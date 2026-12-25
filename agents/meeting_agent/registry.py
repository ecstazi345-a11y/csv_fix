"""Local idempotency registry. Stores hashes and ids, never transcript text."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ProcessedRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._data = self._load()

    def already_processed(
        self,
        *,
        message_id: str,
        meeting_id: str,
        sha256: str,
    ) -> bool:
        for item in self._data["items"]:
            if item.get("sha256") == sha256 and item.get("meeting_id") == meeting_id:
                return True
            if (
                item.get("message_id") == message_id
                and item.get("meeting_id") == meeting_id
                and item.get("sha256") == sha256
            ):
                return True
        return False

    def record(
        self,
        *,
        message_id: str,
        meeting_id: str,
        uid: str,
        sha256: str,
        saved_path: str,
        source_filename: str,
    ) -> None:
        if self.already_processed(
            message_id=message_id,
            meeting_id=meeting_id,
            sha256=sha256,
        ):
            return
        self._data["items"].append(
            {
                "message_id": message_id,
                "meeting_id": meeting_id,
                "uid": uid,
                "sha256": sha256,
                "saved_path": saved_path,
                "source_filename": source_filename,
                "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._save()

    def _load(self) -> dict[str, Any]:
        if not self.path.is_file():
            return {"schema_version": 1, "items": []}
        with self.path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            return {"schema_version": 1, "items": []}
        return data

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.path.with_suffix(".tmp")
        with tmp_path.open("w", encoding="utf-8") as fh:
            json.dump(self._data, fh, ensure_ascii=False, indent=2)
        tmp_path.replace(self.path)
