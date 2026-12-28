"""Controlled processing of one meeting: ingest → registry → analysis → save.

Does not write Google Sheets. A failed run does not replace the last successful report.
"""

from __future__ import annotations

import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from agents.meeting_agent.config import DEFAULT_MAILBOX, runtime_root
from agents.meeting_agent.contracts import MailboxConfig
from agents.meeting_agent.decision_gate import proposal_id
from agents.meeting_agent.ingest import ingest_meeting_transcripts
from agents.meeting_agent.intelligence import analyze_meeting, compact_registry
from agents.meeting_agent.intelligence_cli import _tasks_from_snapshot
from agents.meeting_agent.intelligence_yandex import (
    complete_with_yandex,
    ensure_yandex_transport,
    format_yandex_diagnostic,
    format_yandex_unconfigured,
    yandex_failure_facts,
    yandex_meeting_available,
)
from agents.meeting_agent.long_meeting import PartAnalysisError, analyze_transcript_parts, merge_part_payloads
from agents.meeting_agent.mailbox import ReadOnlyImapMailbox
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.runtime_store import (
    find_transcript,
    meeting_date_from_transcript,
    run_dir,
    save_failed_run,
    save_part_result,
    save_run_inputs,
    save_successful_run,
)
from agents.meeting_agent.sheets_reader import SheetsReadError, read_assignment_registry


def process_meeting(
    *,
    meeting_id: str,
    meeting_date: str = "",
    password: str = "",
    runtime_dir: Path | None = None,
    transcripts_dir: Path | None = None,
    registry_path: Path | None = None,
    registry_snapshot: str = "",
    skip_ingest: bool = False,
    no_yandex: bool = False,
    require_llm: bool = True,
    mailbox: Any = None,
    host: str = DEFAULT_MAILBOX.host,
    port: int = DEFAULT_MAILBOX.port,
    username: str = DEFAULT_MAILBOX.username,
    folder: str = DEFAULT_MAILBOX.folder,
    observability_path: Path | None = None,
) -> dict[str, Any]:
    ident = (meeting_id or "").strip()
    if not ident:
        raise ValueError("meeting_id_required")
    runtime = Path(runtime_dir) if runtime_dir is not None else runtime_root()
    transcripts = Path(transcripts_dir) if transcripts_dir is not None else runtime / "transcripts"
    processed_registry = Path(registry_path) if registry_path is not None else runtime / "processed_registry.json"
    recorder = MeetingObservability(observability_path or (runtime / "observability.sqlite"))
    run_id = recorder.start_run(meeting_id=ident, operation="process_meeting")
    result: dict[str, Any] = {
        "meeting_id": ident,
        "run_id": run_id,
        "observability_run_id": run_id,
        "status": "failed",
        "google_sheets_write": False,
        "report_path": "",
        "reason": "",
    }
    try:
        parsed_date = date.fromisoformat(meeting_date) if meeting_date else None
        if not skip_ingest:
            if mailbox is None:
                if not password:
                    raise RuntimeError("password_required")
                mailbox = ReadOnlyImapMailbox(
                    MailboxConfig(host=host, port=port, username=username, use_ssl=True, folder=folder),
                    password,
                )
            since = (parsed_date - timedelta(days=1)) if parsed_date else (date.today() - timedelta(days=14))
            ingest_report = ingest_meeting_transcripts(
                mailbox,
                meeting_id=ident,
                meeting_date=parsed_date,
                since=since,
                transcripts_dir=transcripts,
                registry_path=processed_registry,
                dry_run=False,
            )
            recorder.record(
                run_id,
                operation="transcript_received",
                title="Получение расшифровки выполнено",
                meeting_id=ident,
                reason="ingest_completed",
                detail={"saved_count": len(ingest_report.saved), "skipped_count": len(ingest_report.skipped)},
            )
            if ingest_report.errors:
                raise RuntimeError("ingest_errors")

        transcript_path = find_transcript(transcripts, ident, meeting_date)
        if transcript_path is None:
            raise RuntimeError("transcript_not_found")
        resolved_date = meeting_date or meeting_date_from_transcript(transcript_path, ident)
        snapshot_payload, tasks = _load_registry_for_process(registry_snapshot, runtime)
        recorder.record(
            run_id,
            operation="registry_read",
            title="Реестр поручений прочитан",
            meeting_id=ident,
            reason="registry_loaded",
            detail={"task_count": len(tasks)},
        )
        save_run_inputs(
            meeting_id=ident,
            run_id=run_id,
            transcript_path=transcript_path,
            registry_snapshot=snapshot_payload,
            runtime_dir=runtime,
        )

        transcript_text = transcript_path.read_text(encoding="utf-8")
        llm_payload = None
        yandex_used = False
        notes: list[str] = []
        diagnostic_lines: list[str] = []
        facts: dict[str, Any] = {}
        part_count = 0
        merge_result = ""
        failure_reason = "yandex_required"
        registry_compact = compact_registry(tasks)
        if not no_yandex and yandex_meeting_available():
            started = time.perf_counter()
            try:
                ensure_yandex_transport()

                def _record_part(operation: str, title: str, reason: str = "", detail: dict[str, Any] | None = None) -> None:
                    recorder.record(
                        run_id,
                        operation=operation,
                        title=title,
                        meeting_id=ident,
                        reason=reason,
                        detail=detail,
                    )

                def _save_part(meta: dict[str, Any]) -> None:
                    save_part_result(
                        meeting_id=ident,
                        run_id=run_id,
                        part_id=str(meta.get("part_id") or "part"),
                        payload=meta,
                        runtime_dir=runtime,
                    )

                analysis = analyze_transcript_parts(
                    transcript=transcript_text,
                    registry_compact=registry_compact,
                    caller=lambda text: complete_with_yandex(
                        transcript=text,
                        registry_compact=registry_compact,
                        probe=False,
                    ),
                    record=_record_part,
                    save_part=_save_part,
                )
                llm_payload = analysis["payload"]
                yandex_used = True
                part_count = int(analysis.get("part_count") or 0)
                merge_result = str(analysis.get("merge_result") or "")
                if analysis.get("mode") == "parts":
                    notes.append(f"Длительная расшифровка обработана частями: {part_count}.")
                recorder.record(
                    run_id,
                    operation="llm_analysis",
                    title="Анализ через YandexGPT выполнен",
                    meeting_id=ident,
                    reason="yandex_used",
                    detail={"part_count": part_count, "merge_result": merge_result},
                )
            except Exception as exc:
                elapsed_ms = int((time.perf_counter() - started) * 1000)
                diagnostic_lines = format_yandex_diagnostic(exc, elapsed_ms)
                attached = getattr(exc, "meeting_agent_facts", None)
                facts = attached if isinstance(attached, dict) else yandex_failure_facts(exc, elapsed_ms=elapsed_ms)
                failure_reason = str(exc).strip()[:200] or type(exc).__name__
                notes.append(f"YandexGPT недоступен: {type(exc).__name__}")
                notes.extend(diagnostic_lines)
                recorder.record(
                    run_id,
                    operation="llm_unavailable",
                    title="Анализ через YandexGPT не выполнен",
                    meeting_id=ident,
                    reason=type(exc).__name__,
                    detail=_observability_yandex_detail(facts if isinstance(facts, dict) else {}),
                )
                if isinstance(exc, PartAnalysisError):
                    save_failed_run(
                        meeting_id=ident,
                        run_id=run_id,
                        reason=failure_reason,
                        runtime_dir=runtime,
                        detail={"diagnostics": diagnostic_lines, "yandex": facts, "part_id": exc.part_id},
                    )
                    recorder.finish(run_id, meeting_id=ident, failed=True, reason=failure_reason)
                    result["reason"] = failure_reason
                    result["diagnostics"] = diagnostic_lines
                    return result
        elif not no_yandex:
            diagnostic_lines = format_yandex_unconfigured()
            notes.append("YandexGPT не настроен.")
            notes.extend(diagnostic_lines)
            recorder.record(
                run_id,
                operation="llm_unavailable",
                title="YandexGPT не настроен",
                meeting_id=ident,
                reason="yandex_unconfigured",
            )

        if require_llm and not yandex_used:
            save_failed_run(
                meeting_id=ident,
                run_id=run_id,
                reason=failure_reason,
                runtime_dir=runtime,
                detail={
                    "diagnostics": diagnostic_lines,
                    "yandex": facts,
                },
            )
            recorder.finish(run_id, meeting_id=ident, failed=True, reason=failure_reason)
            result["reason"] = failure_reason
            result["diagnostics"] = diagnostic_lines
            return result

        report = analyze_meeting(
            transcript_text=transcript_text,
            tasks=tasks,
            meeting_id=ident,
            meeting_date=resolved_date,
            transcript_path=str(transcript_path),
            llm_payload=llm_payload,
            yandex_used=yandex_used,
        )
        report.notes.extend(notes)
        report_path = _publish_validated_report(
            recorder=recorder,
            meeting_id=ident,
            run_id=run_id,
            report=report,
            snapshot_payload=snapshot_payload,
            runtime=runtime,
            part_count=part_count,
            merge_result=merge_result,
        )
        recorder.finish(run_id, meeting_id=ident)
        result.update(
            {
                "status": "success",
                "report_path": str(report_path),
                "analysis_mode": report.analysis_mode,
                "yandex_used": yandex_used,
                "meeting_date": resolved_date,
                "proposed_change_count": len(report.proposed_changes),
            }
        )
        return result
    except Exception as exc:
        failure_detail = {
            "error_type": type(exc).__name__,
            "reason": str(exc)[:200],
            "expected_type": "observability_id" if "invalid format" in str(exc) else "",
            "actual_type": "str" if str(exc) else type(exc).__name__,
        }
        save_failed_run(
            meeting_id=ident,
            run_id=run_id,
            reason=type(exc).__name__ if not str(exc) else str(exc)[:200],
            runtime_dir=runtime,
            detail=failure_detail,
        )
        try:
            recorder.record(
                run_id,
                operation="error",
                title="Обработка совещания не выполнена",
                meeting_id=ident,
                reason=str(exc)[:200] or type(exc).__name__,
            )
            recorder.finish(run_id, meeting_id=ident, failed=True, reason=str(exc)[:200] or type(exc).__name__)
        except Exception:
            pass
        result["reason"] = str(exc)[:200] or type(exc).__name__
        return result
    finally:
        recorder.close()


def _load_registry_for_process(snapshot_path: str, runtime: Path) -> tuple[dict[str, Any], list[Any]]:
    if snapshot_path:
        path = Path(snapshot_path)
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload, _tasks_from_snapshot(path)
    try:
        snapshot = read_assignment_registry()
        payload = snapshot.to_public_dict(include_details=True)
        shared = runtime / "sheets" / "assignment_registry.json"
        shared.parent.mkdir(parents=True, exist_ok=True)
        shared.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return payload, list(snapshot.tasks)
    except SheetsReadError:
        fallback = runtime / "sheets" / "assignment_registry.json"
        if fallback.is_file():
            payload = json.loads(fallback.read_text(encoding="utf-8"))
            return payload, _tasks_from_snapshot(fallback)
        raise


def _publish_validated_report(
    *,
    recorder: MeetingObservability,
    meeting_id: str,
    run_id: str,
    report: Any,
    snapshot_payload: dict[str, Any] | None,
    runtime: Path,
    part_count: int,
    merge_result: str,
    source_run_id: str = "",
) -> Path:
    payload = report.to_dict()
    validation = {
        "meeting_id": meeting_id,
        "run_id": run_id,
        "analysis_mode": report.analysis_mode,
        "yandex_used": report.yandex_used,
        "proposed_change_count": len(report.proposed_changes),
        "clarification_count": len(report.clarifications),
        "requires_manager_confirmation": True,
        "google_sheets_write": False,
        "part_count": part_count,
        "merge_result": merge_result,
        "validation_rejections": list(report.validation_rejections),
    }
    if source_run_id:
        validation["source_run_id"] = source_run_id
    recorder.record(
        run_id,
        operation="validation",
        title="Предложения проверены детерминированными правилами",
        meeting_id=meeting_id,
        reason=report.analysis_mode,
        detail={
            "proposed_change_count": len(report.proposed_changes),
            "clarification_count": len(report.clarifications),
            "part_count": part_count,
            "merge_result": merge_result,
            "validation_result": report.analysis_mode,
            "rejection_count": len(report.validation_rejections),
        },
    )
    for rejection in report.validation_rejections:
        recorder.record(
            run_id,
            operation="validation",
            title="Доказательство не принято",
            meeting_id=meeting_id,
            task_id=str(rejection.get("task_id") or ""),
            reason=str(rejection.get("reason") or ""),
            detail=rejection,
        )
    for change in report.proposed_changes:
        recorder.record(
            run_id,
            operation="proposal_formed",
            title="Сформировано предложение изменения",
            meeting_id=meeting_id,
            task_id=change.task_id,
            reason="requires_manager_confirmation",
            detail={
                "field": change.field,
                "old_value": change.current_value,
                "new_value": change.proposed_value,
                "quote": change.quote,
                "speaker": change.speaker,
            },
        )
        recorder.record(
            run_id,
            operation="human_wait",
            title="Ожидается подтверждение руководителя",
            meeting_id=meeting_id,
            task_id=change.task_id,
            proposal_id=proposal_id(meeting_id, change.task_id, change.field, change.proposed_value),
            reason="manager_confirmation_required",
        )
    return save_successful_run(
        meeting_id=meeting_id,
        run_id=run_id,
        report=payload,
        validation=validation,
        registry_snapshot=snapshot_payload,
        runtime_dir=runtime,
        source_run_id=source_run_id,
    )


def revalidate_saved_run(
    *,
    meeting_id: str,
    source_run_id: str,
    runtime_dir: Path | None = None,
    observability_path: Path | None = None,
) -> dict[str, Any]:
    """Merge saved part results and validate them without a new model call.

    The source run directory is read only. A new run is stored separately.
    """
    ident = (meeting_id or "").strip()
    source_id = (source_run_id or "").strip()
    if not ident or not source_id:
        raise ValueError("meeting_id_and_run_id_required")
    runtime = Path(runtime_dir) if runtime_dir is not None else runtime_root()
    source = run_dir(ident, source_id, runtime)
    result: dict[str, Any] = {
        "meeting_id": ident,
        "source_run_id": source_id,
        "run_id": "",
        "status": "failed",
        "google_sheets_write": False,
        "report_path": "",
        "reason": "",
        "missing": [],
        "incomplete_parts": [],
    }
    transcript_path = source / "transcript.txt"
    registry_path = source / "registry_snapshot.json"
    parts_dir = source / "parts"
    missing: list[str] = []
    if not transcript_path.is_file():
        missing.append("transcript.txt")
    if not registry_path.is_file():
        missing.append("registry_snapshot.json")
    part_paths = sorted(parts_dir.glob("part-*.json")) if parts_dir.is_dir() else []
    if not part_paths:
        missing.append("parts")
    part_rows: list[dict[str, Any]] = []
    incomplete: list[str] = []
    for path in part_paths:
        row = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(row, dict):
            incomplete.append(path.stem)
            continue
        part_rows.append(row)
        part_name = str(row.get("part_id") or path.stem)
        if row.get("status") != "success" or row.get("result") != "success" or not isinstance(row.get("payload"), dict):
            incomplete.append(part_name)
    result["missing"] = missing
    result["incomplete_parts"] = incomplete
    recorder = MeetingObservability(observability_path or (runtime / "observability.sqlite"))
    run_id = recorder.start_run(meeting_id=ident, operation="revalidate_saved_run")
    result["run_id"] = run_id
    try:
        if missing or incomplete:
            reason = "saved_parts_incomplete"
            detail = {
                "source_run_id": source_id,
                "missing": ", ".join(missing),
                "incomplete_parts": ", ".join(incomplete),
                "reason": reason,
            }
            save_failed_run(
                meeting_id=ident,
                run_id=run_id,
                reason=reason,
                runtime_dir=runtime,
                detail=detail,
            )
            recorder.record(
                run_id,
                operation="error",
                title="Сохранённых частей недостаточно для повторной проверки",
                meeting_id=ident,
                reason=reason,
                detail=detail,
            )
            recorder.finish(run_id, meeting_id=ident, failed=True, reason=reason)
            result["reason"] = reason
            return result
        transcript_text = transcript_path.read_text(encoding="utf-8")
        snapshot_payload = json.loads(registry_path.read_text(encoding="utf-8"))
        tasks = _tasks_from_snapshot(registry_path)
        llm_parts: list[dict[str, Any]] = []
        for row in part_rows:
            item = dict(row.get("payload") or {})
            item["_part_id"] = str(row.get("part_id") or "")
            llm_parts.append(item)
        merged = merge_part_payloads(llm_parts, transcript=transcript_text)
        source_name = ""
        ref_path = source / "transcript_ref.json"
        if ref_path.is_file():
            ref = json.loads(ref_path.read_text(encoding="utf-8"))
            if isinstance(ref, dict):
                source_name = str(ref.get("source_name") or "")
        meeting_date = meeting_date_from_transcript(Path(source_name), ident) if source_name else ""
        save_run_inputs(
            meeting_id=ident,
            run_id=run_id,
            transcript_path=transcript_path,
            registry_snapshot=snapshot_payload if isinstance(snapshot_payload, dict) else None,
            runtime_dir=runtime,
        )
        report = analyze_meeting(
            transcript_text=transcript_text,
            tasks=tasks,
            meeting_id=ident,
            meeting_date=meeting_date,
            transcript_path=str(transcript_path),
            llm_payload=merged,
            yandex_used=True,
        )
        report.notes.append(
            f"Повторная проверка сохранённых частей без нового запроса к YandexGPT. Исходный запуск: {source_id}."
        )
        report_path = _publish_validated_report(
            recorder=recorder,
            meeting_id=ident,
            run_id=run_id,
            report=report,
            snapshot_payload=snapshot_payload if isinstance(snapshot_payload, dict) else None,
            runtime=runtime,
            part_count=len(part_rows),
            merge_result="revalidated",
            source_run_id=source_id,
        )
        recorder.finish(run_id, meeting_id=ident)
        result.update(
            {
                "status": "success",
                "report_path": str(report_path),
                "analysis_mode": report.analysis_mode,
                "meeting_date": meeting_date,
                "proposed_change_count": len(report.proposed_changes),
                "rejection_count": len(report.validation_rejections),
            }
        )
        return result
    except Exception as exc:
        save_failed_run(
            meeting_id=ident,
            run_id=run_id,
            reason=str(exc)[:200] or type(exc).__name__,
            runtime_dir=runtime,
            detail={
                "source_run_id": source_id,
                "error_type": type(exc).__name__,
                "reason": str(exc)[:200],
                "expected_type": "observability_id" if "invalid format" in str(exc) else "",
                "actual_type": "str",
            },
        )
        try:
            recorder.record(
                run_id,
                operation="error",
                title="Повторная проверка сохранённых частей не выполнена",
                meeting_id=ident,
                reason=str(exc)[:200] or type(exc).__name__,
            )
            recorder.finish(run_id, meeting_id=ident, failed=True, reason=str(exc)[:200] or type(exc).__name__)
        except Exception:
            pass
        result["reason"] = str(exc)[:200] or type(exc).__name__
        return result
    finally:
        recorder.close()


def render_process_result(result: dict[str, Any]) -> str:
    lines = [
        "DYNAMIS · Meeting Agent",
        f"Совещание: {result.get('meeting_id')}",
        f"run_id: {result.get('run_id')}",
        f"Статус: {result.get('status')}",
    ]
    if result.get("status") == "success":
        lines.append(f"Режим: {result.get('analysis_mode')}")
        lines.append(f"JSON: {result.get('report_path')}")
    else:
        lines.append(f"Причина: {result.get('reason') or 'не сохранена'}")
        lines.append("Предыдущий успешный отчёт не изменён.")
    lines.append("Google Sheets не изменялись.")
    return "\n".join(lines)


def fail_print(message: str) -> None:
    print(message, file=sys.stderr)


def _observability_yandex_detail(facts: dict[str, Any]) -> dict[str, Any]:
    keys = (
        "http_status",
        "error_code",
        "error_type",
        "elapsed_ms",
        "request_chars",
        "transcript_chars",
        "registry_chars",
        "system_chars",
        "request_id",
        "internal_id",
        "client_request_id",
        "model_label",
        "max_tokens",
        "temperature",
    )
    detail = {key: facts[key] for key in keys if key in facts and facts[key] not in (None, "")}
    message = str(facts.get("provider_message") or "")
    if message:
        detail["provider_message"] = message[:450]
        if len(message) > 450:
            detail["provider_message_rest"] = message[450:900]
    return detail
