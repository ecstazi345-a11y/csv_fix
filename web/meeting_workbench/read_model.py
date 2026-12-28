"""Read-only Meeting Agent workspace model.

Reads saved .runtime files only. Does not call Google Sheets, YandexGPT, or write modules.
Missing fields stay marked as missing. Nothing is invented.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.meeting_agent.decision_gate import AUTH_UNAVAILABLE, decision_for, proposal_id
from agents.meeting_agent.observability import MeetingObservability
from agents.meeting_agent.runtime_store import latest_snapshot_path, list_latest_reports
from agents.meeting_agent.sheets_write_config import TEST_SPREADSHEET_ID, WORKING_SPREADSHEET_ID

MISSING = "не сохранено"
TEST_MEETING_IDS = frozenset({"increment03-test"})
RELATED_TEXT_FIELDS = (
    ("assignment", "Обязательство"),
    ("expected_result", "Ожидаемый результат"),
    ("technical_spec", "Техническое задание"),
)
TRACE_KEYS = ("recorded_at", "run_id", "trace_id", "event_id")


def load_workspace(runtime_dir: Path, selected_id: str = "") -> dict[str, Any]:
    runtime_dir = Path(runtime_dir)
    meetings = _load_meetings(runtime_dir)
    journal_events = _load_journal(runtime_dir)
    ingestion = _load_ingestion(runtime_dir)
    ingested_ids = {event["meeting_id"] for event in ingestion if event.get("meeting_id")}
    for meeting in meetings:
        if meeting["meeting_id"] in ingested_ids:
            meeting["processing_state"] = f"{meeting['processing_state']}; расшифровка сохранена"
    selected = _select_meeting(meetings, selected_id)
    if selected is not None:
        registry = _load_registry(runtime_dir, selected)
        selected["events"] = _events_for_meeting(selected, journal_events, ingestion)
        selected["observability_events"] = _observability_events(runtime_dir, selected["meeting_id"])
        selected["processing_state"] = _processing_state_for(selected)
        selected["contradictions"] = _contradictions(selected, registry)
        selected["execution"] = _execution_state(selected)
        selected["missing_trace_fields"] = _missing_trace_fields(selected["events"])
        _classify_changes(selected, runtime_dir)
    return {
        "meetings": meetings,
        "selected": selected,
        "gaps": _logging_gaps(journal_events),
        "runtime_present": runtime_dir.is_dir(),
        "google_sheets_write": False,
        "read_only": True,
        "auth_available": False,
        "write_from_ui_allowed": False,
        "auth_notice": AUTH_UNAVAILABLE,
    }


def _meeting_from_payload(payload: dict[str, Any], source_file: str) -> dict[str, Any]:
    meeting_id = str(payload.get("meeting_id"))
    kind = "test" if meeting_id in TEST_MEETING_IDS or meeting_id.endswith("-test") else "real"
    meeting_date = str(payload.get("meeting_date") or MISSING)
    return {
        "meeting_id": meeting_id,
        "meeting_date": meeting_date,
        "meeting_date_label": _date_label(meeting_date),
        "kind": kind,
        "kind_label": "тестовое совещание" if kind == "test" else "реальное совещание",
        "analysis_mode": str(payload.get("analysis_mode") or MISSING),
        "yandex_used": payload.get("yandex_used"),
        "report_google_sheets_write": payload.get("google_sheets_write"),
        "requires_manager_confirmation": payload.get("requires_manager_confirmation"),
        "discussed_task_ids": list(payload.get("discussed_task_ids") or []),
        "changes": [_change(item) for item in payload.get("proposed_changes") or [] if isinstance(item, dict)],
        "new_assignments": [item for item in payload.get("new_assignments") or [] if isinstance(item, dict)],
        "clarifications": [item for item in payload.get("clarifications") or [] if isinstance(item, dict)],
        "unchanged": [_unchanged(item) for item in payload.get("discussed_unchanged") or [] if isinstance(item, dict)],
        "notes": [str(item) for item in payload.get("notes") or []],
        "source_file": source_file,
        "run_id": str(payload.get("run_id") or ""),
        "processing_state": _processing_state(payload),
    }


def _load_meetings(runtime_dir: Path) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    intelligence_dir = runtime_dir / "intelligence"
    if intelligence_dir.is_dir():
        for path in sorted(intelligence_dir.glob("*.json")):
            payload = _read_json(path)
            if not isinstance(payload, dict) or not payload.get("meeting_id"):
                continue
            meeting_id = str(payload.get("meeting_id"))
            if meeting_id not in by_id:
                by_id[meeting_id] = _meeting_from_payload(payload, path.name)
        for path, payload in list_latest_reports(runtime_dir):
            meeting_id = str(payload.get("meeting_id"))
            relative = str(path.relative_to(intelligence_dir)).replace("\\", "/")
            by_id[meeting_id] = _meeting_from_payload(payload, relative)
    for meeting_id, meeting_date in _ingested_meetings(runtime_dir):
        if meeting_id in by_id:
            continue
        by_id[meeting_id] = {
            "meeting_id": meeting_id,
            "meeting_date": meeting_date or MISSING,
            "meeting_date_label": _date_label(meeting_date or MISSING),
            "kind": "test" if meeting_id in TEST_MEETING_IDS or meeting_id.endswith("-test") else "real",
            "kind_label": "тестовое совещание" if meeting_id in TEST_MEETING_IDS or meeting_id.endswith("-test") else "реальное совещание",
            "analysis_mode": MISSING,
            "yandex_used": None,
            "report_google_sheets_write": None,
            "requires_manager_confirmation": None,
            "discussed_task_ids": [],
            "changes": [],
            "new_assignments": [],
            "clarifications": [],
            "unchanged": [],
            "notes": [],
            "source_file": "",
            "run_id": "",
            "processing_state": "расшифровка сохранена, отчёт анализа не сохранён",
        }
    meetings = list(by_id.values())
    meetings.sort(key=lambda item: (item["kind"] != "real", item["meeting_date"], item["meeting_id"]))
    return meetings


def _ingested_meetings(runtime_dir: Path) -> list[tuple[str, str]]:
    found: dict[str, str] = {}
    payload = _read_json(runtime_dir / "processed_registry.json")
    if isinstance(payload, dict):
        for item in payload.get("items") or []:
            if isinstance(item, dict) and item.get("meeting_id"):
                found[str(item["meeting_id"])] = ""
    transcripts = runtime_dir / "transcripts"
    if transcripts.is_dir():
        for path in transcripts.glob("*.txt"):
            parts = path.stem.split("_")
            if len(parts) >= 2 and parts[0]:
                found.setdefault(parts[0], parts[1] if parts[1] != "unknown-date" else "")
                if not found[parts[0]] and parts[1] != "unknown-date":
                    found[parts[0]] = parts[1]
    return sorted(found.items())


def _change(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "task_id": str(item.get("task_id") or MISSING),
        "field": str(item.get("field") or MISSING),
        "current_value": str(item.get("current_value") or MISSING),
        "proposed_value": str(item.get("proposed_value") or MISSING),
        "quote": str(item.get("quote") or ""),
        "timestamp": str(item.get("timestamp") or MISSING),
        "speaker": str(item.get("speaker") or MISSING),
        "requires_manager_confirmation": bool(item.get("requires_manager_confirmation", True)),
        "owner": "",
        "owner_source": "",
        "proposal_id": "",
        "decision_state": "proposed",
    }


def _unchanged(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "task_id": str(item.get("task_id") or MISSING),
        "assignment": str(item.get("assignment") or MISSING),
        "owner": str(item.get("owner") or MISSING),
        "due_date": str(item.get("due_date") or MISSING),
        "status": str(item.get("status") or MISSING),
        "expected_result": str(item.get("expected_result") or MISSING),
        "quote": str(item.get("quote") or ""),
        "timestamp": str(item.get("timestamp") or MISSING),
        "speaker": str(item.get("speaker") or MISSING),
    }


def _processing_state(payload: dict[str, Any]) -> str:
    mode = str(payload.get("analysis_mode") or "")
    if mode:
        return f"сверка сохранена, режим {mode}"
    return "отчёт сверки сохранён, режим не указан"


def _processing_state_for(meeting: dict[str, Any]) -> str:
    state = meeting["processing_state"]
    if any(event.get("source") == "реестр обработанных расшифровок" for event in meeting.get("events") or []):
        if "расшифровка сохранена" not in state:
            state = f"{state}; расшифровка сохранена"
    if any(event.get("status") == "written" for event in meeting.get("events") or []):
        state = f"{state}; запись срока сохранена в журнале"
    return state


def _date_label(value: str) -> str:
    parts = value.split("-")
    if len(parts) == 3 and all(part.isdigit() for part in parts):
        year, month, day = parts
        return f"{day}.{month}.{year}"
    return value


def _load_journal(runtime_dir: Path) -> list[dict[str, Any]]:
    path = runtime_dir / "sheets_write" / "journal.json"
    payload = _read_json(path)
    if not isinstance(payload, dict):
        return []
    events = []
    for index, item in enumerate(payload.get("events") or [], start=1):
        if not isinstance(item, dict):
            continue
        events.append(_event_view(item, index, "журнал исполнения"))
    return events


def _load_ingestion(runtime_dir: Path) -> list[dict[str, Any]]:
    payload = _read_json(runtime_dir / "processed_registry.json")
    if not isinstance(payload, dict):
        return []
    events = []
    for index, item in enumerate(payload.get("items") or [], start=1):
        if not isinstance(item, dict):
            continue
        events.append(
            {
                "sequence": index,
                "source": "реестр обработанных расшифровок",
                "meeting_id": str(item.get("meeting_id") or ""),
                "task_id": "",
                "recorded_at": str(item.get("processed_at_utc") or MISSING),
                "action": "расшифровка сохранена",
                "result": str(item.get("source_filename") or MISSING),
                "status": "saved",
                "quote": "",
                "cell": "",
                "written": False,
                "verified_value": "",
                "old_value": "",
                "new_value": "",
                "confirmation": MISSING,
                "refusal": "",
                "run_id": MISSING,
                "trace_id": MISSING,
                "event_id": MISSING,
                "spreadsheet_label": "",
            }
        )
    return events


def _event_view(item: dict[str, Any], index: int, source: str) -> dict[str, Any]:
    status = str(item.get("status") or MISSING)
    written = item.get("written") is True or item.get("note_written") is True
    confirmation = MISSING
    if status in {"written", "note-written"}:
        confirmation = "запись выполнена после подтверждения; имя руководителя в журнале не сохранено"
    elif status == "already-applied":
        confirmation = "повторная запись не выполнялась"
    refusal = ""
    if status in {"already-applied", "note-already-applied"}:
        refusal = "повторное исполнение отклонено: изменение уже применено"
    return {
        "sequence": index,
        "source": source,
        "meeting_id": str(item.get("meeting_id") or ""),
        "task_id": str(item.get("task_id") or ""),
        "recorded_at": str(item.get("recorded_at") or item.get("recorded_at_utc") or MISSING),
        "action": _action_label(status, item),
        "result": _result_label(item),
        "status": status,
        "quote": str(item.get("quote") or ""),
        "cell": str(item.get("cell") or ""),
        "written": written,
        "verified_value": str(item.get("verified_value") or ""),
        "old_value": str(item.get("old_value") or ""),
        "new_value": str(item.get("new_value") or ""),
        "confirmation": confirmation,
        "refusal": refusal,
        "run_id": str(item.get("run_id") or MISSING),
        "trace_id": str(item.get("trace_id") or MISSING),
        "event_id": str(item.get("event_id") or MISSING),
        "spreadsheet_label": _spreadsheet_label(str(item.get("spreadsheet_id") or "")),
        "raw_quote": str(item.get("quote") or ""),
    }


def _action_label(status: str, item: dict[str, Any]) -> str:
    labels = {
        "dry-run": "предварительный просмотр изменения",
        "written": "запись срока в Google Sheets",
        "already-applied": "повторный запуск записи срока",
        "note-written": "запись примечания с историей срока",
        "note-already-applied": "повторный запуск записи примечания",
        "note-dry-run": "предварительный просмотр примечания",
    }
    if status in labels:
        return labels[status]
    if item.get("mode"):
        return str(item.get("mode"))
    return status


def _result_label(item: dict[str, Any]) -> str:
    parts = []
    if item.get("old_value") or item.get("new_value"):
        parts.append(f"{item.get('old_value') or MISSING} → {item.get('new_value') or MISSING}")
    if item.get("verified_value"):
        parts.append(f"проверено: {item.get('verified_value')}")
    if item.get("note_written") is True:
        parts.append("примечание записано")
    if item.get("written") is False and item.get("status") == "dry-run":
        parts.append("запись не выполнялась")
    return "; ".join(parts) if parts else MISSING


def _spreadsheet_label(spreadsheet_id: str) -> str:
    if not spreadsheet_id:
        return ""
    if spreadsheet_id == TEST_SPREADSHEET_ID:
        return "тестовая таблица"
    if spreadsheet_id == WORKING_SPREADSHEET_ID:
        return "рабочий реестр"
    return "другая таблица"


def _events_for_meeting(
    meeting: dict[str, Any],
    journal_events: list[dict[str, Any]],
    ingestion: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    quotes = {item["quote"] for item in meeting["changes"] if item.get("quote")}
    selected: list[dict[str, Any]] = []
    for event in ingestion:
        if event.get("meeting_id") == meeting["meeting_id"]:
            selected.append(event)
    for event in journal_events:
        if event.get("meeting_id") and event["meeting_id"] == meeting["meeting_id"]:
            selected.append(event)
            continue
        if not event.get("meeting_id") and event.get("raw_quote") in quotes:
            selected.append(event)
    return selected


def _load_registry(runtime_dir: Path, meeting: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    payload = None
    if meeting and meeting.get("meeting_id"):
        snapshot = latest_snapshot_path(str(meeting["meeting_id"]), runtime_dir)
        payload = _read_json(snapshot)
    if not isinstance(payload, dict):
        payload = _read_json(runtime_dir / "sheets" / "assignment_registry.json")
    if not isinstance(payload, dict):
        return {}
    tasks = {}
    for item in payload.get("tasks") or []:
        if isinstance(item, dict) and item.get("task_id"):
            tasks[str(item["task_id"])] = item
    return tasks


def _contradictions(meeting: dict[str, Any], registry: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    executed = {
        event["task_id"]: event
        for event in meeting.get("events") or []
        if event.get("status") == "written" and event.get("verified_value")
    }
    candidates = list(meeting["changes"])
    for change in candidates:
        task = registry.get(change["task_id"]) or {}
        change["owner"] = str(task.get("owner") or MISSING)
        change["owner_source"] = "сохранённый снимок реестра" if task.get("owner") else MISSING
        old_value = change["current_value"]
        new_value = change["proposed_value"]
        written = executed.get(change["task_id"])
        if written and written.get("verified_value"):
            new_value = written["verified_value"]
        if not task:
            found.append(
                {
                    "task_id": change["task_id"],
                    "field": "technical_spec",
                    "text": "",
                    "old_value": old_value,
                    "new_value": new_value,
                    "source": "снимок реестра не найден",
                    "confirmed": False,
                }
            )
            continue
        for field, label in RELATED_TEXT_FIELDS:
            text = str(task.get(field) or "")
            if old_value and old_value in text and old_value != new_value:
                found.append(
                    {
                        "task_id": change["task_id"],
                        "field": field,
                        "field_label": label,
                        "text": text,
                        "old_value": old_value,
                        "new_value": new_value,
                        "source": "сохранённый снимок реестра, не живое чтение Google Sheets",
                        "confirmed": True,
                    }
                )
    return found


def _execution_state(meeting: dict[str, Any]) -> dict[str, Any]:
    events = meeting.get("events") or []
    written = [event for event in events if event.get("status") == "written"]
    notes = [event for event in events if event.get("status") == "note-written"]
    if written:
        last = written[-1]
        return {
            "label": "срок записан и проверен",
            "detail": (
                f"{last.get('task_id')}: {last.get('old_value') or MISSING} → "
                f"{last.get('verified_value') or last.get('new_value') or MISSING}"
            ),
            "note_saved": bool(notes),
            "confirmation": last.get("confirmation") or MISSING,
        }
    if meeting["changes"]:
        return {
            "label": "изменение предложено, запись в журнале не найдена",
            "detail": "подтверждение и исполнение по сохранённым событиям не подтверждены",
            "note_saved": False,
            "confirmation": MISSING,
        }
    return {
        "label": "изменений для исполнения нет",
        "detail": "отчёт сверки не содержит предлагаемых изменений",
        "note_saved": False,
        "confirmation": "не требуется: предложений нет",
    }


def _missing_trace_fields(events: list[dict[str, Any]]) -> list[str]:
    journal_events = [event for event in events if event.get("source") == "журнал исполнения"]
    missing = []
    for key, label in (
        ("recorded_at", "время"),
        ("run_id", "run_id"),
        ("trace_id", "trace_id"),
        ("event_id", "event_id"),
    ):
        if journal_events and all(event.get(key) in {"", MISSING, None} for event in journal_events):
            missing.append(label)
    return missing


def _observability_events(runtime_dir: Path, meeting_id: str) -> list[dict[str, Any]]:
    db_path = runtime_dir / "observability.sqlite"
    if not db_path.is_file():
        return []
    recorder = MeetingObservability(db_path)
    try:
        return recorder.events_for_meeting(meeting_id)
    finally:
        recorder.close()


def _classify_changes(meeting: dict[str, Any], runtime_dir: Path) -> None:
    executed_ids = {
        event.get("task_id")
        for event in meeting.get("events") or []
        if event.get("status") == "written"
    }
    proposed: list[dict[str, Any]] = []
    confirmed: list[dict[str, Any]] = []
    executed: list[dict[str, Any]] = []
    decisions_path = runtime_dir / "decisions.json"
    for change in meeting.get("changes") or []:
        change["proposal_id"] = proposal_id(
            meeting["meeting_id"],
            change["task_id"],
            change["field"],
            change["proposed_value"],
        )
        decision = decision_for(change["proposal_id"], decisions_path)
        if change["task_id"] in executed_ids:
            change["decision_state"] = "executed"
            executed.append(change)
        elif decision and decision.get("status") == "confirmed":
            change["decision_state"] = "confirmed"
            confirmed.append(change)
        elif decision and decision.get("status") == "rejected":
            change["decision_state"] = "rejected"
            proposed.append(change)
        else:
            change["decision_state"] = "proposed"
            proposed.append(change)
    meeting["proposed_changes"] = proposed
    meeting["confirmed_changes"] = confirmed
    meeting["executed_changes"] = executed


def _logging_gaps(journal_events: list[dict[str, Any]]) -> list[str]:
    gaps = [
        "Meeting Agent не пишет технические логи в журнал исполнения.",
        "События журнала не содержат run_id, trace_id и event_id.",
        "Время записи события в журнале исполнения не сохраняется.",
        "Имя руководителя, подтвердившего запись, в журнале не сохраняется.",
        "Противоречие технического задания не сохранено отдельным событием: оно видно только при сопоставлении снимка реестра и журнала.",
    ]
    if not journal_events:
        gaps.append("Журнал исполнения не найден или пуст.")
    return gaps


def _select_meeting(meetings: list[dict[str, Any]], selected_id: str) -> dict[str, Any] | None:
    if not meetings:
        return None
    if selected_id:
        for meeting in meetings:
            if meeting["meeting_id"] == selected_id:
                return meeting
    for meeting in meetings:
        if meeting["kind"] == "real":
            return meeting
    return meetings[0]


def _read_json(path: Path) -> Any:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
