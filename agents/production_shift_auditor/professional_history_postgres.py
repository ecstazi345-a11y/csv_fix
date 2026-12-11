"""PostgreSQL adapter for PSAA professional audit history v0.2.

Transfers the I2-B put-if-absent semantics. Does not open a DSN, does not
apply sql/psaa_professional_audit_history_v02.sql, and does not claim
production persistence. A caller-supplied connection is required.

The connection must be the limited LOGIN principal. Inside the transaction
the adapter sets the NOLOGIN writer role and then selects one project.
Project authority is the database grant, not this session value.
"""

from __future__ import annotations

import re
from typing import Any, Optional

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
)
from agents.production_shift_auditor.professional_history_contracts import (
    ProfessionalAuditRecord,
    assert_record_integrity,
)
from agents.production_shift_auditor.professional_history_store import (
    ProfessionalPersistResult,
    _checked,
)


_SCHEMA_NAME = re.compile(r"[a-z_][a-z0-9_]{0,62}")
_BACKEND = "POSTGRESQL_NOT_PRODUCTION"
_WRITER_ROLE = "psaa_professional_history_writer"
_FORBIDDEN_ROLES = frozenset({"postgres", "service_role"})

LOCAL_POSTGRESQL_PROOF = "NOT_PERFORMED"
PRODUCTION_MIGRATION_APPLIED = False
PRODUCTION_PERSISTENCE_PROVEN = False


def proof_status() -> dict[str, Any]:
    """Five states. They are not interchangeable."""

    return {
        "postgresql_adapter_implemented": True,
        "sql_contract_ready": True,
        "local_postgresql_proof": LOCAL_POSTGRESQL_PROOF,
        "production_migration_applied": PRODUCTION_MIGRATION_APPLIED,
        "production_persistence_proven": PRODUCTION_PERSISTENCE_PROVEN,
    }


class PostgresProfessionalAuditHistoryStore:
    """Same protocol as the SQLite store. Not a general SQL tool."""

    def __init__(self, connection: Any, *, schema: str = "public") -> None:
        if connection is None or not hasattr(connection, "execute"):
            raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "a database connection is required")
        if not isinstance(schema, str) or _SCHEMA_NAME.fullmatch(schema) is None:
            raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "schema name is not a safe identifier")
        self._conn = connection
        self.schema = schema
        self._table = f"{schema}.psaa_professional_audit_history"
        self.production_migration_applied = False
        self.production_persistence_proven = False
        self.storage_backend = _BACKEND

    def put_if_absent(self, record: ProfessionalAuditRecord) -> ProfessionalPersistResult:
        payload = canonical_json(record.to_dict())
        try:
            with self._conn.transaction():
                self._enter_writer_scope(record.project_code)
                if record.prior_artifact_id and not self._exists(record.prior_artifact_id, record.project_code):
                    raise ShiftAuditHistoryError(
                        CODE_HISTORY_BLOCKER,
                        "prior artifact link is not present in this project",
                    )
                existing = self._fetch_hash(record.artifact_id)
                if existing is not None and existing != record.record_content_hash:
                    raise ShiftAuditHistoryError(
                        CODE_HISTORY_CONFLICT,
                        "artifact_id already persisted with a different content hash",
                    )
                if existing is None:
                    assert_record_integrity(record)
                    inserted = self._execute(
                        f"""
                        INSERT INTO {self._table} (
                            artifact_id, project_code, work_date, shift_type, crew_id,
                            record_content_hash, input_content_hash, artifact_content_hash,
                            audited_at_utc, persisted_at_utc, payload_json, schema_version,
                            storage_backend, production_migration_applied
                        ) VALUES (
                            %s, %s, %s, %s, %s,
                            %s, %s, %s,
                            %s, %s, %s::jsonb, %s,
                            'POSTGRESQL_NOT_PRODUCTION', false
                        )
                        ON CONFLICT (artifact_id) DO NOTHING
                        RETURNING artifact_id
                        """,
                        (
                            record.artifact_id,
                            record.project_code,
                            record.work_date,
                            record.shift_type,
                            record.crew_id,
                            record.record_content_hash,
                            record.input_content_hash,
                            record.artifact_content_hash,
                            record.audited_at_utc,
                            record.persisted_at_utc,
                            payload,
                            record.schema_version,
                        ),
                    ).fetchone()
                    stored = self._fetch_row(record.artifact_id)
                    if stored is None or stored[0] != record.project_code:
                        raise ShiftAuditHistoryError(CODE_HISTORY_READBACK_MISMATCH, "missing after insert")
                    if stored[1] != record.record_content_hash:
                        raise ShiftAuditHistoryError(
                            CODE_HISTORY_CONFLICT,
                            "artifact_id already persisted with a different content hash",
                        )
                    checked = _checked(_as_text(stored[2]), stored[1])
                    if inserted is None:
                        return ProfessionalPersistResult(STATUS_IDEMPOTENT_REPLAY, checked)
                    return ProfessionalPersistResult(STATUS_CREATED, checked)
                row = self._fetch_row(record.artifact_id)
                if row is None:
                    raise ShiftAuditHistoryError(CODE_HISTORY_READBACK_MISMATCH, "existing artifact disappeared")
                return ProfessionalPersistResult(STATUS_IDEMPOTENT_REPLAY, _checked(_as_text(row[2]), row[1]))
        except ShiftAuditHistoryError:
            raise
        except Exception as exc:  # noqa: BLE001
            kind = "transport" if type(exc).__name__ in {"OperationalError", "InterfaceError"} else "write"
            raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, f"postgresql {kind} failed") from exc

    def get_by_artifact_id(
        self, artifact_id: str, *, project_code: str
    ) -> Optional[ProfessionalAuditRecord]:
        try:
            with self._conn.transaction():
                self._enter_writer_scope(project_code)
                row = self._fetch_row(artifact_id)
        except ShiftAuditHistoryError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, "postgresql read failed") from exc
        if row is None:
            return None
        if str(row[0]) != project_code:
            raise ShiftAuditHistoryError(
                CODE_HISTORY_PROJECT_DENIED,
                "artifact belongs to a different project_code",
            )
        return _checked(_as_text(row[2]), row[1])

    def list_for_project(self, project_code: str) -> tuple[ProfessionalAuditRecord, ...]:
        try:
            with self._conn.transaction():
                self._enter_writer_scope(project_code)
                result = self._execute(
                    f"""
                    SELECT record_content_hash, payload_json
                    FROM {self._table}
                    WHERE project_code = %s
                    ORDER BY audited_at_utc ASC, artifact_id ASC
                    """,
                    (project_code,),
                )
                rows = result.fetchall()
        except ShiftAuditHistoryError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, "postgresql read failed") from exc
        return tuple(_checked(_as_text(payload), digest) for digest, payload in rows)

    def _enter_writer_scope(self, project_code: str) -> None:
        """Select a granted project. The session value is not the authority."""

        row = self._execute(
            """
            SELECT r.rolname, r.rolsuper, r.rolbypassrls
            FROM pg_roles r
            WHERE r.rolname = session_user
            """,
        ).fetchone()
        if (
            row is None
            or bool(row[1])
            or bool(row[2])
            or str(row[0]) in _FORBIDDEN_ROLES
        ):
            raise ShiftAuditHistoryError(
                CODE_HISTORY_BLOCKER,
                "agent connection must be a limited login, not postgres, service_role, superuser, or BYPASSRLS",
            )
        self._execute("SELECT set_config('role', %s, true)", (_WRITER_ROLE,))
        self._execute("SELECT set_config('psaa.project_code', %s, true)", (project_code,))

    def _exists(self, artifact_id: str, project_code: str) -> bool:
        row = self._execute(
            f"SELECT project_code FROM {self._table} WHERE artifact_id = %s",
            (artifact_id,),
        ).fetchone()
        return row is not None and str(row[0]) == project_code

    def _fetch_hash(self, artifact_id: str) -> Optional[str]:
        row = self._execute(
            f"SELECT record_content_hash FROM {self._table} WHERE artifact_id = %s",
            (artifact_id,),
        ).fetchone()
        if row is None:
            return None
        return str(row[0])

    def _fetch_row(self, artifact_id: str) -> Optional[tuple[Any, ...]]:
        return self._execute(
            f"""
            SELECT project_code, record_content_hash, payload_json
            FROM {self._table}
            WHERE artifact_id = %s
            """,
            (artifact_id,),
        ).fetchone()

    def _execute(self, sql: str, params: tuple[Any, ...] = ()) -> Any:
        return self._conn.execute(sql, params)


def _as_text(payload: Any) -> str:
    if isinstance(payload, str):
        return payload
    return canonical_json(payload)
