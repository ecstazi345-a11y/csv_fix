"""Meeting Agent Increment 06.0 — multi-meeting storage and processing."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents.meeting_agent.config import LIVE_CHECK_MEETING_ID
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.process import process_meeting
from agents.meeting_agent.runtime_store import (
    latest_report_path,
    list_run_statuses,
    run_dir,
)
from tests.test_meeting_agent_intelligence import TASKS, TRANSCRIPT

WEB_DIR = Path(__file__).resolve().parents[1] / "web"
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))
from meeting_workbench.read_model import load_workspace


SECOND_ID = "4701999001"
SECOND_DATE = "2026-12-27"
SECOND_TRANSCRIPT = """\
Встреча проходила 27.12.2026.

Руководитель:
[00:00:01] По поручению SAB-001.01 принимаю решение перенести срок с 30.01.2027 на 31.01.2027.
"""


def _write_registry(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tasks = []
    for task in TASKS:
        item = dict(task.__dict__)
        item["depends_on"] = list(task.depends_on)
        item["feeds"] = list(task.feeds)
        tasks.append(item)
    path.write_text(json.dumps({"tasks": tasks}, ensure_ascii=False), encoding="utf-8")


def _write_transcript(runtime: Path, meeting_id: str, meeting_date: str, text: str) -> Path:
    folder = runtime / "transcripts"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{meeting_id}_{meeting_date}_testhash12.txt"
    path.write_text(text, encoding="utf-8")
    return path


class MultiMeetingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        self.registry = self.runtime / "sheets" / "assignment_registry.json"
        _write_registry(self.registry)
        self.obs = self.runtime / "observability.sqlite"

    def _process(self, meeting_id: str, meeting_date: str, **kwargs):
        return process_meeting(
            meeting_id=meeting_id,
            meeting_date=meeting_date,
            runtime_dir=self.runtime,
            registry_snapshot=str(self.registry),
            skip_ingest=True,
            no_yandex=True,
            require_llm=False,
            observability_path=self.obs,
            **kwargs,
        )

    def test_live_check_constant_remains_first_meeting(self) -> None:
        self.assertEqual(LIVE_CHECK_MEETING_ID, "4701733774")
        source = Path("agents/meeting_agent/cli.py").read_text(encoding="utf-8")
        self.assertIn("LIVE_CHECK_MEETING_ID", source)
        self.assertIn('"process"', source)

    def test_two_meetings_are_stored_independently(self) -> None:
        _write_transcript(self.runtime, "4701733774", "2026-12-24", TRANSCRIPT)
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        first = self._process("4701733774", "2026-12-24")
        second = self._process(SECOND_ID, SECOND_DATE)
        self.assertEqual(first["status"], "success")
        self.assertEqual(second["status"], "success")
        self.assertNotEqual(first["run_id"], second["run_id"])
        first_report = json.loads(latest_report_path("4701733774", self.runtime).read_text(encoding="utf-8"))
        second_report = json.loads(latest_report_path(SECOND_ID, self.runtime).read_text(encoding="utf-8"))
        self.assertEqual(first_report["meeting_id"], "4701733774")
        self.assertEqual(second_report["meeting_id"], SECOND_ID)
        self.assertTrue((run_dir("4701733774", first["run_id"], self.runtime) / "transcript.txt").is_file())
        self.assertTrue((run_dir(SECOND_ID, second["run_id"], self.runtime) / "registry_snapshot.json").is_file())
        self.assertTrue((run_dir(SECOND_ID, second["run_id"], self.runtime) / "validation.json").is_file())
        historical = self.runtime / "intelligence" / "meeting_proposals.json"
        self.assertFalse(historical.is_file())

    def test_reprocess_keeps_previous_successful_run(self) -> None:
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        first = self._process(SECOND_ID, SECOND_DATE)
        first_report = run_dir(SECOND_ID, first["run_id"], self.runtime) / "report.json"
        before = hashlib.sha256(first_report.read_bytes()).hexdigest()
        second = self._process(SECOND_ID, SECOND_DATE)
        self.assertEqual(second["status"], "success")
        self.assertNotEqual(first["run_id"], second["run_id"])
        after = hashlib.sha256(first_report.read_bytes()).hexdigest()
        self.assertEqual(before, after)
        latest = json.loads(latest_report_path(SECOND_ID, self.runtime).read_text(encoding="utf-8"))
        self.assertEqual(latest["run_id"], second["run_id"])
        statuses = list_run_statuses(SECOND_ID, self.runtime)
        self.assertEqual(len(statuses), 2)
        self.assertTrue(all(item["status"] == "success" for item in statuses))

    def test_failed_run_does_not_replace_successful_report(self) -> None:
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        success = self._process(SECOND_ID, SECOND_DATE)
        latest = latest_report_path(SECOND_ID, self.runtime)
        before = latest.read_text(encoding="utf-8")
        with patch("agents.meeting_agent.process.yandex_meeting_available", return_value=False):
            failed = process_meeting(
                meeting_id=SECOND_ID,
                meeting_date=SECOND_DATE,
                runtime_dir=self.runtime,
                registry_snapshot=str(self.registry),
                skip_ingest=True,
                no_yandex=False,
                require_llm=True,
                observability_path=self.obs,
            )
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["reason"], "yandex_required")
        self.assertEqual(latest.read_text(encoding="utf-8"), before)
        statuses = {item["run_id"]: item["status"] for item in list_run_statuses(SECOND_ID, self.runtime)}
        self.assertEqual(statuses[success["run_id"]], "success")
        self.assertEqual(statuses[failed["run_id"]], "failed")

    def test_observability_is_bound_to_meeting_id(self) -> None:
        _write_transcript(self.runtime, "4701733774", "2026-12-24", TRANSCRIPT)
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        first = self._process("4701733774", "2026-12-24")
        second = self._process(SECOND_ID, SECOND_DATE)
        recorder = MeetingObservability(self.obs)
        try:
            first_events = recorder.events_for_meeting("4701733774")
            second_events = recorder.events_for_meeting(SECOND_ID)
        finally:
            recorder.close()
        self.assertTrue(first_events)
        self.assertTrue(second_events)
        self.assertTrue(all(item["meeting_id"] == "4701733774" for item in first_events))
        self.assertTrue(all(item["meeting_id"] == SECOND_ID for item in second_events))
        self.assertTrue(any(item["run_id"] == first["run_id"] for item in first_events))
        self.assertTrue(any(item["run_id"] == second["run_id"] for item in second_events))
        self.assertFalse(any(item["run_id"] == second["run_id"] for item in first_events))

    def test_process_does_not_write_google_sheets(self) -> None:
        source = Path("agents/meeting_agent/process.py").read_text(encoding="utf-8")
        self.assertNotIn("apply_due_date_change", source)
        self.assertNotIn("authorized_session", source)
        self.assertNotIn("update_cell", source)
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        result = self._process(SECOND_ID, SECOND_DATE)
        self.assertEqual(result["status"], "success")
        self.assertFalse(result["google_sheets_write"])
        report = json.loads(latest_report_path(SECOND_ID, self.runtime).read_text(encoding="utf-8"))
        self.assertFalse(report["google_sheets_write"])
        self.assertFalse((self.runtime / "sheets_write" / "journal.json").is_file())

    def test_workbench_lists_and_selects_new_meeting(self) -> None:
        historical = self.runtime / "intelligence"
        historical.mkdir(parents=True)
        (historical / "meeting_proposals.json").write_text(
            json.dumps(
                {
                    "meeting_id": "4701733774",
                    "meeting_date": "2026-12-24",
                    "analysis_mode": "deterministic+yandexgpt",
                    "proposed_changes": [],
                    "discussed_task_ids": ["SAB-001.01"],
                    "discussed_unchanged": [],
                    "new_assignments": [],
                    "clarifications": [],
                    "notes": [],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        _write_transcript(self.runtime, SECOND_ID, SECOND_DATE, SECOND_TRANSCRIPT)
        result = self._process(SECOND_ID, SECOND_DATE)
        self.assertEqual(result["status"], "success")
        model = load_workspace(self.runtime)
        ids = [item["meeting_id"] for item in model["meetings"]]
        self.assertIn("4701733774", ids)
        self.assertIn(SECOND_ID, ids)
        selected = load_workspace(self.runtime, SECOND_ID)["selected"]
        self.assertEqual(selected["meeting_id"], SECOND_ID)
        self.assertEqual(selected["kind"], "real")
        events = selected["observability_events"]
        self.assertTrue(events)
        self.assertTrue(all(item["meeting_id"] == SECOND_ID for item in events))
        first = load_workspace(self.runtime, "4701733774")["selected"]
        self.assertEqual(first["meeting_id"], "4701733774")
        self.assertEqual(first["meeting_date"], "2026-12-24")


if __name__ == "__main__":
    unittest.main()
