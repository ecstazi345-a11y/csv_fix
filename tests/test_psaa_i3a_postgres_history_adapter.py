"""I3-A PostgreSQL adapter contract tests.

The scripted connection is not PostgreSQL and is not a Supabase proof.
Disposable local PostgreSQL was not reachable, so no server proof is claimed.
"""

from __future__ import annotations

import unittest
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path

from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_BLOCKER,
    CODE_HISTORY_CONFLICT,
    CODE_HISTORY_PROJECT_DENIED,
    CODE_HISTORY_WRITE_FAILED,
    STATUS_CREATED,
    STATUS_IDEMPOTENT_REPLAY,
    ShiftAuditHistoryError,
)
from agents.production_shift_auditor.managed_launcher import (
    PsaaManagedRuntimeLauncher,
    fixed_audit_input_resolver,
)
from agents.production_shift_auditor.managed_run_contracts import (
    PERSISTENCE_CONFIRMED,
    PERSISTENCE_FAILED,
    PsaaManagedCompletionStatus,
    build_psaa_managed_start_input,
)
from agents.production_shift_auditor.professional_history_contracts import (
    LINEAGE_UNSTATED,
    build_professional_audit_record,
)
from agents.production_shift_auditor.professional_history_postgres import (
    LOCAL_POSTGRESQL_PROOF,
    PostgresProfessionalAuditHistoryStore,
    proof_status,
)
from agents.production_shift_auditor.professional_history_store import (
    open_sqlite_professional_history_store,
)
from agents.production_shift_auditor.v02_labor_recommendation import (
    run_joint_professional_execution,
)
from agents.run_control.registry import InMemoryRunControlRegistry
from agents.run_control.service import RunControlService
from agents.observability.durable_recorder import StoreObservabilityRecorder
from agents.observability.sqlite_store import SqliteObservabilityStore
from security.agent_execution_context import (
    PSAA_ALLOWED_TOOLS,
    issue_read_only_agent_context,
)
from security.trusted_audit_history_executor import execute_persist_professional_audit_history
from security.trusted_read_executor import ToolPermissionError


ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "sql" / "psaa_professional_audit_history_v02.sql"


class OperationalError(Exception):
    """Name matches a transport failure. This object is not a database driver."""


class _Result:
    def __init__(self, one, many) -> None:
        self._one = one
        self._many = many

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._many)


class ScriptedConnection:
    """Records adapter statements. Not a PostgreSQL server."""

    def __init__(self) -> None:
        self.rows: dict[str, dict] = {}
        self.inserts = 0
        self.statements: list[str] = []
        self.fail_on = None
        self.principal = ("psaa_professional_history_login", False, False)
        self.conceal_existing_hash = False

    def transaction(self):
        return nullcontext()

    def execute(self, sql, params=()):
        compact = " ".join(sql.split())
        self.statements.append(compact)
        if self.fail_on == "transport":
            raise OperationalError("transport down")
        if compact.startswith("SELECT r.rolname"):
            return _Result(self.principal, [])
        if compact.startswith("SELECT set_config"):
            return _Result(None, [])
        if compact.startswith("INSERT"):
            if self.fail_on == "write":
                raise RuntimeError("write rejected")
            artifact_id = params[0]
            self.inserts += 1
            if artifact_id in self.rows:
                return _Result(None, [])
            self.rows[artifact_id] = {
                "project_code": params[1],
                "record_content_hash": params[5],
                "payload": params[10],
            }
            return _Result((artifact_id,), [])
        if compact.startswith("SELECT project_code, record_content_hash, payload_json"):
            row = self.rows.get(params[0])
            if row is None:
                return _Result(None, [])
            return _Result((row["project_code"], row["record_content_hash"], row["payload"]), [])
        if compact.startswith("SELECT project_code FROM"):
            row = self.rows.get(params[0])
            if row is None:
                return _Result(None, [])
            return _Result((row["project_code"],), [])
        if compact.startswith("SELECT record_content_hash FROM"):
            row = self.rows.get(params[0])
            if row is None or self.conceal_existing_hash:
                self.conceal_existing_hash = False
                return _Result(None, [])
            return _Result((row["record_content_hash"],), [])
        if compact.startswith("SELECT record_content_hash, payload_json"):
            found = [
                (row["record_content_hash"], row["payload"])
                for row in self.rows.values()
                if row["project_code"] == params[0]
            ]
            return _Result(None, found)
        raise AssertionError(compact[:120])


class PostgresAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.execution = run_joint_professional_execution(build_insulation_pipeline_fixture())
        cls.record = build_professional_audit_record(
            cls.execution,
            persisted_at_utc="2026-12-11T00:00:00+00:00",
            lineage_kind="FIRST_AUDIT",
        )
        cls.revised = build_professional_audit_record(
            cls.execution,
            persisted_at_utc="2026-12-11T00:00:00+00:00",
            lineage_kind="SOURCE_RECORD_REVISION",
            prior_artifact_id=cls.record.artifact_id,
        )

    def _store(self, connection=None) -> tuple[PostgresProfessionalAuditHistoryStore, ScriptedConnection]:
        connection = connection or ScriptedConnection()
        return PostgresProfessionalAuditHistoryStore(connection), connection

    def test_sql_contract_blocks_mutation_and_anonymous_write(self) -> None:
        sql = SQL_PATH.read_text(encoding="utf-8")
        self.assertIn("NOT APPLIED", sql)
        self.assertIn("artifact_id text primary key", sql)
        self.assertIn("payload_json jsonb not null", sql)
        self.assertIn("psaa.professional_audit_history.v0.2", sql)
        self.assertIn("record_content_hash = payload_json->>'record_content_hash'", sql)
        self.assertIn("input_content_hash = payload_json->>'input_content_hash'", sql)
        self.assertIn("before update", sql)
        self.assertIn("before delete", sql)
        self.assertIn("PSAA_HISTORY_IMMUTABLE", sql)
        self.assertIn("enable row level security", sql)
        self.assertIn("force row level security", sql)
        self.assertIn("current_setting('psaa.project_code', true)", sql)
        self.assertIn("psaa_professional_history_project_allowed(project_code)", sql)
        self.assertIn("session_user::text", sql)
        self.assertIn("security definer", sql)
        self.assertIn("coalesce(payload_json ?& array[", sql)
        self.assertIn("not a cryptographic verification", sql)
        self.assertIn("nologin nosuperuser nobypassrls noinherit", sql)
        self.assertIn("psaa_professional_history_login", sql)
        self.assertIn("before truncate", sql)
        self.assertIn("revoke update, delete, truncate", sql)
        self.assertIn("from service_role", sql)
        self.assertNotIn("to service_role", sql)
        self.assertNotIn("to postgres", sql)
        self.assertIn("revoke all on table public.psaa_professional_audit_history from public", sql)
        self.assertIn("revoke update, delete", sql)
        self.assertIn("from anon", sql)
        self.assertIn("from authenticated", sql)
        self.assertNotIn("for update", sql)
        self.assertNotIn("for delete", sql)
        self.assertIn("'UNSTATED'", sql)
        self.assertIn("DROP DATABASE", sql)
        self.assertIn("Do not DELETE or UPDATE", sql)

    def test_adapter_statement_has_no_update_or_delete(self) -> None:
        source = Path(ROOT, "agents/production_shift_auditor/professional_history_postgres.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("ON CONFLICT (artifact_id) DO NOTHING", source)
        self.assertIn("set_config('role', %s, true)", source)
        self.assertNotIn("UPDATE ", source)
        self.assertNotIn("DELETE ", source)
        self.assertNotIn("supabase", source.casefold())
        self.assertNotIn("openai", source.casefold())
        store, _connection = self._store()
        self.assertFalse(store.production_migration_applied)
        self.assertFalse(store.production_persistence_proven)
        self.assertEqual(store.storage_backend, "POSTGRESQL_NOT_PRODUCTION")

    def test_put_replays_conflicts_and_keeps_the_previous_version(self) -> None:
        store, connection = self._store()
        created = store.put_if_absent(self.record)
        self.assertTrue(any("set_config('role'" in statement for statement in connection.statements))
        replay = store.put_if_absent(self.record)
        self.assertEqual(created.status, STATUS_CREATED)
        self.assertEqual(replay.status, STATUS_IDEMPOTENT_REPLAY)
        self.assertEqual(connection.inserts, 1)
        self.assertEqual(created.record.lineage_kind, "FIRST_AUDIT")
        self.assertEqual(replay.record.record_content_hash, self.record.record_content_hash)
        self.assertFalse(created.record.supabase_migration_applied)
        self.assertEqual(created.record.production_persistence, "NOT_IMPLEMENTED")

        conflict = replace(self.record, record_content_hash="f" * 64)
        with self.assertRaises(ShiftAuditHistoryError) as raised:
            store.put_if_absent(conflict)
        self.assertEqual(raised.exception.code, CODE_HISTORY_CONFLICT)
        self.assertEqual(connection.inserts, 1)
        kept = store.get_by_artifact_id(self.record.artifact_id, project_code=self.record.project_code)
        self.assertEqual(kept.record_content_hash, self.record.record_content_hash)

        revised = store.put_if_absent(self.revised)
        self.assertEqual(revised.status, STATUS_CREATED)
        self.assertEqual(len(store.list_for_project(self.record.project_code)), 2)
        self.assertEqual(
            store.get_by_artifact_id(self.record.artifact_id, project_code=self.record.project_code).record_content_hash,
            self.record.record_content_hash,
        )
        self.assertEqual(revised.record.prior_artifact_id, self.record.artifact_id)
        self.assertEqual(revised.record.lineage_kind, "SOURCE_RECORD_REVISION")

    def test_hash_project_corrupt_and_missing_prior_are_distinct(self) -> None:
        store, connection = self._store()
        forged = replace(self.record, artifact_id="b" * 64, record_content_hash="c" * 64)
        with self.assertRaises(ShiftAuditHistoryError) as blocked:
            store.put_if_absent(forged)
        self.assertEqual(blocked.exception.code, CODE_HISTORY_BLOCKER)
        self.assertEqual(connection.inserts, 0)

        store.put_if_absent(self.record)
        self.assertIsNone(store.get_by_artifact_id("missing", project_code=self.record.project_code))
        with self.assertRaises(ShiftAuditHistoryError) as denied:
            store.get_by_artifact_id(self.record.artifact_id, project_code="OTHER_PROJECT")
        self.assertEqual(denied.exception.code, CODE_HISTORY_PROJECT_DENIED)

        connection.rows[self.record.artifact_id]["payload"] = "{"
        with self.assertRaises(ShiftAuditHistoryError) as corrupt:
            store.get_by_artifact_id(self.record.artifact_id, project_code=self.record.project_code)
        self.assertEqual(corrupt.exception.code, "PSAA_HISTORY_CORRUPT")

        missing_prior = build_professional_audit_record(
            self.execution,
            persisted_at_utc="2026-12-11T00:00:00+00:00",
            lineage_kind="REAUDIT",
            prior_artifact_id="not-stored",
        )
        with self.assertRaises(ShiftAuditHistoryError) as lineage:
            store.put_if_absent(missing_prior)
        self.assertEqual(lineage.exception.code, CODE_HISTORY_BLOCKER)
        self.assertEqual(self.record.lineage_kind, "FIRST_AUDIT")
        unstated = build_professional_audit_record(
            self.execution,
            persisted_at_utc="2026-12-11T00:00:00+00:00",
        )
        self.assertEqual(unstated.lineage_kind, LINEAGE_UNSTATED)

    def test_transport_and_write_failures_are_not_success(self) -> None:
        transport, _connection = self._store()
        transport._conn.fail_on = "transport"
        with self.assertRaises(ShiftAuditHistoryError) as down:
            transport.put_if_absent(self.record)
        self.assertEqual(down.exception.code, CODE_HISTORY_WRITE_FAILED)
        self.assertIn("transport", str(down.exception).casefold())

        writing, connection = self._store()
        connection.fail_on = "write"
        with self.assertRaises(ShiftAuditHistoryError) as rejected:
            writing.put_if_absent(self.record)
        self.assertEqual(rejected.exception.code, CODE_HISTORY_WRITE_FAILED)
        self.assertIn("write", str(rejected.exception).casefold())
        self.assertEqual(connection.rows, {})

    def test_constructor_cannot_write_and_sqlite_remains(self) -> None:
        store, connection = self._store()
        constructor = issue_read_only_agent_context(
            agent_code="MONTHLY_PLAN_CONSTRUCTOR",
            project_code=self.record.project_code,
        )
        with self.assertRaises(ToolPermissionError):
            execute_persist_professional_audit_history(constructor, record=self.record, store=store)
        self.assertEqual(connection.inserts, 0)
        self.assertEqual(
            PSAA_ALLOWED_TOOLS,
            (
                "load_shift_daily_progress",
                "persist_shift_audit_history",
                "load_shift_audit_history",
            ),
        )
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            sqlite_store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            saved = sqlite_store.put_if_absent(self.record)
            self.assertEqual(saved.status, STATUS_CREATED)
            sqlite_store.close()

    def test_launcher_uses_the_adapter_without_a_production_claim(self) -> None:
        fixture = build_insulation_pipeline_fixture()
        store, _connection = self._store()
        with tempfile_obs() as obs_path:
            obs = SqliteObservabilityStore(obs_path)
            try:
                self._assert_launcher(fixture, store, obs, obs_path)
            finally:
                obs.close()

    def _assert_launcher(self, fixture, store, obs, obs_path) -> None:
        launcher = PsaaManagedRuntimeLauncher(
            audit_input_resolver=fixed_audit_input_resolver(fixture),
            observability_db_path=obs_path,
            professional_history_store=store,
            sync_execution=True,
        )
        service = RunControlService(
            registry=InMemoryRunControlRegistry(),
            recorder=StoreObservabilityRecorder(obs),
            durable_store=obs,
        )
        started = service.start(
            build_psaa_managed_start_input(
                project_code=fixture.project_code,
                work_date=fixture.work_date,
                crew_id=fixture.crew_id,
                shift_type=fixture.shift_type,
                requested_mission_id="mission-i3a",
                idempotency_key="idem-i3a",
            ),
            launcher=launcher,
        )
        managed = launcher.get_result(started.agent_run.run_id, project_code=fixture.project_code)
        self.assertEqual(managed.completion_status, PsaaManagedCompletionStatus.COMPLETED)
        self.assertEqual(managed.persistence_status, PERSISTENCE_CONFIRMED)
        self.assertTrue(managed.professional_artifact_id)
        self.assertEqual(managed.production_persistence, "NOT_IMPLEMENTED")
        self.assertFalse(store.production_persistence_proven)
        self.assertEqual(LOCAL_POSTGRESQL_PROOF, "NOT_PERFORMED")

        failing, _failed_connection = self._store()
        failing._conn.fail_on = "transport"
        failed_launcher = PsaaManagedRuntimeLauncher(
            audit_input_resolver=fixed_audit_input_resolver(fixture),
            observability_db_path=obs_path,
            professional_history_store=failing,
            sync_execution=True,
        )
        failed_start = service.start(
            build_psaa_managed_start_input(
                project_code=fixture.project_code,
                work_date=fixture.work_date,
                crew_id=fixture.crew_id,
                shift_type=fixture.shift_type,
                requested_mission_id="mission-i3a-down",
                idempotency_key="idem-i3a-down",
            ),
            launcher=failed_launcher,
        )
        failed = failed_launcher.get_result(failed_start.agent_run.run_id, project_code=fixture.project_code)
        self.assertEqual(failed.completion_status, PsaaManagedCompletionStatus.FAILED)
        self.assertEqual(failed.persistence_status, PERSISTENCE_FAILED)
        self.assertTrue(failed.professional_evaluation_completed)
        self.assertIsNone(failed.professional_artifact_id)
        self.assertFalse(failed.local_durable_history)

    def test_superuser_connection_is_refused_before_insert(self) -> None:
        connection = ScriptedConnection()
        connection.principal = ("postgres", True, True)
        store, _connection = self._store(connection)
        with self.assertRaises(ShiftAuditHistoryError) as raised:
            store.put_if_absent(self.record)
        self.assertEqual(raised.exception.code, CODE_HISTORY_BLOCKER)
        self.assertEqual(connection.inserts, 0)
        self.assertFalse(any(statement.startswith("INSERT") for statement in connection.statements))

    def test_insert_race_reads_the_existing_row(self) -> None:
        store, connection = self._store()
        store.put_if_absent(self.record)
        connection.conceal_existing_hash = True
        replay = store.put_if_absent(self.record)
        self.assertEqual(replay.status, STATUS_IDEMPOTENT_REPLAY)
        self.assertEqual(connection.inserts, 2)
        self.assertEqual(connection.rows[self.record.artifact_id]["record_content_hash"], self.record.record_content_hash)

        connection.rows[self.record.artifact_id]["record_content_hash"] = "deadbeef"
        connection.conceal_existing_hash = True
        with self.assertRaises(ShiftAuditHistoryError) as raised:
            store.put_if_absent(self.record)
        self.assertEqual(raised.exception.code, CODE_HISTORY_CONFLICT)
        self.assertEqual(connection.rows[self.record.artifact_id]["record_content_hash"], "deadbeef")

    def test_five_proof_states_stay_distinct(self) -> None:
        status = proof_status()
        self.assertEqual(
            status,
            {
                "postgresql_adapter_implemented": True,
                "sql_contract_ready": True,
                "local_postgresql_proof": "NOT_PERFORMED",
                "production_migration_applied": False,
                "production_persistence_proven": False,
            },
        )


class tempfile_obs:
    def __enter__(self) -> Path:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        return Path(self._tmp.name) / "obs.sqlite"

    def __exit__(self, exc_type, exc, tb) -> None:
        self._tmp.cleanup()
