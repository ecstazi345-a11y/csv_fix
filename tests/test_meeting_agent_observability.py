"""Meeting Agent Increment 05.2 — observability events on the existing store."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents.meeting_agent.intelligence_cli import main as intelligence_main
from agents.meeting_agent.observability import MeetingObservability
from agents.observability.sqlite_store import SqliteObservabilityStore
from tests.test_meeting_agent_intelligence import TASKS, TRANSCRIPT


class MeetingObservabilityTests(unittest.TestCase):
    def test_records_required_event_attributes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "observability.sqlite"
            recorder = MeetingObservability(db_path)
            try:
                run_id = recorder.start_run(meeting_id="increment03-test", operation="intelligence")
                event_id = recorder.record(
                    run_id,
                    operation="proposal_formed",
                    title="Сформировано предложение изменения",
                    meeting_id="increment03-test",
                    task_id="SAB-001.01",
                    proposal_id="prop-increment03-test-SAB-001.01-due_date-31.01.2027",
                    reason="requires_manager_confirmation",
                    detail={
                        "old_value": "30.01.2027",
                        "new_value": "31.01.2027",
                        "quote": "перенести срок",
                    },
                )
                recorder.finish(run_id, meeting_id="increment03-test")
                events = recorder.events_for_meeting("increment03-test")
            finally:
                recorder.close()
            matched = [item for item in events if item["event_id"] == event_id]
            self.assertEqual(len(matched), 1)
            event = matched[0]
            self.assertEqual(event["run_id"], run_id)
            self.assertEqual(event["meeting_id"], "increment03-test")
            self.assertEqual(event["task_id"], "SAB-001.01")
            self.assertTrue(event["recorded_at"])
            self.assertEqual(event["agent"], "meeting_agent")
            self.assertEqual(event["operation"], "proposal_formed")
            self.assertEqual(event["status"], "OK")
            self.assertEqual(event["reason"], "requires_manager_confirmation")
            self.assertEqual(event["old_value"], "30.01.2027")
            self.assertEqual(event["new_value"], "31.01.2027")
            store = SqliteObservabilityStore(db_path)
            try:
                stored = store.list_events(run_id)
            finally:
                store.close()
            self.assertTrue(any(item.event_id == event_id for item in stored))
            self.assertNotIn("YANDEX_API_KEY", json.dumps([item.to_dict() for item in stored]))

    def test_intelligence_cli_saves_observability_without_transcript_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transcript = root / "meet.txt"
            registry = root / "registry.json"
            report_path = root / "out.json"
            db_path = root / "observability.sqlite"
            transcript.write_text(TRANSCRIPT, encoding="utf-8")
            registry.write_text(
                json.dumps({"tasks": [task.__dict__ for task in TASKS]}, ensure_ascii=False),
                encoding="utf-8",
            )
            with patch.dict(
                "os.environ",
                {"MEETING_AGENT_OBSERVABILITY_PATH": str(db_path)},
            ):
                code = intelligence_main(
                    [
                        "--transcript",
                        str(transcript),
                        "--meeting-id",
                        "4701733774",
                        "--meeting-date",
                        "2026-12-24",
                        "--registry-snapshot",
                        str(registry),
                        "--report-path",
                        str(report_path),
                        "--no-yandex",
                    ]
                )
            self.assertEqual(code, 0)
            recorder = MeetingObservability(db_path)
            try:
                events = recorder.events_for_meeting("4701733774")
            finally:
                recorder.close()
            operations = {item["operation"] for item in events}
            self.assertIn("run_started", operations)
            self.assertIn("transcript_received", operations)
            self.assertIn("registry_read", operations)
            self.assertIn("validation", operations)
            payload = json.dumps(events, ensure_ascii=False)
            self.assertNotIn("Так, контракты и коммерческие условия.", payload)
            self.assertNotIn("YANDEX_API_KEY", payload)

    def test_error_event_is_saved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "observability.sqlite"
            recorder = MeetingObservability(db_path)
            try:
                run_id = recorder.start_run(meeting_id="increment03-test", operation="sheets_write")
                recorder.record(
                    run_id,
                    operation="error",
                    title="Запись не выполнена",
                    meeting_id="increment03-test",
                    task_id="SAB-001.01",
                    reason="current_value_mismatch",
                )
                recorder.finish(run_id, meeting_id="increment03-test", failed=True, reason="current_value_mismatch")
                events = recorder.events_for_meeting("increment03-test")
            finally:
                recorder.close()
            self.assertTrue(any(item["operation"] == "error" and item["status"] == "FAILED" for item in events))


if __name__ == "__main__":
    unittest.main()
