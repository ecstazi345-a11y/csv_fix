"""Meeting Agent Increment 06.2 — long transcripts that exceed the YandexGPT window.

No live YandexGPT call and no Google Sheets write.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from agents.meeting_agent.intelligence import analyze_meeting
from agents.meeting_agent.intelligence_yandex import (
    MAX_OUTPUT_TOKENS,
    complete_with_yandex,
    completion_is_complete,
    request_size_facts,
)
from agents.meeting_agent.long_meeting import (
    INPUT_TOKEN_LIMIT,
    SAFETY_TOKENS,
    PartAnalysisError,
    analyze_transcript_parts,
    input_budget_chars,
    is_input_token_limit_error,
    merge_part_payloads,
    plan_transcript_parts,
    render_utterances,
)
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.process import process_meeting
from agents.meeting_agent.runtime_store import latest_report_path, save_part_result
from agents.meeting_agent.transcript_parse import parse_transcript
from tests.test_meeting_agent_intelligence import TASKS, _task
from agents.meeting_agent.intelligence import compact_registry


REGISTRY = compact_registry(TASKS)
PROPOSAL = "По поручению SAB-001.01 предлагаю перенести срок на 15.02.2027."
DECISION = "По поручению SAB-001.01 принимаю решение перенести срок на 20.03.2027."


def _ok(payload: dict | None = None, **extra) -> dict:
    result = {
        "complete": True,
        "payload": payload
        or {
            "discussed_task_ids": [],
            "proposed_changes": [],
            "new_assignments": [],
            "clarifications": [],
            "discussed_unchanged": [],
        },
        "finish_reason": "stop",
        "prompt_tokens": 21,
        "completion_tokens": 40,
        "elapsed_ms": 7,
    }
    result.update(extra)
    return result


def _change(quote: str, timestamp: str, value: str) -> dict:
    return {
        "task_id": "SAB-001.01",
        "field": "due_date",
        "current_value": "30.01.2027",
        "proposed_value": value,
        "quote": quote,
        "timestamp": timestamp,
        "requires_manager_confirmation": True,
    }


def _transcript(count: int, body: str = "Обсуждаем ход работ по площадке и фиксируем факт") -> str:
    lines = ["Встреча проходила 28.12.2026.", ""]
    previous = ""
    for index in range(count):
        speaker = "Иван Петров" if index % 2 == 0 else "Мария Смирнова"
        if speaker != previous:
            lines.append(f"{speaker}:")
            previous = speaker
        lines.append(f"[{index // 3600:02d}:{(index // 60) % 60:02d}:{index % 60:02d}] {body} {index}.")
    return "\n".join(lines) + "\n"


def _decision_transcript() -> str:
    lines = ["Встреча проходила 28.12.2026.", "", "Иван Петров:", f"[00:00:01] {PROPOSAL}", "[00:00:02] Дальше."]
    for index in range(3, 8):
        lines.append(f"[00:00:0{index}] Промежуточное обсуждение без нового срока {index}.")
    lines.extend(["", "Мария Смирнова:", f"[00:10:00] {DECISION}"])
    return "\n".join(lines) + "\n"


class LongMeetingSplitTests(unittest.TestCase):
    def test_long_transcript_splits_on_utterance_boundaries(self) -> None:
        text = _transcript(80, "Подробный фрагмент совещания " + ("слово " * 160))
        parsed = parse_transcript(text)
        budget = input_budget_chars()
        full_chars = request_size_facts(transcript=text, registry_compact=REGISTRY)["request_chars"]
        self.assertGreater(full_chars, budget)
        parts = plan_transcript_parts(text, REGISTRY)
        self.assertGreater(len(parts), 1)
        flat = [(item.speaker, item.timestamp, item.text) for part in parts for item in part.utterances]
        self.assertEqual(flat, [(item.speaker, item.timestamp, item.text) for item in parsed])
        rendered = render_utterances(parsed)
        again = parse_transcript(rendered)
        self.assertEqual(
            [(item.speaker, item.timestamp, item.text) for item in again],
            [(item.speaker, item.timestamp, item.text) for item in parsed],
        )
        speakers = {item.speaker for item in parsed}
        self.assertEqual(speakers, {"Иван Петров", "Мария Смирнова"})
        calls: list[str] = []

        def caller(part_text: str) -> dict:
            calls.append(part_text)
            self.assertLessEqual(
                request_size_facts(transcript=part_text, registry_compact=REGISTRY)["request_chars"],
                budget,
            )
            return _ok()

        result = analyze_transcript_parts(transcript=text, registry_compact=REGISTRY, caller=caller)
        self.assertEqual(result["mode"], "parts")
        self.assertEqual(result["part_count"], len(calls))
        self.assertGreater(result["part_count"], 1)
        self.assertTrue(calls)
        self.assertNotIn(text, calls)
        combined = "\n".join(calls)
        self.assertIn("Иван Петров", combined)
        self.assertIn("Мария Смирнова", combined)
        for part in parts:
            rendered = part.model_text()
            for utterance in part.utterances:
                self.assertIn(utterance.speaker, rendered)
                self.assertIn(f"[{utterance.timestamp}] {utterance.text}", rendered)
        for index, part in enumerate(parts[1:], start=1):
            self.assertTrue(part.context_utterances)
            self.assertEqual(
                part.context_utterances,
                parts[index - 1].utterances[-len(part.context_utterances) :],
            )
            self.assertLessEqual(part.timestamp_from, part.timestamp_to)

    def test_confirmed_token_limit_splits_the_part_again(self) -> None:
        text = _transcript(8, "Фрагмент")
        text = text.replace("Фрагмент 0.", "МАРКЕР-НАЧАЛО фрагмент.", 1)
        text = text.replace("Фрагмент 7.", "МАРКЕР-КОНЕЦ фрагмент.", 1)
        saved: list[dict] = []

        def caller(part_text: str) -> dict:
            if "МАРКЕР-НАЧАЛО" in part_text and "МАРКЕР-КОНЕЦ" in part_text:
                raise RuntimeError("number of input tokens must be no more than 32768, got 54942")
            return _ok(prompt_tokens=15)

        result = analyze_transcript_parts(
            transcript=text,
            registry_compact=REGISTRY,
            caller=caller,
            save_part=saved.append,
            chars_per_token=100,
        )
        self.assertGreater(result["part_count"], 1)
        self.assertTrue(any(item["result"] == "input_token_limit" for item in saved))
        self.assertTrue(all(item["result"] == "success" or item["status"] == "failed" for item in saved))
        self.assertNotIn("54942", json.dumps(result["payload"], ensure_ascii=False))

    def test_token_limit_phrase_is_recognized(self) -> None:
        exc = RuntimeError("number of input tokens must be no more than 32768, got 54942")
        self.assertTrue(is_input_token_limit_error(exc))
        self.assertFalse(is_input_token_limit_error(RuntimeError("other failure")))

    def test_boundary_duplicate_is_kept_once(self) -> None:
        change = _change(DECISION, "00:10:00", "20.03.2027")
        merged = merge_part_payloads(
            [
                {"proposed_changes": [change], "discussed_task_ids": ["SAB-001.01"]},
                {"proposed_changes": [dict(change)], "discussed_task_ids": ["SAB-001.01"]},
            ],
            transcript=f"Мария Смирнова:\n[00:10:00] {DECISION}\n",
        )
        self.assertEqual(len(merged["proposed_changes"]), 1)
        self.assertEqual(merged["proposed_changes"][0]["proposed_value"], "20.03.2027")
        self.assertEqual(merged["discussed_task_ids"], ["SAB-001.01"])

    def test_early_proposal_and_later_decision(self) -> None:
        text = _decision_transcript()

        def caller(part_text: str) -> dict:
            changes = []
            if PROPOSAL in part_text and DECISION not in part_text:
                changes.append(_change(PROPOSAL, "00:00:01", "15.02.2027"))
            if DECISION in part_text:
                changes.append(_change(DECISION, "00:10:00", "20.03.2027"))
            return _ok(
                {
                    "discussed_task_ids": ["SAB-001.01"],
                    "proposed_changes": changes,
                    "new_assignments": [],
                    "clarifications": [],
                    "discussed_unchanged": [],
                }
            )

        analysis = analyze_transcript_parts(
            transcript=text,
            registry_compact=REGISTRY,
            caller=caller,
            max_input_tokens=MAX_OUTPUT_TOKENS + SAFETY_TOKENS + 1,
        )
        self.assertEqual(analysis["mode"], "parts")
        self.assertGreater(analysis["part_count"], 1)
        self.assertEqual(
            [item["proposed_value"] for item in analysis["payload"]["proposed_changes"]],
            ["20.03.2027"],
        )
        reasons = {item["reason"] for item in analysis["payload"]["clarifications"]}
        self.assertIn("intermediate_proposal_not_a_decision", reasons)
        report = analyze_meeting(
            transcript_text=text,
            tasks=TASKS,
            meeting_id="3133463253",
            meeting_date="2026-12-28",
            transcript_path="fixture.txt",
            llm_payload=analysis["payload"],
            yandex_used=True,
        )
        values = [item.proposed_value for item in report.proposed_changes]
        self.assertEqual(values, ["20.03.2027"])
        self.assertIn("принимаю решение", report.proposed_changes[0].quote)
        self.assertEqual(report.proposed_changes[0].timestamp, "00:10:00")
        self.assertTrue(report.proposed_changes[0].requires_manager_confirmation)
        self.assertNotIn("15.02.2027", values)
        self.assertTrue(any(item.reason == "intermediate_proposal_not_a_decision" for item in report.clarifications))

    def test_quote_missing_from_transcript_cannot_override_decision(self) -> None:
        text = _decision_transcript()
        invented = "принимаю решение перенести срок на 01.04.2027"
        merged = merge_part_payloads(
            [
                {"proposed_changes": [_change(DECISION, "00:10:00", "20.03.2027")]},
                {"proposed_changes": [_change(invented, "00:12:00", "01.04.2027")]},
            ],
            transcript=text,
        )
        self.assertEqual(merged["proposed_changes"][0]["proposed_value"], "20.03.2027")
        self.assertTrue(
            any(item["reason"] == "llm_quote_not_found_in_transcript" for item in merged["clarifications"])
        )
        report = analyze_meeting(
            transcript_text=text,
            tasks=TASKS,
            meeting_id="3133463253",
            meeting_date="2026-12-28",
            transcript_path="fixture.txt",
            llm_payload=merged,
            yandex_used=True,
        )
        self.assertEqual([item.proposed_value for item in report.proposed_changes], ["20.03.2027"])
        self.assertIn(DECISION, text)

    def test_several_speakers_stay_on_their_utterances(self) -> None:
        text = _transcript(6, "Реплика участников")
        parts = plan_transcript_parts(
            text,
            REGISTRY,
            max_input_tokens=MAX_OUTPUT_TOKENS + SAFETY_TOKENS + 1,
        )
        self.assertGreater(len(parts), 1)
        for part in parts:
            rendered = part.model_text()
            for utterance in part.utterances:
                self.assertIn(f"[{utterance.timestamp}] {utterance.text}", rendered)
                self.assertIn(utterance.speaker, rendered)
                self.assertIn(utterance.speaker, {"Иван Петров", "Мария Смирнова"})

    def test_truncated_response_is_not_success(self) -> None:
        self.assertEqual(MAX_OUTPUT_TOKENS, 1800)
        self.assertEqual(INPUT_TOKEN_LIMIT, 32768)
        self.assertFalse(
            completion_is_complete(
                content='{"proposed_changes": []}',
                finish_reason="length",
                completion_tokens=1800,
            )
        )
        self.assertFalse(
            completion_is_complete(content='{"proposed_changes": [', finish_reason="stop", completion_tokens=20)
        )
        self.assertTrue(
            completion_is_complete(
                content='{"proposed_changes": []}',
                finish_reason="stop",
                completion_tokens=20,
            )
        )
        saved: list[dict] = []
        text = "Иван Петров:\n[00:00:01] Одна реплика без решения.\n"
        with self.assertRaises(PartAnalysisError) as caught:
            analyze_transcript_parts(
                transcript=text,
                registry_compact=REGISTRY,
                caller=lambda part_text: {
                    "complete": False,
                    "payload": {"proposed_changes": [_change(PROPOSAL, "00:00:01", "15.02.2027")]},
                    "finish_reason": "length",
                    "completion_tokens": 1800,
                    "prompt_tokens": 11,
                    "elapsed_ms": 5,
                },
                save_part=saved.append,
            )
        self.assertIn("response_truncated", str(caught.exception))
        self.assertEqual(saved[0]["status"], "failed")
        self.assertEqual(saved[0]["result"], "response_truncated")
        self.assertIsNone(saved[0]["payload"])

    def test_truncated_part_is_split_and_its_payload_is_discarded(self) -> None:
        text = _transcript(4, "Фрагмент")
        text = text.replace("Фрагмент 0.", "МАРКЕР-НАЧАЛО.", 1)
        text = text.replace("Фрагмент 3.", "МАРКЕР-КОНЕЦ. " + DECISION, 1)
        saved: list[dict] = []

        def caller(part_text: str) -> dict:
            if "МАРКЕР-НАЧАЛО" in part_text and "МАРКЕР-КОНЕЦ" in part_text:
                return {
                    "complete": False,
                    "payload": {"proposed_changes": [_change("POISON", "00:00:00", "01.01.1999")]},
                    "finish_reason": "length",
                    "completion_tokens": 1800,
                    "elapsed_ms": 4,
                }
            if DECISION in part_text:
                return _ok({"proposed_changes": [_change(DECISION, "00:00:03", "20.03.2027")]})
            return _ok()

        result = analyze_transcript_parts(
            transcript=text,
            registry_compact=REGISTRY,
            caller=caller,
            save_part=saved.append,
        )
        self.assertTrue(any(item["result"] == "response_truncated" for item in saved))
        self.assertEqual(result["payload"]["proposed_changes"][0]["proposed_value"], "20.03.2027")
        self.assertNotIn("POISON", json.dumps(result["payload"], ensure_ascii=False))
        self.assertNotIn("01.01.1999", json.dumps(result["payload"], ensure_ascii=False))

    def test_one_part_error_fails_the_analysis(self) -> None:
        text = _transcript(6, "Фрагмент для ошибки части")
        saved: list[dict] = []
        calls = {"count": 0}

        def caller(part_text: str) -> dict:
            calls["count"] += 1
            if calls["count"] == 2:
                raise RuntimeError("provider_down")
            return _ok()

        with self.assertRaises(PartAnalysisError):
            analyze_transcript_parts(
                transcript=text,
                registry_compact=REGISTRY,
                caller=caller,
                save_part=saved.append,
                max_input_tokens=MAX_OUTPUT_TOKENS + SAFETY_TOKENS + 1,
            )
        self.assertTrue(any(item["result"] == "success" for item in saved))
        self.assertTrue(any(item["result"] == "model_error" for item in saved))

    def test_short_transcript_stays_one_request(self) -> None:
        text = "Иван Петров:\n[00:00:01] Короткое совещание без переноса.\n"
        calls: list[str] = []

        def caller(part_text: str) -> dict:
            calls.append(part_text)
            return _ok(prompt_tokens=8)

        result = analyze_transcript_parts(transcript=text, registry_compact=REGISTRY, caller=caller)
        self.assertEqual(calls, [text])
        self.assertEqual(result["mode"], "single")
        self.assertEqual(result["part_count"], 1)
        self.assertEqual(result["parts"][0]["prompt_tokens"], 8)
        self.assertEqual(result["parts"][0]["timestamp_from"], "00:00:01")
        self.assertEqual(result["parts"][0]["timestamp_to"], "00:00:01")


class LongMeetingProcessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        self.registry = self.runtime / "sheets" / "assignment_registry.json"
        self.registry.parent.mkdir(parents=True)
        tasks = []
        for task in TASKS:
            item = dict(task.__dict__)
            item["depends_on"] = list(task.depends_on)
            item["feeds"] = list(task.feeds)
            tasks.append(item)
        self.registry.write_text(json.dumps({"tasks": tasks}, ensure_ascii=False), encoding="utf-8")
        self.obs = self.runtime / "observability.sqlite"
        historical = self.runtime / "intelligence"
        historical.mkdir(parents=True)
        self.historical = historical / "meeting_proposals.json"
        self.historical.write_text('{"keep":"previous-report"}', encoding="utf-8")
        self.synthetic = historical / "test_due_date_proposals.json"
        self.synthetic.write_text('{"keep":"synthetic-report"}', encoding="utf-8")

    def _write_transcript(self, meeting_id: str, meeting_date: str, text: str) -> None:
        folder = self.runtime / "transcripts"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{meeting_id}_{meeting_date}_testhash12.txt").write_text(text, encoding="utf-8")

    def test_part_error_does_not_publish_success_or_touch_previous_reports(self) -> None:
        previous_id = "4701733774"
        self._write_transcript(previous_id, "2026-12-24", "Иван Петров:\n[00:00:01] Короткий прошлый отчёт.\n")
        previous = process_meeting(
            meeting_id=previous_id,
            meeting_date="2026-12-24",
            runtime_dir=self.runtime,
            registry_snapshot=str(self.registry),
            skip_ingest=True,
            no_yandex=True,
            require_llm=False,
            observability_path=self.obs,
        )
        self.assertEqual(previous["status"], "success")
        before = latest_report_path(previous_id, self.runtime).read_bytes()
        historical_before = self.historical.read_bytes()
        synthetic_before = self.synthetic.read_bytes()
        long_id = "3133463253"
        self._write_transcript(long_id, "2026-12-28", _transcript(80, "Длинный фрагмент " + ("слово " * 160)))
        calls = {"count": 0}

        def fake_complete(*, transcript: str, registry_compact: list, probe: bool = False) -> dict:
            calls["count"] += 1
            if calls["count"] == 2:
                raise RuntimeError("provider_down")
            return _ok()

        with (
            patch("agents.meeting_agent.process.yandex_meeting_available", return_value=True),
            patch("agents.meeting_agent.process.ensure_yandex_transport", return_value=None),
            patch("agents.meeting_agent.process.complete_with_yandex", side_effect=fake_complete),
        ):
            failed = process_meeting(
                meeting_id=long_id,
                meeting_date="2026-12-28",
                runtime_dir=self.runtime,
                registry_snapshot=str(self.registry),
                skip_ingest=True,
                no_yandex=False,
                require_llm=True,
                observability_path=self.obs,
            )
        self.assertEqual(failed["status"], "failed")
        self.assertFalse(latest_report_path(long_id, self.runtime).is_file())
        self.assertEqual(latest_report_path(previous_id, self.runtime).read_bytes(), before)
        self.assertEqual(hashlib.sha256(before).hexdigest(), hashlib.sha256(latest_report_path(previous_id, self.runtime).read_bytes()).hexdigest())
        self.assertEqual(self.historical.read_bytes(), historical_before)
        self.assertEqual(self.synthetic.read_bytes(), synthetic_before)
        self.assertGreaterEqual(calls["count"], 1)
        self.assertFalse((self.runtime / "sheets_write" / "journal.json").is_file())
        part_files = list((self.runtime / "intelligence" / "meetings").glob("*/runs/*/parts/*.json"))
        self.assertTrue(part_files)
        self.assertTrue(any(json.loads(path.read_text(encoding="utf-8"))["status"] == "failed" for path in part_files))

    def test_long_success_records_parts_and_does_not_write_sheets(self) -> None:
        source = Path("agents/meeting_agent/process.py").read_text(encoding="utf-8")
        long_source = Path("agents/meeting_agent/long_meeting.py").read_text(encoding="utf-8")
        self.assertNotIn("apply_due_date_change", source)
        self.assertNotIn("authorized_session", source)
        self.assertNotIn("update_cell", source)
        self.assertNotIn("apply_due_date_change", long_source)
        self.assertNotIn("update_cell", long_source)
        meeting_id = "3133463253"
        self._write_transcript(meeting_id, "2026-12-28", _transcript(80, "Длинный фрагмент " + ("слово " * 160)))

        def fake_complete(*, transcript: str, registry_compact: list, probe: bool = False) -> dict:
            return _ok()

        with (
            patch("agents.meeting_agent.process.yandex_meeting_available", return_value=True),
            patch("agents.meeting_agent.process.ensure_yandex_transport", return_value=None),
            patch("agents.meeting_agent.process.complete_with_yandex", side_effect=fake_complete),
        ):
            result = process_meeting(
                meeting_id=meeting_id,
                meeting_date="2026-12-28",
                runtime_dir=self.runtime,
                registry_snapshot=str(self.registry),
                skip_ingest=True,
                no_yandex=False,
                require_llm=True,
                observability_path=self.obs,
            )
        self.assertEqual(result["status"], "success")
        self.assertFalse(result["google_sheets_write"])
        report = json.loads(latest_report_path(meeting_id, self.runtime).read_text(encoding="utf-8"))
        self.assertFalse(report["google_sheets_write"])
        self.assertFalse((self.runtime / "sheets_write" / "journal.json").is_file())
        part_files = sorted((self.runtime / "intelligence" / "meetings").glob("*/runs/*/parts/*.json"))
        self.assertGreaterEqual(len(part_files), 2)
        payloads = [json.loads(path.read_text(encoding="utf-8")) for path in part_files]
        for item in payloads:
            self.assertTrue(item["part_id"])
            self.assertTrue(item["timestamp_from"])
            self.assertTrue(item["timestamp_to"])
            self.assertGreater(item["request_chars"], 0)
            self.assertGreater(item["estimated_tokens"], 0)
            self.assertGreaterEqual(item["elapsed_ms"], 0)
            self.assertEqual(item["result"], "success")
            self.assertEqual(item["prompt_tokens"], 21)
            self.assertEqual(item["status"], "success")
        validation = json.loads(
            next((self.runtime / "intelligence" / "meetings").glob("*/runs/*/validation.json")).read_text(encoding="utf-8")
        )
        self.assertGreaterEqual(validation["part_count"], 2)
        self.assertEqual(validation["merge_result"], "merged")
        self.assertTrue(validation["analysis_mode"])
        recorder = MeetingObservability(self.obs)
        try:
            events = recorder.store.list_events(result["run_id"], limit=500)
        finally:
            recorder.close()
        details = [event.to_dict()["detail"] for event in events]
        part_details = [item for item in details if item.get("part_id")]
        self.assertGreaterEqual(len(part_details), 2)
        self.assertTrue(any(item.get("result") == "success" for item in part_details))
        self.assertTrue(any("merge_result" in item for item in details))
        self.assertTrue(any(item.get("validation_result") for item in details))

    def test_short_meeting_process_sends_the_original_transcript_once(self) -> None:
        text = "Иван Петров:\n[00:00:01] Короткое совещание без переноса.\n"
        self._write_transcript("4701999001", "2026-12-27", text)
        seen: list[str] = []

        def fake_complete(*, transcript: str, registry_compact: list, probe: bool = False) -> dict:
            seen.append(transcript)
            return _ok()

        with (
            patch("agents.meeting_agent.process.yandex_meeting_available", return_value=True),
            patch("agents.meeting_agent.process.ensure_yandex_transport", return_value=None),
            patch("agents.meeting_agent.process.complete_with_yandex", side_effect=fake_complete),
        ):
            result = process_meeting(
                meeting_id="4701999001",
                meeting_date="2026-12-27",
                runtime_dir=self.runtime,
                registry_snapshot=str(self.registry),
                skip_ingest=True,
                no_yandex=False,
                require_llm=True,
                observability_path=self.obs,
            )
        self.assertEqual(result["status"], "success")
        self.assertEqual(seen, [text])
        self.assertFalse(result["google_sheets_write"])

    def test_part_file_is_stored_under_the_run_only(self) -> None:
        path = save_part_result(
            meeting_id="3133463253",
            run_id="ma-test-part",
            part_id="part-001",
            payload={"part_id": "part-001", "status": "failed", "result": "model_error"},
            runtime_dir=self.runtime,
        )
        self.assertTrue(path.is_file())
        self.assertIn("ma-test-part", str(path))
        self.assertFalse(latest_report_path("3133463253", self.runtime).is_file())


class YandexCompletionTests(unittest.TestCase):
    def test_truncated_completion_is_not_returned_as_payload(self) -> None:
        captured: dict = {}

        def create(**kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        finish_reason="length",
                        message=SimpleNamespace(content='{"proposed_changes": []}'),
                    )
                ],
                usage=SimpleNamespace(prompt_tokens=100, completion_tokens=1800),
            )

        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        with (
            patch(
                "agents.meeting_agent.intelligence_yandex.yandex_configuration",
                return_value={"base_url": "https://llm.example.test", "folder_id": "folder", "model": "yandexgpt/latest"},
            ),
            patch("agents.meeting_agent.intelligence_yandex.yandex_client", return_value=client),
            patch(
                "agents.meeting_agent.intelligence_yandex.probe_yandex_transport",
                return_value={"tls_ok": True},
            ),
        ):
            result = complete_with_yandex(transcript="Иван:\n[00:00:01] Текст.\n", registry_compact=[])
        self.assertFalse(result["complete"])
        self.assertIsNone(result["payload"])
        self.assertEqual(result["finish_reason"], "length")
        self.assertEqual(result["completion_tokens"], 1800)
        self.assertEqual(captured["max_tokens"], 1800)
        self.assertEqual(captured["temperature"], 0)
        self.assertNotIn("folder", json.dumps(result))


class RegistryShapeTests(unittest.TestCase):
    def test_fixture_task_still_builds(self) -> None:
        task = _task()
        self.assertEqual(task.task_id, "SAB-001.01")
