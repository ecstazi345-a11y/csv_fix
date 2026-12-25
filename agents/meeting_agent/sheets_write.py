"""Controlled due-date update for one test Google Sheets assignment.

Dry-run is the default. A write happens only after explicit confirmation
of one proposal. The working registry cannot be written.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import quote

from agents.meeting_agent.sheets_write_config import (
    ALLOWED_WRITE_SPREADSHEET_IDS,
    DEFAULT_JOURNAL_PATH,
    DEFAULT_PROPOSAL_PATH,
    EXPECTED_CURRENT_VALUE,
    PROPOSED_VALUE,
    REQUEST_TIMEOUT_SECONDS,
    SHEETS_API_ROOT,
    TARGET_FIELD,
    TARGET_TASK_ID,
    TASKS_SHEET_NAME,
    TEST_SPREADSHEET_ID,
    WORKING_SPREADSHEET_ID,
)

_SHEETS_EPOCH = datetime(1899, 12, 30)


class SheetsWriteError(RuntimeError):
    """Fail-closed error for preview or write."""


class SheetsGridClient(Protocol):
    def get_values(self, spreadsheet_id: str, range_a1: str, render: str) -> list[list[Any]]:
        ...

    def update_cell(
        self,
        spreadsheet_id: str,
        range_a1: str,
        value: Any,
        input_option: str,
    ) -> None:
        ...


@dataclass(frozen=True)
class DueDateProposal:
    task_id: str
    field: str
    current_value: str
    proposed_value: str
    quote: str
    timestamp: str
    requires_manager_confirmation: bool


@dataclass(frozen=True)
class CellTarget:
    task_id: str
    row_number: int
    column_number: int
    range_a1: str
    formatted_value: str
    unformatted_value: Any
    formula_value: str


@dataclass(frozen=True)
class WritePreview:
    spreadsheet_id: str
    sheet_name: str
    task_id: str
    field: str
    old_value: str
    new_value: str
    quote: str
    timestamp: str
    cell: str
    dry_run: bool
    write_allowed: bool
    already_applied: bool


class GoogleSheetsGridClient:
    """Minimal Sheets API client. Writes stay inside the allowlist."""

    def __init__(self, session: Any) -> None:
        self._session = session

    def get_values(self, spreadsheet_id: str, range_a1: str, render: str) -> list[list[Any]]:
        url = (
            f"{SHEETS_API_ROOT}/{spreadsheet_id}/values/{quote(range_a1, safe='')}"
        )
        params = {"valueRenderOption": render}
        if render == "UNFORMATTED_VALUE":
            params["dateTimeRenderOption"] = "SERIAL_NUMBER"
        response = self._session.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code in {401, 403}:
            raise SheetsWriteError("google_sheets_auth_required")
        if response.status_code != 200:
            raise SheetsWriteError(f"google_sheets_http_{response.status_code}")
        payload = response.json()
        values = payload.get("values") or []
        return [list(row) for row in values]

    def update_cell(
        self,
        spreadsheet_id: str,
        range_a1: str,
        value: Any,
        input_option: str,
    ) -> None:
        _assert_write_allowed(spreadsheet_id)
        url = (
            f"{SHEETS_API_ROOT}/{spreadsheet_id}/values/{quote(range_a1, safe='')}"
        )
        response = self._session.put(
            url,
            params={"valueInputOption": input_option},
            json={"range": range_a1, "majorDimension": "ROWS", "values": [[value]]},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        if response.status_code in {401, 403}:
            raise SheetsWriteError("google_sheets_write_forbidden")
        if response.status_code != 200:
            raise SheetsWriteError(f"google_sheets_http_{response.status_code}")


def load_due_date_proposal(path: Path | None = None) -> DueDateProposal:
    report_path = Path(path) if path is not None else DEFAULT_PROPOSAL_PATH
    if not report_path.is_file():
        raise SheetsWriteError("proposal_report_missing")
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    matches = []
    for item in payload.get("proposed_changes") or []:
        if not isinstance(item, dict):
            continue
        if str(item.get("task_id") or "") != TARGET_TASK_ID:
            continue
        if str(item.get("field") or "") != TARGET_FIELD:
            continue
        matches.append(item)
    if len(matches) != 1:
        raise SheetsWriteError("proposal_due_date_not_unique")
    item = matches[0]
    proposal = DueDateProposal(
        task_id=TARGET_TASK_ID,
        field=TARGET_FIELD,
        current_value=normalize_due_date(item.get("current_value")),
        proposed_value=normalize_due_date(item.get("proposed_value")),
        quote=str(item.get("quote") or "").strip(),
        timestamp=str(item.get("timestamp") or "").strip(),
        requires_manager_confirmation=bool(item.get("requires_manager_confirmation", True)),
    )
    if proposal.current_value != EXPECTED_CURRENT_VALUE or proposal.proposed_value != PROPOSED_VALUE:
        raise SheetsWriteError("proposal_values_unexpected")
    if not proposal.quote:
        raise SheetsWriteError("proposal_quote_missing")
    if not proposal.requires_manager_confirmation:
        raise SheetsWriteError("proposal_confirmation_required")
    return proposal


def preview_due_date_change(
    client: SheetsGridClient,
    *,
    spreadsheet_id: str = TEST_SPREADSHEET_ID,
    sheet_name: str = TASKS_SHEET_NAME,
    proposal: DueDateProposal | None = None,
    journal_path: Path | None = None,
) -> WritePreview:
    _assert_test_spreadsheet(spreadsheet_id)
    proposal = proposal or load_due_date_proposal()
    target = locate_due_date_cell(client, spreadsheet_id, sheet_name, proposal.task_id)
    current = normalize_due_date(target.formatted_value or target.unformatted_value)
    already = current == proposal.proposed_value or _journal_has_success(
        journal_path or DEFAULT_JOURNAL_PATH,
        spreadsheet_id,
        proposal,
    )
    if not already and current != proposal.current_value:
        raise SheetsWriteError(
            f"current_value_mismatch:{current or 'empty'}!={proposal.current_value}"
        )
    return WritePreview(
        spreadsheet_id=spreadsheet_id,
        sheet_name=sheet_name,
        task_id=proposal.task_id,
        field=proposal.field,
        old_value=proposal.current_value,
        new_value=proposal.proposed_value,
        quote=proposal.quote,
        timestamp=proposal.timestamp,
        cell=target.range_a1,
        dry_run=True,
        write_allowed=False,
        already_applied=already,
    )


def apply_due_date_change(
    client: SheetsGridClient,
    *,
    spreadsheet_id: str,
    confirm_write: bool,
    task_id: str,
    field: str,
    expected_current: str,
    proposed_value: str,
    sheet_name: str = TASKS_SHEET_NAME,
    proposal: DueDateProposal | None = None,
    journal_path: Path | None = None,
) -> dict[str, Any]:
    proposal = proposal or load_due_date_proposal()
    preview = preview_due_date_change(
        client,
        spreadsheet_id=spreadsheet_id,
        sheet_name=sheet_name,
        proposal=proposal,
        journal_path=journal_path,
    )
    result = {
        "mode": "dry-run",
        "spreadsheet_id": spreadsheet_id,
        "task_id": preview.task_id,
        "field": preview.field,
        "old_value": preview.old_value,
        "new_value": preview.new_value,
        "quote": preview.quote,
        "timestamp": preview.timestamp,
        "cell": preview.cell,
        "already_applied": preview.already_applied,
        "written": False,
        "google_sheets_write": False,
    }
    if not confirm_write:
        _append_journal(journal_path or DEFAULT_JOURNAL_PATH, {**result, "status": "dry-run"})
        return result
    _assert_write_allowed(spreadsheet_id)
    if (
        task_id != proposal.task_id
        or field != proposal.field
        or normalize_due_date(expected_current) != proposal.current_value
        or normalize_due_date(proposed_value) != proposal.proposed_value
    ):
        raise SheetsWriteError("confirmation_does_not_match_proposal")
    if preview.already_applied:
        result["mode"] = "already-applied"
        _append_journal(journal_path or DEFAULT_JOURNAL_PATH, {**result, "status": "already-applied"})
        return result

    target = locate_due_date_cell(client, spreadsheet_id, sheet_name, proposal.task_id)
    current = normalize_due_date(target.formatted_value or target.unformatted_value)
    if target.task_id != proposal.task_id:
        raise SheetsWriteError("task_id_mismatch_before_write")
    if current != proposal.current_value:
        raise SheetsWriteError(
            f"current_value_mismatch:{current or 'empty'}!={proposal.current_value}"
        )
    if str(target.formula_value).startswith("="):
        raise SheetsWriteError("target_cell_contains_formula")

    input_option, write_value = _write_payload(target, proposal.proposed_value)
    client.update_cell(spreadsheet_id, target.range_a1, write_value, input_option)

    verified = locate_due_date_cell(client, spreadsheet_id, sheet_name, proposal.task_id)
    verified_value = normalize_due_date(verified.formatted_value or verified.unformatted_value)
    if verified_value != proposal.proposed_value:
        raise SheetsWriteError(f"write_verification_failed:{verified_value or 'empty'}")
    if _is_date_serial(target.unformatted_value) and not _is_date_serial(verified.unformatted_value):
        raise SheetsWriteError("date_type_not_preserved")

    result.update(
        {
            "mode": "write",
            "written": True,
            "google_sheets_write": True,
            "verified_value": verified_value,
            "already_applied": False,
        }
    )
    _append_journal(journal_path or DEFAULT_JOURNAL_PATH, {**result, "status": "written"})
    return result


def locate_due_date_cell(
    client: SheetsGridClient,
    spreadsheet_id: str,
    sheet_name: str,
    task_id: str,
) -> CellTarget:
    range_a1 = f"'{sheet_name}'"
    formatted = client.get_values(spreadsheet_id, range_a1, "FORMATTED_VALUE")
    unformatted = client.get_values(spreadsheet_id, range_a1, "UNFORMATTED_VALUE")
    formulas = client.get_values(spreadsheet_id, range_a1, "FORMULA")
    header_idx, id_col, due_col = _find_header(formatted)
    matches: list[int] = []
    for row_idx, row in enumerate(formatted[header_idx + 1 :], start=header_idx + 1):
        cell_id = _cell(row, id_col).strip()
        if cell_id == task_id:
            matches.append(row_idx)
    if len(matches) != 1:
        raise SheetsWriteError("task_id_not_unique" if matches else "task_id_not_found")
    row_idx = matches[0]
    row_number = row_idx + 1
    column_number = due_col + 1
    return CellTarget(
        task_id=task_id,
        row_number=row_number,
        column_number=column_number,
        range_a1=f"'{sheet_name}'!{_column_letter(column_number)}{row_number}",
        formatted_value=_cell(_row(formatted, row_idx), due_col),
        unformatted_value=_raw_cell(_row(unformatted, row_idx), due_col),
        formula_value=str(_raw_cell(_row(formulas, row_idx), due_col) or ""),
    )


def normalize_due_date(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return _serial_to_date(float(value))
    text = str(value).strip()
    if not text:
        return ""
    for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%d.%m.%Y")
        except ValueError:
            continue
    if text.replace(".", "", 1).isdigit():
        try:
            return _serial_to_date(float(text))
        except ValueError:
            return text
    return text


def _write_payload(target: CellTarget, proposed_value: str) -> tuple[str, Any]:
    if _is_date_serial(target.unformatted_value):
        return "USER_ENTERED", proposed_value
    return "RAW", proposed_value


def _is_date_serial(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _serial_to_date(serial: float) -> str:
    moment = _SHEETS_EPOCH + timedelta(days=serial)
    return moment.strftime("%d.%m.%Y")


def _assert_test_spreadsheet(spreadsheet_id: str) -> None:
    if spreadsheet_id == WORKING_SPREADSHEET_ID:
        raise SheetsWriteError("working_registry_write_forbidden")
    if spreadsheet_id != TEST_SPREADSHEET_ID:
        raise SheetsWriteError("spreadsheet_not_allowed")


def _assert_write_allowed(spreadsheet_id: str) -> None:
    _assert_test_spreadsheet(spreadsheet_id)
    if spreadsheet_id not in ALLOWED_WRITE_SPREADSHEET_IDS:
        raise SheetsWriteError("spreadsheet_not_allowed")


def _find_header(rows: list[list[Any]]) -> tuple[int, int, int]:
    for idx, row in enumerate(rows):
        headers = [_normalize_header(str(cell)) for cell in row]
        if "ID поручения" in headers and "Срок" in headers:
            return idx, headers.index("ID поручения"), headers.index("Срок")
    raise SheetsWriteError("header_not_found")


def _normalize_header(cell: str) -> str:
    text = (cell or "").strip()
    if "ID поручения" in text:
        return "ID поручения"
    return text


def _column_letter(number: int) -> str:
    result = ""
    current = number
    while current:
        current, rem = divmod(current - 1, 26)
        result = chr(65 + rem) + result
    return result


def _row(rows: list[list[Any]], idx: int) -> list[Any]:
    return rows[idx] if idx < len(rows) else []


def _cell(row: list[Any], idx: int) -> str:
    if idx >= len(row) or row[idx] is None:
        return ""
    return str(row[idx]).strip()


def _raw_cell(row: list[Any], idx: int) -> Any:
    if idx >= len(row):
        return ""
    return row[idx]


def _journal_has_success(path: Path, spreadsheet_id: str, proposal: DueDateProposal) -> bool:
    if not path.is_file():
        return False
    payload = json.loads(path.read_text(encoding="utf-8"))
    for item in payload.get("events") or []:
        if (
            item.get("status") == "written"
            and item.get("spreadsheet_id") == spreadsheet_id
            and item.get("task_id") == proposal.task_id
            and item.get("field") == proposal.field
            and item.get("new_value") == proposal.proposed_value
        ):
            return True
    return False


def _append_journal(path: Path, event: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {"events": []}
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload.setdefault("events", [])
    safe = {
        key: event[key]
        for key in (
            "status",
            "mode",
            "spreadsheet_id",
            "task_id",
            "field",
            "old_value",
            "new_value",
            "quote",
            "cell",
            "written",
            "verified_value",
            "already_applied",
        )
        if key in event
    }
    payload["events"].append(safe)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
