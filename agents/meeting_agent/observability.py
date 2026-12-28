"""Meeting Agent adapter over the existing DYNAMIS ObservabilityEvent store.

Does not create a second observability system. Does not write secrets or full transcripts.
"""

from __future__ import annotations

import hashlib
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.meeting_agent.config import DEFAULT_RUNTIME_DIR
from agents.observability.contracts import (
    EventStatus,
    EventType,
    InitiatorType,
    OperationalStatus,
    TriggerType,
    build_agent_run,
    build_human_decision_record_observability_context,
    build_human_decision_request_observability_context,
    build_observability_event,
    build_run_request,
)
from agents.observability.durable_recorder import StoreObservabilityRecorder
from agents.observability.sqlite_store import SqliteObservabilityStore

AGENT_CODE = "meeting_agent"
AGENT_VERSION = "0.1"
DEFAULT_OBSERVABILITY_PATH = DEFAULT_RUNTIME_DIR / "observability.sqlite"
HUMAN_GATE_STAGE = "HUMAN_GATE"

_OPERATION_EVENTS: dict[str, tuple[EventType, EventStatus]] = {
    "run_started": (EventType.RUN_STARTED, EventStatus.OK),
    "transcript_received": (EventType.ARTIFACT_CREATED, EventStatus.OK),
    "registry_read": (EventType.REALITY_REFRESH_COMPLETED, EventStatus.OK),
    "llm_analysis": (EventType.TOOL_CALL_COMPLETED, EventStatus.OK),
    "llm_unavailable": (EventType.TOOL_CALL_DENIED, EventStatus.DENIED),
    "validation": (EventType.STAGE_COMPLETED, EventStatus.OK),
    "proposal_formed": (EventType.ARTIFACT_CREATED, EventStatus.OK),
    "contradiction_found": (EventType.STAGE_COMPLETED, EventStatus.INFO),
    "human_wait": (EventType.HUMAN_WAIT_STARTED, EventStatus.INFO),
    "human_confirmed": (EventType.HUMAN_DECISION_RECEIVED, EventStatus.OK),
    "human_rejected": (EventType.HUMAN_DECISION_RECEIVED, EventStatus.DENIED),
    "write_completed": (EventType.TOOL_CALL_COMPLETED, EventStatus.OK),
    "write_verified": (EventType.REALITY_REFRESH_COMPLETED, EventStatus.OK),
    "write_uncertain": (EventType.EXCEPTION_RAISED, EventStatus.FAILED),
    "error": (EventType.EXCEPTION_RAISED, EventStatus.FAILED),
    "refused": (EventType.TOOL_CALL_DENIED, EventStatus.DENIED),
    "replay_blocked": (EventType.REPLAY_DETECTED, EventStatus.INFO),
    "run_completed": (EventType.RUN_COMPLETED, EventStatus.OK),
    "run_failed": (EventType.RUN_FAILED, EventStatus.FAILED),
    "authorization_denied": (EventType.RUN_DENIED, EventStatus.DENIED),
}


def observability_path() -> Path:
    override = os.getenv("MEETING_AGENT_OBSERVABILITY_PATH", "").strip()
    return Path(override) if override else DEFAULT_OBSERVABILITY_PATH


def _now() -> datetime:
    return datetime.now(timezone.utc)


_OBSERVABILITY_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


def _safe_id(value: str, fallback: str) -> str:
    """Identifier accepted by the observability contract.

    Cyrillic and other letters outside ASCII are encoded. The check itself stays in force.
    """
    raw = (value or "").strip() or fallback
    pieces: list[str] = []
    for char in raw:
        if char.isascii() and (char.isalnum() or char in "._:-"):
            pieces.append(char)
        else:
            pieces.append(f"-u{ord(char):04x}-")
    text = re.sub(r"-{2,}", "-", "".join(pieces)).strip("-")
    if not text or not text[0].isalnum():
        text = f"id-{text}" if text else "id"
    if len(text) <= 128 and _OBSERVABILITY_ID_RE.fullmatch(text):
        return text
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]
    prefix = "".join(char for char in text if char.isascii() and (char.isalnum() or char in "._:-"))[:80]
    if not prefix or not prefix[0].isalnum():
        prefix = "id"
    shortened = f"{prefix}-{digest}"[:128]
    if _OBSERVABILITY_ID_RE.fullmatch(shortened):
        return shortened
    return f"id-{digest}"[:128]


def _bounded_detail(detail: dict[str, Any] | None) -> dict[str, Any]:
    safe: dict[str, Any] = {}
    for key, value in (detail or {}).items():
        if value is None:
            continue
        name = str(key)[:64]
        if isinstance(value, bool) or isinstance(value, int):
            safe[name] = value
        else:
            safe[name] = str(value)[:500]
        if len(safe) >= 32:
            break
    return safe


class MeetingObservability:
    """Records Meeting Agent facts into SqliteObservabilityStore."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else observability_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.store = SqliteObservabilityStore(self.db_path)
        self.recorder = StoreObservabilityRecorder(self.store)

    def close(self) -> None:
        self.store.close()

    def start_run(
        self,
        *,
        meeting_id: str,
        operation: str,
        initiator_id: str = "cli",
    ) -> str:
        now = _now()
        run_id = _safe_id(f"ma-{uuid.uuid4().hex}", "ma-run")
        request_id = _safe_id(f"req-{uuid.uuid4().hex}", "ma-req")
        mission_id = _safe_id(meeting_id, "meeting-unknown")
        month_key = now.strftime("%Y-%m")
        request = build_run_request(
            request_id=request_id,
            requested_at=now,
            agent_code=AGENT_CODE,
            initiator_type=InitiatorType.HUMAN,
            initiator_id=initiator_id,
            trigger_type=TriggerType.MANUAL,
            trigger_reason=operation,
            project_code="SINTARK",
            month_key=month_key,
            requested_mission_id=mission_id,
            idempotency_key=_safe_id(f"idem-{uuid.uuid4().hex}", "ma-idem"),
            scope_request={"meeting_id": mission_id, "operation": operation},
        )
        run = build_agent_run(
            run_id=run_id,
            request_id=request.request_id,
            agent_code=AGENT_CODE,
            agent_version=AGENT_VERSION,
            mission_id=mission_id,
            project_code="SINTARK",
            month_key=month_key,
            initiator_type=InitiatorType.HUMAN,
            initiator_id=initiator_id,
            trigger_type=TriggerType.MANUAL,
            trigger_reason=operation,
            operational_status=OperationalStatus.REQUESTED,
            requested_at=now,
            updated_at=now,
            thread_id=run_id,
            scope_summary={"meeting_id": mission_id, "operation": operation},
        )
        self.store.create_run(run)
        self.record(
            run_id,
            operation="run_started",
            title="Запуск обработки Meeting Agent",
            meeting_id=mission_id,
            reason=operation,
            detail={"run_operation": operation},
        )
        advancing = build_observability_event(
            event_id=_safe_id(f"evt-{uuid.uuid4().hex}", "ma-evt"),
            run_id=run_id,
            agent_code=AGENT_CODE,
            occurred_at=_now(),
            event_type=EventType.RUN_ADVANCING,
            status=EventStatus.OK,
            title="Обработка Meeting Agent начата",
            mission_id=mission_id,
            span_id=run_id,
            request_id=request_id,
            detail={"operation": "run_advancing", "run_operation": operation, "meeting_id": mission_id},
        )
        self.recorder.record_event(advancing)
        return run_id

    def record(
        self,
        run_id: str,
        *,
        operation: str,
        title: str,
        meeting_id: str = "",
        task_id: str = "",
        proposal_id: str = "",
        reason: str = "",
        actor: str = "",
        detail: dict[str, Any] | None = None,
        interrupt_id: str = "",
    ) -> str:
        event_type, status = _OPERATION_EVENTS[operation]
        event_id = _safe_id(f"evt-{uuid.uuid4().hex}", "ma-evt")
        mission_id = _safe_id(meeting_id, "") if meeting_id else None
        payload = _bounded_detail(
            {
                **(detail or {}),
                "operation": operation,
                "meeting_id": meeting_id,
                "task_id": task_id,
                "proposal_id": proposal_id,
                "reason": reason,
                "actor": actor,
            }
        )
        kwargs: dict[str, Any] = {
            "event_id": event_id,
            "run_id": run_id,
            "agent_code": AGENT_CODE,
            "occurred_at": _now(),
            "event_type": event_type,
            "status": status,
            "title": title[:200],
            "mission_id": mission_id,
            "span_id": run_id,
            "detail": payload,
        }
        if task_id:
            kwargs["artifact_type"] = "assignment"
            kwargs["artifact_id"] = _safe_id(task_id, "task")
        if proposal_id and event_type is EventType.HUMAN_DECISION_RECEIVED:
            kwargs["decision_id"] = _safe_id(proposal_id, "proposal")
        if operation == "human_wait":
            wait_id = _safe_id(interrupt_id or f"wait-{proposal_id or run_id}", "wait")
            kwargs["interrupt_id"] = wait_id
            kwargs["stage_id"] = HUMAN_GATE_STAGE
            kwargs["human_decision_request"] = build_human_decision_request_observability_context(
                reason_code="MANAGER_CONFIRMATION_REQUIRED",
                human_readable_reason=reason or "Предложение требует подтверждения руководителем.",
                allowed_decisions=("CONFIRM", "REJECT"),
                evidence_refs=(_safe_id(proposal_id, "proposal"),) if proposal_id else (),
            )
        if operation in {"human_confirmed", "human_rejected"}:
            if not actor:
                raise ValueError("human decision requires a reliably identified actor")
            kwargs["interrupt_id"] = _safe_id(interrupt_id or f"wait-{proposal_id or run_id}", "wait")
            kwargs["decision_id"] = _safe_id(proposal_id or f"decision-{run_id}", "decision")
            kwargs["stage_id"] = HUMAN_GATE_STAGE
            kwargs["human_decision_record"] = build_human_decision_record_observability_context(
                decision_code="CONFIRM" if operation == "human_confirmed" else "REJECT",
                actor_id=_safe_id(actor, "actor"),
                actor_type="HUMAN",
            )
        if operation == "llm_analysis":
            kwargs["tool_name"] = "yandexgpt"
        if operation in {"write_completed", "write_verified", "registry_read"}:
            kwargs["tool_name"] = "google_sheets"
        event = build_observability_event(**kwargs)
        self.recorder.record_event(event)
        return event_id

    def finish(self, run_id: str, *, meeting_id: str, failed: bool = False, reason: str = "") -> None:
        self.record(
            run_id,
            operation="run_failed" if failed else "run_completed",
            title="Обработка Meeting Agent завершена с ошибкой" if failed else "Обработка Meeting Agent завершена",
            meeting_id=meeting_id,
            reason=reason,
        )

    def events_for_meeting(self, meeting_id: str) -> list[dict[str, Any]]:
        mission_id = _safe_id(meeting_id, "")
        rows: list[dict[str, Any]] = []
        for run in self.store.list_runs(agent_code=AGENT_CODE, limit=200):
            if run.mission_id != mission_id:
                continue
            for event in self.store.list_events(run.run_id, limit=500):
                detail = event.to_dict().get("detail") or {}
                rows.append(
                    {
                        "event_id": event.event_id,
                        "run_id": event.run_id,
                        "trace_id": event.span_id or event.run_id,
                        "meeting_id": event.mission_id or "",
                        "task_id": str(detail.get("task_id") or ""),
                        "proposal_id": str(detail.get("proposal_id") or event.decision_id or ""),
                        "recorded_at": event.occurred_at.astimezone(timezone.utc).isoformat(),
                        "agent": event.agent_code,
                        "operation": str(detail.get("operation") or event.event_type.value),
                        "status": event.status.value,
                        "reason": str(detail.get("reason") or ""),
                        "actor": str(detail.get("actor") or ""),
                        "title": event.title,
                        "event_type": event.event_type.value,
                        "old_value": str(detail.get("old_value") or ""),
                        "new_value": str(detail.get("new_value") or ""),
                        "verified_value": str(detail.get("verified_value") or ""),
                        "quote": str(detail.get("quote") or ""),
                    }
                )
        rows.sort(key=lambda item: item["recorded_at"])
        return rows


def record_cli_run(
    *,
    meeting_id: str,
    operation: str,
    events: list[dict[str, Any]],
    failed: bool = False,
    reason: str = "",
    db_path: Path | None = None,
) -> str:
    recorder = MeetingObservability(db_path)
    try:
        run_id = recorder.start_run(meeting_id=meeting_id or "meeting-unknown", operation=operation)
        for item in events:
            recorder.record(run_id, meeting_id=meeting_id, **item)
        recorder.finish(run_id, meeting_id=meeting_id or "meeting-unknown", failed=failed, reason=reason)
        return run_id
    finally:
        recorder.close()
