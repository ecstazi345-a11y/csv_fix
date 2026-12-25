"""
Meeting Agent Increment 04.1 — due-date history, notes, and text consistency tests.

No live Google write. Run:
  python -m unittest tests.test_meeting_agent_sheets_write -v
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agents.meeting_agent.sheets_write import (
    HISTORY_MARKER,
    SheetsWriteError,
    apply_due_date_change,
    apply_history_note,
    inspect_related_text_consistency,
    load_due_date_proposal,
    merge_history_note,
    preview_due_date_change,
    preview_history_note,
)
from agents.meeting_agent.sheets_write_config import (
    TEST_SPREADSHEET_ID,
    WORKING_SPREADSHEET_ID,
)

PROPOSAL = {
    "meeting_id": "increment03-test",
    "meeting_date": "2026-12-25",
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
    ],
}

HEADER = [
    "ID поручения",
    "Ответственный",
    "Обязательство",
    "Срок",
    "Статус",
    "Ожидаемый результат",
    "Техническое задание",
]


class FakeSheetsClient:
    def __init__(
        self,
        due_value: object = "30.01.2027",
        formula: str = "",
        note: str = "",
        technical_spec: str = "Передать ФА в КХМ до 30.01.2027.",
    ) -> None:
        self.due_value = due_value
        self.formula = formula
        self.note = note
        self.technical_spec = technical_spec
        self.writes: list[tuple[str, str, object, str]] = []
        self.note_writes: list[tuple[str, str, str]] = []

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
            ["Реестр", "", "", "", "", "", ""],
            HEADER,
            [
                "SAB-001.01",
                "Храпов А.С.",
                "Разработка и передача ФА",
                due,
                "Назначено",
                "ФА передана КХМ",
                self.technical_spec,
            ],
            [
                "SAB-001.02",
                "Храпов А.С.",
                "Расценки в ВОР",
                "18.01.2027",
                "Назначено",
                "ВОР передана",
                "Передать ВОР",
            ],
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

    def get_note(self, spreadsheet_id: str, range_a1: str) -> str:
        return self.note

    def update_note(self, spreadsheet_id: str, range_a1: str, note: str) -> None:
        self.note_writes.append((spreadsheet_id, range_a1, note))
        self.note = note


class SheetsWriteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.proposal_path = root / "proposal.json"
        self.journal_path = root / "journal.json"
        self.proposal_path.write_text(json.dumps(PROPOSAL, ensure_ascii=False), encoding="utf-8")
        self.proposal = load_due_date_proposal(self.proposal_path)

    def _apply(self, client: FakeSheetsClient, confirm: bool = True) -> dict:
        return apply_due_date_change(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_write=confirm,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
            proposal_path=self.proposal_path,
        )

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
        result = self._apply(client, confirm=True)
        self.assertTrue(result["written"])
        self.assertEqual(result["verified_value"], "31.01.2027")
        self.assertEqual(len(client.writes), 1)
        self.assertEqual(client.writes[0][2], "31.01.2027")
        self.assertTrue(result["note_written"])
        self.assertIn(HISTORY_MARKER, client.note)
        self.assertIn("increment03-test", client.note)
        self.assertIn("тестовое совещание, не производственное", client.note)
        journal = json.loads(self.journal_path.read_text(encoding="utf-8"))
        self.assertEqual(journal["events"][-1]["status"], "note-written")

    def test_without_confirmation_does_not_write(self) -> None:
        client = FakeSheetsClient()
        result = self._apply(client, confirm=False)
        self.assertEqual(result["mode"], "dry-run")
        self.assertFalse(result["written"])
        self.assertEqual(client.writes, [])
        self.assertEqual(client.note_writes, [])
        self.assertEqual(client.due_value, "30.01.2027")

    def test_current_value_mismatch_stops(self) -> None:
        client = FakeSheetsClient(due_value="29.01.2027")
        with self.assertRaises(SheetsWriteError) as ctx:
            self._apply(client, confirm=True)
        self.assertIn("current_value_mismatch", str(ctx.exception))
        self.assertEqual(client.writes, [])

    def test_repeat_execution_does_not_write_again(self) -> None:
        client = FakeSheetsClient()
        first = self._apply(client, confirm=True)
        second = self._apply(client, confirm=True)
        self.assertTrue(first["written"])
        self.assertFalse(second["written"])
        self.assertEqual(second["mode"], "already-applied")
        self.assertEqual(len(client.writes), 1)
        self.assertEqual(len(client.note_writes), 1)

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
                proposal_path=self.proposal_path,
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
                proposal_path=self.proposal_path,
            )
        self.assertEqual(client.writes, [])

    def test_history_note_preserves_user_note_and_does_not_duplicate(self) -> None:
        existing = "Пользовательская пометка"
        entry = "\n".join(
            [
                HISTORY_MARKER,
                "было: 30.01.2027",
                "стало: 31.01.2027",
                "совещание: increment03-test (тестовое совещание, не производственное)",
            ]
        )
        merged, changed = merge_history_note(existing, entry)
        self.assertTrue(changed)
        self.assertIn("Пользовательская пометка", merged)
        again, changed_again = merge_history_note(merged, entry)
        self.assertFalse(changed_again)
        self.assertEqual(again, merged)

    def test_related_text_contradiction_does_not_write_technical_spec(self) -> None:
        client = FakeSheetsClient(due_value="31.01.2027")
        report = inspect_related_text_consistency(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            proposal=self.proposal,
        )
        self.assertTrue(report["text_correction_required"])
        self.assertEqual(report["warnings"][0]["field"], "technical_spec")
        self.assertIn("30.01.2027", report["warnings"][0]["current_text"])
        self.assertIn("31.01.2027", report["warnings"][0]["proposed_text"])
        self.assertFalse(report["warnings"][0]["write_allowed"])
        self.assertEqual(client.writes, [])
        self.assertEqual(client.technical_spec, "Передать ФА в КХМ до 30.01.2027.")

    def test_note_restore_requires_execution_evidence(self) -> None:
        client = FakeSheetsClient(due_value="31.01.2027")
        with self.assertRaises(SheetsWriteError) as ctx:
            preview_history_note(
                client,
                spreadsheet_id=TEST_SPREADSHEET_ID,
                proposal=self.proposal,
                journal_path=self.journal_path,
                proposal_path=self.proposal_path,
            )
        self.assertIn("execution_evidence_insufficient", str(ctx.exception))
        self.assertEqual(client.writes, [])
        self.assertEqual(client.note_writes, [])

    def test_note_restore_dry_run_and_confirmed_note_write(self) -> None:
        client = FakeSheetsClient(due_value="31.01.2027", note="Старое примечание")
        self.journal_path.write_text(
            json.dumps(
                {
                    "events": [
                        {
                            "status": "written",
                            "spreadsheet_id": TEST_SPREADSHEET_ID,
                            "task_id": "SAB-001.01",
                            "field": "due_date",
                            "old_value": "30.01.2027",
                            "new_value": "31.01.2027",
                            "verified_value": "31.01.2027",
                            "written": True,
                        }
                    ]
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        preview = preview_history_note(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            proposal=self.proposal,
            journal_path=self.journal_path,
            proposal_path=self.proposal_path,
        )
        self.assertEqual(preview["mode"], "note-dry-run")
        self.assertFalse(preview["date_write"])
        self.assertIn("Старое примечание", preview["proposed_note"])
        self.assertEqual(client.note_writes, [])
        self.assertEqual(client.writes, [])
        dry = apply_history_note(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_note=False,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
            proposal_path=self.proposal_path,
        )
        self.assertEqual(dry["mode"], "note-dry-run")
        self.assertEqual(client.note_writes, [])
        written = apply_history_note(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_note=True,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
            proposal_path=self.proposal_path,
        )
        self.assertTrue(written["note_written"])
        self.assertEqual(client.writes, [])
        self.assertEqual(client.due_value, "31.01.2027")
        self.assertEqual(len(client.note_writes), 1)
        again = apply_history_note(
            client,
            spreadsheet_id=TEST_SPREADSHEET_ID,
            confirm_note=True,
            task_id="SAB-001.01",
            field="due_date",
            expected_current="30.01.2027",
            proposed_value="31.01.2027",
            proposal=self.proposal,
            journal_path=self.journal_path,
            proposal_path=self.proposal_path,
        )
        self.assertEqual(again["mode"], "note-already-applied")
        self.assertEqual(len(client.note_writes), 1)

    def test_standard_requires_history_and_forbids_hidden_text_fix(self) -> None:
        text = Path("agents/meeting_agent/MEETING_AGENT_STANDARD_v0.1.md").read_text(encoding="utf-8")
        self.assertIn("Историю изменения сохраняй отдельно", text)
        self.assertIn("Связанные текстовые поля не изменяй без отдельного подтверждения", text)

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
