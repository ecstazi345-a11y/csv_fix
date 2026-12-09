"""Partial labor acceptance recommendation."""

from __future__ import annotations

import unittest

from agents.production_shift_auditor.contracts import INPUT_SCHEMA_VERSION, ManagerialAcceptanceStatus
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import HISTORY_SCHEMA_VERSION
from agents.production_shift_auditor.s04_execution_cost import scenario_rate_1000_rub_per_man_hour
from agents.production_shift_auditor.v02_contracts import (
    CAT_IDLE,
    CAT_PENDING,
    CAT_RECOMMENDED,
    CAT_REJECTED,
    CAT_UNAUDITED,
    ContractInvariantError,
    LaborSemanticsAuthority,
)
from agents.production_shift_auditor.v02_labor_recommendation import (
    POLICY_APPROVED,
    POLICY_DEMONSTRATION,
    LaborPart,
    recommend_partial_labor,
    run_joint_professional_execution,
)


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


class AllocationTests(unittest.TestCase):
    def test_known_fund_uses_every_category_once(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part("A", 40),
                _part("B", 20, evidence_sufficient=False),
                _part("C", 10, violation_established=True, violation_applies_to_part=True),
                _part("D", 15, is_idle=True, idle_in_distributable_fund=True, idle_validated=True),
                _part("E", 15, evaluated=False, checks_performed=False),
            ),
            declared_distributable_fund=100,
        )
        self.assertEqual(recommendation.bucket(CAT_RECOMMENDED), 40)
        self.assertEqual(recommendation.bucket(CAT_PENDING), 20)
        self.assertEqual(recommendation.bucket(CAT_REJECTED), 10)
        self.assertEqual(recommendation.bucket(CAT_IDLE), 15)
        self.assertEqual(recommendation.bucket(CAT_UNAUDITED), 15)
        self.assertEqual(recommendation.allocation.authoritative_total_man_minutes, 100)
        self.assertTrue(recommendation.decisions[0].reason_codes)

    def test_positive_recommendation_requires_approved_authority(self) -> None:
        approved = recommend_partial_labor((_part("A", 30),))
        self.assertEqual(approved.bucket(CAT_RECOMMENDED), 30)
        self.assertIn("POSITIVE_RECOMMENDATION_WITHIN_APPROVED_POLICY", approved.decisions[0].reason_codes)
        demonstration = recommend_partial_labor((_part("A", 30, policy_authority=POLICY_DEMONSTRATION),))
        self.assertEqual(demonstration.bucket(CAT_RECOMMENDED), 0)
        self.assertEqual(demonstration.bucket(CAT_UNAUDITED), 30)

    def test_one_operation_violation_does_not_zero_the_rest(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part("GOOD", 50),
                _part("BAD", 10, violation_established=True, violation_applies_to_part=True),
            )
        )
        self.assertEqual(recommendation.bucket(CAT_RECOMMENDED), 50)
        self.assertEqual(recommendation.bucket(CAT_REJECTED), 10)

    def test_missing_evidence_is_pending_not_rejected(self) -> None:
        recommendation = recommend_partial_labor((_part("A", 12, evidence_sufficient=False),))
        self.assertEqual(recommendation.bucket(CAT_PENDING), 12)
        self.assertEqual(recommendation.bucket(CAT_REJECTED), 0)
        self.assertIn("MISSING_EVIDENCE_IS_NOT_REJECTION", recommendation.decisions[0].reason_codes)

    def test_unknown_semantics_have_no_authoritative_balance(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part(
                    "A",
                    8,
                    semantics_authority=LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value,
                ),
            )
        )
        self.assertIsNone(recommendation.allocation.authoritative_total_man_minutes)
        self.assertFalse(recommendation.allocation.balance_applied)
        self.assertTrue(all(recommendation.bucket(category) is None for category in (
            CAT_RECOMMENDED, CAT_PENDING, CAT_REJECTED, CAT_IDLE, CAT_UNAUDITED
        )))
        self.assertEqual(recommendation.allocation.raw_claimed_quantity, 8)
        self.assertIsNone(recommendation.decisions[0].recommended_quantity)

    def test_undistributed_shift_fund_is_not_split(self) -> None:
        recommendation = recommend_partial_labor(
            (_part("SHIFT", 100, distribution_proven=False),),
            declared_distributable_fund=100,
        )
        self.assertEqual(len(recommendation.decisions), 1)
        self.assertEqual(recommendation.bucket(CAT_UNAUDITED), 100)
        self.assertIn("NO_FICTIONAL_OPERATION_SPLIT", recommendation.decisions[0].reason_codes)

    def test_one_finding_is_counted_once(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part(
                    "A",
                    30,
                    finding_keys=("finding-1", "finding-1"),
                    criterion_ids=("K02", "K08"),
                    evidence_sufficient=False,
                    exposure_finding_key="finding-1",
                    economic_exposure=7000,
                ),
                _part(
                    "B",
                    10,
                    evidence_sufficient=False,
                    exposure_finding_key="finding-1",
                    economic_exposure=7000,
                ),
            )
        )
        self.assertEqual(recommendation.decisions[0].finding_keys, ("finding-1",))
        self.assertEqual(recommendation.bucket(CAT_PENDING), 40)
        self.assertEqual(recommendation.economic_exposure_by_finding, (("finding-1", 7000.0),))

    def test_potential_duplicate_is_not_a_proven_duplicate(self) -> None:
        recommendation = recommend_partial_labor((_part("A", 18, potential_duplicate=True),))
        self.assertEqual(recommendation.bucket(CAT_PENDING), 18)
        self.assertEqual(recommendation.bucket(CAT_REJECTED), 0)
        self.assertIn("POTENTIAL_DUPLICATE_NOT_PROVEN_DUPLICATE", recommendation.decisions[0].reason_codes)

    def test_idle_inside_the_fund_is_not_added_to_idle_outside_it(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part("WORK", 80),
                _part("IN", 20, is_idle=True, idle_in_distributable_fund=True, idle_validated=True),
                _part("OUT", 10, is_idle=True, idle_in_distributable_fund=False, idle_validated=True),
            ),
            declared_distributable_fund=100,
        )
        self.assertEqual(recommendation.bucket(CAT_IDLE), 20)
        self.assertEqual(recommendation.bucket(CAT_RECOMMENDED), 80)
        self.assertEqual(recommendation.allocation.excluded_idle_raw_quantity, 10)
        self.assertEqual(recommendation.allocation.authoritative_total_man_minutes, 100)

    def test_benchmark_gap_does_not_accept_one_hour_and_reject_seven(self) -> None:
        recommendation = recommend_partial_labor(
            (
                _part(
                    "OP",
                    8,
                    k08_overrun=True,
                    k08_estimated_quantity=1,
                    k08_excess_quantity=7,
                ),
            )
        )
        decision = recommendation.decisions[0]
        self.assertEqual(recommendation.bucket(CAT_PENDING), 8)
        self.assertEqual(recommendation.bucket(CAT_RECOMMENDED), 0)
        self.assertEqual(recommendation.bucket(CAT_REJECTED), 0)
        self.assertEqual(decision.k08_estimated_quantity, 1)
        self.assertEqual(decision.k08_excess_quantity, 7)
        self.assertEqual(decision.justification_quantity, 8)
        self.assertEqual(decision.recommended_quantity, 0)
        self.assertEqual(decision.rejected_quantity, 0)

    def test_unknown_ev_and_documentary_gap_do_not_zero_supported_labor(self) -> None:
        recommendation = recommend_partial_labor(
            (_part("A", 25, unknown_ev=True, documentary_gap_only=True),)
        )
        self.assertEqual(recommendation.bucket(CAT_RECOMMENDED), 25)
        self.assertIn("UNKNOWN_EV_NOT_ABSENCE_OF_PRODUCTIVE_LABOR", recommendation.decisions[0].reason_codes)
        self.assertIn("DOCUMENTARY_GAP_DOES_NOT_ZERO_LABOR", recommendation.decisions[0].reason_codes)

    def test_conservation_rejects_a_negative_or_a_repeated_part(self) -> None:
        with self.assertRaises(ContractInvariantError):
            recommend_partial_labor((_part("A", -1),))
        with self.assertRaises(ContractInvariantError):
            recommend_partial_labor((_part("A", 10), _part("A", 5)))
        with self.assertRaises(ContractInvariantError):
            recommend_partial_labor((_part("A", 10),), declared_distributable_fund=11)

    def test_human_decision_is_not_created(self) -> None:
        recommendation = recommend_partial_labor((_part("A", 10),))
        self.assertEqual(recommendation.human_acceptance_decision, "NOT_IN_SCOPE")
        self.assertIsNone(recommendation.approved_labor_hours)
        self.assertFalse(recommendation.managerial_acceptance_issued)
        self.assertFalse(recommendation.payroll_write_performed)
        self.assertFalse(recommendation.allocation.acceptance_recommendation_emitted)


class JointTests(unittest.TestCase):
    def test_joint_execution_preserves_the_v01_control_shift(self) -> None:
        joint = run_joint_professional_execution(
            build_insulation_pipeline_fixture(),
            cost_rates=(scenario_rate_1000_rub_per_man_hour(),),
        )
        assessment = joint.criterion_execution.assessment
        self.assertTrue(joint.joint_professional_execution)
        self.assertFalse(joint.managed_runtime_integration)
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
        self.assertEqual(assessment.s01.managerial_acceptance_status, ManagerialAcceptanceStatus.NOT_IN_SCOPE)
        self.assertIsNone(joint.recommendation.allocation.authoritative_total_man_minutes)
        self.assertEqual(joint.recommendation.input_schema_version, INPUT_SCHEMA_VERSION)
        self.assertEqual(joint.recommendation.history_schema_version, HISTORY_SCHEMA_VERSION)
        self.assertFalse(joint.recommendation.independent_labor_source_research_proven)
        self.assertEqual(len(joint.criterion_execution.evaluation.criteria.results), 16)


if __name__ == "__main__":
    unittest.main()
