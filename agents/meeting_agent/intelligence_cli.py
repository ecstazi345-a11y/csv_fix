"""CLI for Meeting Agent Increment 03 — meeting intelligence."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from agents.meeting_agent.config import (
    LIVE_CHECK_MEETING_DATE,
    LIVE_CHECK_MEETING_ID,
    runtime_root,
)
from agents.meeting_agent.runtime_store import (
    find_transcript,
    save_failed_run,
    save_run_inputs,
    save_successful_run,
)
from agents.meeting_agent.decision_gate import proposal_id
from agents.meeting_agent.intelligence import analyze_meeting, compact_registry
from agents.meeting_agent.observability import record_cli_run
from agents.meeting_agent.intelligence_yandex import (
    format_yandex_diagnostic,
    format_yandex_unconfigured,
    propose_with_yandex,
    yandex_meeting_available,
)
from agents.meeting_agent.sheets_config import DEFAULT_SHEETS_SNAPSHOT_PATH
from agents.meeting_agent.sheets_contracts import AssignmentTask
from agents.meeting_agent.sheets_reader import SheetsReadError, read_assignment_registry

DEFAULT_REPORT_PATH = ""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m agents.meeting_agent.intelligence_cli",
        description=(
            "DYNAMIS Meeting Agent · Increment 03: "
            "сопоставление расшифровки совещания с реестром поручений."
        ),
    )
    parser.add_argument("--transcript", default="", help="Путь к TXT-расшифровке.")
    parser.add_argument("--meeting-id", default=LIVE_CHECK_MEETING_ID)
    parser.add_argument("--meeting-date", default=LIVE_CHECK_MEETING_DATE)
    parser.add_argument(
        "--registry-snapshot",
        default="",
        help="Локальный JSON реестра. Если пусто, читается Google Sheets.",
    )
    parser.add_argument(
        "--report-path",
        default="",
        help="Явный путь JSON. Если пусто, отчёт сохраняется по meeting_id и run_id.",
    )
    parser.add_argument(
        "--no-yandex",
        action="store_true",
        help="Не вызывать YandexGPT, только детерминированная сверка.",
    )
    parser.add_argument(
        "--require-llm",
        action="store_true",
        help="Запретить скрытый переход на deterministic, если YandexGPT недоступен.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.require_llm and args.no_yandex:
        print("Параметры --require-llm и --no-yandex нельзя использовать вместе.", file=sys.stderr)
        return 2
    transcript_path = Path(args.transcript) if args.transcript else _default_transcript(args.meeting_id, args.meeting_date)
    if transcript_path is None or not transcript_path.is_file():
        print("Расшифровка не найдена. Сначала выполните Increment 01.", file=sys.stderr)
        return 2
    try:
        tasks = _load_tasks(args.registry_snapshot)
    except SheetsReadError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    transcript_text = transcript_path.read_text(encoding="utf-8")
    llm_payload = None
    yandex_used = False
    notes: list[str] = []
    diagnostic_lines: list[str] = []
    observed: list[dict] = [
        {
            "operation": "transcript_received",
            "title": "Расшифровка получена для сверки",
            "reason": "transcript_loaded",
            "detail": {"transcript_name": transcript_path.name, "char_count": len(transcript_text)},
        },
        {
            "operation": "registry_read",
            "title": "Реестр поручений прочитан",
            "reason": "registry_loaded",
            "detail": {"task_count": len(tasks)},
        },
    ]
    if not args.no_yandex and yandex_meeting_available():
        started = time.perf_counter()
        try:
            llm_payload = propose_with_yandex(
                transcript=transcript_text,
                registry_compact=compact_registry(tasks),
            )
            yandex_used = True
            observed.append(
                {
                    "operation": "llm_analysis",
                    "title": "Анализ через YandexGPT выполнен",
                    "reason": "yandex_used",
                }
            )
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            diagnostic_lines = format_yandex_diagnostic(exc, elapsed_ms)
            notes.append(f"YandexGPT недоступен: {type(exc).__name__}")
            notes.extend(diagnostic_lines)
            observed.append(
                {
                    "operation": "llm_unavailable",
                    "title": "Анализ через YandexGPT не выполнен",
                    "reason": type(exc).__name__,
                }
            )
    elif not args.no_yandex:
        diagnostic_lines = format_yandex_unconfigured()
        observed.append(
            {
                "operation": "llm_unavailable",
                "title": "YandexGPT не настроен",
                "reason": "yandex_unconfigured",
            }
        )
        notes.append(
            "YandexGPT не настроен: нет YANDEX_API_KEY / YANDEX_FOLDER_ID / YANDEX_BASE_URL / YANDEX_MODEL_URI. "
            "Сверка выполнена детерминированно."
        )
        notes.extend(diagnostic_lines)

    report = analyze_meeting(
        transcript_text=transcript_text,
        tasks=tasks,
        meeting_id=args.meeting_id,
        meeting_date=args.meeting_date,
        transcript_path=str(transcript_path),
        llm_payload=llm_payload,
        yandex_used=yandex_used,
    )
    report.notes.extend(notes)
    explicit_report = bool(args.report_path)
    path = Path(args.report_path) if explicit_report else None
    run_id = ""
    if explicit_report:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    observed.append(
        {
            "operation": "validation",
            "title": "Предложения проверены детерминированными правилами",
            "reason": report.analysis_mode,
            "detail": {
                "proposed_change_count": len(report.proposed_changes),
                "clarification_count": len(report.clarifications),
            },
        }
    )
    for change in report.proposed_changes:
        observed.append(
            {
                "operation": "proposal_formed",
                "title": "Сформировано предложение изменения",
                "task_id": change.task_id,
                "reason": "requires_manager_confirmation",
                "detail": {
                    "field": change.field,
                    "old_value": change.current_value,
                    "new_value": change.proposed_value,
                    "quote": change.quote,
                    "speaker": change.speaker,
                },
            }
        )
        observed.append(
            {
                "operation": "human_wait",
                "title": "Ожидается подтверждение руководителя",
                "task_id": change.task_id,
                "proposal_id": proposal_id(args.meeting_id, change.task_id, change.field, change.proposed_value),
                "reason": "manager_confirmation_required",
            }
        )
    failed = bool(args.require_llm and not yandex_used)
    try:
        run_id = record_cli_run(
            meeting_id=args.meeting_id,
            operation="intelligence",
            events=observed,
            failed=failed,
            reason="" if yandex_used or args.no_yandex else "yandex_not_used",
        )
    except Exception as exc:
        print(f"Наблюдаемость не сохранена: {type(exc).__name__}", file=sys.stderr)
        run_id = run_id or f"local-{args.meeting_id}"
    if not explicit_report:
        runtime = runtime_root()
        snapshot_payload = None
        if args.registry_snapshot:
            snapshot_payload = json.loads(Path(args.registry_snapshot).read_text(encoding="utf-8"))
        save_run_inputs(
            meeting_id=args.meeting_id,
            run_id=run_id,
            transcript_path=transcript_path,
            registry_snapshot=snapshot_payload,
            runtime_dir=runtime,
        )
        if failed:
            save_failed_run(
                meeting_id=args.meeting_id,
                run_id=run_id,
                reason="yandex_required",
                runtime_dir=runtime,
            )
            path = runtime / "intelligence" / "meetings" / args.meeting_id / "runs" / run_id / "status.json"
        else:
            path = save_successful_run(
                meeting_id=args.meeting_id,
                run_id=run_id,
                report=report.to_dict(),
                validation={
                    "meeting_id": args.meeting_id,
                    "run_id": run_id,
                    "analysis_mode": report.analysis_mode,
                    "yandex_used": yandex_used,
                    "proposed_change_count": len(report.proposed_changes),
                    "clarification_count": len(report.clarifications),
                    "requires_manager_confirmation": True,
                    "sheets_changed": False,
                },
                registry_snapshot=snapshot_payload,
                runtime_dir=runtime,
            )
    if args.require_llm and not yandex_used:
        for line in diagnostic_lines:
            print(line)
        print("YandexGPT обязателен (--require-llm). Скрытый переход в deterministic запрещён.")
        print(f"JSON: {path}")
        print("Google Sheets не изменялись.")
        return 3
    if diagnostic_lines:
        for line in diagnostic_lines:
            print(line)
        print("")
    print(_render_terminal(report, path))
    return 0


def _default_transcript(meeting_id: str, meeting_date: str) -> Path | None:
    transcripts_dir = runtime_root() / "transcripts"
    return find_transcript(transcripts_dir, meeting_id, meeting_date)


def _load_tasks(snapshot_path: str) -> list[AssignmentTask]:
    if snapshot_path:
        return _tasks_from_snapshot(Path(snapshot_path))
    try:
        snapshot = read_assignment_registry()
        return list(snapshot.tasks)
    except SheetsReadError:
        snapshot_path = runtime_root() / "sheets" / "assignment_registry.json"
        if snapshot_path.is_file():
            return _tasks_from_snapshot(snapshot_path)
        if DEFAULT_SHEETS_SNAPSHOT_PATH.is_file():
            return _tasks_from_snapshot(DEFAULT_SHEETS_SNAPSHOT_PATH)
        raise


def _tasks_from_snapshot(path: Path) -> list[AssignmentTask]:
    data = json.loads(path.read_text(encoding="utf-8"))
    tasks: list[AssignmentTask] = []
    for item in data.get("tasks") or []:
        tasks.append(
            AssignmentTask(
                task_id=str(item.get("task_id") or ""),
                project=str(item.get("project") or ""),
                block=str(item.get("block") or ""),
                owner=str(item.get("owner") or ""),
                assignment=str(item.get("assignment") or ""),
                due_date=str(item.get("due_date") or ""),
                status=str(item.get("status") or ""),
                expected_result=str(item.get("expected_result") or ""),
                control_auto=str(item.get("control_auto") or ""),
                technical_spec=str(item.get("technical_spec") or ""),
                operation_code=str(item.get("operation_code") or ""),
                meeting_date=str(item.get("meeting_date") or ""),
                accepted_by=str(item.get("accepted_by") or ""),
                acceptance_date=str(item.get("acceptance_date") or ""),
                fact_confirmation=str(item.get("fact_confirmation") or ""),
                fact_hours=str(item.get("fact_hours") or ""),
                accepted_hours=str(item.get("accepted_hours") or ""),
                constraint_reason=str(item.get("constraint_reason") or ""),
                evidence_link=str(item.get("evidence_link") or ""),
                depends_on=tuple(item.get("depends_on") or ()),
                feeds=tuple(item.get("feeds") or ()),
            )
        )
    return tasks


def _render_terminal(report, path: Path) -> str:
    lines = [
        "DYNAMIS · Meeting Intelligence",
        f"Встреча: {report.meeting_id} от {report.meeting_date}",
        f"Режим: {report.analysis_mode}",
        f"Обсуждались поручения: {', '.join(report.discussed_task_ids) or 'нет'}",
        "",
        "Предлагаемые изменения:",
    ]
    if not report.proposed_changes:
        lines.append("  нет")
    for item in report.proposed_changes:
        lines.append(
            f"  {item.task_id} · {item.field}: {item.current_value or '—'} → {item.proposed_value}"
        )
        lines.append(f"    [{item.timestamp}] {item.quote}")
        lines.append("    требуется подтверждение руководителем")
    lines.append("")
    lines.append("Новые поручения:")
    if not report.new_assignments:
        lines.append("  нет")
    for item in report.new_assignments:
        lines.append(f"  {item.assignment} · {item.owner or 'ответственный неясен'}")
    lines.append("")
    lines.append("Требуют уточнения:")
    if not report.clarifications:
        lines.append("  нет")
    for item in report.clarifications:
        lines.append(f"  {item.reason}: [{item.timestamp}] {item.quote}")
    lines.append("")
    lines.append("Обсуждались без изменений:")
    if not report.discussed_unchanged:
        lines.append("  нет")
    for item in report.discussed_unchanged:
        lines.append(
            f"  {item.task_id} · {item.assignment} · {item.owner} · {item.due_date or 'без срока'} · {item.status}"
        )
    lines.append("")
    lines.append(f"JSON: {path}")
    lines.append("Google Sheets не изменялись.")
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
