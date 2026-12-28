"""Human decision gate for one Meeting Agent due-date proposal.

Callers must pass a reliably identified actor. Existing sheets_write remains
the only write implementation. The working registry cannot be written.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.meeting_agent.config import DEFAULT_RUNTIME_DIR
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.sheets_write import (
    SheetsWriteError,
    apply_due_date_change,
    load_due_date_proposal,
    locate_due_date_cell,
    normalize_due_date,
)
from agents.meeting_agent.sheets_write_config import (
    DEFAULT_JOURNAL_PATH,
    DEFAULT_PROPOSAL_PATH,
    TASKS_SHEET_NAME,
    TEST_SPREADSHEET_ID,
    WORKING_SPREADSHEET_ID,
)

DEFAULT_DECISIONS_PATH = DEFAULT_RUNTIME_DIR / "decisions.json"
AUTH_UNAVAILABLE = (
    "В Django нет достоверной авторизации уполномоченного пользователя. "
    "Подтверждение, отклонение и запись из интерфейса запрещены."
)


class DecisionGateError(RuntimeError):
    """Fail-closed human decision or execution error."""


def proposal_id(meeting_id: str, task_id: str, field: str, proposed_value: str) -> str:
    raw = f"prop-{meeting_id}-{task_id}-{field}-{proposed_value}"
    return "".join(ch if ch.isalnum() or ch in "._:-" else "-" for ch in raw)[:128]


def django_actor(request: Any) -> str:
    """Return the authenticated Django username. Empty if the user is not identified."""
    user = getattr(request, "user", None)
    if user is None:
        return ""
    if not getattr(user, "is_authenticated", False):
        return ""
    getter = getattr(user, "get_username", None)
    username = str(getter() if callable(getter) else getattr(user, "username", "") or "").strip()
    return username


def open_sheets_client() -> Any:
    from agents.meeting_agent.sheets_write import GoogleSheetsGridClient
    from agents.meeting_agent.sheets_write_auth import authorized_session

    return GoogleSheetsGridClient(authorized_session())


def load_decisions(path: Path | None = None) -> dict[str, Any]:
    target = Path(path) if path is not None else DEFAULT_DECISIONS_PATH
    if not target.is_file():
        return {"decisions": []}
    payload = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        return {"decisions": []}
    payload.setdefault("decisions", [])
    return payload


def decision_for(proposal_key: str, path: Path | None = None) -> dict[str, Any] | None:
    for item in load_decisions(path).get("decisions") or []:
        if isinstance(item, dict) and item.get("proposal_id") == proposal_key:
            return item
    return None


def _save_decision(record: dict[str, Any], path: Path | None = None) -> None:
    target = Path(path) if path is not None else DEFAULT_DECISIONS_PATH
    payload = load_decisions(target)
    kept = [item for item in payload.get("decisions") or [] if item.get("proposal_id") != record["proposal_id"]]
    kept.append(record)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"decisions": kept}, ensure_ascii=False, indent=2), encoding="utf-8")


def require_actor(actor: str) -> str:
    ident = (actor or "").strip()
    if not ident:
        raise DecisionGateError(AUTH_UNAVAILABLE)
    return ident


def confirm_proposal(
    *,
    actor: str,
    meeting_id: str,
    task_id: str,
    field: str,
    current_value: str,
    proposed_value: str,
    quote: str,
    decisions_path: Path | None = None,
    observability: MeetingObservability | None = None,
) -> dict[str, Any]:
    ident = require_actor(actor)
    key = proposal_id(meeting_id, task_id, field, proposed_value)
    existing = decision_for(key, decisions_path)
    if existing and existing.get("status") == "confirmed":
        return existing
    if existing and existing.get("status") == "rejected":
        raise DecisionGateError("proposal_already_rejected")
    record = {
        "proposal_id": key,
        "meeting_id": meeting_id,
        "task_id": task_id,
        "field": field,
        "current_value": current_value,
        "proposed_value": proposed_value,
        "quote": quote,
        "status": "confirmed",
        "actor": ident,
    }
    _save_decision(record, decisions_path)
    if observability is not None:
        run_id = observability.start_run(meeting_id=meeting_id, operation="human_confirm", initiator_id=ident)
        observability.record(
            run_id,
            operation="human_confirmed",
            title="Руководитель подтвердил предложение",
            meeting_id=meeting_id,
            task_id=task_id,
            proposal_id=key,
            reason="manager_confirmed",
            actor=ident,
            detail={"old_value": current_value, "new_value": proposed_value, "quote": quote},
        )
        observability.finish(run_id, meeting_id=meeting_id)
    return record


def reject_proposal(
    *,
    actor: str,
    meeting_id: str,
    task_id: str,
    field: str,
    current_value: str,
    proposed_value: str,
    quote: str,
    decisions_path: Path | None = None,
    observability: MeetingObservability | None = None,
) -> dict[str, Any]:
    ident = require_actor(actor)
    key = proposal_id(meeting_id, task_id, field, proposed_value)
    record = {
        "proposal_id": key,
        "meeting_id": meeting_id,
        "task_id": task_id,
        "field": field,
        "current_value": current_value,
        "proposed_value": proposed_value,
        "quote": quote,
        "status": "rejected",
        "actor": ident,
    }
    _save_decision(record, decisions_path)
    if observability is not None:
        run_id = observability.start_run(meeting_id=meeting_id, operation="human_reject", initiator_id=ident)
        observability.record(
            run_id,
            operation="human_rejected",
            title="Руководитель отклонил предложение",
            meeting_id=meeting_id,
            task_id=task_id,
            proposal_id=key,
            reason="manager_rejected",
            actor=ident,
            detail={"old_value": current_value, "new_value": proposed_value, "quote": quote},
        )
        observability.finish(run_id, meeting_id=meeting_id)
    return record


def execute_confirmed_change(
    client: Any,
    *,
    actor: str,
    meeting_id: str,
    task_id: str,
    field: str,
    expected_current: str,
    proposed_value: str,
    spreadsheet_id: str = TEST_SPREADSHEET_ID,
    proposal_path: Path | None = None,
    journal_path: Path | None = None,
    decisions_path: Path | None = None,
    observability: MeetingObservability | None = None,
) -> dict[str, Any]:
    ident = require_actor(actor)
    if spreadsheet_id == WORKING_SPREADSHEET_ID:
        raise DecisionGateError("working_registry_write_forbidden")
    if spreadsheet_id != TEST_SPREADSHEET_ID:
        raise DecisionGateError("only_test_spreadsheet_write_allowed")
    key = proposal_id(meeting_id, task_id, field, proposed_value)
    decision = decision_for(key, decisions_path)
    if not decision or decision.get("status") != "confirmed":
        raise DecisionGateError("unconfirmed_execution_forbidden")
    if decision.get("actor") != ident:
        raise DecisionGateError("actor_does_not_match_confirmation")
    proposal = load_due_date_proposal(proposal_path or DEFAULT_PROPOSAL_PATH)
    if (
        proposal.task_id != task_id
        or proposal.field != field
        or proposal.current_value != expected_current
        or proposal.proposed_value != proposed_value
    ):
        raise DecisionGateError("proposal_id_does_not_match_saved_proposal")
    run_id = ""
    if observability is not None:
        run_id = observability.start_run(meeting_id=meeting_id, operation="execute_confirmed", initiator_id=ident)
    try:
        result = apply_due_date_change(
            client,
            spreadsheet_id=spreadsheet_id,
            confirm_write=True,
            task_id=task_id,
            field=field,
            expected_current=expected_current,
            proposed_value=proposed_value,
            proposal=proposal,
            journal_path=journal_path or DEFAULT_JOURNAL_PATH,
            proposal_path=proposal_path or DEFAULT_PROPOSAL_PATH,
        )
    except SheetsWriteError as exc:
        if observability is not None and run_id:
            operation = "write_uncertain" if "write_verification_failed" in str(exc) else "error"
            observability.record(
                run_id,
                operation=operation,
                title="Запись не подтверждена повторным чтением" if operation == "write_uncertain" else "Ошибка записи",
                meeting_id=meeting_id,
                task_id=task_id,
                proposal_id=key,
                reason=str(exc),
                actor=ident,
            )
            observability.finish(run_id, meeting_id=meeting_id, failed=True, reason=str(exc))
        raise DecisionGateError(str(exc)) from exc
    if observability is not None and run_id:
        if result.get("already_applied") or result.get("mode") == "already-applied":
            observability.record(
                run_id,
                operation="replay_blocked",
                title="Повторное исполнение остановлено: изменение уже применено",
                meeting_id=meeting_id,
                task_id=task_id,
                proposal_id=key,
                reason="already_applied",
                actor=ident,
                detail={
                    "old_value": result.get("old_value"),
                    "new_value": result.get("new_value"),
                    "verified_value": result.get("verified_value") or result.get("new_value"),
                },
            )
        else:
            observability.record(
                run_id,
                operation="write_completed",
                title="Срок записан в тестовую таблицу",
                meeting_id=meeting_id,
                task_id=task_id,
                proposal_id=key,
                reason="confirmed_write",
                actor=ident,
                detail={
                    "old_value": result.get("old_value"),
                    "new_value": result.get("new_value"),
                    "quote": result.get("quote"),
                    "verified_value": result.get("verified_value"),
                },
            )
            observability.record(
                run_id,
                operation="write_verified",
                title="Результат записи проверен повторным чтением",
                meeting_id=meeting_id,
                task_id=task_id,
                proposal_id=key,
                reason="read_after_write",
                actor=ident,
                detail={"verified_value": result.get("verified_value")},
            )
        consistency = result.get("consistency") or {}
        if consistency.get("text_correction_required"):
            observability.record(
                run_id,
                operation="contradiction_found",
                title="Обнаружено противоречие в тексте поручения",
                meeting_id=meeting_id,
                task_id=task_id,
                proposal_id=key,
                reason="related_text_keeps_old_date",
                actor=ident,
            )
        observability.finish(run_id, meeting_id=meeting_id)
    return result


def verify_written_result(
    client: Any,
    *,
    actor: str,
    meeting_id: str,
    task_id: str,
    proposed_value: str,
    spreadsheet_id: str = TEST_SPREADSHEET_ID,
    observability: MeetingObservability | None = None,
) -> dict[str, Any]:
    ident = require_actor(actor)
    if spreadsheet_id != TEST_SPREADSHEET_ID:
        raise DecisionGateError("only_test_spreadsheet_verify_allowed")
    target = locate_due_date_cell(client, spreadsheet_id, TASKS_SHEET_NAME, task_id)
    current = normalize_due_date(target.formatted_value or target.unformatted_value)
    matched = current == proposed_value
    if observability is not None:
        run_id = observability.start_run(meeting_id=meeting_id, operation="verify_result", initiator_id=ident)
        observability.record(
            run_id,
            operation="write_verified" if matched else "write_uncertain",
            title="Проверка результата записи",
            meeting_id=meeting_id,
            task_id=task_id,
            reason="verified" if matched else "verification_mismatch",
            actor=ident,
            detail={"verified_value": current, "new_value": proposed_value},
        )
        observability.finish(run_id, meeting_id=meeting_id, failed=not matched, reason="" if matched else "verification_mismatch")
    return {
        "task_id": task_id,
        "current_value": current,
        "expected_value": proposed_value,
        "matched": matched,
        "google_sheets_write": False,
    }
