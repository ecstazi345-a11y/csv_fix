"""Meeting Agent Increment 05.2 — three speakers, proposal, objection, manager decision."""

from __future__ import annotations

import unittest
from pathlib import Path

from agents.meeting_agent.intelligence import analyze_meeting
from agents.meeting_agent.sheets_contracts import AssignmentTask
from agents.meeting_agent.transcript_parse import parse_transcript

FIXTURE = Path("agents/meeting_agent/fixtures/increment05_three_speakers.txt")


def _task() -> AssignmentTask:
    return AssignmentTask(
        task_id="SAB-001.01",
        project="SAB",
        block="",
        owner="Храпов А.С.",
        assignment="Разработка и передача ФА",
        due_date="30.01.2027",
        status="Назначено",
        expected_result="ФА передана КХМ",
        control_auto="",
        technical_spec="",
        operation_code="",
        meeting_date="",
        accepted_by="",
        acceptance_date="",
        fact_confirmation="",
        fact_hours="",
        accepted_hours="",
        constraint_reason="",
        evidence_link="",
    )


class ThreeSpeakerTranscriptTests(unittest.TestCase):
    def test_parser_keeps_speaker_time_text_and_order(self) -> None:
        items = parse_transcript(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(len(items), 4)
        self.assertEqual([item.speaker for item in items], [
            "Храпов А.С.",
            "Тронин В.А.",
            "Смирнова Е.П.",
            "Руководитель",
        ])
        self.assertEqual([item.timestamp for item in items], [
            "00:00:01",
            "00:00:08",
            "00:00:15",
            "00:00:22",
        ])
        self.assertIn("Какой сейчас срок", items[0].text)
        self.assertIn("Предлагаю перенести", items[1].text)
        self.assertIn("Возражаю", items[2].text)
        self.assertIn("принимаю решение", items[3].text)

    def test_manager_decision_is_evidence_and_speaker_is_not_owner(self) -> None:
        report = analyze_meeting(
            transcript_text=FIXTURE.read_text(encoding="utf-8"),
            tasks=[_task()],
            meeting_id="increment05-speakers",
            meeting_date="2026-12-28",
            transcript_path=str(FIXTURE),
        )
        self.assertEqual(len(report.proposed_changes), 1)
        change = report.proposed_changes[0]
        self.assertEqual(change.task_id, "SAB-001.01")
        self.assertEqual(change.proposed_value, "31.01.2027")
        self.assertEqual(change.speaker, "Руководитель")
        self.assertEqual(change.timestamp, "00:00:22")
        self.assertTrue(change.requires_manager_confirmation)
        self.assertFalse(any(item.field == "owner" for item in report.proposed_changes))

    def test_objection_without_manager_decision_goes_to_clarification(self) -> None:
        text = FIXTURE.read_text(encoding="utf-8").rsplit("Руководитель:", 1)[0]
        report = analyze_meeting(
            transcript_text=text,
            tasks=[_task()],
            meeting_id="increment05-speakers",
            meeting_date="2026-12-28",
            transcript_path=str(FIXTURE),
        )
        self.assertEqual(report.proposed_changes, [])
        self.assertTrue(
            any(item.reason == "due_date_disputed_needs_manager_confirmation" for item in report.clarifications)
        )


if __name__ == "__main__":
    unittest.main()
