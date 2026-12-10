"""Local durable store for PSAA professional audit history v0.2.

Same put-if-absent discipline as the S01 history store.
Not a Supabase adapter and not a write into web/db.sqlite3.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Optional, Protocol, runtime_checkable

from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_BLOCKER,
    CODE_HISTORY_CONFLICT,
    CODE_HISTORY_PROJECT_DENIED,
    CODE_HISTORY_READBACK_MISMATCH,
    CODE_HISTORY_WRITE_FAILED,
    STATUS_CREATED,
    STATUS_IDEMPOTENT_REPLAY,
    ShiftAuditHistoryError,
    canonical_json,
    content_hash,
)
from agents.production_shift_auditor.professional_history_contracts import (
    CODE_HISTORY_CORRUPT,
    ProfessionalAuditRecord,
    assert_record_integrity,
    identity_body,
    record_from_dict,
)


_TABLE = "psaa_professional_audit_history"

_BOOTSTRAP_SQL = f"""
CREATE TABLE IF NOT EXISTS {_TABLE} (
    artifact_id TEXT PRIMARY KEY,
    project_code TEXT NOT NULL,
    work_date TEXT NOT NULL,
    shift_type TEXT,
    crew_id TEXT NOT NULL,
    record_content_hash TEXT NOT NULL,
    audited_at_utc TEXT NOT NULL,
    persisted_at_utc TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_psaa_professional_history_grain
ON {_TABLE} (project_code, work_date, crew_id, shift_type);

CREATE INDEX IF NOT EXISTS ix_psaa_professional_history_project
ON {_TABLE} (project_code, audited_at_utc);
"""


class ProfessionalPersistResult:
    def __init__(self, status: str, record: ProfessionalAuditRecord) -> None:
        self.status = status
        self.record = record


@runtime_checkable
class ProfessionalAuditHistoryStore(Protocol):
    def put_if_absent(self, record: ProfessionalAuditRecord) -> ProfessionalPersistResult:
        ...

    def get_by_artifact_id(
        self, artifact_id: str, *, project_code: str
    ) -> Optional[ProfessionalAuditRecord]:
        ...

    def list_for_project(self, project_code: str) -> tuple[ProfessionalAuditRecord, ...]:
        ...


def _checked(payload: str, column_hash: str) -> ProfessionalAuditRecord:
    try:
        record = record_from_dict(json.loads(payload))
    except (TypeError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise ShiftAuditHistoryError(CODE_HISTORY_CORRUPT, "professional artifact payload is corrupt") from exc
    expected = content_hash({**identity_body(record), "artifact_id": record.artifact_id})
    if record.record_content_hash != column_hash or record.record_content_hash != expected:
        raise ShiftAuditHistoryError(CODE_HISTORY_CORRUPT, "professional artifact hash does not match its body")
    return record


class SqliteProfessionalAuditHistoryStore:
    def __init__(self, *, db_path: Path, connection: sqlite3.Connection) -> None:
        self.db_path = Path(db_path)
        self._conn = connection
        self._lock = threading.RLock()
        self._closed = False

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._conn.close()
                self._closed = True

    def put_if_absent(self, record: ProfessionalAuditRecord) -> ProfessionalPersistResult:
        self._require_open()
        payload = canonical_json(record.to_dict())
        with self._lock:
            try:
                if record.prior_artifact_id and not self._exists(record.prior_artifact_id, record.project_code):
                    raise ShiftAuditHistoryError(
                        CODE_HISTORY_BLOCKER,
                        "prior artifact link is not present in this project",
                    )
                row = self._conn.execute(
                    f"SELECT record_content_hash, payload_json FROM {_TABLE} WHERE artifact_id = ?",
                    (record.artifact_id,),
                ).fetchone()
                if row is not None and row[0] != record.record_content_hash:
                    raise ShiftAuditHistoryError(
                        CODE_HISTORY_CONFLICT,
                        "artifact_id already persisted with a different content hash",
                    )
                if row is None:
                    assert_record_integrity(record)
                    self._conn.execute(
                        f"""
                        INSERT INTO {_TABLE} (
                            artifact_id, project_code, work_date, shift_type, crew_id,
                            record_content_hash, audited_at_utc, persisted_at_utc, payload_json
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            record.artifact_id,
                            record.project_code,
                            record.work_date,
                            record.shift_type,
                            record.crew_id,
                            record.record_content_hash,
                            record.audited_at_utc,
                            record.persisted_at_utc,
                            payload,
                        ),
                    )
                    self._conn.commit()
                    readback = self.get_by_artifact_id(record.artifact_id, project_code=record.project_code)
                    if readback is None or readback.record_content_hash != record.record_content_hash:
                        raise ShiftAuditHistoryError(CODE_HISTORY_READBACK_MISMATCH, "missing after insert")
                    return ProfessionalPersistResult(STATUS_CREATED, readback)
                return ProfessionalPersistResult(STATUS_IDEMPOTENT_REPLAY, _checked(row[1], row[0]))
            except ShiftAuditHistoryError:
                raise
            except Exception as exc:  # noqa: BLE001
                raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, "sqlite write failed") from exc

    def get_by_artifact_id(
        self, artifact_id: str, *, project_code: str
    ) -> Optional[ProfessionalAuditRecord]:
        self._require_open()
        with self._lock:
            row = self._conn.execute(
                f"SELECT project_code, record_content_hash, payload_json FROM {_TABLE} WHERE artifact_id = ?",
                (artifact_id,),
            ).fetchone()
            if row is None:
                return None
            if str(row[0]) != project_code:
                raise ShiftAuditHistoryError(
                    CODE_HISTORY_PROJECT_DENIED,
                    "artifact belongs to a different project_code",
                )
            return _checked(row[2], row[1])

    def list_for_project(self, project_code: str) -> tuple[ProfessionalAuditRecord, ...]:
        self._require_open()
        with self._lock:
            rows = self._conn.execute(
                f"""
                SELECT record_content_hash, payload_json FROM {_TABLE}
                WHERE project_code = ?
                ORDER BY audited_at_utc ASC, artifact_id ASC
                """,
                (project_code,),
            ).fetchall()
            return tuple(_checked(payload, digest) for digest, payload in rows)

    def _exists(self, artifact_id: str, project_code: str) -> bool:
        row = self._conn.execute(
            f"SELECT project_code FROM {_TABLE} WHERE artifact_id = ?",
            (artifact_id,),
        ).fetchone()
        return row is not None and str(row[0]) == project_code

    def _require_open(self) -> None:
        if self._closed:
            raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "professional history store is closed")


def open_sqlite_professional_history_store(db_path: Path) -> SqliteProfessionalAuditHistoryStore:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(_BOOTSTRAP_SQL)
    connection.commit()
    return SqliteProfessionalAuditHistoryStore(db_path=path, connection=connection)


def open_existing_sqlite_professional_history_store(
    db_path: Path,
) -> Optional[SqliteProfessionalAuditHistoryStore]:
    path = Path(db_path)
    if not path.is_file():
        return None
    connection = sqlite3.connect(path)
    return SqliteProfessionalAuditHistoryStore(db_path=path, connection=connection)
