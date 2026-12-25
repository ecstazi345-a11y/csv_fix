"""
Meeting Agent Increment 04 — controlled due-date write tests.

No live Google write. Run:
  python -m unittest tests.test_meeting_agent_sheets_write -v
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agents.meeting_agent.sheets_write import (
    SheetsWriteError,
    apply_due_date_change,
    load_due_date_proposal,
    preview_due_date_change,
)
from agents.meeting_agent.sheets_write_config import (
    TEST_SPREADSHEET_ID,
    WORKING_SPREADSHEET_ID,
)

PROPOSAL = {
    "proposed_changes": [
        {
            "task_id": "SAB-001.01",
            "field": "due_date",
            "current_value": "30.01.2027",
            "proposed_value": "31.01.2027",
            "quote": "По поручению SAB-001.01 принимаю решение перенести срок с 30.01.2027 на 31.01.2027.",
            "timestamp": "00:00:01",
            "requires_manager_confirmation": True,
        }
    ]
}

HEADER = ["ID поручения", "Ответственный", "Обязательство", "Срок", "Статус"]


class FakeSheetsClient:
    def __init__(self, due_value: object = "30.01.2027", formula: str = "") -> None:
        self.due_value = due_value
        self.formula = formula
        self.writes: list[tuple[str, str, object, str]] = []

    def _rows(self, render: str) -> list[list[object]]:
        due: object
        if render == "FORMULA":
            due = self.formula or self.due_value
        elif render == "UNFORMATTED_VALUE":
            due = self.due_value
        else:
            due = self.due_value
            if isinstance(due, (int, float)):
                due = "30.01.2027" if float(due) == 46417 else "31.01.2027"
        return [
            ["Реестр", "", "", "", ""],
            HEADER,
            ["SAB-001.01", "Храпов А.С.", "Разработка и передача ФА", due, "Назначено"],
            ["SAB-001.02", "Храпов А.С.", "Расценки в ВОР", "18.01.2027", "Назначено"],
        ]

    def get_values(self, spreadsheet_id: str, range_a1: str, render: str) -> list[list[object]]:
        return self._rows(render)

    def update_cell(
        self,
        spreadsheet_id: str,
        range_a1: str,
        value: object,
        input_option: str,
    ) -> None:
        self.writes.append((spreadsheet_id, range_a1, value, input_option))
        self.due_value = value


class SheetsWriteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.proposal_path = root / "proposal.json"
        self.journal_path = root / "journal.json"
        self.proposal_path.write_text(json.dumps(PROPOSAL, ensure_ascii=False), encoding="utf-8")
        self.proposal = load_due_date_proposal(self.proposal_path)

    def test_success_preview_and_confirmed_write(self) -> None:
        client = FakeSheetsClient()
        preview = preview_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            proposal=self.proposal,
            journal_path=self.journal_path,
        )
        self.assertEqual(preview.old_value, "30.01.2027")
        self.assertEqual(preview.new_value, "31.01.2027")
        self.assertTrue(preview.quote)
        self.assertTrue(preview.dry_run)
        result = apply_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_write=True,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
        )
        self.assertTrue(result["written"])
        self.assertEqual(result["verified_value"], "31.01.2027")
        self.assertEqual(len(client.writes), 1)
        self.assertEqual(client.writes[0][2], "31.01.2027")
        journal = json.loads(self.journal_path.read_text(encoding="utf-8"))
        self.assertEqual(journal["events"][-1]["status"], "written")

    def test_without_confirmation_does_not_write(self) -> None:
        client = FakeSheetsClient()
        result = apply_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_write=False,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
        )
        self.assertEqual(result["mode"], "dry-run")
        self.assertFalse(result["written"])
        self.assertEqual(client.writes, [])
        self.assertEqual(client.due_value, "30.01.2027")

    def test_current_value_mismatch_stops(self) -> None:
        client = FakeSheetsClient(due_value="29.01.2027")
        with self.assertRaises(SheetsWriteError) as ctx:
            apply_due_date_change(
                client,
                spreadsheet_id=TEST_SPREADSHEET_ID,
                confirm_write=True,
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                proposal=self.proposal,
                journal_path=self.journal_path,
            )
        self.assertIn("current_value_mismatch", str(ctx.exception))
        self.assertEqual(client.writes, [])

    def test_repeat_execution_does_not_write_again(self) -> None:
        client = FakeSheetsClient()
        first = apply_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_write=True,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
        )
        second = apply_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_write=True,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
        )
        self.assertTrue(first["written"])
        self.assertFalse(second["written"])
        self.assertEqual(second["mode"], "already-applied")
        self.assertEqual(len(client.writes), 1)

    def test_write_to_another_spreadsheet_is_forbidden(self) -> None:
        client = FakeSheetsClient()
        with self.assertRaises(SheetsWriteError) as ctx:
            apply_due_date_change(
                client,
                spreadsheet_id=WORKING_SPREADSHEET_ID,
                confirm_write=True,
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                proposal=self.proposal,
                journal_path=self.journal_path,
            )
        self.assertIn("working_registry_write_forbidden", str(ctx.exception))
        self.assertEqual(client.writes, [])
        with self.assertRaises(SheetsWriteError):
            apply_due_date_change(
                client,
                spreadsheet_id="another-sheet-id",
                confirm_write=True,
                task_id="SAB-001.01",
                field="due_date",
                expected_current="30.01.2027",
                proposed_value="31.01.2027",
                proposal=self.proposal,
                journal_path=self.journal_path,
            )
        self.assertEqual(client.writes, [])

    def test_intelligence_does_not_import_write_module(self) -> None:
        for name in (
            "agents/meeting_agent/intelligence.py",
            "agents/meeting_agent/intelligence_cli.py",
            "agents/meeting_agent/intelligence_yandex.py",
        ):
            source = Path(name).read_text(encoding="utf-8")
            self.assertNotIn("sheets_write", source)


if __name__ == "__main__":
    unittest.main()
