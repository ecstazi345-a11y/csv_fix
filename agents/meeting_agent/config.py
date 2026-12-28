"""Non-secret defaults for Meeting Agent Increment 01."""

from __future__ import annotations

import os
from pathlib import Path

from agents.meeting_agent.contracts import MailboxConfig

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RUNTIME_DIR = REPO_ROOT / ".runtime" / "meeting_agent"
DEFAULT_TRANSCRIPTS_DIR = DEFAULT_RUNTIME_DIR / "transcripts"
DEFAULT_REGISTRY_PATH = DEFAULT_RUNTIME_DIR / "processed_registry.json"


def runtime_root() -> Path:
    override = os.getenv("MEETING_AGENT_RUNTIME_DIR", "").strip()
    return Path(override) if override else DEFAULT_RUNTIME_DIR

DEFAULT_MAILBOX = MailboxConfig()

# Live-check target from Increment 01 acceptance.
LIVE_CHECK_MEETING_ID = "4701733774"
LIVE_CHECK_MEETING_DATE = "2026-12-24"
