"""CLI for Meeting Agent Increment 04 — dry-run by default, write only after confirmation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agents.meeting_agent.sheets_write import (
    GoogleSheetsGridClient,
    SheetsWriteError,
    apply_due_date_change,
    load_due_date_proposal,
    locate_due_date_cell,
    normalize_due_date,
    preview_due_date_change,
)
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
            "DYNAMIS Meeting Agent · Increment 04: "
            "dry-run и подтверждённое изменение срока в тестовой Google Sheets."
        ),
    )
    parser.add_argument("--spreadsheet-id", default=TEST_SPREADSHEET_ID)
    parser.add_argument("--proposal-path", default=str(DEFAULT_PROPOSAL_PATH))
    parser.add_argument("--journal-path", default=str(DEFAULT_JOURNAL_PATH))
    parser.add_argument(
        "--confirm-write",
        action="store_true",
        help="Разрешить запись только вместе с точным подтверждением предложения.",
    )
    parser.add_argument("--task-id", default="")
    parser.add_argument("--field", default="")
    parser.add_argument("--expected-current", default="")
    parser.add_argument("--proposed-value", default="")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Только прочитать текущий срок SAB-001.01.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        proposal = load_due_date_proposal(Path(args.proposal_path))
        client = GoogleSheetsGridClient(authorized_session())
        if args.verify:
            target = locate_due_date_cell(
                client,
                args.spreadsheet_id,
                TASKS_SHEET_NAME,
                proposal.task_id,
            )
            current = normalize_due_date(target.formatted_value or target.unformatted_value)
            print(
                json.dumps(
                    {
                        "mode": "verify",
                        "task_id": proposal.task_id,
                        "current_value": current,
                        "cell": target.range_a1,
                        "google_sheets_write": False,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0
        if args.confirm_write and not all(
            [args.task_id, args.field, args.expected_current, args.proposed_value]
        ):
            raise SheetsWriteError("confirmation_fields_required")
        result = apply_due_date_change(
            client,
            spreadsheet_id=args.spreadsheet_id,
            confirm_write=bool(args.confirm_write),
            task_id=args.task_id,
            field=args.field,
            expected_current=args.expected_current,
            proposed_value=args.proposed_value,
            proposal=proposal,
            journal_path=Path(args.journal_path),
        )
    except (SheetsWriteError, SheetsAuthError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("mode") == "dry-run":
        print("Запись не выполнялась. Нужно явное подтверждение руководителя.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
