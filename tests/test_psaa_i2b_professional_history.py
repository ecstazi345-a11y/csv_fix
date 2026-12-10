"""I2-B durable professional audit memory.

Uses an isolated temporary SQLite file. Does not open web/db.sqlite3
and does not apply the PostgreSQL proposal.
"""

from __future__ import annotations

import sqlite3
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from agents.production_shift_auditor.contracts import LaborUnit
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_BLOCKER,
    CODE_HISTORY_CONFLICT,
    CODE_HISTORY_PROJECT_DENIED,
    HISTORY_SCHEMA_VERSION,
    STATUS_CREATED,
    STATUS_IDEMPOTENT_REPLAY,
    ShiftAuditHistoryError,
)
from agents.production_shift_auditor.history_store import (
    open_existing_sqlite_history_store,
    open_sqlite_history_store,
)
from agents.production_shift_auditor.professional_history_contracts import (
    CODE_HISTORY_CORRUPT,
    LINEAGE_UNSTATED,
    PROFESSIONAL_HISTORY_SCHEMA_VERSION,
    STORAGE_SCOPE,
    build_professional_audit_record,
    reuse_decision,
)
from agents.production_shift_auditor.professional_history_store import (
    open_existing_sqlite_professional_history_store,
    open_sqlite_professional_history_store,
)
from agents.production_shift_auditor.s01_mathematical_integrity import evaluate_s01
from agents.production_shift_auditor.v02_contracts import (
    CAT_IDLE,
    CAT_PENDING,
    CAT_RECOMMENDED,
    CAT_REJECTED,
    CAT_UNAUDITED,
    CRITERION_IDS,
    LaborSemanticsAuthority,
)
from agents.production_shift_auditor.v02_labor_recommendation import (
    POLICY_APPROVED,
    LaborPart,
    recommend_partial_labor,
    run_joint_professional_execution,
)
from security.agent_execution_context import (
    PSAA_ALLOWED_TOOLS,
    TOOL_LOAD_SHIFT_AUDIT_HISTORY,
    TOOL_LOAD_SHIFT_DAILY_PROGRESS,
    TOOL_PERSIST_SHIFT_AUDIT_HISTORY,
    issue_read_only_agent_context,
)
from security.trusted_audit_history_executor import (
    execute_load_professional_audit_history,
    execute_persist_professional_audit_history,
    execute_persist_shift_audit_history,
)
from security.trusted_read_executor import ToolPermissionError


ROOT = Path(__file__).resolve().parents[1]
STAMP = "2026-12-10T00:00:00+00:00"


def _part(operation_id: str, quantity: float, **overrides) -> LaborPart:
    payload = dict(
        operation_id=operation_id,
        quantity=quantity,
        semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        shift_id="shift-1",
        source_record_id=operation_id,
        evaluated=True,
        checks_performed=True,
        evidence_sufficient=True,
        policy_authority=POLICY_APPROVED,
        distribution_proven=True,
    )
    payload.update(overrides)
    return LaborPart(**payload)


def _proven_fund():
    return recommend_partial_labor(
        (
            _part("A", 40),
            _part("B", 20, evidence_sufficient=False),
            _part("C", 10, violation_established=True, violation_applies_to_part=True),
            _part("D", 15, is_idle=True, idle_in_distributable_fund=True, idle_validated=True),
            _part("E", 15, evaluated=False, checks_performed=False),
        ),
        declared_distributable_fund=100,
    )


class ProfessionalHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.base = build_insulation_pipeline_fixture()
        cls.execution = run_joint_professional_execution(cls.base)

    def _record(self, execution=None, **kwargs):
        return build_professional_audit_record(
            self.execution if execution is None else execution,
            persisted_at_utc=STAMP,
            **kwargs,
        )

    def _context(self, project="FIXTURE_INSULATION_DEMO"):
        return issue_read_only_agent_context(
            agent_code="PRODUCTION_SHIFT_AUDITOR",
            project_code=project,
        )

    def test_full_result_is_read_back_by_a_fresh_process(self) -> None:
        record = self._record(lineage_kind="FIRST_AUDIT")
        self.assertEqual(record.schema_version, PROFESSIONAL_HISTORY_SCHEMA_VERSION)
        self.assertEqual(set(record.skill_results), {f"s{index:02d}" for index in range(1, 13)})
        self.assertEqual(
            tuple(item["criterion_id"] for item in record.criterion_results),
            CRITERION_IDS,
        )
        self.assertIsNone(record.execution_event_id)
        self.assertIsNone(record.source_version)
        self.assertFalse(record.evaluation_boundaries["durable_history_persisted"])
        self.assertFalse(record.evaluation_boundaries["managerial_acceptance_issued"])
        self.assertFalse(record.evaluation_boundaries["production_readiness_proven"])
        self.assertEqual(record.recommendation["human_acceptance_decision"], "NOT_IN_SCOPE")
        self.assertIsNone(record.recommendation["approved_labor_hours"])
        self.assertFalse(record.recommendation["payroll_write_performed"])
        self.assertFalse(record.recommendation["allocation"]["balance_applied"])
        self.assertIsNone(record.recommendation["allocation"]["authoritative_total_man_minutes"])
        self.assertNotEqual(
            record.recommendation["allocation"]["semantics_authority"],
            LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        )
        self.assertEqual(record.skill_results["s11"]["approved_norm_status"], "APPROVED_LABOR_NORMS_NOT_CREATED")
        self.assertEqual(
            record.skill_results["s12"]["approved_production_labor_norm_created_status"],
            "APPROVED_PRODUCTION_LABOR_NORM_CREATED_NO",
        )
        for candidate in record.skill_results["s12"]["knowledge_candidates"]:
            self.assertEqual(candidate["approved_labor_norm_status"], "APPROVED_PRODUCTION_LABOR_NORM_NOT_CREATED")
        self.assertEqual(record.storage_scope, STORAGE_SCOPE)
        self.assertFalse(record.supabase_migration_applied)
        self.assertFalse(record.automatic_reuse_authorized)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "professional_history.sqlite"
            self.assertFalse(str(path).endswith("web\\db.sqlite3") or str(path).endswith("web/db.sqlite3"))
            store = open_sqlite_professional_history_store(path)
            ctx = self._context()
            saved = execute_persist_professional_audit_history(ctx, record=record, store=store)
            self.assertEqual(saved.status, STATUS_CREATED)
            loaded = execute_load_professional_audit_history(
                ctx, store=store, artifact_id=record.artifact_id
            )
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].artifact_id, record.artifact_id)
            self.assertEqual(loaded[0].record_content_hash, record.record_content_hash)
            self.assertEqual(loaded[0].input_content_hash, record.input_content_hash)
            store.close()

            completed = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "import sys\n"
                        "from pathlib import Path\n"
                        "sys.path.insert(0, sys.argv[1])\n"
                        "from agents.production_shift_auditor.professional_history_store import "
                        "open_existing_sqlite_professional_history_store\n"
                        "store = open_existing_sqlite_professional_history_store(Path(sys.argv[2]))\n"
                        "rows = store.list_for_project(sys.argv[3])\n"
                        "print(len(rows))\n"
                        "print(rows[0].artifact_id)\n"
                        "print(rows[0].record_content_hash)\n"
                        "print(rows[0].input_content_hash)\n"
                        "store.close()\n"
                    ),
                    str(ROOT),
                    str(path),
                    record.project_code,
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            count, artifact_id, record_hash, source_hash = completed.stdout.splitlines()
            self.assertEqual(count, "1")
            self.assertEqual(artifact_id, record.artifact_id)
            self.assertEqual(record_hash, record.record_content_hash)
            self.assertEqual(source_hash, record.input_content_hash)

    def test_identical_write_does_not_duplicate(self) -> None:
        record = self._record(lineage_kind="FIRST_AUDIT")
        with tempfile.TemporaryDirectory() as directory:
            store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            ctx = self._context()
            first = execute_persist_professional_audit_history(ctx, record=record, store=store)
            second = execute_persist_professional_audit_history(ctx, record=record, store=store)
            self.assertEqual(first.status, STATUS_CREATED)
            self.assertEqual(second.status, STATUS_IDEMPOTENT_REPLAY)
            self.assertEqual(len(store.list_for_project(record.project_code)), 1)
            store.close()

    def test_conflict_and_source_hash_substitution_are_rejected(self) -> None:
        record = self._record(lineage_kind="FIRST_AUDIT")
        with tempfile.TemporaryDirectory() as directory:
            store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            ctx = self._context()
            execute_persist_professional_audit_history(ctx, record=record, store=store)
            conflict = replace(
                record,
                completeness_limitations=record.completeness_limitations + ("TAMPERED",),
                record_content_hash="f" * 64,
            )
            with self.assertRaises(ShiftAuditHistoryError) as raised:
                execute_persist_professional_audit_history(ctx, record=conflict, store=store)
            self.assertEqual(raised.exception.code, CODE_HISTORY_CONFLICT)
            kept = store.get_by_artifact_id(record.artifact_id, project_code=record.project_code)
            self.assertEqual(kept.record_content_hash, record.record_content_hash)
            self.assertNotIn("TAMPERED", kept.completeness_limitations)

            forged = replace(record, input_content_hash="a" * 64, artifact_id="b" * 64, record_content_hash="c" * 64)
            with self.assertRaises(ShiftAuditHistoryError) as blocked:
                store.put_if_absent(forged)
            self.assertEqual(blocked.exception.code, CODE_HISTORY_BLOCKER)
            self.assertEqual(len(store.list_for_project(record.project_code)), 1)
            store.close()

    def test_a_new_audit_keeps_the_previous_version(self) -> None:
        first = self._record(lineage_kind="FIRST_AUDIT")
        operations = list(self.base.operations)
        operations[0] = replace(operations[0], claimed_labor_quantity=90.0)
        revised = replace(self.base, operations=tuple(operations), source_version_ref="source-revision-2")
        second_execution = run_joint_professional_execution(revised)
        second = build_professional_audit_record(
            second_execution,
            persisted_at_utc=STAMP,
            lineage_kind="SOURCE_RECORD_REVISION",
            prior_artifact_id=first.artifact_id,
        )
        self.assertNotEqual(second.artifact_id, first.artifact_id)
        self.assertNotEqual(second.input_content_hash, first.input_content_hash)
        self.assertIsNone(second.execution_event_id)
        with tempfile.TemporaryDirectory() as directory:
            store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            ctx = self._context()
            execute_persist_professional_audit_history(ctx, record=first, store=store)
            execute_persist_professional_audit_history(ctx, record=second, store=store)
            rows = store.list_for_project(first.project_code)
            self.assertEqual(len(rows), 2)
            stored_first = store.get_by_artifact_id(first.artifact_id, project_code=first.project_code)
            self.assertEqual(stored_first.record_content_hash, first.record_content_hash)
            self.assertIsNone(stored_first.source_version)
            self.assertEqual(rows[1].source_version, "source-revision-2")
            self.assertEqual(rows[1].prior_artifact_id, first.artifact_id)
            missing = build_professional_audit_record(
                second_execution,
                persisted_at_utc=STAMP,
                lineage_kind="NEW_EVIDENCE",
                prior_artifact_id="not-a-stored-artifact",
            )
            with self.assertRaises(ShiftAuditHistoryError) as raised:
                store.put_if_absent(missing)
            self.assertEqual(raised.exception.code, CODE_HISTORY_BLOCKER)
            self.assertEqual(len(store.list_for_project(first.project_code)), 2)
            store.close()

    def test_project_isolation_and_unauthorized_write(self) -> None:
        record = self._record(lineage_kind="FIRST_AUDIT")
        with tempfile.TemporaryDirectory() as directory:
            store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            execute_persist_professional_audit_history(self._context(), record=record, store=store)
            other = self._context("OTHER_PROJECT")
            with self.assertRaises(ShiftAuditHistoryError) as denied:
                execute_load_professional_audit_history(other, store=store, artifact_id=record.artifact_id)
            self.assertEqual(denied.exception.code, CODE_HISTORY_PROJECT_DENIED)
            with self.assertRaises(ShiftAuditHistoryError):
                execute_persist_professional_audit_history(other, record=record, store=store)
            constructor = issue_read_only_agent_context(
                agent_code="MONTHLY_PLAN_CONSTRUCTOR",
                project_code=record.project_code,
            )
            with self.assertRaises(ToolPermissionError):
                execute_persist_professional_audit_history(constructor, record=record, store=store)
            self.assertEqual(len(store.list_for_project(record.project_code)), 1)
            store.close()

    def test_unknown_values_criteria_and_proven_fund_are_preserved(self) -> None:
        diagnostic = {
            "provider_error_class": "TimeoutError",
            "http_status": None,
            "provider_error_code": None,
            "stage": "transport",
            "refusal_category": "timeout",
            "retry_with_new_grant": None,
        }
        proven = _proven_fund()
        record = self._record(
            lineage_kind=LINEAGE_UNSTATED,
            research_diagnostic=diagnostic,
            proven_fund_recommendation=proven,
        )
        self.assertEqual(record.lineage_kind, LINEAGE_UNSTATED)
        self.assertIsNone(record.prior_artifact_id)
        self.assertIsNone(record.execution_event_id)
        self.assertEqual(record.research_diagnostic, diagnostic)
        buckets = {item["category"]: item["authoritative_man_minutes"] for item in record.proven_fund_recommendation["allocation"]["buckets"]}
        self.assertEqual(buckets[CAT_RECOMMENDED], 40)
        self.assertEqual(buckets[CAT_PENDING], 20)
        self.assertEqual(buckets[CAT_REJECTED], 10)
        self.assertEqual(buckets[CAT_IDLE], 15)
        self.assertEqual(buckets[CAT_UNAUDITED], 15)
        self.assertTrue(record.proven_fund_recommendation["allocation"]["balance_applied"])
        self.assertFalse(record.recommendation["allocation"]["balance_applied"])
        self.assertIn("K12", {item["criterion_id"] for item in record.criterion_results})
        for item in record.criterion_results:
            self.assertIn("underlying_finding_keys", item)
            self.assertIn(
                item["evaluation_status"],
                {"PASS", "FAIL", "INSUFFICIENT_DATA", "REVIEW_REQUIRED", "NOT_APPLICABLE", "NOT_EVALUATED"},
            )
        with self.assertRaises(ShiftAuditHistoryError):
            self._record(
                research_diagnostic={
                    "provider_error_class": "sk-secret",
                    "http_status": None,
                    "provider_error_code": None,
                    "stage": "transport",
                    "refusal_category": "timeout",
                    "retry_with_new_grant": None,
                }
            )
        with tempfile.TemporaryDirectory() as directory:
            store = open_sqlite_professional_history_store(Path(directory) / "history.sqlite")
            saved = execute_persist_professional_audit_history(self._context(), record=record, store=store)
            loaded = store.get_by_artifact_id(saved.record.artifact_id, project_code=record.project_code)
            self.assertEqual(loaded.proven_fund_recommendation["allocation"]["authoritative_total_man_minutes"], 100)
            self.assertIsNone(loaded.recommendation["allocation"]["authoritative_total_man_minutes"])
            self.assertEqual(loaded.research_diagnostic["provider_error_class"], "TimeoutError")
            self.assertNotIn("sk-", str(loaded.research_diagnostic))
            store.close()

    def test_missing_and_corrupt_artifacts_are_distinct(self) -> None:
        record = self._record(lineage_kind="FIRST_AUDIT")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.sqlite"
            store = open_sqlite_professional_history_store(path)
            execute_persist_professional_audit_history(self._context(), record=record, store=store)
            self.assertIsNone(store.get_by_artifact_id("missing", project_code=record.project_code))
            store._conn.execute(
                "UPDATE psaa_professional_audit_history SET payload_json = ? WHERE artifact_id = ?",
                ("{", record.artifact_id),
            )
            store._conn.commit()
            with self.assertRaises(ShiftAuditHistoryError) as raised:
                store.get_by_artifact_id(record.artifact_id, project_code=record.project_code)
            self.assertEqual(raised.exception.code, CODE_HISTORY_CORRUPT)
            store.close()

    def test_s01_history_remains_compatible_in_the_same_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.sqlite"
            legacy = open_sqlite_history_store(path)
            artifact = evaluate_s01(self.base, audit_id="s01-compat")
            ctx = self._context()
            saved = execute_persist_shift_audit_history(ctx, audit_input=self.base, artifact=artifact, store=legacy)
            self.assertEqual(saved.record.schema_version, HISTORY_SCHEMA_VERSION)
            legacy.close()

            professional = open_sqlite_professional_history_store(path)
            record = self._record(lineage_kind="FIRST_AUDIT")
            execute_persist_professional_audit_history(ctx, record=record, store=professional)
            professional.close()

            legacy_again = open_existing_sqlite_history_store(path)
            reloaded = legacy_again.get_by_audit_id("s01-compat", project_code=self.base.project_code)
            self.assertEqual(reloaded.schema_version, HISTORY_SCHEMA_VERSION)
            self.assertEqual(reloaded.record_content_hash, saved.record.record_content_hash)
            legacy_again.close()
            professional_again = open_existing_sqlite_professional_history_store(path)
            kept = professional_again.get_by_artifact_id(record.artifact_id, project_code=record.project_code)
            self.assertEqual(kept.record_content_hash, record.record_content_hash)
            connection = sqlite3.connect(path)
            names = {
                row[0]
                for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
            }
            connection.close()
            professional_again.close()
            self.assertIn("psaa_shift_audit_history", names)
            self.assertIn("psaa_professional_audit_history", names)

    def test_stored_result_is_not_a_current_reevaluation(self) -> None:
        record = self._record(lineage_kind="EXISTING_RESULT_READBACK")
        self.assertEqual(
            reuse_decision(record, source_content_hash=None, policy_version=record.policy_version),
            "COMPARABILITY_NOT_PROVEN",
        )
        self.assertEqual(
            reuse_decision(
                record,
                source_content_hash=record.input_content_hash,
                policy_version=record.policy_version,
            ),
            "STORED_ARTIFACT_RETRIEVAL",
        )
        self.assertEqual(
            reuse_decision(
                record,
                source_content_hash=record.input_content_hash,
                policy_version="other-policy",
            ),
            "NOT_A_CURRENT_REEVALUATION",
        )
        self.assertFalse(record.automatic_reuse_authorized)

    def test_psaa_tools_are_unchanged(self) -> None:
        self.assertEqual(
            PSAA_ALLOWED_TOOLS,
            (
                TOOL_LOAD_SHIFT_DAILY_PROGRESS,
                TOOL_PERSIST_SHIFT_AUDIT_HISTORY,
                TOOL_LOAD_SHIFT_AUDIT_HISTORY,
            ),
        )
        context = self._context()
        self.assertFalse(context.write_allowed)
        self.assertNotIn(LaborUnit.HOUR_FIELD_UNPROVEN, {item.labor_unit for item in self.base.operations})
