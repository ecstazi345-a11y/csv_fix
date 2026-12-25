"""Read-only Google Sheets access for the SINTARK assignment registry.

Uses HTTP GET only. Does not write, update, or delete spreadsheet data.
There is no existing Google Sheets adapter in DYNAMIS; this module is the
minimal reader for Increment 02.
"""

from __future__ import annotations

import csv
import io
from typing import Callable, Protocol
from urllib.parse import quote

import requests

from agents.meeting_agent.sheets_config import (
    GVIZ_CSV_URL,
    RELATIONS_SHEET_NAME,
    REQUEST_TIMEOUT_SECONDS,
    SPREADSHEET_ID,
    TASKS_SHEET_NAME,
)
from agents.meeting_agent.sheets_contracts import (
    AssignmentRegistrySnapshot,
    AssignmentRelation,
    AssignmentTask,
)

CsvFetcher = Callable[[str, str], str]


class HttpGetSession(Protocol):
    def get(self, url: str, timeout: float | tuple[float, float]) -> requests.Response:
        """Read-only HTTP GET."""


class SheetsReadError(RuntimeError):
    """Fail-closed error while reading the assignment registry."""


class ReadOnlySheetsTransport:
    """GET-only transport. Write verbs are not implemented."""

    def __init__(self, session: HttpGetSession | None = None) -> None:
        self._session = session or requests.Session()

    def fetch_csv(self, spreadsheet_id: str, sheet_name: str) -> str:
        url = GVIZ_CSV_URL.format(
            spreadsheet_id=spreadsheet_id,
            sheet_name=quote(sheet_name),
        )
        response = self._session.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code in {401, 403}:
            raise SheetsReadError(
                "google_sheets_auth_required: таблица недоступна для чтения без авторизации"
            )
        if response.status_code != 200:
            raise SheetsReadError(f"google_sheets_http_{response.status_code}")
        content_type = (response.headers.get("content-type") or "").lower()
        text = response.content.decode("utf-8-sig")
        if "text/html" in content_type or text.lstrip().lower().startswith("<!doctype html"):
            raise SheetsReadError(
                "google_sheets_auth_required: получен HTML вместо CSV, нужна авторизация Google"
            )
        return text


def read_assignment_registry(
    *,
    spreadsheet_id: str = SPREADSHEET_ID,
    tasks_sheet: str = TASKS_SHEET_NAME,
    relations_sheet: str = RELATIONS_SHEET_NAME,
    fetch_csv: CsvFetcher | None = None,
) -> AssignmentRegistrySnapshot:
    fetcher = fetch_csv or ReadOnlySheetsTransport().fetch_csv
    tasks = parse_tasks_csv(fetcher(spreadsheet_id, tasks_sheet))
    relations = parse_relations_csv(fetcher(spreadsheet_id, relations_sheet))
    tasks = attach_relations(tasks, relations)
    if not tasks:
        raise SheetsReadError("assignment_registry_empty")
    return AssignmentRegistrySnapshot(
        spreadsheet_id=spreadsheet_id,
        tasks_sheet=tasks_sheet,
        relations_sheet=relations_sheet,
        read_mode="google_sheets_csv_get",
        tasks=tasks,
        relations=relations,
    )


def parse_tasks_csv(csv_text: str) -> list[AssignmentTask]:
    rows = _read_csv(csv_text)
    header_idx, headers = _find_header(rows, required=("Ответственный", "Статус", "Обязательство"))
    index = _header_index(headers)
    id_key = _resolve_task_id_header(headers)
    tasks: list[AssignmentTask] = []
    for row in rows[header_idx + 1 :]:
        values = _row_map(row, index)
        task_id = values.get(id_key, "").strip()
        if not task_id or task_id == "ID поручения":
            continue
        tasks.append(
            AssignmentTask(
                task_id=task_id,
                project=values.get("Проект", ""),
                block=values.get("Блок", ""),
                owner=values.get("Ответственный", ""),
                assignment=values.get("Обязательство", ""),
                due_date=values.get("Срок", ""),
                status=values.get("Статус", ""),
                expected_result=values.get("Ожидаемый результат", ""),
                control_auto=values.get("Контроль (авто)", ""),
                technical_spec=values.get("Техническое задание", ""),
                operation_code=values.get("Код операции", ""),
                meeting_date=values.get("Дата совещания", ""),
                accepted_by=values.get("Кто принял", ""),
                acceptance_date=values.get("Дата приёмки", ""),
                fact_confirmation=values.get("Факт / подтверждение", ""),
                fact_hours=values.get("Факт чел.-ч", ""),
                accepted_hours=values.get("Принято чел.-ч", ""),
                constraint_reason=values.get("Причина / ограничение", ""),
                evidence_link=values.get("Доказательство / ссылка", ""),
            )
        )
    return tasks


def parse_relations_csv(csv_text: str) -> list[AssignmentRelation]:
    rows = _read_csv(csv_text)
    header_idx, headers = _find_header(rows, required=("ID связи", "Источник ID", "Зависимый ID"))
    index = _header_index(headers)
    relations: list[AssignmentRelation] = []
    for row in rows[header_idx + 1 :]:
        values = _row_map(row, index)
        relation_id = values.get("ID связи", "").strip()
        if not relation_id:
            continue
        relations.append(
            AssignmentRelation(
                relation_id=relation_id,
                project=values.get("Проект", ""),
                source_id=values.get("Источник ID", ""),
                dependent_id=values.get("Зависимый ID", ""),
                relation_type=values.get("Тип связи", ""),
                condition=values.get("Условие / влияние", ""),
                status=values.get("Статус связи", ""),
            )
        )
    return relations


def attach_relations(
    tasks: list[AssignmentTask],
    relations: list[AssignmentRelation],
) -> list[AssignmentTask]:
    depends: dict[str, list[str]] = {task.task_id: [] for task in tasks}
    feeds: dict[str, list[str]] = {task.task_id: [] for task in tasks}
    for rel in relations:
        if rel.dependent_id in depends and rel.source_id:
            depends[rel.dependent_id].append(rel.source_id)
        if rel.source_id in feeds and rel.dependent_id:
            feeds[rel.source_id].append(rel.dependent_id)
    attached: list[AssignmentTask] = []
    for task in tasks:
        attached.append(
            AssignmentTask(
                **{
                    **task.__dict__,
                    "depends_on": tuple(depends.get(task.task_id, [])),
                    "feeds": tuple(feeds.get(task.task_id, [])),
                }
            )
        )
    return attached


def _read_csv(csv_text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(csv_text)))


def _find_header(
    rows: list[list[str]],
    *,
    required: tuple[str, ...],
) -> tuple[int, list[str]]:
    for idx, row in enumerate(rows):
        normalized = [_normalize_header(cell) for cell in row]
        if all(name in normalized for name in required):
            return idx, normalized
    raise SheetsReadError(f"header_not_found:{','.join(required)}")


def _normalize_header(cell: str) -> str:
    text = (cell or "").strip()
    if "ID поручения" in text:
        return "ID поручения"
    return text


def _resolve_task_id_header(headers: list[str]) -> str:
    if "ID поручения" in headers:
        return "ID поручения"
    raise SheetsReadError("task_id_column_not_found")


def _header_index(headers: list[str]) -> dict[str, int]:
    return {name: idx for idx, name in enumerate(headers) if name}


def _row_map(row: list[str], index: dict[str, int]) -> dict[str, str]:
    values: dict[str, str] = {}
    for name, idx in index.items():
        values[name] = row[idx].strip() if idx < len(row) else ""
    return values
