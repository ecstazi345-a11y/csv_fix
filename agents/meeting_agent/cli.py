"""CLI for Meeting Agent Increment 01.

Password is read with getpass or a GUI dialog and is never accepted as a
command-line argument.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from agents.meeting_agent.config import (
    DEFAULT_MAILBOX,
    DEFAULT_REGISTRY_PATH,
    DEFAULT_TRANSCRIPTS_DIR,
    LIVE_CHECK_MEETING_DATE,
    LIVE_CHECK_MEETING_ID,
)
from agents.meeting_agent.contracts import MailboxConfig
from agents.meeting_agent.ingest import ingest_meeting_transcripts
from agents.meeting_agent.observability import record_cli_run
from agents.meeting_agent.mailbox import ReadOnlyImapMailbox
from agents.meeting_agent.password_input import prompt_console_password, prompt_gui_password
from agents.meeting_agent.secrets import public_error


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m agents.meeting_agent",
        description=(
            "DYNAMIS Meeting Agent · Increment 01: "
            "read-only получение TXT-расшифровок Телемоста из корпоративной почты."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="Найти письма Телемоста и извлечь TXT.")
    ingest.add_argument("--meeting-id", default=None, help="Фильтр по номеру встречи.")
    ingest.add_argument(
        "--meeting-date",
        default=None,
        help="Фильтр по дате встречи YYYY-MM-DD.",
    )
    ingest.add_argument(
        "--since",
        default=None,
        help="IMAP SINCE дата YYYY-MM-DD. По умолчанию: дата встречи минус 1 день.",
    )
    ingest.add_argument("--host", default=DEFAULT_MAILBOX.host)
    ingest.add_argument("--port", type=int, default=DEFAULT_MAILBOX.port)
    ingest.add_argument("--username", default=DEFAULT_MAILBOX.username)
    ingest.add_argument("--folder", default=DEFAULT_MAILBOX.folder)
    ingest.add_argument(
        "--output-dir",
        default=str(DEFAULT_TRANSCRIPTS_DIR),
        help="Каталог локальных TXT. По умолчанию .runtime/meeting_agent/transcripts.",
    )
    ingest.add_argument(
        "--registry-path",
        default=str(DEFAULT_REGISTRY_PATH),
    )
    ingest.add_argument(
        "--dry-run",
        action="store_true",
        help="Разобрать письма без записи TXT и реестра.",
    )
    ingest.add_argument(
        "--gui-password",
        action="store_true",
        help="Запросить пароль в окне Windows со звёздочками и вставкой из буфера.",
    )

    live = sub.add_parser(
        "live-check",
        help="Первый живой тест: встреча №4701733774 от 24.12.2026.",
    )
    live.add_argument("--username", default=DEFAULT_MAILBOX.username)
    live.add_argument("--host", default=DEFAULT_MAILBOX.host)
    live.add_argument("--port", type=int, default=DEFAULT_MAILBOX.port)
    live.add_argument("--folder", default=DEFAULT_MAILBOX.folder)
    live.add_argument("--output-dir", default=str(DEFAULT_TRANSCRIPTS_DIR))
    live.add_argument("--registry-path", default=str(DEFAULT_REGISTRY_PATH))
    live.add_argument(
        "--gui-password",
        action="store_true",
        help="Запросить пароль в окне Windows со звёздочками и вставкой из буфера.",
    )

    process = sub.add_parser(
        "process",
        help="Обработать одно совещание: расшифровка, реестр, анализ, сохранение предложения.",
    )
    process.add_argument("--meeting-id", required=True, help="Номер совещания.")
    process.add_argument("--meeting-date", default=None, help="Дата совещания YYYY-MM-DD.")
    process.add_argument("--host", default=DEFAULT_MAILBOX.host)
    process.add_argument("--port", type=int, default=DEFAULT_MAILBOX.port)
    process.add_argument("--username", default=DEFAULT_MAILBOX.username)
    process.add_argument("--folder", default=DEFAULT_MAILBOX.folder)
    process.add_argument("--runtime-dir", default="", help="Каталог runtime Meeting Agent.")
    process.add_argument("--registry-snapshot", default="", help="Локальный JSON реестра для проверки.")
    process.add_argument(
        "--skip-ingest",
        action="store_true",
        help="Не читать почту, использовать уже сохранённую расшифровку.",
    )
    process.add_argument(
        "--no-yandex",
        action="store_true",
        help="Не вызывать YandexGPT. Для контрольной обработки реального совещания не использовать.",
    )
    process.add_argument(
        "--gui-password",
        action="store_true",
        help="Запросить пароль в окне Windows со звёздочками и вставкой из буфера.",
    )

    revalidate = sub.add_parser(
        "revalidate",
        help="Повторно объединить сохранённые части совещания без нового запроса к YandexGPT.",
    )
    revalidate.add_argument("--meeting-id", required=True, help="Номер совещания.")
    revalidate.add_argument("--run-id", required=True, help="Исходный run_id с сохранёнными частями.")
    revalidate.add_argument("--runtime-dir", default="", help="Каталог runtime Meeting Agent.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "live-check":
        return _run_live_check(args)
    if args.command == "ingest":
        return _run_ingest(args)
    if args.command == "process":
        return _run_process(args)
    if args.command == "revalidate":
        return _run_revalidate(args)
    parser.error("unknown command")
    return 2


def _run_live_check(args: argparse.Namespace) -> int:
    ingest_args = argparse.Namespace(
        meeting_id=LIVE_CHECK_MEETING_ID,
        meeting_date=LIVE_CHECK_MEETING_DATE,
        since=None,
        host=args.host,
        port=args.port,
        username=args.username,
        folder=args.folder,
        output_dir=args.output_dir,
        registry_path=args.registry_path,
        dry_run=False,
        gui_password=bool(getattr(args, "gui_password", False)),
    )
    return _run_ingest(ingest_args)


def _run_ingest(args: argparse.Namespace) -> int:
    meeting_date = _parse_iso_date(args.meeting_date) if args.meeting_date else None
    since = _parse_iso_date(args.since) if args.since else None
    if since is None and meeting_date is not None:
        since = meeting_date - timedelta(days=1)
    if since is None:
        since = date.today() - timedelta(days=14)

    password = _read_password(use_gui=bool(getattr(args, "gui_password", False)))
    if not password:
        print("Пароль не введён. Остановка.", file=sys.stderr)
        return 2

    mailbox = ReadOnlyImapMailbox(
        MailboxConfig(
            host=args.host,
            port=args.port,
            username=args.username,
            use_ssl=True,
            folder=args.folder,
        ),
        password,
    )
    try:
        report = ingest_meeting_transcripts(
            mailbox,
            meeting_id=args.meeting_id,
            meeting_date=meeting_date,
            since=since,
            transcripts_dir=Path(args.output_dir),
            registry_path=Path(args.registry_path),
            dry_run=bool(getattr(args, "dry_run", False)),
        )
    except Exception as exc:
        try:
            record_cli_run(
                meeting_id=args.meeting_id or "meeting-unknown",
                operation="ingest",
                events=[{"operation": "error", "title": "Получение расшифровки не выполнено", "reason": type(exc).__name__}],
                failed=True,
                reason=type(exc).__name__,
            )
        except Exception:
            pass
        print(public_error(exc, password), file=sys.stderr)
        return 1
    finally:
        password = ""

    observed = []
    for item in report.saved:
        observed.append(
            {
                "operation": "transcript_received",
                "title": "Расшифровка сохранена",
                "reason": item.status,
                "detail": {
                    "meeting_id": item.meeting_id,
                    "source_filename": item.source_filename,
                    "char_count": item.char_count,
                },
            }
        )
    if report.errors:
        observed.append(
            {
                "operation": "error",
                "title": "Получение расшифровки завершилось с ошибками",
                "reason": "ingest_errors",
                "detail": {"error_count": len(report.errors)},
            }
        )
    try:
        record_cli_run(
            meeting_id=args.meeting_id or (report.saved[0].meeting_id if report.saved else "meeting-unknown"),
            operation="ingest",
            events=observed,
            failed=bool(report.errors),
            reason="ingest_errors" if report.errors else "",
        )
    except Exception as exc:
        print(f"Наблюдаемость не сохранена: {type(exc).__name__}", file=sys.stderr)

    print(json.dumps(report.to_public_dict(), ensure_ascii=False, indent=2))
    if report.errors:
        return 1
    if args.meeting_id and not report.saved and not any(
        item.get("reason") == "already_processed" for item in report.skipped
    ):
        print(
            "TXT встречи не извлечён. Проверьте, что письмо с конспектом уже пришло.",
            file=sys.stderr,
        )
        return 3
    return 0


def _run_process(args: argparse.Namespace) -> int:
    from agents.meeting_agent.process import fail_print, process_meeting, render_process_result

    password = ""
    if not args.skip_ingest:
        password = _read_password(use_gui=bool(getattr(args, "gui_password", False)))
        if not password:
            print("Пароль не введён. Остановка.", file=sys.stderr)
            return 2
    runtime_dir = Path(args.runtime_dir) if args.runtime_dir else None
    try:
        result = process_meeting(
            meeting_id=args.meeting_id,
            meeting_date=args.meeting_date or "",
            password=password,
            runtime_dir=runtime_dir,
            registry_snapshot=args.registry_snapshot,
            skip_ingest=bool(args.skip_ingest),
            no_yandex=bool(args.no_yandex),
            require_llm=not bool(args.no_yandex),
            host=args.host,
            port=args.port,
            username=args.username,
            folder=args.folder,
        )
    except Exception as exc:
        fail_print(public_error(exc, password))
        return 1
    finally:
        password = ""
    print(render_process_result(result))
    if result.get("status") != "success":
        fail_print("Обработка не завершена успешно.")
        return 1
    return 0


def _run_revalidate(args: argparse.Namespace) -> int:
    from agents.meeting_agent.process import fail_print, render_process_result, revalidate_saved_run

    runtime_dir = Path(args.runtime_dir) if args.runtime_dir else None
    try:
        result = revalidate_saved_run(
            meeting_id=args.meeting_id,
            source_run_id=args.run_id,
            runtime_dir=runtime_dir,
        )
    except Exception as exc:
        fail_print(public_error(exc, ""))
        return 1
    print(render_process_result(result))
    if result.get("source_run_id"):
        print(f"Исходный запуск: {result.get('source_run_id')}")
    if result.get("status") != "success":
        missing = result.get("missing") or []
        incomplete = result.get("incomplete_parts") or []
        if missing:
            fail_print("Не хватает файлов: " + ", ".join(missing))
        if incomplete:
            fail_print("Неуспешные части: " + ", ".join(incomplete))
        fail_print("Повторная проверка не завершена успешно.")
        return 1
    return 0


def _read_password(*, use_gui: bool) -> str:
    if use_gui:
        return prompt_gui_password()
    return prompt_console_password()


def _parse_iso_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


if __name__ == "__main__":
    raise SystemExit(main())
