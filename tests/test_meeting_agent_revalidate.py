"""Meeting Agent Increment 06.3 — evidence ids and revalidation without YandexGPT."""

from __future__ import annotations

import hashlib
import inspect
import json
import tempfile
import unittest
from pathlib import Path

from agents.meeting_agent.cli import build_parser
from agents.meeting_agent.decision_gate import proposal_id
from agents.meeting_agent.intelligence import analyze_meeting
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.process import revalidate_saved_run
from agents.meeting_agent.runtime_store import latest_report_path, run_dir
from agents.observability.contracts import _ID_RE
from tests.test_meeting_agent_intelligence import TASKS


DECISION = "По поручению SAB-001.01 принимаю решение перенести срок на 31.01.2027."
TRANSCRIPT = f"""Встреча проходила 28.12.2026.

Иван Петров:
[00:07:08] По поручению SAB-001.01 работа выполнена.
[00:10:00] {DECISION}
"""


def _registry(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tasks = []
    for task in TASKS:
        item = dict(task.__dict__)
        item["depends_on"] = list(task.depends_on)
        item["feeds"] = list(task.feeds)
        tasks.append(item)
    path.write_text(json.dumps({"tasks": tasks}, ensure_ascii=False), encoding="utf-8")


def _part(part_id: str, payload: dict, *, status: str = "success") -> dict:
    return {
        "part_id": part_id,
        "status": status,
        "result": status,
        "timestamp_from": "00:07:08",
        "timestamp_to": "00:10:00",
        "request_chars": 120,
        "estimated_tokens": 60,
        "elapsed_ms": 5,
        "payload": payload,
    }


class EvidenceFormatTests(unittest.TestCase):
    def test_cyrillic_status_does_not_break_evidence_refs(self) -> None:
        business_id = proposal_id("3133463253", "SAB-001.01", "status", "выполнен")
        self.assertNotRegex(business_id, r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "observability.sqlite"
            recorder = MeetingObservability(db_path)
            try:
                run_id = recorder.start_run(meeting_id="3133463253", operation="revalidate")
                recorder.record(
                    run_id,
                    operation="human_wait",
                    title="Ожидается подтверждение руководителя",
                    meeting_id="3133463253",
                    task_id="SAB-001.01",
                    proposal_id=business_id,
                    reason="manager_confirmation_required",
                )
                stored = recorder.store.list_events(run_id, limit=20)
            finally:
                recorder.close()
        waits = [event.to_dict() for event in stored if event.to_dict()["detail"].get("operation") == "human_wait"]
        self.assertEqual(len(waits), 1)
        event = waits[0]
        refs = event["human_decision_request"]["evidence_refs"]
        self.assertTrue(refs)
        self.assertTrue(all(_ID_RE.fullmatch(ref) for ref in refs))
        self.assertTrue(_ID_RE.fullmatch(event["interrupt_id"]))
        self.assertIn("выполнен", event["detail"]["proposal_id"])

    def test_range_timestamp_is_rejected_without_inventing_a_timecode(self) -> None:
        report = analyze_meeting(
            transcript_text=TRANSCRIPT,
            tasks=TASKS,
            meeting_id="3133463253",
            meeting_date="2026-12-28",
            transcript_path="fixture.txt",
            llm_payload={
                "proposed_changes": [
                    {
                        "_part_id": "part-002",
                        "task_id": "SAB-001.01",
                        "field": "due_date",
                        "current_value": "30.01.2027",
                        "proposed_value": "31.01.2027",
                        "quote": DECISION,
                        "timestamp": "[00:10:00] - [00:12:00]",
                    }
                ],
                "new_assignments": [
                    {
                        "_part_id": "part-002",
                        "task_id": "SAB-006.1",
                        "assignment": "Совершенно новое поручение вне реестра",
                        "owner": "Иванов",
                    }
                ],
            },
            yandex_used=True,
        )
        self.assertTrue(all("[" not in item.timestamp for item in report.proposed_changes))
        self.assertEqual(report.new_assignments, [])
        ranged = [
            item
            for item in report.validation_rejections
            if item["reason"] == "timestamp_not_a_single_utterance" and item["field"] == "due_date"
        ]
        self.assertEqual(len(ranged), 1)
        self.assertEqual(ranged[0]["part_id"], "part-002")
        self.assertEqual(ranged[0]["task_id"], "SAB-001.01")
        self.assertEqual(ranged[0]["expected_type"], "utterance_timestamp")
        self.assertEqual(ranged[0]["actual_type"], "str")
        missing_quote = [
            item for item in report.validation_rejections if item["reason"] == "evidence_quote_missing"
        ]
        self.assertTrue(missing_quote)
        self.assertEqual(missing_quote[0]["field"], "new_assignment")
        self.assertEqual(missing_quote[0]["expected_type"], "transcript_quote")
        self.assertEqual(missing_quote[0]["actual_type"], "missing")


class RevalidateSavedPartsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        self.meeting_id = "3133463253"
        self.source_id = "ma-source-run"
        source = run_dir(self.meeting_id, self.source_id, self.runtime)
        (source / "parts").mkdir(parents=True)
        (source / "transcript.txt").write_text(TRANSCRIPT, encoding="utf-8")
        _registry(source / "registry_snapshot.json")
        (source / "transcript_ref.json").write_text(
            json.dumps({"source_name": "3133463253_2026-12-28_testhash.txt"}),
            encoding="utf-8",
        )
        self.source_status = source / "status.json"
        self.source_status.write_text('{"status":"failed","detail":{}}', encoding="utf-8")
        self.source_hash = hashlib.sha256(self.source_status.read_bytes()).hexdigest()

    def test_revalidate_merges_saved_parts_without_calling_the_model(self) -> None:
        source = run_dir(self.meeting_id, self.source_id, self.runtime)
        part_one = _part(
            "part-001",
            {
                "proposed_changes": [
                    {
                        "task_id": "SAB-001.01",
                        "field": "due_date",
                        "current_value": "30.01.2027",
                        "proposed_value": "31.01.2027",
                        "quote": DECISION,
                        "timestamp": "00:10:00",
                    }
                ]
            },
        )
        part_two = _part(
            "part-002",
            {
                "proposed_changes": [
                    {
                        "task_id": "SAB-001.01",
                        "field": "owner",
                        "current_value": "Храпов А.С.",
                        "proposed_value": "Олейник А.И.",
                        "quote": "Ответственный будет Олейник Андрей",
                        "timestamp": "[00:16:38] - [00:16:56]",
                    }
                ],
                "new_assignments": [
                    {
                        "task_id": "SAB-006.1",
                        "assignment": "Совершенно новое поручение вне реестра",
                        "owner": "Иванов",
                    }
                ],
                "clarifications": [
                    {
                        "task_id": "SAB-003.01",
                        "clarification": "Модель пересказала обсуждение своими словами.",
                    }
                ],
            },
        )
        (source / "parts" / "part-001.json").write_text(json.dumps(part_one, ensure_ascii=False), encoding="utf-8")
        (source / "parts" / "part-002.json").write_text(json.dumps(part_two, ensure_ascii=False), encoding="utf-8")
        source_text = inspect.getsource(revalidate_saved_run)
        self.assertNotIn("complete_with_yandex", source_text)
        self.assertNotIn("yandex_client", source_text)
        result = revalidate_saved_run(
            meeting_id=self.meeting_id,
            source_run_id=self.source_id,
            runtime_dir=self.runtime,
        )
        self.assertEqual(result["status"], "success", result.get("reason"))
        self.assertNotEqual(result["run_id"], self.source_id)
        self.assertEqual(hashlib.sha256(self.source_status.read_bytes()).hexdigest(), self.source_hash)
        report = json.loads(latest_report_path(self.meeting_id, self.runtime).read_text(encoding="utf-8"))
        self.assertEqual(report["source_run_id"], self.source_id)
        self.assertEqual(report["run_id"], result["run_id"])
        self.assertFalse(report["google_sheets_write"])
        self.assertNotIn("[00:16:38] - [00:16:56]", json.dumps(report["proposed_changes"], ensure_ascii=False))
        self.assertEqual(report["new_assignments"], [])
        reasons = {item["reason"] for item in report["validation_rejections"]}
        self.assertIn("timestamp_not_a_single_utterance", reasons)
        self.assertIn("evidence_quote_missing", reasons)
        self.assertTrue(any(item["field"] == "status" and item["proposed_value"] == "выполнен" for item in report["proposed_changes"]))
        self.assertTrue(any(item["field"] == "due_date" and item["proposed_value"] == "31.01.2027" for item in report["proposed_changes"]))

    def test_incomplete_saved_parts_are_not_published(self) -> None:
        source = run_dir(self.meeting_id, self.source_id, self.runtime)
        (source / "parts" / "part-001.json").write_text(
            json.dumps(_part("part-001", {"proposed_changes": []}), ensure_ascii=False),
            encoding="utf-8",
        )
        (source / "parts" / "part-002.json").write_text(
            json.dumps(_part("part-002", {"proposed_changes": []}, status="failed"), ensure_ascii=False),
            encoding="utf-8",
        )
        previous = latest_report_path(self.meeting_id, self.runtime)
        previous.parent.mkdir(parents=True, exist_ok=True)
        previous.write_text('{"keep":"previous"}', encoding="utf-8")
        before = previous.read_bytes()
        result = revalidate_saved_run(
            meeting_id=self.meeting_id,
            source_run_id=self.source_id,
            runtime_dir=self.runtime,
        )
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["reason"], "saved_parts_incomplete")
        self.assertIn("part-002", result["incomplete_parts"])
        self.assertEqual(previous.read_bytes(), before)
        self.assertEqual(hashlib.sha256(self.source_status.read_bytes()).hexdigest(), self.source_hash)
        self.assertFalse((run_dir(self.meeting_id, result["run_id"], self.runtime) / "report.json").is_file())

    def test_revalidate_command_is_available(self) -> None:
        parser = build_parser()
        help_text = parser._subparsers._group_actions[0].choices["revalidate"].format_help()
        self.assertIn("--run-id", help_text)
        self.assertIn("--meeting-id", help_text)
        self.assertNotIn("--gui-password", help_text)
