"""CLI for Meeting Agent Increment 04.1 — dry-run by default, writes only after confirmation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agents.meeting_agent.sheets_write import (
    GoogleSheetsGridClient,
    SheetsWriteError,
    apply_due_date_change,
    apply_history_note,
    inspect_related_text_consistency,
    load_due_date_proposal,
    locate_due_date_cell,
    normalize_due_date,
    preview_history_note,
)
from agents.meeting_agent.observability import record_cli_run
from agents.meeting_agent.sheets_write import load_meeting_context
from agents.meeting_agent.sheets_write_auth import SheetsAuthError, authorized_session
from agents.meeting_agent.sheets_write_config import (
    DEFAULT_JOURNAL_PATH,
    DEFAULT_PROPOSAL_PATH,
    TASKS_SHEET_NAME,
    TEST_SPREADSHEET_ID,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m agents.meeting_agent.sheets_write_cli",
        description=(
            "DYNAMIS Meeting Agent · Increment 04.1: "
            "история срока, dry-run примечания и согласованность текста поручения."
        ),
    )
    parser.add_argument("--spreadsheet-id", default=TEST_SPREADSHEET_ID)
    parser.add_argument("--proposal-path", default=str(DEFAULT_PROPOSAL_PATH))
    parser.add_argument("--journal-path", default=str(DEFAULT_JOURNAL_PATH))
    parser.add_argument(
        "--confirm-write",
        action="store_true",
        help="Разрешить запись даты только вместе с точным подтверждением предложения.",
    )
    parser.add_argument(
        "--confirm-note",
        action="store_true",
        help="Разрешить запись примечания без повторной записи даты.",
    )
    parser.add_argument("--task-id", default="")
    parser.add_argument("--field", default="")
    parser.add_argument("--expected-current", default="")
    parser.add_argument("--proposed-value", default="")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Прочитать текущий срок, примечание и противоречия текста.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        proposal = load_due_date_proposal(Path(args.proposal_path))
        client = GoogleSheetsGridClient(authorized_session())
        journal_path = Path(args.journal_path)
        proposal_path = Path(args.proposal_path)
        if args.verify:
            target = locate_due_date_cell(
                client,
                args.spreadsheet_id,
                TASKS_SHEET_NAME,
                proposal.task_id,
            )
            current = normalize_due_date(target.formatted_value or target.unformatted_value)
            note = client.get_note(args.spreadsheet_id, target.range_a1)
            consistency = inspect_related_text_consistency(
                client,
                spreadsheet_id=args.spreadsheet_id,
                proposal=proposal,
            )
            verify_payload = {
                "mode": "verify",
                "task_id": proposal.task_id,
                "current_value": current,
                "date_is_calendar": isinstance(target.unformatted_value, (int, float)),
                "cell": target.range_a1,
                "note_present": bool(note.strip()),
                "note": note,
                "consistency": consistency,
                "google_sheets_write": False,
            }
            try:
                context = load_meeting_context(proposal_path)
                observed = [
                    {
                        "operation": "write_verified",
                        "title": "Результат записи проверен чтением",
                        "task_id": proposal.task_id,
                        "reason": "verify",
                        "detail": {"verified_value": current, "new_value": proposal.proposed_value},
                    }
                ]
                if consistency.get("text_correction_required"):
                    observed.append(
                        {
                            "operation": "contradiction_found",
                            "title": "Обнаружено противоречие в тексте поручения",
                            "task_id": proposal.task_id,
                            "reason": "related_text_keeps_old_date",
                        }
                    )
                record_cli_run(meeting_id=context["meeting_id"], operation="sheets_verify", events=observed)
            except Exception as exc:
                print(f"Наблюдаемость не сохранена: {type(exc).__name__}", file=sys.stderr)
            print(json.dumps(verify_payload, ensure_ascii=False, indent=2))
            return 0
        if args.confirm_write and args.confirm_note:
            raise SheetsWriteError("confirm_write_and_confirm_note_are_separate")
        if (args.confirm_write or args.confirm_note) and not all(
            [args.task_id, args.field, args.expected_current, args.proposed_value]
        ):
            raise SheetsWriteError("confirmation_fields_required")
        if args.confirm_note:
            result = apply_history_note(
                client,
                spreadsheet_id=args.spreadsheet_id,
                confirm_note=True,
                task_id=args.task_id,
                field=args.field,
                expected_current=args.expected_current,
                proposed_value=args.proposed_value,
                proposal=proposal,
                journal_path=journal_path,
                proposal_path=proposal_path,
            )
        else:
            result = apply_due_date_change(
                client,
                spreadsheet_id=args.spreadsheet_id,
                confirm_write=bool(args.confirm_write),
                task_id=args.task_id,
                field=args.field,
                expected_current=args.expected_current,
                proposed_value=args.proposed_value,
                proposal=proposal,
                journal_path=journal_path,
                proposal_path=proposal_path,
            )
            result["consistency"] = inspect_related_text_consistency(
                client,
                spreadsheet_id=args.spreadsheet_id,
                proposal=proposal,
            )
            if result.get("already_applied") or result.get("mode") == "dry-run":
                try:
                    result["note_preview"] = preview_history_note(
                        client,
                        spreadsheet_id=args.spreadsheet_id,
                        proposal=proposal,
                        journal_path=journal_path,
                        proposal_path=proposal_path,
                    )
                except SheetsWriteError as exc:
                    result["note_preview_error"] = str(exc)
    except (SheetsWriteError, SheetsAuthError) as exc:
        try:
            context = load_meeting_context(Path(args.proposal_path))
            meeting_id = context["meeting_id"]
        except Exception:
            meeting_id = "increment03-test"
        reason = str(exc)
        operation = "write_uncertain" if "write_verification_failed" in reason else "error"
        try:
            record_cli_run(
                meeting_id=meeting_id,
                operation="sheets_write",
                events=[{"operation": operation, "title": "Запись или проверка не выполнены", "reason": reason[:200]}],
                failed=True,
                reason=reason[:200],
            )
        except Exception:
            pass
        print(str(exc), file=sys.stderr)
        return 1
    try:
        context = load_meeting_context(Path(args.proposal_path))
        meeting_id = context["meeting_id"]
    except Exception:
        meeting_id = "increment03-test"
    observed = []
    if args.verify:
        observed.append(
            {
                "operation": "write_verified",
                "title": "Результат записи проверен чтением",
                "task_id": proposal.task_id,
                "reason": "verify",
                "detail": {"verified_value": result.get("current_value"), "new_value": proposal.proposed_value},
            }
        )
        if (result.get("consistency") or {}).get("text_correction_required"):
            observed.append(
                {
                    "operation": "contradiction_found",
                    "title": "Обнаружено противоречие в тексте поручения",
                    "task_id": proposal.task_id,
                    "reason": "related_text_keeps_old_date",
                }
            )
    elif result.get("mode") == "already-applied":
        observed.append(
            {
                "operation": "replay_blocked",
                "title": "Повторное исполнение остановлено: изменение уже применено",
                "task_id": proposal.task_id,
                "reason": "already_applied",
                "detail": {"old_value": result.get("old_value"), "new_value": result.get("new_value")},
            }
        )
    elif result.get("written"):
        observed.extend(
            [
                {
                    "operation": "write_completed",
                    "title": "Срок записан в тестовую таблицу",
                    "task_id": proposal.task_id,
                    "reason": "cli_confirm_write",
                    "detail": {
                        "old_value": result.get("old_value"),
                        "new_value": result.get("new_value"),
                        "quote": result.get("quote"),
                        "verified_value": result.get("verified_value"),
                    },
                },
                {
                    "operation": "write_verified",
                    "title": "Результат записи проверен повторным чтением",
                    "task_id": proposal.task_id,
                    "reason": "read_after_write",
                    "detail": {"verified_value": result.get("verified_value")},
                },
            ]
        )
        if (result.get("consistency") or {}).get("text_correction_required"):
            observed.append(
                {
                    "operation": "contradiction_found",
                    "title": "Обнаружено противоречие в тексте поручения",
                    "task_id": proposal.task_id,
                    "reason": "related_text_keeps_old_date",
                }
            )
    else:
        observed.append(
            {
                "operation": "human_wait",
                "title": "Ожидается подтверждение руководителя",
                "task_id": proposal.task_id,
                "proposal_id": f"prop-{meeting_id}-{proposal.task_id}-{proposal.field}-{proposal.proposed_value}",
                "reason": "dry_run_without_write",
                "detail": {"old_value": result.get("old_value"), "new_value": result.get("new_value"), "quote": result.get("quote")},
            }
        )
    try:
        record_cli_run(meeting_id=meeting_id, operation="sheets_write", events=observed)
    except Exception as exc:
        print(f"Наблюдаемость не сохранена: {type(exc).__name__}", file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("mode") in {"dry-run", "note-dry-run"}:
        print("Запись не выполнялась. Нужно явное подтверждение руководителя.")
    if (result.get("consistency") or {}).get("text_correction_required"):
        print("Обнаружено противоречие в тексте поручения. Техническое задание без отдельного подтверждения не изменяется.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
