"""Non-secret defaults for Meeting Agent Increment 04 — controlled Sheets write."""

from __future__ import annotations

import os
from pathlib import Path

from agents.meeting_agent.config import DEFAULT_RUNTIME_DIR

WORKING_SPREADSHEET_ID = "17ZDZRrU6UDvwDsMl6G2NT6MYGcibn4rJEa06aOsxraQ"
TEST_SPREADSHEET_ID = "1DAY0fJD8onR5FWhoRk_HJcixmDddRkbtR3_9sGEJqew"
TASKS_SHEET_NAME = "01 Задачи"
ALLOWED_WRITE_SPREADSHEET_IDS = frozenset({TEST_SPREADSHEET_ID})
TARGET_TASK_ID = "SAB-001.01"
TARGET_FIELD = "due_date"
EXPECTED_CURRENT_VALUE = "30.01.2027"
PROPOSED_VALUE = "31.01.2027"
SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets"
SHEETS_API_ROOT = "https://sheets.googleapis.com/v4/spreadsheets"
REQUEST_TIMEOUT_SECONDS = 30

DEFAULT_PROPOSAL_PATH = DEFAULT_RUNTIME_DIR / "intelligence" / "test_due_date_proposals.json"
DEFAULT_JOURNAL_PATH = DEFAULT_RUNTIME_DIR / "sheets_write" / "journal.json"
DEFAULT_KEY_PATH = (
    Path(os.environ.get("LOCALAPPDATA") or "")
    / "DYNAMIS"
    / "secrets"
    / "google-sheets-meeting-agent.json"
)
