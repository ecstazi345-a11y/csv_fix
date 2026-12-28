"""CLI for Meeting Agent Increment 02 — read-only Google Sheets registry."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agents.meeting_agent.sheets_config import (
    DEFAULT_SHEETS_SNAPSHOT_PATH,
    RELATIONS_SHEET_NAME,
    SPREADSHEET_ID,
    TASKS_SHEET_NAME,
)
from agents.meeting_agent.observability import record_cli_run
from agents.meeting_agent.sheets_reader import SheetsReadError, read_assignment_registry


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m agents.meeting_agent.sheets_cli",
        description=(
            "DYNAMIS Meeting Agent · Increment 02: "
            "read-only чтение реестра поручений СИНТАРК из Google Sheets."
        ),
    )
    parser.add_argument(
        "--spreadsheet-id",
        default=SPREADSHEET_ID,
    )
    parser.add_argument("--tasks-sheet", default=TASKS_SHEET_NAME)
    parser.add_argument("--relations-sheet", default=RELATIONS_SHEET_NAME)
    parser.add_argument(
        "--snapshot-path",
        default=str(DEFAULT_SHEETS_SNAPSHOT_PATH),
        help="Локальный JSON-снимок. Каталог .runtime/ исключён из Git.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Печатать полные поля поручений, включая ТЗ.",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Не записывать локальный снимок.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        snapshot = read_assignment_registry(
            spreadsheet_id=args.spreadsheet_id,
            tasks_sheet=args.tasks_sheet,
            relations_sheet=args.relations_sheet,
        )
    except SheetsReadError as exc:
        try:
            record_cli_run(
                meeting_id="registry-read",
                operation="registry_read",
                events=[{"operation": "error", "title": "Чтение реестра не выполнено", "reason": str(exc)[:200]}],
                failed=True,
                reason=str(exc)[:200],
            )
        except Exception:
            pass
        print(str(exc), file=sys.stderr)
        if "auth_required" in str(exc):
            print(
                "Следующий шаг: открыть таблицу как Viewer для сервисного аккаунта "
                "Google и положить JSON-ключ вне Git.",
                file=sys.stderr,
            )
        return 1
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    payload = snapshot.to_public_dict(include_details=bool(args.full))
    if not args.no_save:
        path = Path(args.snapshot_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(snapshot.to_public_dict(include_details=True), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        payload["snapshot_path"] = str(path)
    try:
        record_cli_run(
            meeting_id="registry-read",
            operation="registry_read",
            events=[
                {
                    "operation": "registry_read",
                    "title": "Реестр поручений прочитан",
                    "reason": "google_sheets_csv_get",
                    "detail": {"task_count": len(snapshot.tasks)},
                }
            ],
        )
    except Exception as exc:
        print(f"Наблюдаемость не сохранена: {type(exc).__name__}", file=sys.stderr)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
