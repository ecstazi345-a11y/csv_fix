"""Meeting Agent Increment 05.2 — confirmation, authority, write verification, replay."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agents.meeting_agent.decision_gate import (
    AUTH_UNAVAILABLE,
    DecisionGateError,
    confirm_proposal,
    execute_confirmed_change,
    reject_proposal,
    verify_written_result,
)
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.sheets_write_config import TEST_SPREADSHEET_ID, WORKING_SPREADSHEET_ID
from tests.test_meeting_agent_sheets_write import PROPOSAL, FakeSheetsClient


class DecisionGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.proposal_path = self.root / "proposal.json"
        self.journal_path = self.root / "journal.json"
        self.decisions_path = self.root / "decisions.json"
        self.db_path = self.root / "observability.sqlite"
        self.proposal_path.write_text(json.dumps(PROPOSAL, ensure_ascii=False), encoding="utf-8")
        self.observability = MeetingObservability(self.db_path)
        self.addCleanup(self.observability.close)

    def test_unidentified_actor_cannot_confirm_or_execute(self) -> None:
        with self.assertRaises(DecisionGateError) as raised:
            confirm_proposal(
                actor="",
                meeting_id="increment03-test",
                task_id="SAB-001.01",
                field="due_date",
                current_value="30.01.2027",
                proposed_value="31.01.2027",
                quote=PROPOSAL["proposed_changes"][0]["quote"],
                decisions_path=self.decisions_path,
            )
        self.assertIn("нет достоверной авторизации", str(raised.exception))
        self.assertEqual(str(raised.exception), AUTH_UNAVAILABLE)
        client = FakeSheetsClient()
        with self.assertRaises(DecisionGateError):
            execute_confirmed_change(
                client,
                actor="",
                meeting_id="increment03-test",
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                proposal_path=self.proposal_path,
                journal_path=self.journal_path,
                decisions_path=self.decisions_path,
            )
        self.assertEqual(client.writes, [])

    def test_unconfirmed_execution_is_forbidden(self) -> None:
        client = FakeSheetsClient()
        with self.assertRaises(DecisionGateError) as raised:
            execute_confirmed_change(
                client,
                actor="manager.sintark",
                meeting_id="increment03-test",
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                proposal_path=self.proposal_path,
                journal_path=self.journal_path,
                decisions_path=self.decisions_path,
            )
        self.assertEqual(str(raised.exception), "unconfirmed_execution_forbidden")
        self.assertEqual(client.writes, [])

    def test_confirmed_write_is_verified_and_replay_does_not_duplicate(self) -> None:
        confirm_proposal(
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            field="due_date",
            current_value="30.01.2027",
            proposed_value="31.01.2027",
            quote=PROPOSAL["proposed_changes"][0]["quote"],
            decisions_path=self.decisions_path,
            observability=self.observability,
        )
        client = FakeSheetsClient()
        first = execute_confirmed_change(
            client,
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal_path=self.proposal_path,
            journal_path=self.journal_path,
            decisions_path=self.decisions_path,
            observability=self.observability,
        )
        self.assertTrue(first["written"])
        self.assertEqual(first["verified_value"], "31.01.2027")
        self.assertEqual(len(client.writes), 1)
        second = execute_confirmed_change(
            client,
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal_path=self.proposal_path,
            journal_path=self.journal_path,
            decisions_path=self.decisions_path,
            observability=self.observability,
        )
        self.assertEqual(second["mode"], "already-applied")
        self.assertEqual(len(client.writes), 1)
        checked = verify_written_result(
            client,
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            proposed_value="31.01.2027",
            observability=self.observability,
        )
        self.assertTrue(checked["matched"])
        events = self.observability.events_for_meeting("increment03-test")
        operations = {item["operation"] for item in events}
        self.assertIn("human_confirmed", operations)
        self.assertIn("write_completed", operations)
        self.assertIn("write_verified", operations)
        self.assertIn("replay_blocked", operations)

    def test_working_registry_write_is_forbidden(self) -> None:
        confirm_proposal(
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            field="due_date",
            current_value="30.01.2027",
            proposed_value="31.01.2027",
            quote=PROPOSAL["proposed_changes"][0]["quote"],
            decisions_path=self.decisions_path,
        )
        client = FakeSheetsClient()
        with self.assertRaises(DecisionGateError) as raised:
            execute_confirmed_change(
                client,
                actor="manager.sintark",
                meeting_id="increment03-test",
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                spreadsheet_id=WORKING_SPREADSHEET_ID,
                proposal_path=self.proposal_path,
                journal_path=self.journal_path,
                decisions_path=self.decisions_path,
            )
        self.assertEqual(str(raised.exception), "working_registry_write_forbidden")
        self.assertEqual(client.writes, [])
        self.assertEqual(TEST_SPREADSHEET_ID, "1DAY0fJD8onR5FWhoRk_HJcixmDddRkbtR3_9sGEJqew")

    def test_reject_is_saved_for_identified_actor(self) -> None:
        record = reject_proposal(
            actor="manager.sintark",
            meeting_id="increment03-test",
            task_id="SAB-001.01",
            field="due_date",
            current_value="30.01.2027",
            proposed_value="31.01.2027",
            quote=PROPOSAL["proposed_changes"][0]["quote"],
            decisions_path=self.decisions_path,
            observability=self.observability,
        )
        self.assertEqual(record["status"], "rejected")
        events = self.observability.events_for_meeting("increment03-test")
        self.assertTrue(any(item["operation"] == "human_rejected" for item in events))


if __name__ == "__main__":
    unittest.main()
