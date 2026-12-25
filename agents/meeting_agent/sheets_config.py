"""Non-secret defaults for Meeting Agent Increment 02 — Google Sheets read."""

from __future__ import annotations

from pathlib import Path

from agents.meeting_agent.config import DEFAULT_RUNTIME_DIR

SPREADSHEET_ID = "17ZDZRrU6UDvwDsMl6G2NT6MYGcibn4rJEa06aOsxraQ"
TASKS_SHEET_NAME = "01 Задачи"
RELATIONS_SHEET_NAME = "04 Связи"

# Public CSV visualization endpoint. GET-only. Official /export currently returns 401.
GVIZ_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq"
    "?tqx=out:csv&sheet={sheet_name}"
)

DEFAULT_SHEETS_SNAPSHOT_PATH = DEFAULT_RUNTIME_DIR / "sheets" / "assignment_registry.json"
REQUEST_TIMEOUT_SECONDS = 30
