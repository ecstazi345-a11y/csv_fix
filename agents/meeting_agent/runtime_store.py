"""Per-meeting and per-run artifact storage.

Historical files stay in place. A failed run never replaces the last successful report.
Missing historical fields are not invented.
"""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.meeting_agent.config import runtime_root

_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_id(value: str) -> str:
    cleaned = _SAFE_RE.sub("_", (value or "").strip()).strip("._")
    return cleaned or "unknown"


def meetings_root(runtime_dir: Path | None = None) -> Path:
    return Path(runtime_dir or runtime_root()) / "intelligence" / "meetings"


def meeting_dir(meeting_id: str, runtime_dir: Path | None = None) -> Path:
    return meetings_root(runtime_dir) / safe_id(meeting_id)


def run_dir(meeting_id: str, run_id: str, runtime_dir: Path | None = None) -> Path:
    return meeting_dir(meeting_id, runtime_dir) / "runs" / safe_id(run_id)


def latest_report_path(meeting_id: str, runtime_dir: Path | None = None) -> Path:
    return meeting_dir(meeting_id, runtime_dir) / "latest.json"


def latest_snapshot_path(meeting_id: str, runtime_dir: Path | None = None) -> Path:
    return meeting_dir(meeting_id, runtime_dir) / "registry_snapshot.json"


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def read_json(path: Path) -> Any:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def find_transcript(
    transcripts_dir: Path,
    meeting_id: str,
    meeting_date: str = "",
) -> Path | None:
    if not transcripts_dir.is_dir():
        return None
    if meeting_date:
        dated = sorted(transcripts_dir.glob(f"{safe_id(meeting_id)}_{safe_id(meeting_date)}_*.txt"))
        if dated:
            return dated[-1]
    matches = sorted(transcripts_dir.glob(f"{safe_id(meeting_id)}_*.txt"))
    return matches[-1] if matches else None


def meeting_date_from_transcript(path: Path, meeting_id: str) -> str:
    prefix = f"{safe_id(meeting_id)}_"
    name = path.name
    if name.startswith(prefix):
        rest = name[len(prefix) :]
        date_part = rest.split("_", 1)[0]
        if date_part and date_part != "unknown-date":
            return date_part
    return ""


def save_run_inputs(
    *,
    meeting_id: str,
    run_id: str,
    transcript_path: Path | None,
    registry_snapshot: dict[str, Any] | None,
    runtime_dir: Path | None = None,
) -> Path:
    target = run_dir(meeting_id, run_id, runtime_dir)
    target.mkdir(parents=True, exist_ok=True)
    transcript_ref = {
        "meeting_id": meeting_id,
        "run_id": run_id,
        "source_path": str(transcript_path) if transcript_path else "",
        "copied_path": "",
    }
    if transcript_path is not None and transcript_path.is_file():
        copied = target / "transcript.txt"
        shutil.copyfile(transcript_path, copied)
        transcript_ref["copied_path"] = str(copied)
        transcript_ref["source_name"] = transcript_path.name
    write_json(target / "transcript_ref.json", transcript_ref)
    if registry_snapshot is not None:
        write_json(target / "registry_snapshot.json", registry_snapshot)
    return target


def save_failed_run(
    *,
    meeting_id: str,
    run_id: str,
    reason: str,
    runtime_dir: Path | None = None,
    detail: dict[str, Any] | None = None,
) -> Path:
    target = run_dir(meeting_id, run_id, runtime_dir)
    target.mkdir(parents=True, exist_ok=True)
    status = {
        "meeting_id": meeting_id,
        "run_id": run_id,
        "status": "failed",
        "reason": reason,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "google_sheets_write": False,
        "detail": detail or {},
    }
    write_json(target / "status.json", status)
    return target


def save_part_result(
    *,
    meeting_id: str,
    run_id: str,
    part_id: str,
    payload: dict[str, Any],
    runtime_dir: Path | None = None,
) -> Path:
    """Store one part of a long meeting under its run. Does not publish latest.json."""
    target = run_dir(meeting_id, run_id, runtime_dir) / "parts" / f"{safe_id(part_id)}.json"
    write_json(target, payload)
    return target


def save_successful_run(
    *,
    meeting_id: str,
    run_id: str,
    report: dict[str, Any],
    validation: dict[str, Any],
    registry_snapshot: dict[str, Any] | None,
    runtime_dir: Path | None = None,
    source_run_id: str = "",
) -> Path:
    target = run_dir(meeting_id, run_id, runtime_dir)
    target.mkdir(parents=True, exist_ok=True)
    payload = dict(report)
    payload["meeting_id"] = meeting_id
    payload["run_id"] = run_id
    payload["google_sheets_write"] = False
    if source_run_id:
        payload["source_run_id"] = source_run_id
    write_json(target / "report.json", payload)
    write_json(target / "validation.json", validation)
    write_json(
        target / "status.json",
        {
            "meeting_id": meeting_id,
            "run_id": run_id,
            "status": "success",
            "reason": "",
            "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
            "google_sheets_write": False,
            **({"source_run_id": source_run_id} if source_run_id else {}),
        },
    )
    write_json(latest_report_path(meeting_id, runtime_dir), payload)
    if registry_snapshot is not None:
        write_json(target / "registry_snapshot.json", registry_snapshot)
        write_json(latest_snapshot_path(meeting_id, runtime_dir), registry_snapshot)
    return latest_report_path(meeting_id, runtime_dir)


def list_latest_reports(runtime_dir: Path | None = None) -> list[tuple[Path, dict[str, Any]]]:
    root = meetings_root(runtime_dir)
    if not root.is_dir():
        return []
    found: list[tuple[Path, dict[str, Any]]] = []
    for path in sorted(root.glob("*/latest.json")):
        payload = read_json(path)
        if isinstance(payload, dict) and payload.get("meeting_id"):
            found.append((path, payload))
    return found


def list_run_statuses(meeting_id: str, runtime_dir: Path | None = None) -> list[dict[str, Any]]:
    root = meeting_dir(meeting_id, runtime_dir) / "runs"
    if not root.is_dir():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(root.glob("*/status.json")):
        payload = read_json(path)
        if isinstance(payload, dict):
            rows.append(payload)
    return rows
