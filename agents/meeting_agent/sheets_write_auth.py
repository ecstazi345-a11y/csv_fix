"""Service-account auth for Meeting Agent Increment 04.

The key file is used only through google-auth at runtime.
Key contents, tokens, and credential fields are never printed.
"""

from __future__ import annotations

from pathlib import Path

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

from agents.meeting_agent.sheets_write_config import DEFAULT_KEY_PATH, SHEETS_SCOPE


class SheetsAuthError(RuntimeError):
    """Fail-closed auth error without secret material."""


def authorized_session(key_path: Path | None = None) -> requests.Session:
    path = Path(key_path) if key_path is not None else DEFAULT_KEY_PATH
    if not path.is_file():
        raise SheetsAuthError("google_sheets_key_missing")
    try:
        credentials = service_account.Credentials.from_service_account_file(
            str(path),
            scopes=[SHEETS_SCOPE],
        )
        credentials.refresh(Request())
    except SheetsAuthError:
        raise
    except Exception as exc:
        raise SheetsAuthError(f"google_sheets_auth_failed:{type(exc).__name__}") from None
    token = str(getattr(credentials, "token", "") or "").strip()
    if not token:
        raise SheetsAuthError("google_sheets_auth_failed:empty_token")
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {token}"
    session.headers["Accept"] = "application/json"
    return session
