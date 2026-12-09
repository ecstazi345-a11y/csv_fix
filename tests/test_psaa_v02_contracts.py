"""PSAA v0.2 contract foundation. Does not re-score v0.1 skill engines."""

from __future__ import annotations

import unittest

from agents.production_shift_auditor.contracts import (
    ARTIFACT_SCHEMA_VERSION,
    INPUT_SCHEMA_VERSION,
    LaborUnit,
    OperationLaborClaim,
    ShiftAuditInput,
)
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    HISTORY_SCHEMA_VERSION,
    build_history_record,
)
from agents.production_shift_auditor.professional_assessment import assess_shift
from agents.production_shift_auditor.s09_contracts import S09_ARTIFACT_SCHEMA_VERSION
from agents.production_shift_auditor.v02_contracts import (
    CAT_PENDING,
    CAT_RECOMMENDED,
    CAT_REJECTED,
    CRITERION_IDS,
    CRITERION_RESULT_SCHEMA_VERSION,
    FOUNDATION_SCHEMA_VERSION,
    LABOR_ALLOCATION_SCHEMA_VERSION,
    READINESS_SCHEMA_VERSION,
    ClaimedLaborLine,
    ContractInvariantError,
    CriterionEvaluationStatus,
    DeductionRequest,
    DefectScope,
    LaborSemanticsAuthority,
    ReconstructionLevel,
    ReadinessStatus,
    allocate_labor,
    assess_readiness,
    build_criterion_result,
    collapse_deduction_bases,
    derive_v02_foundation,
    insufficient_data_criterion,
)


def _proven(operation_id: str, minutes: float, **kwargs) -> ClaimedLaborLine:
    return ClaimedLaborLine(
        operation_id=operation_id,
        raw_quantity=minutes,
        raw_unit_label="MAN_MINUTE",
        semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        **kwargs,
    )


def _bucket(allocation, category: str) -> float:
    for item in allocation.buckets:
        if item.category == category:
            assert item.authoritative_man_minutes is not None
            return item.authoritative_man_minutes
    raise AssertionError(category)


class CriterionSemanticsTests(unittest.TestCase):
    def test_identifiers_are_stable(self) -> None:
        foundation = derive_v02_foundation(build_insulation_pipeline_fixture())
        self.assertEqual(
            tuple(item.criterion_id for item in foundation.criteria.results),
            CRITERION_IDS,
        )
        self.assertEqual(len(CRITERION_IDS), 16)
        self.assertFalse(hasattr(foundation.criteria, "mean_score"))

    def test_fail_is_not_insufficient_data(self) -> None:
        with self.assertRaises(ContractInvariantError):
            build_criterion_result(
                criterion_id="K01",
                applicability="APPLICABLE",
                evaluation_status=CriterionEvaluationStatus.FAIL.value,
                reason_codes=("DATA_ABSENT",),
                evaluation_performed=True,
                violation_established=True,
                professional_findings=("missing field",),
                defect_scope=DefectScope.SOURCE_WIDE.value,
            )
        insufficient = insufficient_data_criterion(
            "K01",
            reason_codes=("DATA_ABSENT",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluated_inputs=("project_code",),
            evidence_authority="NOT_ESTABLISHED",
            required_action="Дополнить запись",
            suggested_responsible_role="FOREMAN",
        )
        self.assertEqual(
            insufficient.evaluation_status,
            CriterionEvaluationStatus.INSUFFICIENT_DATA.value,
        )

    def test_not_evaluated_is_not_pass(self) -> None:
        with self.assertRaises(ContractInvariantError):
            build_criterion_result(
                criterion_id="K02",
                applicability="APPLICABLE",
                evaluation_status=CriterionEvaluationStatus.PASS.value,
                evaluation_performed=False,
                sufficient_conditions_met=False,
            )
        passed = build_criterion_result(
            criterion_id="K02",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.PASS.value,
            evaluated_inputs=("approved_rule",),
            reason_codes=("RULE_CONSISTENT",),
            evidence_authority="METADATA_VALIDATED",
            evaluation_performed=True,
            sufficient_conditions_met=True,
        )
        self.assertEqual(passed.evaluation_status, CriterionEvaluationStatus.PASS.value)
        foundation = derive_v02_foundation(build_insulation_pipeline_fixture())
        self.assertNotIn(CriterionEvaluationStatus.PASS.value, foundation.criteria.statuses)
        self.assertNotIn(CriterionEvaluationStatus.FAIL.value, foundation.criteria.statuses)
        self.assertIn(
            CriterionEvaluationStatus.NOT_EVALUATED.value,
            foundation.criteria.statuses,
        )
        self.assertIn(
            CriterionEvaluationStatus.INSUFFICIENT_DATA.value,
            foundation.criteria.statuses,
        )

    def test_one_finding_is_one_deduction_basis(self) -> None:
        shared = ("F1",)
        first = build_criterion_result(
            criterion_id="K03",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("spatial_reference",),
            professional_findings=("same object signal",),
            reason_codes=("POTENTIAL_DUPLICATE",),
            underlying_finding_keys=shared,
            evaluation_performed=True,
        )
        second = build_criterion_result(
            criterion_id="K07",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("project_history",),
            professional_findings=("same object signal",),
            reason_codes=("POTENTIAL_DUPLICATE",),
            underlying_finding_keys=shared,
            evaluation_performed=True,
        )
        self.assertEqual(collapse_deduction_bases((first, second)), ("F1",))


class LaborAllocationTests(unittest.TestCase):
    def test_categories_do_not_overlap_and_balance_when_proven(self) -> None:
        allocation = allocate_labor(
            (
                _proven("A", 40, requested_category=CAT_RECOMMENDED),
                _proven("B", 60, requested_category=CAT_REJECTED),
            )
        )
        self.assertTrue(allocation.balance_applied)
        self.assertEqual(allocation.authoritative_total_man_minutes, 100)
        self.assertEqual(_bucket(allocation, CAT_RECOMMENDED), 40)
        self.assertEqual(_bucket(allocation, CAT_REJECTED), 60)
        identifiers = [bucket.operation_identifiers for bucket in allocation.buckets]
        flat = [operation_id for group in identifiers for operation_id in group]
        self.assertEqual(len(flat), len(set(flat)))
        self.assertFalse(allocation.acceptance_recommendation_emitted)
        self.assertFalse(allocation.payroll_entitlement_modified)

    def test_unknown_semantics_have_no_calculated_balance(self) -> None:
        allocation = allocate_labor(
            (
                ClaimedLaborLine(
                    operation_id="A",
                    raw_quantity=90,
                    raw_unit_label=LaborUnit.HOUR_FIELD_UNPROVEN.value,
                    semantics_authority=LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value,
                    requested_category=CAT_RECOMMENDED,
                ),
            )
        )
        self.assertFalse(allocation.balance_applied)
        self.assertIsNone(allocation.authoritative_total_man_minutes)
        self.assertEqual(allocation.raw_claimed_quantity, 90)
        self.assertTrue(
            all(bucket.authoritative_man_minutes is None for bucket in allocation.buckets)
        )
        self.assertEqual(allocation.allocation_readiness, "INSUFFICIENT")

    def test_missing_raw_quantity_is_not_a_factual_zero(self) -> None:
        allocation = allocate_labor(
            (
                ClaimedLaborLine(
                    operation_id="A",
                    raw_quantity=None,
                    raw_unit_label=LaborUnit.HOUR_FIELD_UNPROVEN.value,
                    semantics_authority=LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value,
                ),
            )
        )
        self.assertIsNone(allocation.raw_claimed_quantity)
        self.assertIsNone(allocation.authoritative_total_man_minutes)

    def test_idle_inside_the_fund_is_not_added_twice(self) -> None:
        allocation = allocate_labor(
            (
                _proven("WORK", 80, requested_category=CAT_RECOMMENDED),
                _proven(
                    "IDLE",
                    20,
                    is_idle=True,
                    idle_included_in_distributable_fund=True,
                ),
            )
        )
        self.assertEqual(_bucket(allocation, CAT_RECOMMENDED), 80)
        self.assertEqual(_bucket(allocation, "separately_validated_idle_labor"), 20)
        self.assertEqual(allocation.authoritative_total_man_minutes, 100)
        idle_ids = next(
            bucket.operation_identifiers
            for bucket in allocation.buckets
            if bucket.category == "separately_validated_idle_labor"
        )
        recommended_ids = next(
            bucket.operation_identifiers
            for bucket in allocation.buckets
            if bucket.category == CAT_RECOMMENDED
        )
        self.assertNotIn("IDLE", recommended_ids)
        self.assertEqual(idle_ids, ("IDLE",))

    def test_idle_outside_the_fund_is_excluded(self) -> None:
        allocation = allocate_labor(
            (
                _proven("WORK", 100, requested_category=CAT_RECOMMENDED),
                _proven(
                    "IDLE",
                    20,
                    is_idle=True,
                    idle_included_in_distributable_fund=False,
                ),
            )
        )
        self.assertEqual(allocation.authoritative_total_man_minutes, 100)
        self.assertEqual(_bucket(allocation, "separately_validated_idle_labor"), 0)
        self.assertEqual(allocation.excluded_idle_raw_quantity, 20)

    def test_same_finding_does_not_subtract_labor_twice(self) -> None:
        allocation = allocate_labor(
            (_proven("A", 100), _proven("B", 100)),
            (
                DeductionRequest("A", "F1", CAT_REJECTED),
                DeductionRequest("B", "F1", CAT_REJECTED),
                DeductionRequest("A", "F1", CAT_REJECTED),
            ),
        )
        self.assertEqual(_bucket(allocation, CAT_REJECTED), 100)
        self.assertEqual(_bucket(allocation, "unaudited_labor"), 100)
        self.assertEqual(allocation.authoritative_total_man_minutes, 200)
        self.assertEqual(allocation.deduction_bases, ("F1",))

    def test_composite_operation_is_not_split(self) -> None:
        allocation = allocate_labor(
            (
                _proven(
                    "MIX",
                    50,
                    is_composite=True,
                    composite_detail_supplied=False,
                    requested_category=CAT_REJECTED,
                ),
            ),
            (DeductionRequest("MIX", "F9", CAT_PENDING),),
        )
        self.assertEqual(_bucket(allocation, "unaudited_labor"), 50)
        self.assertEqual(_bucket(allocation, CAT_REJECTED), 0)
        self.assertEqual(_bucket(allocation, CAT_PENDING), 0)
        self.assertEqual(allocation.composite_unallocated_operation_ids, ("MIX",))

    def test_acceptance_percent_is_rejected(self) -> None:
        with self.assertRaises(ContractInvariantError):
            allocate_labor((_proven("A", 10),), acceptance_percent=0.5)


class ReadinessTests(unittest.TestCase):
    def test_facets_are_independent(self) -> None:
        readiness = assess_readiness(
            engineering_context=True,
            as_built_documentation=False,
        )
        self.assertEqual(
            readiness.engineering_context.status,
            ReadinessStatus.READY_WITHIN_STATED_LIMITS.value,
        )
        self.assertEqual(
            readiness.as_built_documentation.status,
            ReadinessStatus.INSUFFICIENT_DATA.value,
        )
        self.assertEqual(
            readiness.general_work_log_draft.status,
            ReadinessStatus.NOT_EVALUATED.value,
        )
        self.assertEqual(
            readiness.personal_labor_attribution.status,
            ReadinessStatus.NOT_EVALUATED.value,
        )
        self.assertEqual(
            readiness.payroll_input.status,
            ReadinessStatus.NOT_EVALUATED.value,
        )
        self.assertFalse(readiness.zeroes_productive_labor)

    def test_textual_localization_cannot_become_r2(self) -> None:
        spatial = assess_readiness(textual_localization=True).spatial_reconstruction
        self.assertEqual(spatial.level, ReconstructionLevel.R1.value)
        self.assertNotEqual(spatial.level, ReconstructionLevel.R2.value)

    def test_design_geometry_cannot_become_r3(self) -> None:
        spatial = assess_readiness(
            textual_localization=True,
            source_drawing_spatial_reference=True,
            element_geometry_reconstructed=True,
            design_geometry_only=True,
        ).spatial_reconstruction
        self.assertEqual(spatial.level, ReconstructionLevel.R2.value)

    def test_unreadiness_does_not_change_proven_labor(self) -> None:
        allocation = allocate_labor((_proven("A", 30, requested_category=CAT_RECOMMENDED),))
        readiness = assess_readiness(as_built_documentation=False, payroll_input=False)
        self.assertFalse(readiness.zeroes_productive_labor)
        self.assertEqual(allocation.authoritative_total_man_minutes, 30)


class V01CompatibilityTests(unittest.TestCase):
    def test_existing_professional_results_and_history_schema_stay_v01(self) -> None:
        audit_input = build_insulation_pipeline_fixture()
        before_input = audit_input.to_dict()
        assessment = assess_shift(audit_input, audit_id="v02-compat")
        before_s01 = assessment.s01.to_dict()
        before_s09 = assessment.s09.to_dict()
        foundation = derive_v02_foundation(audit_input)
        self.assertEqual(audit_input.to_dict(), before_input)
        self.assertEqual(assessment.s01.to_dict(), before_s01)
        self.assertEqual(assessment.s09.to_dict(), before_s09)
        self.assertEqual(assessment.s01.schema_version, ARTIFACT_SCHEMA_VERSION)
        self.assertEqual(assessment.s09.schema_version, S09_ARTIFACT_SCHEMA_VERSION)
        self.assertEqual(audit_input.schema_version, INPUT_SCHEMA_VERSION)
        self.assertEqual(HISTORY_SCHEMA_VERSION, "psaa_shift_audit_history.v0.1")
        record = build_history_record(
            audit_input,
            assessment.s01,
            persisted_at_utc="2026-12-09T00:00:00+00:00",
        )
        self.assertEqual(record.schema_version, HISTORY_SCHEMA_VERSION)
        self.assertNotIn("criterion_id", record.artifact_snapshot)
        self.assertEqual(foundation.schema_version, FOUNDATION_SCHEMA_VERSION)
        self.assertEqual(
            foundation.criteria.schema_version,
            CRITERION_RESULT_SCHEMA_VERSION,
        )
        self.assertEqual(
            foundation.labor_allocation.schema_version,
            LABOR_ALLOCATION_SCHEMA_VERSION,
        )
        self.assertEqual(foundation.readiness.schema_version, READINESS_SCHEMA_VERSION)
        self.assertFalse(foundation.acceptance_recommendation_emitted)
        self.assertIsNone(foundation.labor_allocation.authoritative_total_man_minutes)


class ProductionInputPreservationTests(unittest.TestCase):
    def test_unproven_hour_field_is_preserved_and_not_balanced(self) -> None:
        audit_input = ShiftAuditInput(
            schema_version=INPUT_SCHEMA_VERSION,
            source_kind="DAILY_PROGRESS_ACTIVE",
            project_code="PRJ",
            work_date="2026-11-01",
            shift_type="DAY",
            crew_id="CREW",
            crew_size=2,
            productive_hours_per_person=8,
            operations=(
                OperationLaborClaim(
                    operation_name="Монтаж",
                    claimed_labor_quantity=0.0,
                    labor_unit=LaborUnit.HOUR_FIELD_UNPROVEN,
                    source_record_ids=("rec-1",),
                ),
            ),
            labor_semantics_status="PARTIALLY_PROVEN",
            labor_semantics_note="unproven",
        )
        foundation = derive_v02_foundation(audit_input)
        allocation = foundation.labor_allocation
        self.assertEqual(
            allocation.semantics_authority,
            LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value,
        )
        self.assertEqual(allocation.raw_claimed_quantity, 0.0)
        self.assertIsNone(allocation.authoritative_total_man_minutes)
        self.assertIn("RAW_ZERO_PLACEHOLDER_NOT_AUTHORITATIVE", allocation.reason_codes)
        by_id = {item.criterion_id: item for item in foundation.criteria.results}
        self.assertEqual(by_id["K16"].evaluation_status, "INSUFFICIENT_DATA")
        self.assertEqual(by_id["K16"].defect_scope, DefectScope.SOURCE_WIDE.value)
        self.assertEqual(by_id["K13"].evaluation_status, "NOT_EVALUATED")
        self.assertEqual(by_id["K14"].evaluation_status, "NOT_EVALUATED")
        self.assertEqual(by_id["K15"].evaluation_status, "NOT_EVALUATED")
        self.assertEqual(foundation.readiness.spatial_reconstruction.level, None)


if __name__ == "__main__":
    unittest.main()
