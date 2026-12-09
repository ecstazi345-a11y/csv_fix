"""PSAA v0.2 professional criterion evaluator."""

from __future__ import annotations

import unittest

from agents.production_shift_auditor.contracts import (
    INPUT_SCHEMA_VERSION,
    ManagerialAcceptanceStatus,
)
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import HISTORY_SCHEMA_VERSION
from agents.production_shift_auditor.s04_execution_cost import (
    scenario_rate_1000_rub_per_man_hour,
)
from agents.production_shift_auditor.v02_contracts import (
    CRITERION_IDS,
    CriterionEvaluationStatus,
    LaborSemanticsAuthority,
)
from agents.production_shift_auditor.v02_criterion_evaluator import (
    DrawingRevisionEvidence,
    IndependentLaborReference,
    SpatialEvidence,
    WorkPermitRecord,
    compare_independent_labor,
    run_joint_criterion_evaluation,
)
from agents.production_shift_auditor.v02_terminology import (
    DISPLAY_LANGUAGE_ORDER,
    TERMS,
    display_name,
    term,
    terminology_registry_complete,
)


def _proven_reference(**overrides) -> IndependentLaborReference:
    payload = dict(
        operation_id="op-1",
        quantity=1.0,
        quantity_unit="operation",
        claimed_labor_hours=8.0,
        semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        unit_labor_hours=1.0,
        source_id="norm-independent",
        source_version="1",
        source_kind="APPROVED_COMPANY_NORM",
        applicability_proven=True,
        physical_unit_matches=True,
        cost_rate_per_man_hour=1000.0,
        cost_rate_currency="RUB",
    )
    payload.update(overrides)
    return IndependentLaborReference(**payload)


class CriteriaTests(unittest.TestCase):
    def test_identifiers_and_k12_follow_the_other_criteria(self) -> None:
        joint = run_joint_criterion_evaluation(build_insulation_pipeline_fixture())
        ids = tuple(item.criterion_id for item in joint.evaluation.criteria.results)
        self.assertEqual(ids, CRITERION_IDS)
        k12 = joint.evaluation.result("K12")
        self.assertEqual(
            k12.evaluated_inputs,
            tuple(identifier for identifier in CRITERION_IDS if identifier != "K12"),
        )
        self.assertNotIn(CriterionEvaluationStatus.PASS.value, joint.evaluation.criteria.statuses)
        self.assertNotEqual(k12.evaluation_status, CriterionEvaluationStatus.NOT_APPLICABLE.value)

    def test_missing_context_is_not_not_applicable_and_absence_is_not_fail(self) -> None:
        joint = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(applicability="PERMIT_REQUIREMENT_UNKNOWN"),
        )
        k01 = joint.evaluation.result("K01")
        self.assertEqual(k01.evaluation_status, CriterionEvaluationStatus.INSUFFICIENT_DATA.value)
        self.assertIn("PERMIT_REQUIREMENT_UNKNOWN", k01.reason_codes)
        self.assertNotEqual(k01.applicability, "NOT_APPLICABLE")
        self.assertFalse(joint.evaluation.work_authorization_issued)

    def test_shared_finding_is_one_deduction_basis(self) -> None:
        joint = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(
                applicability="PERMIT_APPLICABILITY_VERIFIED",
                number="PTW-1",
                authorized_work_type="COLD_WORK",
                claimed_work_type="HOT_WORK",
                valid_from="2026-10-01",
                valid_to="2026-10-31",
                status="ACTIVE",
                document_reference="doc-1",
                work_date="2026-10-09",
            ),
            labor_references=(_proven_reference(),),
        )
        self.assertEqual(
            joint.evaluation.deduction_bases.count("labor-justification:op-1:norm-independent"),
            1,
        )
        minutes = [
            labor.authoritative_man_minutes
            for result in joint.evaluation.criteria.results
            for labor in result.affected_labor
            if labor.deduction_basis_key == "labor-justification:op-1:norm-independent"
        ]
        self.assertEqual(minutes, [420.0])
        self.assertIn("permit-work-type-conflict", joint.evaluation.result("K12").underlying_finding_keys)
        self.assertEqual(
            joint.evaluation.deduction_bases.count("permit-work-type-conflict"),
            1,
        )


class PermitTests(unittest.TestCase):
    def test_permit_is_not_a_work_assignment_and_missing_document_is_not_a_violation(self) -> None:
        self.assertNotEqual(term("Work_Permit_Number").technical_identifier, "Work_Assignment_ID")
        joint = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(applicability="PERMIT_REQUIRED_INFORMATION_MISSING"),
        )
        k01 = joint.evaluation.result("K01")
        self.assertNotEqual(k01.evaluation_status, CriterionEvaluationStatus.FAIL.value)
        self.assertIn("PERMIT_DOCUMENT_ABSENCE_NOT_A_VIOLATION", k01.reason_codes)
        self.assertFalse(joint.evaluation.work_authorization_issued)

    def test_confirmed_work_type_conflict_is_escalated_without_authorization(self) -> None:
        joint = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(
                applicability="PERMIT_CONFIRMED_CONFLICT",
                number="PTW-2",
                authorized_work_type="COLD_WORK",
                claimed_work_type="HOT_WORK",
                valid_from="2026-10-01",
                valid_to="2026-10-31",
                status="ACTIVE",
                document_reference="doc-2",
                work_date="2026-10-09",
            ),
        )
        k02 = joint.evaluation.result("K02")
        self.assertEqual(k02.evaluation_status, CriterionEvaluationStatus.FAIL.value)
        self.assertIn("PERMIT_WORK_TYPE_CONFLICT", k02.reason_codes)
        self.assertFalse(joint.evaluation.work_authorization_issued)
        self.assertFalse(joint.evaluation.managerial_acceptance_issued)

    def test_validity_window_is_checked_when_dates_are_sufficient(self) -> None:
        inside = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(
                applicability="PERMIT_APPLICABILITY_VERIFIED",
                number="PTW-3",
                authorized_work_type="COLD_WORK",
                claimed_work_type="COLD_WORK",
                valid_from="2026-10-01",
                valid_to="2026-10-31",
                status="ACTIVE",
                document_reference="doc-3",
                work_date="2026-10-09",
            ),
        )
        self.assertIn("PERMIT_DATE_COVERS_WORK_DATE", inside.evaluation.result("K05").reason_codes)
        self.assertNotIn(
            "PERMIT_OUTSIDE_VALID_PERIOD",
            inside.evaluation.result("K05").reason_codes,
        )
        outside = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            permit=WorkPermitRecord(
                applicability="PERMIT_APPLICABILITY_VERIFIED",
                number="PTW-4",
                authorized_work_type="COLD_WORK",
                claimed_work_type="COLD_WORK",
                valid_from="2026-10-01",
                valid_to="2026-10-08",
                status="ACTIVE",
                document_reference="doc-4",
                work_date="2026-10-09",
            ),
        )
        self.assertEqual(
            outside.evaluation.result("K05").evaluation_status,
            CriterionEvaluationStatus.FAIL.value,
        )
        self.assertIn("PERMIT_OUTSIDE_VALID_PERIOD", outside.evaluation.result("K05").reason_codes)
        self.assertFalse(outside.evaluation.work_authorization_issued)


class TerminologyTests(unittest.TestCase):
    def test_registry_order_and_stable_identifiers(self) -> None:
        self.assertEqual(DISPLAY_LANGUAGE_ORDER, ("ru", "en", "zh_cn"))
        self.assertTrue(terminology_registry_complete())
        spatial = term("Spatial_Reference")
        self.assertEqual(
            spatial.display_lines(),
            (
                "Пространственная разметка на рабочей документации",
                "Spatial Markup on Construction Drawings",
                "施工图空间定位标注",
                "Spatial_Reference",
            ),
        )
        identifiers = [item.technical_identifier for item in TERMS]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        for identifier in ("K08", "Work_Permit_Required", "S11", "B03"):
            item = term(identifier)
            self.assertEqual(
                (display_name(identifier, "ru"), display_name(identifier, "en"), display_name(identifier, "zh_cn")),
                (item.ru, item.en, item.zh_cn),
            )

    def test_display_language_does_not_change_the_calculation(self) -> None:
        reference = _proven_reference()
        first = compare_independent_labor(reference)
        _ = display_name("K08", "zh_cn")
        second = compare_independent_labor(reference)
        self.assertEqual(first.variance_hours, second.variance_hours)
        self.assertEqual(first.ratio, 8.0)
        self.assertNotEqual(display_name("K08", "zh_cn"), "K08")


class LaborAssessmentTests(unittest.TestCase):
    def test_eight_hours_against_one_hour_reference(self) -> None:
        math = compare_independent_labor(_proven_reference())
        self.assertEqual(math.estimated_hours, 1.0)
        self.assertEqual(math.variance_hours, 7.0)
        self.assertEqual(math.ratio, 8.0)
        self.assertEqual(math.variance_percent, 700.0)
        self.assertEqual(math.economic_exposure, 7000.0)
        self.assertEqual(math.exposure_currency, "RUB")
        self.assertTrue(math.exposure_is_scenario)
        self.assertEqual(math.rejected_hours_assigned, 0.0)
        self.assertIsNone(math.recommended_hours_assigned)

    def test_range_excess_uses_the_upper_bound(self) -> None:
        math = compare_independent_labor(
            _proven_reference(lower_unit_labor_hours=0.5, upper_unit_labor_hours=2.0)
        )
        self.assertEqual(math.lower_hours, 0.5)
        self.assertEqual(math.upper_hours, 2.0)
        self.assertEqual(math.excess_hours, 6.0)
        self.assertEqual(math.economic_exposure, 6000.0)

    def test_missing_or_unusable_reference_does_not_pass_or_invent_cost(self) -> None:
        missing = run_joint_criterion_evaluation(build_insulation_pipeline_fixture())
        self.assertNotEqual(
            missing.evaluation.result("K08").evaluation_status,
            CriterionEvaluationStatus.PASS.value,
        )
        self.assertIn("BENCHMARK_ABSENT", missing.evaluation.result("K08").reason_codes)
        incomparable = compare_independent_labor(_proven_reference(physical_unit_matches=False))
        self.assertFalse(incomparable.calculated)
        self.assertIsNone(incomparable.variance_hours)
        unproven = compare_independent_labor(
            _proven_reference(semantics_authority=LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value)
        )
        self.assertFalse(unproven.calculated)
        self.assertIsNone(unproven.economic_exposure)
        no_rate = compare_independent_labor(_proven_reference(cost_rate_per_man_hour=None))
        self.assertIsNone(no_rate.economic_exposure)
        self.assertNotEqual(no_rate.economic_exposure, 0)
        self.assertIn("RATE_ABSENT", no_rate.reason_codes)
        self.assertEqual(no_rate.rejected_hours_assigned, 0.0)
        derived = compare_independent_labor(_proven_reference(derived_from_claim_under_review=True))
        self.assertFalse(derived.calculated)
        self.assertIn("BENCHMARK_DERIVED_FROM_CLAIM", derived.reason_codes)
        included = compare_independent_labor(_proven_reference(included_auxiliary_hours=5.0))
        self.assertEqual(included.estimated_hours, 1.0)
        zero = compare_independent_labor(_proven_reference(unit_labor_hours=0.0))
        self.assertIsNone(zero.ratio)
        self.assertIn("ZERO_DENOMINATOR_NO_RATIO", zero.reason_codes)


class FixtureCompatibilityTests(unittest.TestCase):
    def test_control_shift_and_v01_contracts_stay_unchanged(self) -> None:
        joint = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            cost_rates=(scenario_rate_1000_rub_per_man_hour(),),
        )
        assessment = joint.assessment
        self.assertEqual(len(assessment.audit_input.operations), 11)
        self.assertEqual(assessment.s01.s01_metrics.claimed_total_man_minutes, 1425.0)
        self.assertEqual(assessment.s01.s01_metrics.target_fund_man_minutes, 1440.0)
        self.assertEqual(assessment.s01.s01_metrics.absolute_deviation_man_minutes, 15.0)
        self.assertEqual(
            assessment.s04.cost_conservation.total_calculated_direct_labor_cost_exact,
            "23750.0000",
        )
        self.assertEqual(assessment.s12.shift_summary.unit_labor_observation_count, 2)
        self.assertEqual(assessment.s12.shift_summary.knowledge_candidate_count, 3)
        self.assertEqual(assessment.s12.shift_summary.verified_knowledge_count, 0)
        self.assertEqual(assessment.s12.shift_summary.approved_labor_norm_count, 0)
        self.assertEqual(
            assessment.s01.managerial_acceptance_status,
            ManagerialAcceptanceStatus.NOT_IN_SCOPE,
        )
        self.assertEqual(joint.evaluation.input_schema_version, INPUT_SCHEMA_VERSION)
        self.assertEqual(joint.evaluation.history_schema_version, HISTORY_SCHEMA_VERSION)
        self.assertTrue(joint.joint_invocation)
        self.assertFalse(joint.managed_runtime_integration)
        self.assertFalse(joint.evaluation.partial_labor_acceptance_algorithm_implemented)
        self.assertFalse(joint.evaluation.durable_history_persisted)
        self.assertFalse(joint.evaluation.production_readiness_proven)

    def test_revision_and_geometry_limits(self) -> None:
        future = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            drawing_revision=DrawingRevisionEvidence(
                document_code="RD-1",
                revision="C",
                release_status="ISSUED",
                effective_date="2026-12-01",
                work_date="2026-10-09",
            ),
            spatial_evidence=SpatialEvidence(design_geometry_only=True),
        )
        self.assertEqual(
            future.evaluation.result("K13").evaluation_status,
            CriterionEvaluationStatus.FAIL.value,
        )
        self.assertNotEqual(
            future.evaluation.result("K14").evaluation_status,
            CriterionEvaluationStatus.PASS.value,
        )
        text_only = run_joint_criterion_evaluation(
            build_insulation_pipeline_fixture(),
            spatial_evidence=SpatialEvidence(textual_localization=True),
        )
        self.assertIn(
            "TEXTUAL_LOCALIZATION_NOT_GEOMETRY",
            text_only.evaluation.result("K14").reason_codes,
        )


if __name__ == "__main__":
    unittest.main()
