"""PSAA v0.2 — map fields the trusted READ already selects. No new decisions."""

from __future__ import annotations

import unittest

from agents.production_shift_auditor.contracts import (
    ARTIFACT_SCHEMA_VERSION,
    INPUT_SCHEMA_VERSION,
)
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    HISTORY_SCHEMA_VERSION,
    build_history_record,
    content_hash,
)
from agents.production_shift_auditor.production_context import (
    CONTEXT_SOURCE_FIELDS,
    FIELDS_NOT_IN_TRUSTED_READ,
    PRODUCTION_CONTEXT_SCHEMA_VERSION,
    ProductionContextError,
    map_production_context,
)
from agents.production_shift_auditor.production_source import (
    build_trusted_production_audit_input_resolver,
)
from agents.production_shift_auditor.read_adapter import rows_to_shift_audit_input
from agents.production_shift_auditor.s01_mathematical_integrity import evaluate_s01
from agents.production_shift_auditor.s09_contracts import S09_ARTIFACT_SCHEMA_VERSION
from services.psaa_shift_read_service import SELECT_COLUMNS
from tests.test_psaa_i2a_production_source import _Harness


def _row(**overrides):
    base = {
        "airtable_record_id": "rec-1",
        "project_code": "PRJ",
        "work_date": "2026-11-01",
        "shift_type": "DAY",
        "crew_id": "CREW",
        "crew_size": 2,
        "system_label": "К1",
        "iwp_id": "IWP-8",
        "boq": "2041-01-01",
        "boq_name": "Труба",
        "facility_building": "16160-17",
        "operation_location": "оси А-Б / пом. 114",
        "operation_main_parameter": "DN50",
        "direct_work_hours": 2.5,
        "productive_work_hours": 2.0,
        "idle_hours": 0.5,
        "idle_reason": "ожидание материала",
        "operation_comment": "комментарий операции",
        "comment_foreman": "комментарий мастера",
    }
    base.update(overrides)
    return base


def _map(*rows, **scope):
    return map_production_context(
        rows,
        project_code=scope.get("project_code", "PRJ"),
        crew_id=scope.get("crew_id", "CREW"),
        work_date=scope.get("work_date", "2026-11-01"),
        shift_type=scope.get("shift_type", "DAY"),
    )


class MappingTests(unittest.TestCase):
    def test_existing_selected_fields_are_mapped(self) -> None:
        envelope = _map(_row())
        record = envelope.records[0]
        for field in (
            "system_label",
            "iwp_id",
            "boq",
            "boq_name",
            "facility_building",
            "operation_location",
            "operation_main_parameter",
            "productive_work_hours",
            "idle_hours",
            "idle_reason",
            "operation_comment",
            "comment_foreman",
        ):
            item = record.value(field)
            if field in {"direct_work_hours", "productive_work_hours", "idle_hours"}:
                self.assertIn(item.presence, {"PRESENT_UNPROVEN", "EXPLICIT_ZERO"})
            else:
                self.assertEqual(item.presence, "PRESENT_RAW")
            self.assertIsNotNone(item.original_value)
        self.assertTrue(set(CONTEXT_SOURCE_FIELDS).issubset(set(SELECT_COLUMNS)))
        self.assertNotIn("work_category", SELECT_COLUMNS)
        self.assertIn("work_category", FIELDS_NOT_IN_TRUSTED_READ)

    def test_missing_field_is_not_a_fabricated_value(self) -> None:
        envelope = _map({"airtable_record_id": "rec-1", "project_code": "PRJ"})
        system = envelope.records[0].value("system_label")
        self.assertEqual(system.presence, "FIELD_ABSENT")
        self.assertIsNone(system.original_value)

    def test_explicit_zero_is_not_a_missing_value(self) -> None:
        missing = _map(_row(direct_work_hours=None)).records[0].value("direct_work_hours")
        zero = _map(_row(direct_work_hours=0)).records[0].value("direct_work_hours")
        absent_column = _map(
            {key: value for key, value in _row().items() if key != "direct_work_hours"}
        ).records[0].value("direct_work_hours")
        self.assertEqual(missing.presence, "VALUE_ABSENT")
        self.assertEqual(zero.presence, "EXPLICIT_ZERO")
        self.assertEqual(zero.original_value, "0")
        self.assertEqual(absent_column.presence, "FIELD_ABSENT")

    def test_unknown_labor_semantics_stay_unproven(self) -> None:
        record = _map(_row()).records[0]
        for field in ("direct_work_hours", "productive_work_hours", "idle_hours"):
            item = record.value(field)
            self.assertIn(item.presence, {"PRESENT_UNPROVEN", "EXPLICIT_ZERO"})
            self.assertFalse(item.is_confirmed)
            self.assertEqual(
                item.semantics_authority,
                "HOUR_FIELD_UNPROVEN_NOT_CONFIRMED_MAN_HOURS",
            )

    def test_productive_name_is_not_confirmed_labor(self) -> None:
        item = _map(_row()).records[0].value("productive_work_hours")
        self.assertEqual(item.presence, "PRESENT_UNPROVEN")
        self.assertFalse(item.is_confirmed)
        self.assertEqual(item.semantics_authority, "HOUR_FIELD_UNPROVEN_NOT_CONFIRMED_MAN_HOURS")

    def test_idle_is_not_double_counted_or_forced_into_the_fund(self) -> None:
        envelope = _map(_row())
        self.assertFalse(envelope.hours_summed)
        self.assertFalse(envelope.direct_equals_productive_plus_idle_assumed)
        self.assertFalse(envelope.idle_included_in_distributable_fund)
        idle = envelope.records[0].value("idle_hours")
        direct = envelope.records[0].value("direct_work_hours")
        self.assertNotEqual(idle.original_value, direct.original_value)

    def test_idle_reason_is_not_an_established_cause(self) -> None:
        item = _map(_row()).records[0].value("idle_reason")
        self.assertEqual(item.original_value, "ожидание материала")
        self.assertEqual(item.semantics_authority, "DECLARED_REASON_NOT_ESTABLISHED_CAUSE")

    def test_raw_location_does_not_assign_r2_or_r3(self) -> None:
        record = _map(_row()).records[0]
        location = record.value("operation_location")
        self.assertEqual(location.original_value, "оси А-Б / пом. 114")
        self.assertIsNone(record.reconstruction_level)
        self.assertFalse(record.textual_localization_passes_r1)
        self.assertIn("NOT_R2_NOT_R3", location.semantics_authority)
        for structured in ("grid_axes", "room_number", "elevation_mark"):
            self.assertIn(structured, FIELDS_NOT_IN_TRUSTED_READ)

    def test_system_label_is_not_a_verified_identity(self) -> None:
        item = _map(_row(system_label="помещение 114")).records[0].value("system_label")
        self.assertEqual(item.original_value, "помещение 114")
        self.assertEqual(item.semantics_authority, "DECLARED_SYSTEM_LABEL_NOT_VERIFIED_IDENTITY")
        iwp = _map(_row()).records[0].value("iwp_id")
        self.assertIn("NOT_BOQ", iwp.semantics_authority)
        self.assertNotEqual(iwp.original_value, _map(_row()).records[0].value("boq").original_value)

    def test_technical_parameter_keeps_provenance(self) -> None:
        item = _map(_row()).records[0].value("operation_main_parameter")
        self.assertEqual(item.source_field, "operation_main_parameter")
        self.assertEqual(item.original_value, "DN50")
        self.assertEqual(item.semantics_authority, "RAW_TECHNICAL_PARAMETER_NOT_VERIFIED")

    def test_records_keep_independent_context(self) -> None:
        envelope = _map(
            _row(airtable_record_id="rec-1", operation_location="пом. 1"),
            _row(airtable_record_id="rec-2", operation_location="пом. 2", system_label="К2"),
        )
        self.assertEqual(envelope.records[0].source_record_id, "rec-1")
        self.assertEqual(envelope.records[1].source_record_id, "rec-2")
        self.assertEqual(
            envelope.records[0].value("operation_location").original_value,
            "пом. 1",
        )
        self.assertEqual(
            envelope.records[1].value("system_label").original_value,
            "К2",
        )

    def test_project_and_shift_isolation(self) -> None:
        with self.assertRaises(ProductionContextError) as raised:
            _map(_row(project_code="OTHER"))
        self.assertEqual(raised.exception.code, "PROJECT_ISOLATION")
        with self.assertRaises(ProductionContextError) as raised_shift:
            _map(_row(crew_id="OTHER_CREW"))
        self.assertEqual(raised_shift.exception.code, "SHIFT_ISOLATION")

    def test_invalid_labor_text_is_not_rewritten_as_zero(self) -> None:
        item = _map(_row(idle_hours="не число")).records[0].value("idle_hours")
        self.assertEqual(item.presence, "INVALID")
        self.assertEqual(item.original_value, "не число")
        self.assertFalse(item.is_confirmed)


class SnapshotAndCoreTests(_Harness):
    def test_snapshot_keeps_rows_and_v01_input_hash(self) -> None:
        frame_rows = [_row(), _row(airtable_record_id="rec-2", operation_location="пом. 2")]

        def fake_loader(context, **kwargs):
            del context, kwargs
            import pandas as pd

            return pd.DataFrame(frame_rows), {
                "error": None,
                "row_count": 2,
                "source": "daily_progress_active",
                "live_data_proof": "OK",
            }

        resolver = build_trusted_production_audit_input_resolver(read_loader=fake_loader)
        result, launcher = self._start(
            resolver,
            project_code="PRJ",
            work_date="2026-11-01",
            crew_id="CREW",
            shift_type="DAY",
            idempotency_key="idem-context",
        )
        managed = launcher.get_result(result.agent_run.run_id)
        audit_input = managed.professional_assessment.audit_input
        self.assertEqual(audit_input.schema_version, INPUT_SCHEMA_VERSION)
        self.assertNotIn("system_label", audit_input.to_dict())
        snap = resolver.last_snapshot
        self.assertIsNotNone(snap)
        assert snap is not None
        self.assertEqual(
            snap.original_rows_content_hash,
            content_hash([dict(row) for row in snap.original_rows]),
        )
        self.assertEqual(dict(snap.original_rows[0])["system_label"], "К1")
        self.assertEqual(snap.normalized_input_content_hash, content_hash(audit_input.to_dict()))
        self.assertEqual(snap.production_context.schema_version, PRODUCTION_CONTEXT_SCHEMA_VERSION)
        self.assertEqual(len(snap.production_context.records), 2)
        self.assertTrue(snap.to_safe_dict()["production_context_is_not_source_version"])
        self.assertFalse(snap.production_context.production_write_performed)
        self.assertFalse(snap.production_context.changes_source_event_version)
        self.assertEqual(
            managed.professional_assessment.s01.schema_version,
            ARTIFACT_SCHEMA_VERSION,
        )
        self.assertEqual(
            managed.professional_assessment.s09.schema_version,
            S09_ARTIFACT_SCHEMA_VERSION,
        )

    def test_mapping_does_not_change_v01_professional_output_or_history(self) -> None:
        rows = [_row()]
        before = rows_to_shift_audit_input(
            rows,
            project_code="PRJ",
            crew_id="CREW",
            work_date="2026-11-01",
            shift_type="DAY",
        )
        before_dict = before.to_dict()
        artifact_before = evaluate_s01(before, audit_id="map-compat").to_dict()
        _map(*rows)
        self.assertEqual(before.to_dict(), before_dict)
        artifact_after = evaluate_s01(before, audit_id="map-compat").to_dict()
        self.assertIn("created_at_utc", artifact_before)
        self.assertIn("created_at_utc", artifact_after)
        artifact_before.pop("created_at_utc")
        artifact_after.pop("created_at_utc")
        self.assertEqual(artifact_after, artifact_before)
        fixture = build_insulation_pipeline_fixture()
        fixture_artifact = evaluate_s01(fixture, audit_id="hist-compat")
        record = build_history_record(
            fixture,
            fixture_artifact,
            persisted_at_utc="2026-12-09T00:00:00+00:00",
        )
        self.assertEqual(record.schema_version, HISTORY_SCHEMA_VERSION)
        self.assertEqual(HISTORY_SCHEMA_VERSION, "psaa_shift_audit_history.v0.1")
        self.assertNotIn("production_context", record.artifact_snapshot)
        self.assertNotIn("system_label", record.input_snapshot)


if __name__ == "__main__":
    unittest.main()
