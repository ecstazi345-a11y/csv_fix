"""I2-C managed v0.2 execution through the existing PSAA launcher.

Uses an isolated temporary SQLite file and an explicitly marked test source.
Does not open web/db.sqlite3, production Supabase, or the OpenAI adapter.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

from agents.observability.contracts import EventType, OperationalStatus, _unfreeze_jsonable
from agents.observability.durable_recorder import StoreObservabilityRecorder
from agents.observability.sqlite_store import SqliteObservabilityStore
from agents.production_shift_auditor import AGENT_CODE
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_PROJECT_DENIED,
    CODE_HISTORY_WRITE_FAILED,
    STATUS_CREATED,
    ShiftAuditHistoryError,
)
from agents.production_shift_auditor.managed_launcher import (
    PsaaManagedRuntimeLauncher,
    fixed_audit_input_resolver,
)
from agents.production_shift_auditor.managed_run_contracts import (
    PERSISTENCE_CONFIRMED,
    PERSISTENCE_FAILED,
    PERSISTENCE_NOT_REQUESTED,
    PsaaManagedCompletionStatus,
    PsaaManagedLauncherError,
    build_psaa_managed_start_input,
)
from agents.production_shift_auditor.production_source import (
    build_trusted_production_audit_input_resolver,
)
from agents.production_shift_auditor.professional_assessment import assess_shift
from agents.production_shift_auditor.professional_history_contracts import (
    PROFESSIONAL_HISTORY_SCHEMA_VERSION,
)
from agents.production_shift_auditor.professional_history_store import (
    open_sqlite_professional_history_store,
)
from agents.production_shift_auditor.v02_contracts import CRITERION_IDS, LaborSemanticsAuthority
from agents.run_control.contracts import StartOutcome
from agents.run_control.registry import InMemoryRunControlRegistry
from agents.run_control.service import RunControlService
from security.agent_execution_context import (
    PSAA_ALLOWED_TOOLS,
    issue_read_only_agent_context,
)
from security.trusted_audit_history_executor import execute_load_professional_audit_history


ROOT = Path(__file__).resolve().parents[1]


def _test_rows(**overrides) -> pd.DataFrame:
    """Anonymized test source. Not a production audit."""

    row = {
        "airtable_record_id": "rec_test_1",
        "project_code": "PRJ_DEMO",
        "work_date": "2026-10-01",
        "shift_type": "DAY",
        "crew_id": "CREW_A",
        "crew_size": 3,
        "foreman": "F1",
        "facility_building": "B1",
        "construction_discipline": "изоляция",
        "boq": "BOQ_TEST",
        "boq_name": "Test insulation",
        "unit_of_measure": "м2",
        "quantity_today": 10.0,
        "direct_work_hours": 2.0,
        "operation_type": "Монтаж изоляции",
        "operation_quantity": None,
        "operation_comment": None,
        "comment_foreman": None,
        "source_mark": "I2C_TEST_SOURCE_NOT_PRODUCTION",
    }
    row.update(overrides)
    return pd.DataFrame([row])


class _Harness(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.obs_path = Path(self.tmp.name) / "obs.sqlite"
        self.history_path = Path(self.tmp.name) / "professional.sqlite"
        self.history = open_sqlite_professional_history_store(self.history_path)
        self.registry = InMemoryRunControlRegistry()
        self.obs = SqliteObservabilityStore(self.obs_path)
        self.service = RunControlService(
            registry=self.registry,
            recorder=StoreObservabilityRecorder(self.obs),
            durable_store=self.obs,
        )

    def tearDown(self) -> None:
        self.history.close()
        self.obs.close()
        self.tmp.cleanup()

    def _launcher(self, resolver, *, store=None):
        return PsaaManagedRuntimeLauncher(
            audit_input_resolver=resolver,
            observability_db_path=self.obs_path,
            professional_history_store=self.history if store is None else store,
            sync_execution=True,
        )

    def _start(self, launcher, **overrides):
        start = build_psaa_managed_start_input(
            project_code=overrides.pop("project_code", "PRJ_DEMO"),
            work_date=overrides.pop("work_date", "2026-10-01"),
            crew_id=overrides.pop("crew_id", "CREW_A"),
            shift_type=overrides.pop("shift_type", "DAY"),
            requested_mission_id=overrides.pop("requested_mission_id", "mission-i2c"),
            idempotency_key=overrides.pop("idempotency_key", "idem-i2c"),
            metadata=overrides.pop("metadata", {"source": "i2c_test_not_production"}),
        )
        return self.service.start(start, launcher=launcher)


class ManagedV02ExecutionTests(_Harness):
    def test_launcher_runs_v02_and_a_fresh_process_reads_it_back(self) -> None:
        def loader(context, *, crew_id, work_date, shift_type=None):
            self.assertEqual(context.agent_code, AGENT_CODE)
            self.assertEqual(context.project_code, "PRJ_DEMO")
            return _test_rows(), {
                "error": None,
                "row_count": 1,
                "source": "daily_progress_active",
                "live_data_proof": "TEST_ONLY",
            }

        resolver = build_trusted_production_audit_input_resolver(read_loader=loader)
        launcher = self._launcher(resolver)
        started = self._start(launcher)
        self.assertEqual(started.outcome, StartOutcome.AUTHORIZED)
        managed = launcher.get_result(started.agent_run.run_id, project_code="PRJ_DEMO")
        self.assertEqual(managed.completion_status, PsaaManagedCompletionStatus.COMPLETED)
        self.assertTrue(managed.professional_evaluation_completed)
        self.assertEqual(managed.persistence_status, PERSISTENCE_CONFIRMED)
        self.assertEqual(managed.persistence_outcome, STATUS_CREATED)
        self.assertEqual(managed.professional_history_schema_version, PROFESSIONAL_HISTORY_SCHEMA_VERSION)
        self.assertTrue(managed.local_durable_history)
        self.assertEqual(managed.production_persistence, "NOT_IMPLEMENTED")
        self.assertTrue(managed.production_context_present)
        self.assertEqual(managed.human_acceptance_decision, "NOT_IN_SCOPE")
        self.assertFalse(managed.recommendation_balance_applied)
        self.assertEqual(managed.criterion_ids, CRITERION_IDS)
        self.assertTrue(managed.professional_artifact_id)
        self.assertIn("K12_DOES_NOT_ALLOCATE_THE_FIVE_CATEGORIES", managed.integration_limitations)
        self.assertIn("EXTERNAL_RESEARCH_ADAPTER_NOT_INVOKED", managed.integration_limitations)
        self.assertIn("CALLER_INDEPENDENT_LABOR_REFERENCE_NOT_SUPPLIED", managed.integration_limitations)
        self.assertEqual(managed.professional_assessment.s11.approved_norm_status, "APPROVED_LABOR_NORMS_NOT_CREATED")

        stored = self.history.get_by_artifact_id(managed.professional_artifact_id, project_code="PRJ_DEMO")
        self.assertEqual(stored.record_content_hash, managed.professional_record_content_hash)
        self.assertEqual(stored.input_content_hash, managed.source_content_hash)
        self.assertIsNotNone(stored.production_context)
        self.assertEqual(set(stored.skill_results), {f"s{index:02d}" for index in range(1, 13)})
        statuses = {item["evaluation_status"] for item in stored.criterion_results}
        self.assertTrue(statuses & {"INSUFFICIENT_DATA", "NOT_EVALUATED", "REVIEW_REQUIRED", "NOT_APPLICABLE"})
        self.assertEqual(stored.recommendation["human_acceptance_decision"], "NOT_IN_SCOPE")
        self.assertIsNone(stored.recommendation["approved_labor_hours"])
        self.assertFalse(stored.recommendation["payroll_write_performed"])
        self.assertFalse(stored.evaluation_boundaries["durable_history_persisted"])
        self.assertFalse(stored.evaluation_boundaries["managed_runtime_integration"])
        self.assertFalse(stored.evaluation_boundaries["managerial_acceptance_issued"])
        self.assertIsNone(stored.execution_event_id)
        self.assertEqual(stored.lineage_kind, "UNSTATED")
        self.assertNotEqual(
            stored.recommendation["allocation"]["semantics_authority"],
            LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        )

        run = self.obs.get_run(started.agent_run.run_id)
        self.assertEqual(run.operational_status, OperationalStatus.COMPLETED)
        events = self.obs.list_events(started.agent_run.run_id, limit=50)
        completed = [event for event in events if event.event_type is EventType.RUN_COMPLETED][0]
        detail = dict(_unfreeze_jsonable(completed.detail))
        self.assertEqual(detail.get("durable_professional_history"), True)
        self.assertEqual(detail.get("managerial_acceptance_performed"), False)
        self.assertEqual(detail.get("production_persistence"), "NOT_IMPLEMENTED")

        artifact_id = managed.professional_artifact_id
        record_hash = managed.professional_record_content_hash
        source_hash = managed.source_content_hash
        self.history.close()
        completed_process = subprocess.run(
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
                    "row = store.get_by_artifact_id(sys.argv[3], project_code=sys.argv[4])\n"
                    "print(row.artifact_id)\n"
                    "print(row.record_content_hash)\n"
                    "print(row.input_content_hash)\n"
                    "print(row.schema_version)\n"
                    "store.close()\n"
                ),
                str(ROOT),
                str(self.history_path),
                artifact_id,
                "PRJ_DEMO",
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        fresh_id, fresh_hash, fresh_source, fresh_schema = completed_process.stdout.splitlines()
        self.assertEqual(fresh_id, artifact_id)
        self.assertEqual(fresh_hash, record_hash)
        self.assertEqual(fresh_source, source_hash)
        self.assertEqual(fresh_schema, PROFESSIONAL_HISTORY_SCHEMA_VERSION)

    def test_fixture_keeps_unknown_labor_and_does_not_rerun_assessment(self) -> None:
        fixture = build_insulation_pipeline_fixture()
        launcher = self._launcher(fixed_audit_input_resolver(fixture))
        with mock.patch(
            "agents.production_shift_auditor.v02_criterion_evaluator.assess_shift",
            wraps=assess_shift,
        ) as assessment:
            started = self._start(
                launcher,
                project_code=fixture.project_code,
                work_date=fixture.work_date,
                crew_id=fixture.crew_id,
                shift_type=fixture.shift_type,
                requested_mission_id="mission-fixture",
                idempotency_key="idem-fixture",
            )
        self.assertEqual(assessment.call_count, 1)
        managed = launcher.get_result(started.agent_run.run_id, project_code=fixture.project_code)
        self.assertEqual(managed.completion_status, PsaaManagedCompletionStatus.COMPLETED)
        self.assertFalse(managed.production_context_present)
        self.assertIn("PRODUCTION_CONTEXT_NOT_SUPPLIED", managed.integration_limitations)
        self.assertIn("UNKNOWN_LABOR_SEMANTICS_IS_NOT_A_PROVEN_FUND", managed.integration_limitations)
        stored = self.history.get_by_artifact_id(
            managed.professional_artifact_id, project_code=fixture.project_code
        )
        self.assertFalse(stored.recommendation["allocation"]["balance_applied"])
        self.assertIsNone(stored.recommendation["allocation"]["authoritative_total_man_minutes"])
        self.assertFalse(stored.recommendation["independent_labor_source_research_proven"])
        self.assertTrue(stored.skill_results["s01"]["audit_id"].startswith("psaa_managed:"))

    def test_source_failure_and_persist_failure_do_not_claim_durability(self) -> None:
        def broken_loader(*_args, **_kwargs):
            raise RuntimeError("trusted test source unavailable")

        resolver = build_trusted_production_audit_input_resolver(read_loader=broken_loader)
        launcher = self._launcher(resolver)
        started = self._start(launcher, idempotency_key="idem-no-source", requested_mission_id="mission-no-source")
        managed = launcher.get_result(started.agent_run.run_id, project_code="PRJ_DEMO")
        self.assertEqual(managed.completion_status, PsaaManagedCompletionStatus.FAILED)
        self.assertIsNone(managed.professional_artifact_id)
        self.assertFalse(managed.local_durable_history)
        self.assertEqual(self.history.list_for_project("PRJ_DEMO"), ())

        class RejectingStore:
            def put_if_absent(self, record):
                raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, "forced persist failure")

            def get_by_artifact_id(self, artifact_id, *, project_code):
                return None

            def list_for_project(self, project_code):
                return ()

        fixture = build_insulation_pipeline_fixture()
        failing = PsaaManagedRuntimeLauncher(
            audit_input_resolver=fixed_audit_input_resolver(fixture),
            observability_db_path=self.obs_path,
            professional_history_store=RejectingStore(),
            sync_execution=True,
        )
        failed_start = self._start(
            failing,
            project_code=fixture.project_code,
            work_date=fixture.work_date,
            crew_id=fixture.crew_id,
            shift_type=fixture.shift_type,
            requested_mission_id="mission-persist-fail",
            idempotency_key="idem-persist-fail",
        )
        failed = failing.get_result(failed_start.agent_run.run_id, project_code=fixture.project_code)
        self.assertEqual(failed.completion_status, PsaaManagedCompletionStatus.FAILED)
        self.assertEqual(failed.persistence_status, PERSISTENCE_FAILED)
        self.assertTrue(failed.professional_evaluation_completed)
        self.assertIsNone(failed.professional_artifact_id)
        self.assertFalse(failed.local_durable_history)
        self.assertIsNotNone(failed.professional_assessment)
        self.assertEqual(failed.human_acceptance_decision, "NOT_IN_SCOPE")

    def test_authority_project_replay_and_new_source_version(self) -> None:
        calls = {"n": 0}

        def loader(context, *, crew_id, work_date, shift_type=None):
            calls["n"] += 1
            hours = 2.0 if calls["n"] == 1 else 4.0
            return _test_rows(direct_work_hours=hours, airtable_record_id=f"rec_test_{calls['n']}"), {
                "error": None,
                "row_count": 1,
                "source": "daily_progress_active",
                "live_data_proof": "TEST_ONLY",
            }

        resolver = build_trusted_production_audit_input_resolver(read_loader=loader)
        launcher = self._launcher(resolver)
        first = self._start(launcher, idempotency_key="idem-replay", requested_mission_id="mission-replay")
        replay = self._start(launcher, idempotency_key="idem-replay", requested_mission_id="mission-replay")
        self.assertEqual(replay.outcome, StartOutcome.IDEMPOTENT_REPLAY)
        self.assertEqual(replay.agent_run.run_id, first.agent_run.run_id)
        self.assertEqual(len(self.history.list_for_project("PRJ_DEMO")), 1)
        kept = launcher.get_result(first.agent_run.run_id, project_code="PRJ_DEMO")
        first_hash = kept.professional_record_content_hash

        second = self._start(
            launcher,
            idempotency_key="idem-revised",
            requested_mission_id="mission-revised",
            metadata={
                "source": "i2c_test_not_production",
                "professional_lineage_kind": "SOURCE_RECORD_REVISION",
                "prior_professional_artifact_id": kept.professional_artifact_id,
            },
        )
        revised = launcher.get_result(second.agent_run.run_id, project_code="PRJ_DEMO")
        self.assertEqual(revised.completion_status, PsaaManagedCompletionStatus.COMPLETED)
        self.assertNotEqual(revised.professional_artifact_id, kept.professional_artifact_id)
        self.assertEqual(len(self.history.list_for_project("PRJ_DEMO")), 2)
        revised_row = self.history.get_by_artifact_id(
            revised.professional_artifact_id, project_code="PRJ_DEMO"
        )
        self.assertEqual(revised_row.prior_artifact_id, kept.professional_artifact_id)
        self.assertEqual(revised_row.lineage_kind, "SOURCE_RECORD_REVISION")
        self.assertIsNone(revised_row.execution_event_id)
        self.assertEqual(
            self.history.get_by_artifact_id(
                kept.professional_artifact_id, project_code="PRJ_DEMO"
            ).record_content_hash,
            first_hash,
        )

        denied = self._start(
            launcher,
            idempotency_key="idem-missing-prior",
            requested_mission_id="mission-missing-prior",
            metadata={
                "source": "i2c_test_not_production",
                "professional_lineage_kind": "REAUDIT",
                "prior_professional_artifact_id": "not-a-stored-artifact",
            },
        )
        missing = launcher.get_result(denied.agent_run.run_id, project_code="PRJ_DEMO")
        self.assertEqual(missing.completion_status, PsaaManagedCompletionStatus.FAILED)
        self.assertIsNone(missing.professional_artifact_id)
        self.assertEqual(len(self.history.list_for_project("PRJ_DEMO")), 2)
        self.assertEqual(
            self.history.get_by_artifact_id(kept.professional_artifact_id, project_code="PRJ_DEMO").record_content_hash,
            first_hash,
        )

        self.assertIsNone(launcher.get_result(first.agent_run.run_id, project_code="OTHER_PROJECT"))
        other = issue_read_only_agent_context(agent_code=AGENT_CODE, project_code="OTHER_PROJECT")
        with self.assertRaises(ShiftAuditHistoryError) as isolated:
            execute_load_professional_audit_history(
                other,
                store=self.history,
                artifact_id=kept.professional_artifact_id,
            )
        self.assertEqual(isolated.exception.code, CODE_HISTORY_PROJECT_DENIED)

        constructor = issue_read_only_agent_context(
            agent_code="MONTHLY_PLAN_CONSTRUCTOR",
            project_code="PRJ_DEMO",
            run_id=first.agent_run.run_id,
        )
        with self.assertRaises(PsaaManagedLauncherError):
            launcher.launch(
                run_request=first.run_request,
                agent_run=first.agent_run,
                context=constructor,
            )
        self.assertEqual(len(self.history.list_for_project("PRJ_DEMO")), 2)

    def test_v01_path_stays_process_local_and_tools_stay_closed(self) -> None:
        fixture = build_insulation_pipeline_fixture()
        launcher = PsaaManagedRuntimeLauncher(
            audit_input_resolver=fixed_audit_input_resolver(fixture),
            observability_db_path=self.obs_path,
            sync_execution=True,
        )
        started = self._start(
            launcher,
            project_code=fixture.project_code,
            work_date=fixture.work_date,
            crew_id=fixture.crew_id,
            shift_type=fixture.shift_type,
            requested_mission_id="mission-v01",
            idempotency_key="idem-v01",
        )
        managed = launcher.get_result(started.agent_run.run_id, project_code=fixture.project_code)
        self.assertEqual(managed.completion_status, PsaaManagedCompletionStatus.COMPLETED)
        self.assertEqual(managed.persistence_status, PERSISTENCE_NOT_REQUESTED)
        self.assertFalse(managed.professional_evaluation_completed)
        self.assertFalse(managed.local_durable_history)
        self.assertIsNone(managed.professional_artifact_id)
        self.assertIn("process_local", managed.artifact_schema_note)
        events = self.obs.list_events(started.agent_run.run_id, limit=50)
        artifact = [event for event in events if event.event_type is EventType.ARTIFACT_CREATED][0]
        detail = dict(_unfreeze_jsonable(artifact.detail))
        self.assertEqual(detail.get("storage_kind"), "PROCESS_LOCAL")
        self.assertEqual(detail.get("durable_professional_history"), False)
        self.assertEqual(self.history.list_for_project(fixture.project_code), ())
        self.assertEqual(len(PSAA_ALLOWED_TOOLS), 3)
        self.assertNotIn("openai", Path(ROOT, "agents/production_shift_auditor/managed_launcher.py").read_text(encoding="utf-8").casefold())
        self.assertFalse(str(self.history_path).endswith("web\\db.sqlite3"))
