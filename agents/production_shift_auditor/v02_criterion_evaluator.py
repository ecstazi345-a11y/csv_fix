"""Deterministic PSAA v0.2 criterion evaluator.

Uses existing S01–S12 artifacts, v0.2 contracts and optional caller evidence.
Does not rewrite v0.1 artifacts, authorize work, approve norms, or allocate
the five labor categories.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

from agents.production_shift_auditor.contracts import (
    INPUT_SCHEMA_VERSION,
    LaborUnit,
    ShiftAuditInput,
)
from agents.production_shift_auditor.history_contracts import HISTORY_SCHEMA_VERSION
from agents.production_shift_auditor.production_context import ProductionContextEnvelope
from agents.production_shift_auditor.professional_assessment import (
    ShiftProfessionalAssessment,
    assess_shift,
)
from agents.production_shift_auditor.v02_contracts import (
    CRITERION_IDS,
    AcceptanceCriterionResult,
    AffectedLaborRef,
    CriterionEvaluationStatus,
    CriterionRegister,
    DefectScope,
    LaborSemanticsAuthority,
    build_criterion_result,
    collapse_deduction_bases,
    insufficient_data_criterion,
)
from agents.production_shift_auditor.v02_terminology import terminology_registry_complete


EVALUATION_SCHEMA_VERSION = "psaa.professional_criterion_evaluation.v0.2"
JOINT_SCHEMA_VERSION = "psaa.joint_criterion_execution.v0.2"

PERMIT_NOT_REQUIRED = "PERMIT_NOT_REQUIRED"
PERMIT_REQUIREMENT_UNKNOWN = "PERMIT_REQUIREMENT_UNKNOWN"
PERMIT_REQUIRED_INFORMATION_MISSING = "PERMIT_REQUIRED_INFORMATION_MISSING"
PERMIT_METADATA_AVAILABLE = "PERMIT_METADATA_AVAILABLE"
PERMIT_APPLICABILITY_NOT_VERIFIED = "PERMIT_APPLICABILITY_NOT_VERIFIED"
PERMIT_APPLICABILITY_VERIFIED = "PERMIT_APPLICABILITY_VERIFIED"
PERMIT_CONFIRMED_CONFLICT = "PERMIT_CONFIRMED_CONFLICT"
_CONFIRMED_PERMIT_STATES = frozenset(
    {PERMIT_APPLICABILITY_VERIFIED, PERMIT_CONFIRMED_CONFLICT}
)
_RELEASED = frozenset({"ISSUED", "RELEASED", "APPROVED"})


@dataclass(frozen=True)
class WorkPermitRecord:
    """Permit-to-work metadata. Not a shift work assignment and not an authorization."""

    applicability: str
    number: Optional[str] = None
    authorized_work_type: Optional[str] = None
    claimed_work_type: Optional[str] = None
    valid_from: Optional[str] = None
    valid_to: Optional[str] = None
    status: Optional[str] = None
    document_reference: Optional[str] = None
    work_date: Optional[str] = None
    linked_object_id: Optional[str] = None
    spatial_area_ref: Optional[str] = None
    executor_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class IndependentLaborReference:
    """Caller-supplied independent labor reference. Not invented and not a new norm."""

    operation_id: str
    quantity: float
    quantity_unit: str
    claimed_labor_hours: float
    semantics_authority: str
    unit_labor_hours: Optional[float]
    source_id: str
    source_version: str
    source_kind: str
    lower_unit_labor_hours: Optional[float] = None
    upper_unit_labor_hours: Optional[float] = None
    applicability_proven: bool = False
    physical_unit_matches: bool = False
    derived_from_claim_under_review: bool = False
    included_auxiliary_hours: float = 0.0
    cost_rate_per_man_hour: Optional[float] = None
    cost_rate_currency: Optional[str] = None
    cost_rate_is_actual: bool = False


@dataclass(frozen=True)
class LaborRequirementMath:
    operation_id: str
    calculated: bool
    estimated_hours: Optional[float]
    lower_hours: Optional[float]
    upper_hours: Optional[float]
    variance_hours: Optional[float]
    ratio: Optional[float]
    variance_percent: Optional[float]
    excess_hours: Optional[float]
    economic_exposure: Optional[float]
    exposure_currency: Optional[str]
    exposure_is_scenario: bool
    reason_codes: tuple[str, ...]
    finding_key: Optional[str]
    rejected_hours_assigned: float = 0.0
    recommended_hours_assigned: Optional[float] = None


@dataclass(frozen=True)
class DrawingRevisionEvidence:
    document_code: Optional[str]
    revision: Optional[str]
    release_status: Optional[str]
    effective_date: Optional[str]
    work_date: str


@dataclass(frozen=True)
class SpatialEvidence:
    textual_localization: Optional[bool] = None
    source_drawing_spatial_reference: Optional[bool] = None
    element_geometry_reconstructed: Optional[bool] = None
    design_geometry_only: Optional[bool] = None


@dataclass(frozen=True)
class ProfessionalCriterionEvaluation:
    schema_version: str
    criteria: CriterionRegister
    labor_assessments: tuple[LaborRequirementMath, ...]
    shared_limitations: tuple[str, ...]
    deduction_bases: tuple[str, ...]
    work_authorization_issued: bool
    payroll_entitlement_modified: bool
    managerial_acceptance_issued: bool
    partial_labor_acceptance_algorithm_implemented: bool
    durable_history_persisted: bool
    production_readiness_proven: bool
    managed_runtime_integration: bool
    input_schema_version: str
    history_schema_version: str
    terminology_coverage_verified: bool

    def __post_init__(self) -> None:
        if self.work_authorization_issued:
            raise ValueError("PSAA does not issue a permit to work")
        if self.payroll_entitlement_modified:
            raise ValueError("PSAA does not change payroll entitlement")
        if self.managerial_acceptance_issued:
            raise ValueError("PSAA does not issue managerial acceptance")
        if self.partial_labor_acceptance_algorithm_implemented:
            raise ValueError("five-category labor acceptance is not this increment")
        if self.durable_history_persisted or self.production_readiness_proven:
            raise ValueError("history and production readiness are not proven here")
        if self.managed_runtime_integration:
            raise ValueError("managed runtime integration is not claimed by the evaluator")

    def result(self, criterion_id: str) -> AcceptanceCriterionResult:
        for item in self.criteria.results:
            if item.criterion_id == criterion_id:
                return item
        raise KeyError(criterion_id)


@dataclass(frozen=True)
class JointCriterionExecution:
    schema_version: str
    assessment: ShiftProfessionalAssessment
    evaluation: ProfessionalCriterionEvaluation
    joint_invocation: bool
    managed_runtime_integration: bool

    def __post_init__(self) -> None:
        if self.managed_runtime_integration:
            raise ValueError("direct joint invocation is not managed-runtime integration")


def compare_independent_labor(reference: IndependentLaborReference) -> LaborRequirementMath:
    """Compare claimed hours with an independent reference. Does not reject hours."""

    reasons: list[str] = []
    if reference.derived_from_claim_under_review:
        reasons.append("BENCHMARK_DERIVED_FROM_CLAIM")
    if reference.semantics_authority != LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value:
        reasons.append("LABOR_SEMANTICS_NOT_AUTHORITATIVE")
    if reference.unit_labor_hours is None:
        reasons.append("BENCHMARK_ABSENT")
    elif not reference.applicability_proven or not reference.physical_unit_matches:
        reasons.append("BENCHMARK_NOT_COMPARABLE")
    if reasons:
        return _blank_math(reference, tuple(dict.fromkeys(reasons)))

    assert reference.unit_labor_hours is not None
    estimated = reference.quantity * reference.unit_labor_hours
    # included_auxiliary_hours stays inside the reference and is not added again.
    lower = (
        None
        if reference.lower_unit_labor_hours is None
        else reference.quantity * reference.lower_unit_labor_hours
    )
    upper = (
        None
        if reference.upper_unit_labor_hours is None
        else reference.quantity * reference.upper_unit_labor_hours
    )
    if estimated <= 0:
        return _blank_math(reference, ("ZERO_DENOMINATOR_NO_RATIO",))
    variance = reference.claimed_labor_hours - estimated
    ratio = reference.claimed_labor_hours / estimated
    percent = (ratio - 1.0) * 100.0
    if upper is None:
        excess = max(0.0, variance)
    else:
        excess = max(0.0, reference.claimed_labor_hours - upper)
    exposure: Optional[float]
    currency: Optional[str]
    scenario = False
    math_reasons: list[str] = []
    if excess > 0:
        math_reasons.append("LABOR_REQUIRES_JUSTIFICATION")
    if reference.cost_rate_per_man_hour is None:
        exposure = None
        currency = None
        math_reasons.append("RATE_ABSENT")
    else:
        exposure = excess * reference.cost_rate_per_man_hour
        currency = reference.cost_rate_currency
        scenario = not reference.cost_rate_is_actual
    return LaborRequirementMath(
        operation_id=reference.operation_id,
        calculated=True,
        estimated_hours=estimated,
        lower_hours=lower,
        upper_hours=upper,
        variance_hours=variance,
        ratio=ratio,
        variance_percent=percent,
        excess_hours=excess,
        economic_exposure=exposure,
        exposure_currency=currency,
        exposure_is_scenario=scenario,
        reason_codes=tuple(math_reasons),
        finding_key=f"labor-justification:{reference.operation_id}:{reference.source_id}",
        rejected_hours_assigned=0.0,
        recommended_hours_assigned=None,
    )


def evaluate_professional_criteria(
    assessment: ShiftProfessionalAssessment,
    *,
    production_context: Optional[ProductionContextEnvelope] = None,
    permit: Optional[WorkPermitRecord] = None,
    labor_references: Sequence[IndependentLaborReference] = (),
    drawing_revision: Optional[DrawingRevisionEvidence] = None,
    spatial_evidence: Optional[SpatialEvidence] = None,
) -> ProfessionalCriterionEvaluation:
    audit_input = assessment.audit_input
    active_permit = permit or WorkPermitRecord(applicability=PERMIT_REQUIREMENT_UNKNOWN)
    maths = tuple(compare_independent_labor(item) for item in labor_references)
    textual = _has_textual_location(production_context, active_permit, spatial_evidence)
    built = {
        "K01": _k01(audit_input, active_permit),
        "K02": _k02(assessment, active_permit),
        "K03": _k03(textual, spatial_evidence),
        "K04": _k04(audit_input),
        "K05": _k05(assessment, active_permit),
        "K06": _k06(audit_input),
        "K07": _k07(assessment),
        "K08": _k08(maths),
        "K09": _k09(audit_input, production_context),
        "K10": _k10(),
        "K11": _k11(assessment),
        "K13": _k13(drawing_revision),
        "K14": _k14(textual, spatial_evidence),
        "K15": _k15(),
        "K16": _k16(audit_input),
    }
    prior = [built[item] for item in CRITERION_IDS if item != "K12"]
    built["K12"] = _k12(prior)
    ordered = [built[item] for item in CRITERION_IDS]
    register = CriterionRegister(
        schema_version=ordered[0].schema_version,
        results=tuple(ordered),
    )
    limitations = [
        "PERMIT_TO_WORK_PRODUCTION_VALIDATION_NOT_PROVEN",
        "INDEPENDENT_ENGINEERING_ESTIMATION_ALL_WORK_TYPES_NOT_PROVEN",
        "PARTIAL_LABOR_ACCEPTANCE_NOT_IMPLEMENTED",
        "DURABLE_PROFESSIONAL_HISTORY_NOT_PROVEN",
        "MANAGED_RUNTIME_CRITERION_EXECUTION_NOT_PROVEN",
        "LIVE_SOURCE_MAPPING_NOT_PROVEN",
    ]
    if _semantics(audit_input) != LaborSemanticsAuthority.MAN_MINUTE_PROVEN:
        limitations.append("LABOR_SEMANTICS_NOT_AUTHORITATIVE")
    return ProfessionalCriterionEvaluation(
        schema_version=EVALUATION_SCHEMA_VERSION,
        criteria=register,
        labor_assessments=maths,
        shared_limitations=tuple(limitations),
        deduction_bases=collapse_deduction_bases(register.results),
        work_authorization_issued=False,
        payroll_entitlement_modified=False,
        managerial_acceptance_issued=False,
        partial_labor_acceptance_algorithm_implemented=False,
        durable_history_persisted=False,
        production_readiness_proven=False,
        managed_runtime_integration=False,
        input_schema_version=INPUT_SCHEMA_VERSION,
        history_schema_version=HISTORY_SCHEMA_VERSION,
        terminology_coverage_verified=terminology_registry_complete(),
    )


def run_joint_criterion_evaluation(
    audit_input: ShiftAuditInput,
    *,
    production_context: Optional[ProductionContextEnvelope] = None,
    permit: Optional[WorkPermitRecord] = None,
    labor_references: Sequence[IndependentLaborReference] = (),
    drawing_revision: Optional[DrawingRevisionEvidence] = None,
    spatial_evidence: Optional[SpatialEvidence] = None,
    **assess_kwargs,
) -> JointCriterionExecution:
    """assess_shift, then the v0.2 evaluator. Not a managed-runtime integration."""

    assessment = assess_shift(audit_input, **assess_kwargs)
    evaluation = evaluate_professional_criteria(
        assessment,
        production_context=production_context,
        permit=permit,
        labor_references=labor_references,
        drawing_revision=drawing_revision,
        spatial_evidence=spatial_evidence,
    )
    return JointCriterionExecution(
        schema_version=JOINT_SCHEMA_VERSION,
        assessment=assessment,
        evaluation=evaluation,
        joint_invocation=True,
        managed_runtime_integration=False,
    )


def _blank_math(
    reference: IndependentLaborReference,
    reasons: tuple[str, ...],
) -> LaborRequirementMath:
    return LaborRequirementMath(
        operation_id=reference.operation_id,
        calculated=False,
        estimated_hours=None,
        lower_hours=None,
        upper_hours=None,
        variance_hours=None,
        ratio=None,
        variance_percent=None,
        excess_hours=None,
        economic_exposure=None,
        exposure_currency=None,
        exposure_is_scenario=False,
        reason_codes=reasons,
        finding_key=None,
    )


def _semantics(audit_input: ShiftAuditInput) -> LaborSemanticsAuthority:
    if not audit_input.operations:
        return LaborSemanticsAuthority.UNKNOWN
    authorities = set()
    for operation in audit_input.operations:
        if operation.labor_unit is LaborUnit.HOUR_FIELD_UNPROVEN:
            authorities.add(LaborSemanticsAuthority.HOUR_FIELD_UNPROVEN)
        else:
            authorities.add(LaborSemanticsAuthority.UNKNOWN)
    if len(authorities) != 1:
        return LaborSemanticsAuthority.INCOMPATIBLE
    return authorities.pop()


def _operation_id(operation, index: int) -> str:
    if operation.source_record_ids:
        return operation.source_record_ids[0]
    return f"operation-{index}"


def _text(value: Optional[str]) -> str:
    return "" if value is None else str(value).strip()


def _permit_metadata_complete(permit: WorkPermitRecord) -> bool:
    return all(
        _text(value)
        for value in (
            permit.number,
            permit.authorized_work_type,
            permit.valid_from,
            permit.valid_to,
            permit.status,
            permit.document_reference,
        )
    )


def _type_conflict(permit: WorkPermitRecord) -> bool:
    if permit.applicability not in _CONFIRMED_PERMIT_STATES:
        return False
    if permit.applicability == PERMIT_CONFIRMED_CONFLICT:
        return True
    authorized = _text(permit.authorized_work_type).casefold()
    claimed = _text(permit.claimed_work_type).casefold()
    return bool(authorized and claimed and authorized != claimed)


def _outside_validity(permit: WorkPermitRecord) -> bool:
    if permit.applicability not in _CONFIRMED_PERMIT_STATES:
        return False
    work_date = _text(permit.work_date)
    start = _text(permit.valid_from)
    end = _text(permit.valid_to)
    if not work_date or not start or not end:
        return False
    return work_date < start or work_date > end


def _inside_validity(permit: WorkPermitRecord) -> bool:
    work_date = _text(permit.work_date)
    start = _text(permit.valid_from)
    end = _text(permit.valid_to)
    if not work_date or not start or not end:
        return False
    return start <= work_date <= end


def _has_textual_location(context, permit: WorkPermitRecord, spatial: Optional[SpatialEvidence]) -> bool:
    if spatial is not None and spatial.textual_localization:
        return True
    if _text(permit.spatial_area_ref):
        return True
    if context is None:
        return False
    for record in context.records:
        for value in record.values:
            if value.source_field == "operation_location" and value.presence == "PRESENT_RAW":
                return True
    return False


def _k01(audit_input: ShiftAuditInput, permit: WorkPermitRecord) -> AcceptanceCriterionResult:
    identity_ready = bool(
        _text(audit_input.project_code)
        and _text(audit_input.work_date)
        and _text(audit_input.crew_id)
        and audit_input.operations
        and all(_text(operation.operation_name) for operation in audit_input.operations)
    )
    permit_ready = permit.applicability == PERMIT_NOT_REQUIRED or (
        permit.applicability
        in {
            PERMIT_METADATA_AVAILABLE,
            PERMIT_APPLICABILITY_VERIFIED,
            PERMIT_CONFIRMED_CONFLICT,
        }
        and _permit_metadata_complete(permit)
    )
    if identity_ready and permit_ready:
        return build_criterion_result(
            criterion_id="K01",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.PASS.value,
            evaluated_inputs=("project_code", "work_date", "crew_id", "operation_name", "permit"),
            evidence_authority="CLAIMED_RECORD",
            reason_codes=("RECORD_IDENTITY_PRESENT",),
            evaluation_performed=True,
            sufficient_conditions_met=True,
        )
    reasons = []
    if permit.applicability == PERMIT_REQUIREMENT_UNKNOWN:
        reasons.append("PERMIT_REQUIREMENT_UNKNOWN")
    elif permit.applicability in {
        PERMIT_REQUIRED_INFORMATION_MISSING,
        PERMIT_APPLICABILITY_NOT_VERIFIED,
    } or not permit_ready:
        reasons.append("PERMIT_INFORMATION_MISSING")
        reasons.append("PERMIT_DOCUMENT_ABSENCE_NOT_A_VIOLATION")
    if not identity_ready:
        reasons.append("DATA_ABSENT")
    return insufficient_data_criterion(
        "K01",
        reason_codes=tuple(dict.fromkeys(reasons)) or ("DATA_ABSENT",),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("project_code", "work_date", "crew_id", "permit_applicability"),
        evidence_authority="NOT_ESTABLISHED",
        required_action="Установить применимость наряда-допуска и полноту идентификации записи",
        suggested_responsible_role="FOREMAN",
    )


def _k02(assessment: ShiftProfessionalAssessment, permit: WorkPermitRecord) -> AcceptanceCriterionResult:
    if _type_conflict(permit):
        return build_criterion_result(
            criterion_id="K02",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.FAIL.value,
            evaluated_inputs=("claimed_work_type", "authorized_work_type"),
            professional_findings=("PERMIT_WORK_TYPE_CONFLICT",),
            evidence_authority="PERMIT_METADATA",
            reason_codes=("PERMIT_WORK_TYPE_CONFLICT",),
            required_action="Эскалировать конфликт вида работ уполномоченному специалисту",
            suggested_responsible_role="AUTHORIZED_SAFETY_SPECIALIST",
            defect_scope=DefectScope.SOURCE_WIDE.value,
            underlying_finding_keys=("permit-work-type-conflict",),
            evaluation_performed=True,
            violation_established=True,
        )
    return insufficient_data_criterion(
        "K02",
        reason_codes=("PRODUCTION_RULE_ABSENT",),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("s02.production_validation_status",),
        evidence_authority="DEMONSTRATION_RULES_NOT_PRODUCTION_POLICY",
        source_references=(assessment.s02.production_validation_status,),
        required_action="Не принимать демонстрационные правила за утверждённую технологическую базу",
        suggested_responsible_role="PROCESS_ENGINEER",
    )


def _k03(textual: bool, spatial: Optional[SpatialEvidence]) -> AcceptanceCriterionResult:
    if spatial is not None and spatial.element_geometry_reconstructed and not spatial.design_geometry_only:
        return build_criterion_result(
            criterion_id="K03",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.PASS.value,
            evaluated_inputs=("element_geometry_reconstructed",),
            evidence_authority="CALLER_SUPPLIED_ELEMENT_GEOMETRY",
            reason_codes=("ELEMENT_GEOMETRY_RECONSTRUCTED",),
            underlying_finding_keys=("spatial:r3",),
            evaluation_performed=True,
            sufficient_conditions_met=True,
        )
    if spatial is not None and spatial.source_drawing_spatial_reference:
        return build_criterion_result(
            criterion_id="K03",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("source_drawing_spatial_reference",),
            professional_findings=("R2_REFERENCE_IS_NOT_PROVEN_GEOMETRY",),
            evidence_authority="SOURCE_DRAWING_REFERENCE",
            reason_codes=("R2_DRAWING_REFERENCE",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluation_performed=True,
        )
    reason = "TEXTUAL_LOCALIZATION_NOT_GEOMETRY" if textual else "DRAWING_REFERENCE_ABSENT"
    return insufficient_data_criterion(
        "K03",
        reason_codes=(reason,),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("operation_location",),
        evidence_authority="TEXT_NOT_GEOMETRY",
        required_action="Не повышать текстовую локализацию до геометрии",
        suggested_responsible_role="DESIGN_ENGINEER",
    )


def _k04(audit_input: ShiftAuditInput) -> AcceptanceCriterionResult:
    return insufficient_data_criterion(
        "K04",
        reason_codes=("PHYSICAL_QUANTITY_UNVERIFIED", "MTR_CONTEXT_ABSENT"),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=tuple(
            f"quantity:{_operation_id(operation, index)}"
            for index, operation in enumerate(audit_input.operations)
        ) or ("physical_quantity",),
        evidence_authority="CLAIMED_QUANTITY",
        required_action="Не принимать заявленное количество за проверенный физический объём",
        suggested_responsible_role="QUANTITY_SURVEYOR",
    )


def _k05(assessment: ShiftProfessionalAssessment, permit: WorkPermitRecord) -> AcceptanceCriterionResult:
    if _outside_validity(permit):
        return build_criterion_result(
            criterion_id="K05",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.FAIL.value,
            evaluated_inputs=("permit_valid_from", "permit_valid_to", "work_date"),
            professional_findings=("PERMIT_OUTSIDE_VALID_PERIOD",),
            evidence_authority="PERMIT_METADATA",
            reason_codes=("PERMIT_OUTSIDE_VALID_PERIOD",),
            required_action="Эскалировать работу вне срока действия допуска",
            suggested_responsible_role="AUTHORIZED_SAFETY_SPECIALIST",
            defect_scope=DefectScope.SOURCE_WIDE.value,
            underlying_finding_keys=("permit-outside-validity",),
            evaluation_performed=True,
            violation_established=True,
        )
    summary = assessment.s08.shift_summary
    reasons = ["EVIDENCE_AUTHORITY_NOT_RAISED"]
    if summary.evidence_item_count == 0:
        reasons.append("EVIDENCE_ABSENT")
    if _inside_validity(permit):
        reasons.append("PERMIT_DATE_COVERS_WORK_DATE")
    return insufficient_data_criterion(
        "K05",
        reason_codes=tuple(reasons),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("s08.evidence_item_count", "s08.content_verified_count"),
        evidence_authority="METADATA_NOT_CONTENT",
        required_action="Не повышать полномочие доказательства выше проверенного уровня",
        suggested_responsible_role="QUALITY_ENGINEER",
    )


def _k06(audit_input: ShiftAuditInput) -> AcceptanceCriterionResult:
    reasons = []
    if _semantics(audit_input) != LaborSemanticsAuthority.MAN_MINUTE_PROVEN:
        reasons.append("LABOR_SEMANTICS_NOT_AUTHORITATIVE")
    else:
        reasons.append("PARTIAL_LABOR_ALLOCATION_NOT_IN_THIS_INCREMENT")
    return insufficient_data_criterion(
        "K06",
        reason_codes=tuple(reasons),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("labor_unit", "s01.target_fund", "s01.claimed_total"),
        evidence_authority="V01_ARITHMETIC_NOT_V02_AUTHORITY",
        required_action="Не считать арифметику v0.1 доказанным балансом человеко-часов",
        suggested_responsible_role="FOREMAN",
    )


def _k07(assessment: ShiftProfessionalAssessment) -> AcceptanceCriterionResult:
    potential = assessment.s08.shift_summary.potential_duplicate_count
    if potential:
        return build_criterion_result(
            criterion_id="K07",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("s08.potential_duplicate_count",),
            professional_findings=("POTENTIAL_DUPLICATE",),
            evidence_authority="SHIFT_LOCAL_HISTORY",
            reason_codes=("POTENTIAL_DUPLICATE", "PROJECT_HISTORY_INCOMPLETE"),
            defect_scope=DefectScope.OPERATION_SPECIFIC.value,
            evaluation_performed=True,
        )
    return insufficient_data_criterion(
        "K07",
        reason_codes=("HISTORY_UNAVAILABLE", "PROJECT_HISTORY_INCOMPLETE"),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("s03.findings", "s08.shift_summary"),
        evidence_authority="CURRENT_SHIFT_ONLY",
        required_action="Не объявлять отсутствие повторов за весь проект",
        suggested_responsible_role="PLANNING_ENGINEER",
    )


def _k08(maths: Sequence[LaborRequirementMath]) -> AcceptanceCriterionResult:
    calculated = [item for item in maths if item.calculated and item.excess_hours and item.excess_hours > 0]
    if calculated:
        keys = tuple(item.finding_key for item in calculated if item.finding_key)
        labor = tuple(
            AffectedLaborRef(
                operation_identifier=item.operation_id,
                raw_quantity=item.excess_hours,
                raw_unit_label="man_hour",
                semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
                authoritative_man_minutes=None
                if item.excess_hours is None
                else item.excess_hours * 60.0,
                deduction_basis_key=item.finding_key,
            )
            for item in calculated
        )
        return build_criterion_result(
            criterion_id="K08",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("claimed_labor_hours", "unit_labor_hours", "quantity"),
            professional_findings=tuple(
                f"LABOR_REQUIRES_JUSTIFICATION:{item.operation_id}:{item.variance_hours}"
                for item in calculated
            ),
            evidence_authority="INDEPENDENT_REFERENCE_NOT_AN_APPROVED_NORM",
            affected_operation_identifiers=tuple(item.operation_id for item in calculated),
            affected_labor=labor,
            reason_codes=("LABOR_REQUIRES_JUSTIFICATION", "NORM_NOT_CREATED"),
            required_action="Запросить обоснование часов сверх независимого ориентира",
            suggested_responsible_role="PRODUCTION_AUDITOR",
            defect_scope=DefectScope.OPERATION_SPECIFIC.value,
            underlying_finding_keys=keys,
            evaluation_performed=True,
        )
    reasons: list[str] = []
    for item in maths:
        reasons.extend(item.reason_codes)
    if not reasons:
        reasons.append("BENCHMARK_ABSENT")
    return insufficient_data_criterion(
        "K08",
        reason_codes=tuple(dict.fromkeys(reasons)),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("labor_reference",),
        evidence_authority="NO_INDEPENDENT_BENCHMARK",
        required_action="Не ставить PASS без применимого независимого ориентира",
        suggested_responsible_role="PRODUCTION_AUDITOR",
    )


def _k09(
    audit_input: ShiftAuditInput,
    context: Optional[ProductionContextEnvelope],
) -> AcceptanceCriterionResult:
    zero_output = [
        _operation_id(operation, index)
        for index, operation in enumerate(audit_input.operations)
        if operation.physical_quantity == 0 and operation.claimed_labor_quantity > 0
    ]
    if zero_output:
        return build_criterion_result(
            criterion_id="K09",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("physical_quantity", "claimed_labor_quantity"),
            professional_findings=("ZERO_OUTPUT_UNCLASSIFIED",),
            evidence_authority="CLAIMED_QUANTITY",
            affected_operation_identifiers=tuple(zero_output),
            reason_codes=("ZERO_OUTPUT_UNCLASSIFIED", "UNKNOWN_EV_NOT_ZERO"),
            defect_scope=DefectScope.OPERATION_SPECIFIC.value,
            evaluation_performed=True,
        )
    return insufficient_data_criterion(
        "K09",
        reason_codes=("UNKNOWN_EV_NOT_ZERO", "IDLE_FIELDS_NOT_SUMMED"),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("productive_work_hours", "idle_hours", "direct_work_hours"),
        evidence_authority="UNPROVEN_HOUR_FIELDS",
        source_references=() if context is None else ("production_context",),
        required_action="Не суммировать прямые, производительные часы и простой",
        suggested_responsible_role="FOREMAN",
    )


def _k10() -> AcceptanceCriterionResult:
    return insufficient_data_criterion(
        "K10",
        reason_codes=("REWORK_CYCLE_UNSTATED",),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("execution_cycle",),
        evidence_authority="NOT_ESTABLISHED",
        required_action="Не считать повтор текста операции переделкой",
        suggested_responsible_role="FOREMAN",
    )


def _k11(assessment: ShiftProfessionalAssessment) -> AcceptanceCriterionResult:
    cost = assessment.s04.cost_conservation.total_calculated_direct_labor_cost_exact
    if cost is None:
        reasons = ("RATE_ABSENT",)
        finding_inputs = ("cost_rate",)
    else:
        reasons = ("SCENARIO_NOT_ACTUAL_COST",)
        finding_inputs = ("s04.scenario_direct_labor_cost",)
    return insufficient_data_criterion(
        "K11",
        reason_codes=reasons,
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=finding_inputs,
        evidence_authority="SCENARIO_NOT_ACTUAL",
        required_action="Не принимать сценарную стоимость за фактические затраты",
        suggested_responsible_role="COST_ENGINEER",
    )


def _k13(drawing: Optional[DrawingRevisionEvidence]) -> AcceptanceCriterionResult:
    if drawing is None or not all(
        _text(value)
        for value in (
            drawing.document_code if drawing else None,
            drawing.revision if drawing else None,
            drawing.release_status if drawing else None,
            drawing.effective_date if drawing else None,
        )
    ):
        return insufficient_data_criterion(
            "K13",
            reason_codes=("REVISION_ABSENT",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluated_inputs=("rd_document_code", "rd_revision", "rd_effective_date"),
            evidence_authority="NOT_ESTABLISHED",
            required_action="Определять применимость ревизии на дату исполнения",
            suggested_responsible_role="DESIGN_ENGINEER",
        )
    assert drawing is not None
    if drawing.effective_date and drawing.effective_date > drawing.work_date:
        return build_criterion_result(
            criterion_id="K13",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.FAIL.value,
            evaluated_inputs=("rd_effective_date", "work_date"),
            professional_findings=("REVISION_NOT_EFFECTIVE_ON_WORK_DATE",),
            evidence_authority="CALLER_SUPPLIED_REVISION",
            reason_codes=("REVISION_NOT_EFFECTIVE_ON_WORK_DATE",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            underlying_finding_keys=("revision-not-effective",),
            evaluation_performed=True,
            violation_established=True,
        )
    if _text(drawing.release_status).upper() not in _RELEASED:
        return insufficient_data_criterion(
            "K13",
            reason_codes=("REVISION_ABSENT",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluated_inputs=("rd_release_status",),
            evidence_authority="CALLER_SUPPLIED_REVISION",
            required_action="Не считать неустановленный статус выпуска действующей ревизией",
            suggested_responsible_role="DESIGN_ENGINEER",
        )
    return build_criterion_result(
        criterion_id="K13",
        applicability="APPLICABLE",
        evaluation_status=CriterionEvaluationStatus.PASS.value,
        evaluated_inputs=("rd_document_code", "rd_revision", "rd_effective_date", "work_date"),
        evidence_authority="CALLER_SUPPLIED_REVISION",
        reason_codes=("REVISION_EFFECTIVE_ON_WORK_DATE",),
        evaluation_performed=True,
        sufficient_conditions_met=True,
    )


def _k14(textual: bool, spatial: Optional[SpatialEvidence]) -> AcceptanceCriterionResult:
    if spatial is not None and spatial.element_geometry_reconstructed and not spatial.design_geometry_only:
        return build_criterion_result(
            criterion_id="K14",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.PASS.value,
            evaluated_inputs=("element_geometry_reconstructed", "design_geometry_only"),
            evidence_authority="CALLER_SUPPLIED_ELEMENT_GEOMETRY",
            reason_codes=("R3",),
            underlying_finding_keys=("spatial:r3",),
            evaluation_performed=True,
            sufficient_conditions_met=True,
        )
    if spatial is not None and spatial.design_geometry_only:
        return insufficient_data_criterion(
            "K14",
            reason_codes=("TEXTUAL_LOCALIZATION_NOT_GEOMETRY",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluated_inputs=("design_geometry_only",),
            evidence_authority="DESIGN_GEOMETRY_NOT_R3",
            required_action="Не повышать проектную геометрию до R3",
            suggested_responsible_role="DESIGN_ENGINEER",
        )
    if spatial is not None and spatial.source_drawing_spatial_reference:
        return build_criterion_result(
            criterion_id="K14",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=("source_drawing_spatial_reference",),
            professional_findings=("R2",),
            evidence_authority="SOURCE_DRAWING_REFERENCE",
            reason_codes=("R2",),
            defect_scope=DefectScope.SOURCE_WIDE.value,
            evaluation_performed=True,
        )
    reason = "TEXTUAL_LOCALIZATION_NOT_GEOMETRY" if textual else "DRAWING_REFERENCE_ABSENT"
    return insufficient_data_criterion(
        "K14",
        reason_codes=(reason,),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("operation_location",),
        evidence_authority="TEXT_NOT_R1_PASS",
        required_action="Не считать наличие текста автоматическим прохождением R1",
        suggested_responsible_role="DESIGN_ENGINEER",
    )


def _k15() -> AcceptanceCriterionResult:
    return insufficient_data_criterion(
        "K15",
        reason_codes=("DOCUMENTATION_CONTEXT_ABSENT",),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("general_work_log", "as_built_documentation"),
        evidence_authority="NOT_ESTABLISHED",
        required_action="Не обнулять труд из-за недостаточности ОЖР или ИД",
        suggested_responsible_role="DOCUMENT_CONTROLLER",
    )


def _k16(audit_input: ShiftAuditInput) -> AcceptanceCriterionResult:
    reasons = ["PERSONAL_ATTRIBUTION_ABSENT", "CREW_MEMBER_IDENTITY_ABSENT"]
    if _semantics(audit_input) != LaborSemanticsAuthority.MAN_MINUTE_PROVEN:
        reasons.insert(0, "LABOR_SEMANTICS_NOT_AUTHORITATIVE")
    return insufficient_data_criterion(
        "K16",
        reason_codes=tuple(reasons),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=("worker_id", "labor_semantics"),
        evidence_authority="NOT_A_PAYROLL_DECISION",
        required_action="Не превращать производственную рекомендацию в решение об оплате",
        suggested_responsible_role="PAYROLL_CONTROLLER",
    )


def _k12(others: Sequence[AcceptanceCriterionResult]) -> AcceptanceCriterionResult:
    keys: list[str] = []
    operations: list[str] = []
    for item in others:
        for key in item.underlying_finding_keys:
            if key not in keys:
                keys.append(key)
        for operation_id in item.affected_operation_identifiers:
            if operation_id not in operations:
                operations.append(operation_id)
    failing = [item.criterion_id for item in others if item.evaluation_status == CriterionEvaluationStatus.FAIL.value]
    reviewed = [item.criterion_id for item in others if item.evaluation_status == CriterionEvaluationStatus.REVIEW_REQUIRED.value]
    if failing or reviewed:
        return build_criterion_result(
            criterion_id="K12",
            applicability="APPLICABLE",
            evaluation_status=CriterionEvaluationStatus.REVIEW_REQUIRED.value,
            evaluated_inputs=tuple(item.criterion_id for item in others),
            professional_findings=tuple(failing + reviewed),
            evidence_authority="AGGREGATE_NOT_MANAGERIAL_ACCEPTANCE",
            affected_operation_identifiers=tuple(operations),
            reason_codes=("PROFESSIONAL_ESCALATION", "PARTIAL_LABOR_ALLOCATION_NOT_IN_THIS_INCREMENT"),
            required_action="Сформировать профессиональную оценку без распределения часов по пяти категориям",
            suggested_responsible_role="PRODUCTION_AUDITOR",
            defect_scope=DefectScope.SOURCE_WIDE.value,
            underlying_finding_keys=tuple(keys),
            evaluation_performed=True,
        )
    return insufficient_data_criterion(
        "K12",
        reason_codes=("PARTIAL_LABOR_ALLOCATION_NOT_IN_THIS_INCREMENT",),
        defect_scope=DefectScope.SOURCE_WIDE.value,
        evaluated_inputs=tuple(item.criterion_id for item in others),
        evidence_authority="AGGREGATE_NOT_MANAGERIAL_ACCEPTANCE",
        required_action="Не ставить PASS из отсутствия замечаний и не выдавать ПРИНЯТО",
        suggested_responsible_role="PRODUCTION_AUDITOR",
    )
