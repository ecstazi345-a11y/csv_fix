"""Local transcript artifact store. Writes only under the runtime directory."""

from __future__ import annotations

import re
from pathlib import Path

_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


def save_transcript(
    *,
    transcripts_dir: Path,
    meeting_id: str,
    meeting_date: str | None,
    sha256: str,
    content_bytes: bytes,
) -> Path:
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    date_part = meeting_date or "unknown-date"
    filename = (
        f"{_safe(meeting_id)}_{_safe(date_part)}_{sha256[:12]}.txt"
    )
    path = transcripts_dir / filename
    if path.is_file():
        existing = path.read_bytes()
        if existing == content_bytes:
            return path
    path.write_bytes(content_bytes)
    return path


def _safe(value: str) -> str:
    cleaned = _SAFE_RE.sub("_", value).strip("._")
    return cleaned or "unknown"
