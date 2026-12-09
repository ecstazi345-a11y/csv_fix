"""Partial labor acceptance recommendation. Process-local. Not managerial acceptance.

Reuses psaa.labor_recommendation_allocation.v0.2. Does not invent a fund,
split a shift total across operations, or treat a benchmark gap as accepted
and rejected hours.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

from agents.production_shift_auditor.contracts import INPUT_SCHEMA_VERSION, LaborUnit, ShiftAuditInput
from agents.production_shift_auditor.history_contracts import HISTORY_SCHEMA_VERSION
from agents.production_shift_auditor.v02_contracts import (
    CAT_IDLE,
    CAT_PENDING,
    CAT_RECOMMENDED,
    CAT_REJECTED,
    CAT_UNAUDITED,
    LABOR_CATEGORIES,
    ClaimedLaborLine,
    ContractInvariantError,
    LaborRecommendationAllocation,
    LaborSemanticsAuthority,
    allocate_labor,
)
from agents.production_shift_auditor.v02_criterion_evaluator import (
    JointCriterionExecution,
    run_joint_criterion_evaluation,
)


RECOMMENDATION_SCHEMA_VERSION = "psaa.partial_labor_recommendation.v0.2"
JOINT_PROFESSIONAL_SCHEMA_VERSION = "psaa.joint_professional_execution.v0.2"
POLICY_APPROVED = "APPROVED_PRODUCTION"
POLICY_DEMONSTRATION = "DEMONSTRATION_V01"
POLICY_ABSENT = "ABSENT"


@dataclass(frozen=True)
class LaborPart:
    """One identifiable labor part. A missing quantity stays missing."""

    operation_id: str
    quantity: Optional[float]
    semantics_authority: str
    shift_id: str = ""
    source_record_id: str = ""
    raw_unit_label: str = "man_minute"
    evaluated: bool = False
    checks_performed: bool = False
    evidence_sufficient: bool = False
    violation_established: bool = False
    violation_applies_to_part: bool = False
    policy_authority: str = POLICY_ABSENT
    finding_keys: tuple[str, ...] = ()
    criterion_ids: tuple[str, ...] = ()
    is_idle: bool = False
    idle_in_distributable_fund: bool = False
    idle_validated: bool = False
    distribution_proven: bool = True
    documentary_gap_only: bool = False
    potential_duplicate: bool = False
    k08_overrun: bool = False
    k08_estimated_quantity: Optional[float] = None
    k08_excess_quantity: Optional[float] = None
    unknown_ev: bool = False
    economic_exposure: Optional[float] = None
    exposure_finding_key: Optional[str] = None


@dataclass(frozen=True)
class PartDecision:
    operation_id: str
    category: str
    reason_codes: tuple[str, ...]
    finding_keys: tuple[str, ...]
    criterion_ids: tuple[str, ...]
    quantity: Optional[float]
    k08_estimated_quantity: Optional[float]
    k08_excess_quantity: Optional[float]
    justification_quantity: Optional[float]
    recommended_quantity: Optional[float]
    rejected_quantity: Optional[float]


@dataclass(frozen=True)
class PartialLaborRecommendation:
    schema_version: str
    allocation: LaborRecommendationAllocation
    decisions: tuple[PartDecision, ...]
    economic_exposure_by_finding: tuple[tuple[str, float], ...]
    human_acceptance_decision: str
    approved_labor_hours: Optional[float]
    managerial_acceptance_issued: bool
    payroll_entitlement_modified: bool
    payroll_write_performed: bool
    independent_labor_source_research_proven: bool
    independent_engineering_estimation_all_work_types_proven: bool
    managed_runtime_integration: bool
    durable_history_persisted: bool
    production_readiness_proven: bool
    input_schema_version: str
    history_schema_version: str

    def __post_init__(self) -> None:
        if self.human_acceptance_decision != "NOT_IN_SCOPE":
            raise ContractInvariantError("human acceptance decision is not changed")
        if self.approved_labor_hours is not None:
            raise ContractInvariantError("approved labor hours are not written")
        if self.managerial_acceptance_issued or self.payroll_entitlement_modified or self.payroll_write_performed:
            raise ContractInvariantError("recommendation is not acceptance, payroll, or a write")
        if (
            self.independent_labor_source_research_proven
            or self.independent_engineering_estimation_all_work_types_proven
            or self.managed_runtime_integration
            or self.durable_history_persisted
            or self.production_readiness_proven
        ):
            raise ContractInvariantError("those readiness claims are not proven in this increment")
        if self.allocation.acceptance_recommendation_emitted:
            raise ContractInvariantError("allocation contract does not emit managerial acceptance")

    def bucket(self, category: str) -> Optional[float]:
        for item in self.allocation.buckets:
            if item.category == category:
                return item.authoritative_man_minutes
        raise KeyError(category)


@dataclass(frozen=True)
class JointProfessionalExecution:
    schema_version: str
    criterion_execution: JointCriterionExecution
    recommendation: PartialLaborRecommendation
    joint_professional_execution: bool
    managed_runtime_integration: bool


def decide_labor_part(part: LaborPart) -> PartDecision:
    """One part, one category. Absence of a violation is not a positive recommendation."""

    reasons: list[str] = []
    if part.unknown_ev:
        reasons.append("UNKNOWN_EV_NOT_ABSENCE_OF_PRODUCTIVE_LABOR")
    if part.documentary_gap_only:
        reasons.append("DOCUMENTARY_GAP_DOES_NOT_ZERO_LABOR")
    if not part.distribution_proven:
        reasons.append("NO_FICTIONAL_OPERATION_SPLIT")
        category = CAT_UNAUDITED
    elif part.is_idle and part.idle_validated and part.idle_in_distributable_fund:
        reasons.append("VALIDATED_IDLE_INSIDE_FUND")
        category = CAT_IDLE
    elif part.is_idle and not part.idle_in_distributable_fund:
        reasons.append("IDLE_OUTSIDE_DISTRIBUTABLE_FUND")
        category = CAT_UNAUDITED
    elif part.is_idle:
        reasons.append("IDLE_NOT_VALIDATED")
        category = CAT_PENDING
    elif not part.evaluated or not part.checks_performed:
        reasons.append("PART_NOT_EVALUATED")
        category = CAT_UNAUDITED
    elif part.k08_overrun:
        reasons.append("K08_GAP_IS_NOT_ACCEPTED_OR_REJECTED_HOURS")
        category = CAT_PENDING
    elif part.potential_duplicate:
        reasons.append("POTENTIAL_DUPLICATE_NOT_PROVEN_DUPLICATE")
        category = CAT_PENDING
    elif part.violation_established and part.violation_applies_to_part:
        if part.policy_authority == POLICY_APPROVED:
            reasons.append("ESTABLISHED_VIOLATION_ON_THIS_PART")
            category = CAT_REJECTED
        else:
            reasons.append("NO_AUTHORITY_TO_REJECT")
            category = CAT_PENDING
    elif not part.evidence_sufficient:
        reasons.append("MISSING_EVIDENCE_IS_NOT_REJECTION")
        category = CAT_PENDING
    elif part.policy_authority != POLICY_APPROVED:
        reasons.append("DEMONSTRATION_POLICY_IS_NOT_POSITIVE_AUTHORITY")
        category = CAT_UNAUDITED
    else:
        reasons.append("POSITIVE_RECOMMENDATION_WITHIN_APPROVED_POLICY")
        category = CAT_RECOMMENDED
    if category not in LABOR_CATEGORIES:
        raise ContractInvariantError(category)
    proven = part.semantics_authority == LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value

    def _placed(matches: bool) -> Optional[float]:
        if not proven or part.quantity is None:
            return None
        return part.quantity if matches else 0.0

    return PartDecision(
        operation_id=part.operation_id,
        category=category,
        reason_codes=tuple(dict.fromkeys(reasons)),
        finding_keys=tuple(dict.fromkeys(part.finding_keys)),
        criterion_ids=part.criterion_ids,
        quantity=part.quantity,
        k08_estimated_quantity=part.k08_estimated_quantity,
        k08_excess_quantity=part.k08_excess_quantity,
        justification_quantity=part.quantity if category == CAT_PENDING and proven else None,
        recommended_quantity=_placed(category == CAT_RECOMMENDED),
        rejected_quantity=_placed(category == CAT_REJECTED),
    )


def recommend_partial_labor(
    parts: Sequence[LaborPart],
    *,
    declared_distributable_fund: Optional[float] = None,
) -> PartialLaborRecommendation:
    _reject_invalid_quantities(parts)
    decisions = tuple(decide_labor_part(part) for part in parts)
    lines = []
    for part, decision in zip(parts, decisions):
        outside = part.is_idle and not part.idle_in_distributable_fund
        lines.append(
            ClaimedLaborLine(
                operation_id=part.operation_id,
                raw_quantity=part.quantity,
                raw_unit_label=part.raw_unit_label,
                semantics_authority=part.semantics_authority,
                requested_category=None if outside else decision.category,
                is_idle=part.is_idle,
                idle_included_in_distributable_fund=part.idle_in_distributable_fund and part.idle_validated,
            )
        )
    allocation = allocate_labor(lines)
    if allocation.balance_applied and declared_distributable_fund is not None:
        if abs(float(allocation.authoritative_total_man_minutes) - float(declared_distributable_fund)) > 1e-9:
            raise ContractInvariantError("parts do not match the declared distributable fund")
    _assert_conservation(allocation)
    return PartialLaborRecommendation(
        schema_version=RECOMMENDATION_SCHEMA_VERSION,
        allocation=allocation,
        decisions=decisions,
        economic_exposure_by_finding=_exposure_once(parts),
        human_acceptance_decision="NOT_IN_SCOPE",
        approved_labor_hours=None,
        managerial_acceptance_issued=False,
        payroll_entitlement_modified=False,
        payroll_write_performed=False,
        independent_labor_source_research_proven=False,
        independent_engineering_estimation_all_work_types_proven=False,
        managed_runtime_integration=False,
        durable_history_persisted=False,
        production_readiness_proven=False,
        input_schema_version=INPUT_SCHEMA_VERSION,
        history_schema_version=HISTORY_SCHEMA_VERSION,
    )


def parts_from_shift(audit_input: ShiftAuditInput) -> tuple[LaborPart, ...]:
    """Keep v0.1 quantities raw. Do not promote them to authoritative man-minutes."""

    parts = []
    for index, operation in enumerate(audit_input.operations):
        authority = (
            LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN.value
            if operation.labor_unit is LaborUnit.HOUR_FIELD_UNPROVEN
            else LaborSemanticsAuthority.UNKNOWN.value
        )
        parts.append(
            LaborPart(
                operation_id=operation.source_record_ids[0] if operation.source_record_ids else f"operation-{index}",
                quantity=operation.claimed_labor_quantity,
                semantics_authority=authority,
                shift_id=audit_input.work_date,
                source_record_id=operation.source_record_ids[0] if operation.source_record_ids else "",
                raw_unit_label=operation.labor_unit.value,
                policy_authority=POLICY_DEMONSTRATION,
            )
        )
    return tuple(parts)


def run_joint_professional_execution(
    audit_input: ShiftAuditInput,
    parts: Optional[Sequence[LaborPart]] = None,
    **criterion_kwargs,
) -> JointProfessionalExecution:
    execution = run_joint_criterion_evaluation(audit_input, **criterion_kwargs)
    recommendation = recommend_partial_labor(
        tuple(parts) if parts is not None else parts_from_shift(audit_input)
    )
    return JointProfessionalExecution(
        schema_version=JOINT_PROFESSIONAL_SCHEMA_VERSION,
        criterion_execution=execution,
        recommendation=recommendation,
        joint_professional_execution=True,
        managed_runtime_integration=False,
    )


def _reject_invalid_quantities(parts: Sequence[LaborPart]) -> None:
    seen: set[str] = set()
    for part in parts:
        if part.operation_id in seen:
            raise ContractInvariantError("one labor part is allocated once")
        seen.add(part.operation_id)
        if part.quantity is not None and part.quantity < 0:
            raise ContractInvariantError("labor quantity cannot be negative")


def _assert_conservation(allocation: LaborRecommendationAllocation) -> None:
    if not allocation.balance_applied:
        if allocation.authoritative_total_man_minutes is not None:
            raise ContractInvariantError("unproven labor has no authoritative balance")
        return
    total = float(allocation.authoritative_total_man_minutes or 0.0)
    placed = 0.0
    seen: set[str] = set()
    for bucket in allocation.buckets:
        amount = float(bucket.authoritative_man_minutes or 0.0)
        if amount < -1e-9:
            raise ContractInvariantError("negative labor bucket")
        placed += amount
        overlap = seen.intersection(bucket.operation_identifiers)
        if overlap:
            raise ContractInvariantError("a labor part is in two categories")
        seen.update(bucket.operation_identifiers)
    if abs(placed - total) > 1e-9:
        raise ContractInvariantError("labor categories do not conserve the fund")


def _exposure_once(parts: Sequence[LaborPart]) -> tuple[tuple[str, float], ...]:
    found: dict[str, float] = {}
    for part in parts:
        key = part.exposure_finding_key
        if key is None or part.economic_exposure is None:
            continue
        if key in found and abs(found[key] - part.economic_exposure) > 1e-9:
            raise ContractInvariantError("one finding has one economic exposure")
        found.setdefault(key, part.economic_exposure)
    return tuple(found.items())
