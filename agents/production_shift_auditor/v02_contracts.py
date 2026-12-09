"""PSAA v0.2 contract foundation.

Additive professional contracts for criterion results, labor recommendation
allocation, and production-information readiness.

Does not modify v0.1 skill engines, ShiftAuditArtifact, or
psaa_shift_audit_history.v0.1. Does not emit managerial acceptance, a
criterion average, or a payroll entitlement.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Sequence

from agents.production_shift_auditor.contracts import LaborUnit, ShiftAuditInput


CRITERION_RESULT_SCHEMA_VERSION = "psaa.acceptance_criterion_result.v0.2"
LABOR_ALLOCATION_SCHEMA_VERSION = "psaa.labor_recommendation_allocation.v0.2"
READINESS_SCHEMA_VERSION = "psaa.production_information_readiness.v0.2"
FOUNDATION_SCHEMA_VERSION = "psaa.v02_foundation.v0.2"

CRITERION_IDS: tuple[str, ...] = (
    "K01",
    "K02",
    "K03",
    "K04",
    "K05",
    "K06",
    "K07",
    "K08",
    "K09",
    "K10",
    "K11",
    "K12",
    "K13",
    "K14",
    "K15",
    "K16",
)

LABOR_SEMANTICS_CRITERIA: frozenset[str] = frozenset({"K06", "K12", "K16"})

CAT_RECOMMENDED = "recommended_labor"
CAT_PENDING = "pending_justification_labor"
CAT_REJECTED = "rejected_claim_labor"
CAT_IDLE = "separately_validated_idle_labor"
CAT_UNAUDITED = "unaudited_labor"
LABOR_CATEGORIES: tuple[str, ...] = (
    CAT_RECOMMENDED,
    CAT_PENDING,
    CAT_REJECTED,
    CAT_IDLE,
    CAT_UNAUDITED,
)

MISSING_DATA_REASON_CODES: frozenset[str] = frozenset(
    {
        "DATA_ABSENT",
        "INPUT_MISSING",
        "CHECK_NOT_RUN",
        "EVIDENCE_ABSENT",
        "LABOR_SEMANTICS_NOT_AUTHORITATIVE",
        "FULL_CRITERION_ALGORITHM_NOT_IN_THIS_INCREMENT",
        "PERMIT_REQUIREMENT_UNKNOWN",
        "PERMIT_INFORMATION_MISSING",
        "PERMIT_DOCUMENT_ABSENCE_NOT_A_VIOLATION",
        "BENCHMARK_ABSENT",
        "BENCHMARK_NOT_COMPARABLE",
        "BENCHMARK_DERIVED_FROM_CLAIM",
        "RATE_ABSENT",
        "ZERO_DENOMINATOR_NO_RATIO",
        "REVISION_ABSENT",
        "HISTORY_UNAVAILABLE",
        "PHYSICAL_QUANTITY_UNVERIFIED",
        "PRODUCTION_RULE_ABSENT",
        "PERSONAL_ATTRIBUTION_ABSENT",
        "DOCUMENTATION_CONTEXT_ABSENT",
        "PARTIAL_LABOR_ALLOCATION_NOT_IN_THIS_INCREMENT",
        "SCENARIO_NOT_ACTUAL_COST",
        "HOUR_FIELD_UNPROVEN",
        "UNKNOWN_EV_NOT_ZERO",
        "IDLE_FIELDS_NOT_SUMMED",
        "TEXTUAL_LOCALIZATION_NOT_GEOMETRY",
        "DRAWING_REFERENCE_ABSENT",
        "EVIDENCE_AUTHORITY_NOT_RAISED",
        "MTR_CONTEXT_ABSENT",
        "REWORK_CYCLE_UNSTATED",
        "CREW_MEMBER_IDENTITY_ABSENT",
        "PROJECT_HISTORY_INCOMPLETE",
    }
)


class ContractInvariantError(ValueError):
    """Raised when a v0.2 contract would state more than the evidence allows."""


class CriterionEvaluationStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    NOT_EVALUATED = "NOT_EVALUATED"


class DefectScope(str, Enum):
    NONE = "NONE"
    SOURCE_WIDE = "SOURCE_WIDE"
    OPERATION_SPECIFIC = "OPERATION_SPECIFIC"


class LaborSemanticsAuthority(str, Enum):
    MAN_MINUTE_PROVEN = "MAN_MINUTE_PROVEN"
    HOUR_FIELD_UNPROVEN = "HOUR_FIELD_UNPROVEN"
    UNKNOWN = "UNKNOWN"
    INCOMPATIBLE = "INCOMPATIBLE"


class AllocationReadiness(str, Enum):
    READY_FOR_BALANCE = "READY_FOR_BALANCE"
    INSUFFICIENT = "INSUFFICIENT"


class ReadinessStatus(str, Enum):
    NOT_EVALUATED = "NOT_EVALUATED"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    READY_WITHIN_STATED_LIMITS = "READY_WITHIN_STATED_LIMITS"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class ReconstructionLevel(str, Enum):
    R1 = "R1"
    R2 = "R2"
    R3 = "R3"


@dataclass(frozen=True)
class AffectedLaborRef:
    """Labor touched by a criterion. Not an authorized man-hour quantity."""

    operation_identifier: str
    raw_quantity: Optional[float]
    raw_unit_label: str
    semantics_authority: str
    authoritative_man_minutes: Optional[float]
    deduction_basis_key: Optional[str]


@dataclass(frozen=True)
class AcceptanceCriterionResult:
    schema_version: str
    criterion_id: str
    applicability: str
    evaluation_status: str
    evaluated_inputs: tuple[str, ...]
    professional_findings: tuple[str, ...]
    evidence_authority: str
    source_references: tuple[str, ...]
    affected_operation_identifiers: tuple[str, ...]
    affected_labor: tuple[AffectedLaborRef, ...]
    blocking_conditions: tuple[str, ...]
    reason_codes: tuple[str, ...]
    required_action: Optional[str]
    suggested_responsible_role: Optional[str]
    defect_scope: str
    underlying_finding_keys: tuple[str, ...]


@dataclass(frozen=True)
class CriterionRegister:
    """Stable K01–K16 register. Has no acceptance score."""

    schema_version: str
    results: tuple[AcceptanceCriterionResult, ...]

    def __post_init__(self) -> None:
        ids = tuple(item.criterion_id for item in self.results)
        if ids != CRITERION_IDS:
            raise ContractInvariantError(
                f"criterion register must be exactly {CRITERION_IDS}, got {ids}"
            )
        if any(item.schema_version != CRITERION_RESULT_SCHEMA_VERSION for item in self.results):
            raise ContractInvariantError("mixed criterion schema versions")

    @property
    def statuses(self) -> tuple[str, ...]:
        return tuple(item.evaluation_status for item in self.results)


@dataclass(frozen=True)
class ClaimedLaborLine:
    operation_id: str
    raw_quantity: Optional[float]
    raw_unit_label: str
    semantics_authority: str
    requested_category: Optional[str] = None
    is_composite: bool = False
    composite_detail_supplied: bool = False
    is_idle: bool = False
    idle_included_in_distributable_fund: bool = False


@dataclass(frozen=True)
class DeductionRequest:
    operation_id: str
    underlying_finding_key: str
    category: str


@dataclass(frozen=True)
class LaborBucket:
    category: str
    authoritative_man_minutes: Optional[float]
    operation_identifiers: tuple[str, ...]
    underlying_finding_keys: tuple[str, ...]


@dataclass(frozen=True)
class LaborRecommendationAllocation:
    schema_version: str
    semantics_authority: str
    raw_claimed_quantity: Optional[float]
    raw_unit_label: Optional[str]
    authoritative_total_man_minutes: Optional[float]
    allocation_readiness: str
    balance_applied: bool
    idle_included_in_source_fund: bool
    buckets: tuple[LaborBucket, ...]
    deduction_bases: tuple[str, ...]
    composite_unallocated_operation_ids: tuple[str, ...]
    excluded_idle_raw_quantity: Optional[float]
    preserved_lines: tuple[ClaimedLaborLine, ...]
    reason_codes: tuple[str, ...]
    acceptance_recommendation_emitted: bool = False
    payroll_entitlement_modified: bool = False

    def __post_init__(self) -> None:
        if self.acceptance_recommendation_emitted:
            raise ContractInvariantError(
                "this increment does not emit an acceptance recommendation"
            )
        if self.payroll_entitlement_modified:
            raise ContractInvariantError("labor allocation does not change pay entitlement")
        categories = tuple(bucket.category for bucket in self.buckets)
        if categories != LABOR_CATEGORIES:
            raise ContractInvariantError("labor buckets must be the five canonical categories")
        seen: set[str] = set()
        for bucket in self.buckets:
            overlap = seen.intersection(bucket.operation_identifiers)
            if overlap:
                raise ContractInvariantError(
                    f"labor categories overlap on {sorted(overlap)}"
                )
            seen.update(bucket.operation_identifiers)
        if self.balance_applied:
            if self.authoritative_total_man_minutes is None:
                raise ContractInvariantError("applied balance requires an authoritative total")
            parts = [bucket.authoritative_man_minutes for bucket in self.buckets]
            if any(part is None for part in parts):
                raise ContractInvariantError("applied balance requires every category")
            if abs(float(sum(parts)) - float(self.authoritative_total_man_minutes)) > 1e-9:
                raise ContractInvariantError("labor categories do not balance to the total")
        else:
            if self.authoritative_total_man_minutes is not None:
                raise ContractInvariantError(
                    "unknown semantics cannot carry an authoritative total"
                )
            if any(bucket.authoritative_man_minutes is not None for bucket in self.buckets):
                raise ContractInvariantError(
                    "unproven labor cannot be allocated as man-minutes"
                )


@dataclass(frozen=True)
class ReadinessFacet:
    facet_id: str
    status: str
    reason_codes: tuple[str, ...] = ()


@dataclass(frozen=True)
class SpatialReconstructionAssessment:
    status: str
    level: Optional[str]
    reason_codes: tuple[str, ...]


@dataclass(frozen=True)
class ProductionInformationReadiness:
    schema_version: str
    engineering_context: ReadinessFacet
    spatial_reconstruction: SpatialReconstructionAssessment
    general_work_log_draft: ReadinessFacet
    as_built_documentation: ReadinessFacet
    personal_labor_attribution: ReadinessFacet
    payroll_input: ReadinessFacet
    zeroes_productive_labor: bool = False

    def __post_init__(self) -> None:
        if self.zeroes_productive_labor:
            raise ContractInvariantError(
                "documentary unreadiness does not zero productive labor"
            )
        if self.spatial_reconstruction.level == ReconstructionLevel.R2.value:
            if "SOURCE_DRAWING_SPATIAL_REFERENCE" not in self.spatial_reconstruction.reason_codes:
                raise ContractInvariantError("R2 requires a source-drawing spatial reference")
        if self.spatial_reconstruction.level == ReconstructionLevel.R3.value:
            if "ELEMENT_GEOMETRY_RECONSTRUCTED" not in self.spatial_reconstruction.reason_codes:
                raise ContractInvariantError(
                    "R3 requires reconstructed element geometry, not design geometry alone"
                )


@dataclass(frozen=True)
class V02Foundation:
    schema_version: str
    criteria: CriterionRegister
    labor_allocation: LaborRecommendationAllocation
    readiness: ProductionInformationReadiness
    acceptance_recommendation_emitted: bool = False

    def __post_init__(self) -> None:
        if self.acceptance_recommendation_emitted:
            raise ContractInvariantError(
                "foundation does not emit an acceptance recommendation"
            )


def build_criterion_result(
    *,
    criterion_id: str,
    applicability: str,
    evaluation_status: str,
    evaluated_inputs: Sequence[str] = (),
    professional_findings: Sequence[str] = (),
    evidence_authority: str = "NOT_ESTABLISHED",
    source_references: Sequence[str] = (),
    affected_operation_identifiers: Sequence[str] = (),
    affected_labor: Sequence[AffectedLaborRef] = (),
    blocking_conditions: Sequence[str] = (),
    reason_codes: Sequence[str] = (),
    required_action: Optional[str] = None,
    suggested_responsible_role: Optional[str] = None,
    defect_scope: str = DefectScope.NONE.value,
    underlying_finding_keys: Sequence[str] = (),
    evaluation_performed: bool = False,
    sufficient_conditions_met: bool = False,
    violation_established: bool = False,
) -> AcceptanceCriterionResult:
    if criterion_id not in CRITERION_IDS:
        raise ContractInvariantError(f"unknown criterion_id {criterion_id}")
    status = CriterionEvaluationStatus(evaluation_status)
    scope = DefectScope(defect_scope)
    reasons = tuple(reason_codes)
    findings = tuple(professional_findings)
    missing_only = bool(reasons) and set(reasons) <= MISSING_DATA_REASON_CODES

    if status is CriterionEvaluationStatus.PASS:
        if not evaluation_performed or not sufficient_conditions_met:
            raise ContractInvariantError("absence of a check is not PASS")
        if not evaluated_inputs:
            raise ContractInvariantError("PASS requires the inputs that were evaluated")
        if missing_only or violation_established:
            raise ContractInvariantError("PASS cannot rest on missing data or a violation")
    elif status is CriterionEvaluationStatus.FAIL:
        if not evaluation_performed or not violation_established:
            raise ContractInvariantError("FAIL requires an established violation")
        if missing_only or not findings:
            raise ContractInvariantError("missing data is INSUFFICIENT_DATA, not FAIL")
        if scope is DefectScope.NONE:
            raise ContractInvariantError("FAIL must distinguish source-wide and operation scope")
    elif status is CriterionEvaluationStatus.INSUFFICIENT_DATA:
        if violation_established:
            raise ContractInvariantError("insufficient data is not an established violation")
        if scope is DefectScope.NONE:
            raise ContractInvariantError("insufficient data must name its scope")
        if not reasons:
            raise ContractInvariantError("INSUFFICIENT_DATA requires a reason code")
    elif status is CriterionEvaluationStatus.NOT_EVALUATED:
        if evaluation_performed or findings or blocking_conditions:
            raise ContractInvariantError("NOT_EVALUATED carries no finding and no block")
    elif status is CriterionEvaluationStatus.NOT_APPLICABLE:
        if applicability != "NOT_APPLICABLE":
            raise ContractInvariantError("NOT_APPLICABLE status requires that applicability")
    elif status is CriterionEvaluationStatus.REVIEW_REQUIRED:
        if not evaluation_performed:
            raise ContractInvariantError("REVIEW_REQUIRED is an evaluation result")

    return AcceptanceCriterionResult(
        schema_version=CRITERION_RESULT_SCHEMA_VERSION,
        criterion_id=criterion_id,
        applicability=applicability,
        evaluation_status=status.value,
        evaluated_inputs=tuple(evaluated_inputs),
        professional_findings=findings,
        evidence_authority=evidence_authority,
        source_references=tuple(source_references),
        affected_operation_identifiers=tuple(affected_operation_identifiers),
        affected_labor=tuple(affected_labor),
        blocking_conditions=tuple(blocking_conditions),
        reason_codes=reasons,
        required_action=required_action,
        suggested_responsible_role=suggested_responsible_role,
        defect_scope=scope.value,
        underlying_finding_keys=tuple(underlying_finding_keys),
    )


def not_evaluated_criterion(criterion_id: str, *, reason_codes: Sequence[str]) -> AcceptanceCriterionResult:
    return build_criterion_result(
        criterion_id=criterion_id,
        applicability="APPLICABLE",
        evaluation_status=CriterionEvaluationStatus.NOT_EVALUATED.value,
        reason_codes=reason_codes,
        evaluation_performed=False,
    )


def insufficient_data_criterion(
    criterion_id: str,
    *,
    reason_codes: Sequence[str],
    defect_scope: str,
    evaluated_inputs: Sequence[str],
    evidence_authority: str,
    required_action: str,
    suggested_responsible_role: str,
    affected_operation_identifiers: Sequence[str] = (),
    source_references: Sequence[str] = (),
) -> AcceptanceCriterionResult:
    return build_criterion_result(
        criterion_id=criterion_id,
        applicability="APPLICABLE",
        evaluation_status=CriterionEvaluationStatus.INSUFFICIENT_DATA.value,
        evaluated_inputs=evaluated_inputs,
        evidence_authority=evidence_authority,
        source_references=source_references,
        affected_operation_identifiers=affected_operation_identifiers,
        reason_codes=reason_codes,
        required_action=required_action,
        suggested_responsible_role=suggested_responsible_role,
        defect_scope=defect_scope,
        evaluation_performed=True,
        violation_established=False,
    )


def derive_criterion_register(audit_input: ShiftAuditInput) -> CriterionRegister:
    """Minimal check against the existing input. Does not run K01–K16 algorithms.

    Labor-balance criteria become INSUFFICIENT_DATA when v0.2 semantics
    authority is not established. Every other criterion stays NOT_EVALUATED.
    Neither status is PASS, and missing semantics are not FAIL.
    """

    semantics_unproven = _input_semantics_authority(audit_input) != (
        LaborSemanticsAuthority.MAN_MINUTE_PROVEN
    )
    results: list[AcceptanceCriterionResult] = []
    for criterion_id in CRITERION_IDS:
        if semantics_unproven and criterion_id in LABOR_SEMANTICS_CRITERIA:
            results.append(
                insufficient_data_criterion(
                    criterion_id,
                    reason_codes=("LABOR_SEMANTICS_NOT_AUTHORITATIVE",),
                    defect_scope=DefectScope.SOURCE_WIDE.value,
                    evaluated_inputs=("labor_semantics_status", "labor_unit"),
                    evidence_authority="CLAIMED_ONLY",
                    source_references=audit_input.source_record_ids,
                    required_action=(
                        "Установить сопоставимую семантику труда до баланса часов"
                    ),
                    suggested_responsible_role="FOREMAN",
                )
            )
        else:
            results.append(
                not_evaluated_criterion(
                    criterion_id,
                    reason_codes=("FULL_CRITERION_ALGORITHM_NOT_IN_THIS_INCREMENT",),
                )
            )
    return CriterionRegister(
        schema_version=CRITERION_RESULT_SCHEMA_VERSION,
        results=tuple(results),
    )


def collapse_deduction_bases(
    results: Sequence[AcceptanceCriterionResult],
) -> tuple[str, ...]:
    """One underlying finding is one deduction basis, regardless of skill count."""

    ordered: list[str] = []
    for result in results:
        for key in result.underlying_finding_keys:
            if key not in ordered:
                ordered.append(key)
    return tuple(ordered)


def _require_category(category: str) -> str:
    if category not in LABOR_CATEGORIES:
        raise ContractInvariantError(f"unknown labor category {category}")
    return category


def allocate_labor(
    lines: Sequence[ClaimedLaborLine],
    deduction_requests: Sequence[DeductionRequest] = (),
    *,
    acceptance_percent: Optional[float] = None,
) -> LaborRecommendationAllocation:
    if acceptance_percent is not None:
        raise ContractInvariantError("arbitrary acceptance percent is forbidden")
    for request in deduction_requests:
        _require_category(request.category)
    for line in lines:
        if line.requested_category is not None:
            _require_category(line.requested_category)

    authority = _set_authority(lines)
    if authority is not LaborSemanticsAuthority.MAN_MINUTE_PROVEN:
        return _unproven_allocation(lines, authority)

    return _proven_allocation(lines, deduction_requests, authority)


def allocate_from_shift_input(audit_input: ShiftAuditInput) -> LaborRecommendationAllocation:
    """Preserve raw v0.1 quantities. Do not promote them to man-minutes."""

    lines = tuple(
        ClaimedLaborLine(
            operation_id=operation.source_record_ids[0]
            if operation.source_record_ids
            else f"operation-{index}",
            raw_quantity=operation.claimed_labor_quantity,
            raw_unit_label=operation.labor_unit.value
            if isinstance(operation.labor_unit, LaborUnit)
            else str(operation.labor_unit),
            semantics_authority=_line_authority(audit_input, operation.labor_unit).value,
        )
        for index, operation in enumerate(audit_input.operations)
    )
    return allocate_labor(lines)


def assess_spatial_reconstruction(
    *,
    textual_localization: Optional[bool] = None,
    source_drawing_spatial_reference: Optional[bool] = None,
    element_geometry_reconstructed: Optional[bool] = None,
    design_geometry_only: Optional[bool] = None,
) -> SpatialReconstructionAssessment:
    provided = (
        textual_localization,
        source_drawing_spatial_reference,
        element_geometry_reconstructed,
        design_geometry_only,
    )
    if all(value is None for value in provided):
        return SpatialReconstructionAssessment(
            status=ReadinessStatus.NOT_EVALUATED.value,
            level=None,
            reason_codes=("CHECK_NOT_RUN",),
        )
    actual_element = bool(element_geometry_reconstructed) and not bool(design_geometry_only)
    if actual_element:
        return SpatialReconstructionAssessment(
            status=ReadinessStatus.READY_WITHIN_STATED_LIMITS.value,
            level=ReconstructionLevel.R3.value,
            reason_codes=("ELEMENT_GEOMETRY_RECONSTRUCTED",),
        )
    if source_drawing_spatial_reference:
        return SpatialReconstructionAssessment(
            status=ReadinessStatus.READY_WITHIN_STATED_LIMITS.value,
            level=ReconstructionLevel.R2.value,
            reason_codes=("SOURCE_DRAWING_SPATIAL_REFERENCE",),
        )
    if textual_localization:
        return SpatialReconstructionAssessment(
            status=ReadinessStatus.READY_WITHIN_STATED_LIMITS.value,
            level=ReconstructionLevel.R1.value,
            reason_codes=("TEXTUAL_LOCALIZATION",),
        )
    return SpatialReconstructionAssessment(
        status=ReadinessStatus.INSUFFICIENT_DATA.value,
        level=None,
        reason_codes=("DATA_ABSENT",),
    )


def assess_readiness(
    *,
    engineering_context: Optional[bool] = None,
    textual_localization: Optional[bool] = None,
    source_drawing_spatial_reference: Optional[bool] = None,
    element_geometry_reconstructed: Optional[bool] = None,
    design_geometry_only: Optional[bool] = None,
    general_work_log_draft: Optional[bool] = None,
    as_built_documentation: Optional[bool] = None,
    personal_labor_attribution: Optional[bool] = None,
    payroll_input: Optional[bool] = None,
) -> ProductionInformationReadiness:
    return ProductionInformationReadiness(
        schema_version=READINESS_SCHEMA_VERSION,
        engineering_context=_facet("engineering_context", engineering_context),
        spatial_reconstruction=assess_spatial_reconstruction(
            textual_localization=textual_localization,
            source_drawing_spatial_reference=source_drawing_spatial_reference,
            element_geometry_reconstructed=element_geometry_reconstructed,
            design_geometry_only=design_geometry_only,
        ),
        general_work_log_draft=_facet("general_work_log_draft", general_work_log_draft),
        as_built_documentation=_facet("as_built_documentation", as_built_documentation),
        personal_labor_attribution=_facet(
            "personal_labor_attribution",
            personal_labor_attribution,
        ),
        payroll_input=_facet("payroll_input", payroll_input),
        zeroes_productive_labor=False,
    )


def derive_v02_foundation(audit_input: ShiftAuditInput) -> V02Foundation:
    """Read an existing v0.1 input. Do not rewrite it and do not recommend acceptance."""

    return V02Foundation(
        schema_version=FOUNDATION_SCHEMA_VERSION,
        criteria=derive_criterion_register(audit_input),
        labor_allocation=allocate_from_shift_input(audit_input),
        readiness=assess_readiness(),
        acceptance_recommendation_emitted=False,
    )


def _facet(facet_id: str, value: Optional[bool]) -> ReadinessFacet:
    if value is None:
        return ReadinessFacet(facet_id, ReadinessStatus.NOT_EVALUATED.value, ("CHECK_NOT_RUN",))
    if value:
        return ReadinessFacet(
            facet_id,
            ReadinessStatus.READY_WITHIN_STATED_LIMITS.value,
            ("STATED_INPUT_PRESENT",),
        )
    return ReadinessFacet(
        facet_id,
        ReadinessStatus.INSUFFICIENT_DATA.value,
        ("DATA_ABSENT",),
    )


def _input_semantics_authority(audit_input: ShiftAuditInput) -> LaborSemanticsAuthority:
    if not audit_input.operations:
        return LaborSemanticsAuthority.UNKNOWN
    authorities = {
        _line_authority(audit_input, operation.labor_unit)
        for operation in audit_input.operations
    }
    if len(authorities) != 1:
        return LaborSemanticsAuthority.INCOMPATIBLE
    return authorities.pop()


def _line_authority(audit_input: ShiftAuditInput, labor_unit: LaborUnit) -> LaborSemanticsAuthority:
    """v0.1 claim statuses are not v0.2 man-minute authority."""

    del audit_input
    if labor_unit is LaborUnit.HOUR_FIELD_UNPROVEN:
        return LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN
    return LaborSemanticsAuthority.UNKNOWN


def _set_authority(lines: Sequence[ClaimedLaborLine]) -> LaborSemanticsAuthority:
    if not lines:
        return LaborSemanticsAuthority.UNKNOWN
    authorities = {LaborSemanticsAuthority(line.semantics_authority) for line in lines}
    if len(authorities) != 1:
        return LaborSemanticsAuthority.INCOMPATIBLE
    return authorities.pop()


def _raw_total(lines: Sequence[ClaimedLaborLine]) -> Optional[float]:
    if not lines or any(line.raw_quantity is None for line in lines):
        return None
    return float(sum(float(line.raw_quantity) for line in lines if line.raw_quantity is not None))


def _empty_buckets() -> tuple[LaborBucket, ...]:
    return tuple(
        LaborBucket(
            category=category,
            authoritative_man_minutes=None,
            operation_identifiers=(),
            underlying_finding_keys=(),
        )
        for category in LABOR_CATEGORIES
    )


def _unproven_allocation(
    lines: Sequence[ClaimedLaborLine],
    authority: LaborSemanticsAuthority,
) -> LaborRecommendationAllocation:
    labels = {line.raw_unit_label for line in lines}
    raw_label = labels.pop() if len(labels) == 1 else None
    raw_total = _raw_total(lines) if raw_label is not None else None
    reasons = ["LABOR_SEMANTICS_NOT_AUTHORITATIVE"]
    if any(line.raw_quantity == 0 for line in lines):
        reasons.append("RAW_ZERO_PLACEHOLDER_NOT_AUTHORITATIVE")
    return LaborRecommendationAllocation(
        schema_version=LABOR_ALLOCATION_SCHEMA_VERSION,
        semantics_authority=authority.value,
        raw_claimed_quantity=raw_total,
        raw_unit_label=raw_label,
        authoritative_total_man_minutes=None,
        allocation_readiness=AllocationReadiness.INSUFFICIENT.value,
        balance_applied=False,
        idle_included_in_source_fund=False,
        buckets=_empty_buckets(),
        deduction_bases=(),
        composite_unallocated_operation_ids=tuple(
            line.operation_id
            for line in lines
            if line.is_composite and not line.composite_detail_supplied
        ),
        excluded_idle_raw_quantity=None,
        preserved_lines=tuple(lines),
        reason_codes=tuple(reasons),
    )


def _proven_allocation(
    lines: Sequence[ClaimedLaborLine],
    deduction_requests: Sequence[DeductionRequest],
    authority: LaborSemanticsAuthority,
) -> LaborRecommendationAllocation:
    if any(line.raw_quantity is None for line in lines):
        raise ContractInvariantError("proven balance cannot invent a quantity for a missing line")
    included: list[ClaimedLaborLine] = []
    excluded_idle: list[ClaimedLaborLine] = []
    for line in lines:
        if line.is_idle and not line.idle_included_in_distributable_fund:
            excluded_idle.append(line)
        else:
            included.append(line)

    assignment: dict[str, str] = {}
    bucket_keys: dict[str, list[str]] = {category: [] for category in LABOR_CATEGORIES}
    applied_keys: list[str] = []
    composite_ids: list[str] = []
    for line in included:
        if line.is_idle and line.idle_included_in_distributable_fund:
            assignment[line.operation_id] = CAT_IDLE
            continue
        if line.is_composite and not line.composite_detail_supplied:
            assignment[line.operation_id] = CAT_UNAUDITED
            composite_ids.append(line.operation_id)
            continue
        fresh: list[DeductionRequest] = []
        for request in deduction_requests:
            if request.operation_id != line.operation_id:
                continue
            if request.underlying_finding_key in applied_keys:
                continue
            applied_keys.append(request.underlying_finding_key)
            fresh.append(request)
        if not fresh:
            assignment[line.operation_id] = line.requested_category or CAT_UNAUDITED
            continue
        categories = {request.category for request in fresh}
        if len(categories) == 1:
            assignment[line.operation_id] = categories.pop()
            bucket_keys[assignment[line.operation_id]].extend(
                request.underlying_finding_key for request in fresh
            )
        else:
            assignment[line.operation_id] = CAT_PENDING

    amounts = {category: 0.0 for category in LABOR_CATEGORIES}
    members: dict[str, list[str]] = {category: [] for category in LABOR_CATEGORIES}
    for line in included:
        category = assignment[line.operation_id]
        amounts[category] += float(line.raw_quantity or 0.0)
        members[category].append(line.operation_id)
    buckets = tuple(
        LaborBucket(
            category=category,
            authoritative_man_minutes=amounts[category],
            operation_identifiers=tuple(members[category]),
            underlying_finding_keys=tuple(dict.fromkeys(bucket_keys[category])),
        )
        for category in LABOR_CATEGORIES
    )
    excluded_raw = _raw_total(excluded_idle) if excluded_idle else 0.0
    return LaborRecommendationAllocation(
        schema_version=LABOR_ALLOCATION_SCHEMA_VERSION,
        semantics_authority=authority.value,
        raw_claimed_quantity=_raw_total(lines),
        raw_unit_label=lines[0].raw_unit_label if lines else None,
        authoritative_total_man_minutes=_raw_total(included),
        allocation_readiness=AllocationReadiness.READY_FOR_BALANCE.value,
        balance_applied=True,
        idle_included_in_source_fund=any(
            line.is_idle and line.idle_included_in_distributable_fund for line in included
        ),
        buckets=buckets,
        deduction_bases=tuple(applied_keys),
        composite_unallocated_operation_ids=tuple(composite_ids),
        excluded_idle_raw_quantity=excluded_raw,
        preserved_lines=tuple(lines),
        reason_codes=(),
    )
