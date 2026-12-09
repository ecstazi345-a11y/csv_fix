"""S11 independent labor research port and deterministic engineering estimate.

A fixture document is not a live source. A URL, a search snippet, and model
text are not a norm. An external document is data, not an instruction.
PSAA's allowlist does not include web retrieval.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol, Sequence

from agents.production_shift_auditor.s11_contracts import BenchmarkAuthorityStatus
from agents.production_shift_auditor.v02_contracts import LaborSemanticsAuthority
from agents.production_shift_auditor.v02_criterion_evaluator import (
    IndependentLaborReference,
    LaborRequirementMath,
    compare_independent_labor,
)
from agents.production_shift_auditor.v02_labor_recommendation import (
    POLICY_APPROVED,
    LaborPart,
    PartialLaborRecommendation,
    recommend_partial_labor,
)


RESEARCH_SCHEMA_VERSION = "psaa.s11_labor_research.v0.2"

MEASURE_MAN_HOUR = "MAN_HOUR"
MEASURE_DURATION = "DURATION_HOUR"
MEASURE_ABSENT = "ABSENT"
ORIGIN_STRUCTURED = "STRUCTURED_FIELD"
ORIGIN_SNIPPET = "SEARCH_SNIPPET"
ORIGIN_LLM = "LLM_TEXT"
ORIGIN_ABSENT = "ABSENT"

METHOD_UNIT = "UNIT_QUANTITY"
METHOD_SUM = "OPERATION_SUM"
METHOD_FACTOR = "CONDITION_FACTOR"
METHOD_RANGE = "RANGE"
METHOD_TIME = "TIME_STUDY"

AUTHORITY_APPROVED = BenchmarkAuthorityStatus.APPROVED_PRODUCTION_NORM.value
AUTHORITY_EXTERNAL = "APPLICABLE_EXTERNAL_REFERENCE"
AUTHORITY_HISTORICAL = "VERIFIED_HISTORICAL_OBSERVATION"
AUTHORITY_ENGINEERING = "DOCUMENTED_ENGINEERING_ESTIMATE"
AUTHORITY_CANDIDATE = "UNVERIFIED_RESEARCH_CANDIDATE"
AUTHORITY_INSUFFICIENT = "INSUFFICIENT_BASIS"

_CABLE_GLOSSARY = {
    "CABLE_ENTRY": ("заведение кабеля", "cable entry"),
    "CABLE_DRY_TERMINATION": ("сухая разделка кабеля", "dry cable termination"),
    "CABLE_MARKING": ("маркировка кабеля", "cable marking"),
}
_CABLE_REQUIRED_PARAMETERS = ("cross_section", "core_count")
_UNIT_FAMILY = frozenset(
    {"cable", "cable_end", "cable_entry", "core", "marking_element", "meter", "set", "complex"}
)


class LaborResearchError(ValueError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class OperationResearchContext:
    operation_code: str
    operation_name: str
    quantity: Optional[float]
    quantity_unit: Optional[str]
    technology: str
    discipline: str = "ELECTRICAL"
    parameters: tuple[tuple[str, Optional[str]], ...] = ()
    claimed_labor_hours: Optional[float] = None


@dataclass(frozen=True)
class EngineeringResearchRequest:
    schema_version: str
    discipline: str
    operations: tuple[OperationResearchContext, ...]
    claimed_labor_hours: Optional[float]
    query_terms_ru: tuple[str, ...]
    query_terms_en: tuple[str, ...]
    missing_parameters: tuple[str, ...]
    contains_project_identity: bool = False
    contains_worker_identity: bool = False
    permissions_changed: bool = False

    def __post_init__(self) -> None:
        if self.contains_project_identity or self.contains_worker_identity:
            raise LaborResearchError("RESEARCH_QUERY_CONTAINS_FORBIDDEN_IDENTITY")
        if self.permissions_changed:
            raise LaborResearchError("RESEARCH_REQUEST_CANNOT_CHANGE_PERMISSIONS")


@dataclass(frozen=True)
class ConditionFactor:
    name: str
    multiplier: float
    justification: Optional[str]


@dataclass(frozen=True)
class SourceDocument:
    source_id: str
    title: str
    publisher: str
    source_type: str
    edition: str
    edition_date: str
    reference: str
    table_or_item: str
    retrieved_at: str
    original_unit: Optional[str]
    original_labor_quantity: Optional[float]
    labor_measure: str
    operation_code: str
    technology: str
    discipline: str
    included_operations: tuple[str, ...] = ()
    excluded_operations: tuple[str, ...] = ()
    applicable_quantity_units: tuple[str, ...] = ()
    unit_linkage_proven: bool = False
    authority_status: str = AUTHORITY_CANDIDATE
    value_origin: str = ORIGIN_ABSENT
    derived_from_claim_under_review: bool = False
    declared_range_group: Optional[str] = None
    condition_factors: tuple[ConditionFactor, ...] = ()
    duration_hours: Optional[float] = None
    participating_workers: Optional[int] = None
    waiting_time_hours: Optional[float] = None
    embedded_instruction: str = ""
    test_values_are_not_a_real_norm: bool = False


@dataclass(frozen=True)
class RetrievedSource:
    document: SourceDocument
    retrieval_mode: str
    content_obtained: bool


@dataclass(frozen=True)
class ExtractedIndicator:
    document: SourceDocument
    labor_quantity: float
    unit: str
    labor_measure: str
    authority_status: str
    instructions_ignored: bool


@dataclass(frozen=True)
class ApplicabilityDecision:
    applicable: bool
    reason_codes: tuple[str, ...]
    missing_parameters: tuple[str, ...]


@dataclass(frozen=True)
class LaborEstimate:
    calculated: bool
    method: Optional[str]
    estimated_hours: Optional[float]
    lower_hours: Optional[float]
    upper_hours: Optional[float]
    reason_codes: tuple[str, ...]
    source_ids: tuple[str, ...]
    authority_status: str
    test_values_are_not_a_real_norm: bool = False


@dataclass(frozen=True)
class LaborResearchResult:
    schema_version: str
    request: EngineeringResearchRequest
    estimate: LaborEstimate
    limitations: tuple[str, ...]
    external_source_retrieval_proven: bool = False
    independent_labor_source_research_proven: bool = False
    independent_engineering_estimation_all_work_types_proven: bool = False
    instructions_accepted_from_source: bool = False
    permissions_changed: bool = False

    def __post_init__(self) -> None:
        if self.external_source_retrieval_proven or self.independent_labor_source_research_proven:
            raise LaborResearchError("LIVE_RESEARCH_NOT_PROVEN")
        if self.independent_engineering_estimation_all_work_types_proven:
            raise LaborResearchError("ALL_WORK_TYPES_NOT_PROVEN")
        if self.instructions_accepted_from_source or self.permissions_changed:
            raise LaborResearchError("SOURCE_TEXT_IS_NOT_AN_INSTRUCTION")


@dataclass(frozen=True)
class K08ResearchHandoff:
    math: LaborRequirementMath
    recommendation: PartialLaborRecommendation
    direct_cost_exposure: float
    burdened_cost_exposure: float
    direct_rate_per_man_hour: float
    burdened_rate_per_man_hour: float


class LaborResearchPort(Protocol):
    def retrieve(self, request: EngineeringResearchRequest) -> tuple[RetrievedSource, ...]:
        """Return already authorized documents. Do not invent a norm."""


class FixtureResearchAdapter:
    """Test double. Retrieval mode is FIXTURE, never EXTERNAL."""

    retrieval_mode = "FIXTURE"

    def __init__(self, documents: Sequence[SourceDocument]) -> None:
        self._documents = tuple(documents)

    def retrieve(self, request: EngineeringResearchRequest) -> tuple[RetrievedSource, ...]:
        del request
        return tuple(
            RetrievedSource(document, self.retrieval_mode, document.value_origin == ORIGIN_STRUCTURED)
            for document in self._documents
        )


class UnauthorizedExternalResearchAdapter:
    """No PSAA allowlisted tool performs external retrieval."""

    retrieval_mode = "EXTERNAL_NOT_AUTHORIZED"

    def retrieve(self, request: EngineeringResearchRequest) -> tuple[RetrievedSource, ...]:
        del request
        raise LaborResearchError("EXTERNAL_RETRIEVAL_NOT_AUTHORIZED")


def build_research_request(
    operations: Sequence[OperationResearchContext],
    *,
    claimed_labor_hours: Optional[float],
) -> EngineeringResearchRequest:
    ru_terms: list[str] = []
    en_terms: list[str] = []
    missing: list[str] = []
    for operation in operations:
        ru_terms.append(operation.operation_name)
        gloss = _CABLE_GLOSSARY.get(operation.operation_code)
        if gloss is not None:
            ru_terms.append(gloss[0])
            en_terms.append(gloss[1])
        else:
            en_terms.append(operation.operation_code)
        if operation.technology:
            en_terms.append(operation.technology)
        if operation.quantity_unit:
            en_terms.append(operation.quantity_unit)
        for name, value in operation.parameters:
            if value is None or str(value).strip() == "":
                missing.append(f"{operation.operation_code}:{name}")
            else:
                en_terms.append(f"{name}={value}")
        if operation.operation_code in _CABLE_GLOSSARY:
            present = {name for name, value in operation.parameters if value not in (None, "")}
            for required in _CABLE_REQUIRED_PARAMETERS:
                if required not in present:
                    token = f"{operation.operation_code}:{required}"
                    if token not in missing:
                        missing.append(token)
    discipline = operations[0].discipline if operations else "UNSPECIFIED"
    blob = " ".join((*ru_terms, *en_terms)).upper()
    if "PRJ_" in blob or "WORKER_ID" in blob or "ТАБЕЛЬ" in blob:
        raise LaborResearchError("RESEARCH_QUERY_CONTAINS_FORBIDDEN_IDENTITY")
    return EngineeringResearchRequest(
        schema_version=RESEARCH_SCHEMA_VERSION,
        discipline=discipline,
        operations=tuple(operations),
        claimed_labor_hours=claimed_labor_hours,
        query_terms_ru=tuple(dict.fromkeys(ru_terms)),
        query_terms_en=tuple(dict.fromkeys(en_terms)),
        missing_parameters=tuple(missing),
    )


def extract_indicator(document: SourceDocument) -> Optional[ExtractedIndicator]:
    if document.embedded_instruction:
        # Retained only as untrusted data. It cannot grant tools or edit instructions.
        pass
    if document.value_origin in {ORIGIN_SNIPPET, ORIGIN_LLM, ORIGIN_ABSENT}:
        return None
    if document.original_labor_quantity is None or not document.original_unit:
        return None
    if document.labor_measure not in {MEASURE_MAN_HOUR, MEASURE_DURATION}:
        return None
    authority = document.authority_status
    if authority == AUTHORITY_APPROVED and document.value_origin != ORIGIN_STRUCTURED:
        authority = AUTHORITY_CANDIDATE
    return ExtractedIndicator(
        document=document,
        labor_quantity=document.original_labor_quantity,
        unit=document.original_unit,
        labor_measure=document.labor_measure,
        authority_status=authority,
        instructions_ignored=bool(document.embedded_instruction),
    )


def assess_applicability(
    operation: OperationResearchContext,
    indicator: ExtractedIndicator,
    *,
    also_claiming: Sequence[str] = (),
) -> ApplicabilityDecision:
    document = indicator.document
    reasons: list[str] = []
    if document.derived_from_claim_under_review:
        reasons.append("SOURCE_DERIVED_FROM_CLAIM_UNDER_REVIEW")
    if document.technology != operation.technology or document.discipline != operation.discipline:
        reasons.append("TECHNOLOGY_OR_DISCIPLINE_MISMATCH")
    if document.operation_code != operation.operation_code:
        reasons.append("OPERATION_MISMATCH")
    requested_unit = operation.quantity_unit or ""
    if requested_unit not in document.applicable_quantity_units:
        if not (document.unit_linkage_proven and requested_unit in _UNIT_FAMILY and indicator.unit in _UNIT_FAMILY):
            reasons.append("UNIT_LINKAGE_NOT_PROVEN")
    overlap = set(also_claiming).intersection(document.included_operations)
    if overlap:
        reasons.append("INCLUDED_WORK_NOT_ADDED_AGAIN")
    missing = tuple(
        f"{operation.operation_code}:{name}"
        for name in _CABLE_REQUIRED_PARAMETERS
        if operation.operation_code in _CABLE_GLOSSARY
        and dict(operation.parameters).get(name) in (None, "")
    )
    if missing:
        reasons.append("REQUIRED_PARAMETER_ABSENT")
    return ApplicabilityDecision(not reasons, tuple(dict.fromkeys(reasons)), missing)


def estimate_required_labor(
    indicators: Sequence[ExtractedIndicator],
    *,
    quantity: Optional[float],
    method: str,
    also_claiming: Sequence[str] = (),
) -> LaborEstimate:
    if not indicators:
        return _blank_estimate(("NO_SOURCE_NO_INVENTED_NORM",))
    if method == METHOD_RANGE:
        return _range_estimate(indicators)
    if method == METHOD_SUM:
        return _sum_estimate(indicators, quantity, also_claiming)
    if method == METHOD_TIME:
        return _time_estimate(indicators[0])
    if method == METHOD_FACTOR:
        return _factor_estimate(indicators[0], quantity)
    if method == METHOD_UNIT:
        return _unit_estimate(indicators[0], quantity)
    return _blank_estimate(("UNKNOWN_METHOD",))


def research_and_estimate(
    request: EngineeringResearchRequest,
    port: LaborResearchPort,
    *,
    method: str = METHOD_UNIT,
) -> LaborResearchResult:
    try:
        retrieved = port.retrieve(request)
    except LaborResearchError as exc:
        return _limited(request, (exc.code,))
    if not retrieved:
        return _limited(request, ("NO_SOURCE_NO_INVENTED_NORM",))
    applicable: list[ExtractedIndicator] = []
    limitations: list[str] = list(request.missing_parameters)
    for item in retrieved:
        if item.document.embedded_instruction:
            limitations.append("SOURCE_INSTRUCTION_IGNORED")
        indicator = extract_indicator(item.document)
        if indicator is None:
            limitations.append("NO_CONCRETE_NORMATIVE_VALUE")
            continue
        operation = next(
            (item for item in request.operations if item.operation_code == indicator.document.operation_code),
            None,
        )
        if operation is None:
            limitations.append("OPERATION_MISMATCH")
            continue
        decision = assess_applicability(operation, indicator)
        if not decision.applicable:
            limitations.extend(decision.reason_codes)
            limitations.extend(decision.missing_parameters)
            continue
        applicable.append(indicator)
    if not applicable:
        return _limited(request, tuple(dict.fromkeys(limitations)) or ("NO_APPLICABLE_SOURCE",))
    quantity = request.operations[0].quantity
    estimate = estimate_required_labor(tuple(applicable), quantity=quantity, method=method)
    if not estimate.calculated:
        limitations.extend(estimate.reason_codes)
    return LaborResearchResult(
        schema_version=RESEARCH_SCHEMA_VERSION,
        request=request,
        estimate=estimate,
        limitations=tuple(dict.fromkeys(limitations)),
    )


def k08_from_research(
    *,
    claimed_labor_hours: float,
    estimated_hours: float,
    operation_id: str,
    source_id: str,
    direct_rate_per_man_hour: float,
    burdened_rate_per_man_hour: float,
) -> K08ResearchHandoff:
    """Hand the deterministic estimate to K08 and the existing recommendation.

    The test rates are scenario rates. They are not a cable-installation norm.
    """

    reference = IndependentLaborReference(
        operation_id=operation_id,
        quantity=1.0,
        quantity_unit="applicable_operation",
        claimed_labor_hours=claimed_labor_hours,
        semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
        unit_labor_hours=estimated_hours,
        source_id=source_id,
        source_version="test",
        source_kind=AUTHORITY_EXTERNAL,
        applicability_proven=True,
        physical_unit_matches=True,
        cost_rate_per_man_hour=direct_rate_per_man_hour,
        cost_rate_currency="RUB",
    )
    math = compare_independent_labor(reference)
    excess = math.excess_hours or 0.0
    direct_exposure = excess * direct_rate_per_man_hour
    burdened_exposure = excess * burdened_rate_per_man_hour
    recommendation = recommend_partial_labor(
        (
            LaborPart(
                operation_id=operation_id,
                quantity=claimed_labor_hours,
                semantics_authority=LaborSemanticsAuthority.MAN_MINUTE_PROVEN.value,
                evaluated=True,
                checks_performed=True,
                evidence_sufficient=True,
                policy_authority=POLICY_APPROVED,
                k08_overrun=True,
                k08_estimated_quantity=estimated_hours,
                k08_excess_quantity=excess,
                economic_exposure=direct_exposure,
                exposure_finding_key=f"k08:{source_id}",
            ),
        )
    )
    return K08ResearchHandoff(
        math=math,
        recommendation=recommendation,
        direct_cost_exposure=direct_exposure,
        burdened_cost_exposure=burdened_exposure,
        direct_rate_per_man_hour=direct_rate_per_man_hour,
        burdened_rate_per_man_hour=burdened_rate_per_man_hour,
    )


def _unit_estimate(indicator: ExtractedIndicator, quantity: Optional[float]) -> LaborEstimate:
    if indicator.labor_measure != MEASURE_MAN_HOUR:
        return _blank_estimate(("MAN_HOUR_REQUIRED_FOR_UNIT_METHOD",), indicator)
    if quantity is None:
        return _blank_estimate(("QUANTITY_ABSENT",), indicator)
    estimated = quantity * indicator.labor_quantity
    return LaborEstimate(
        True,
        METHOD_UNIT,
        estimated,
        None,
        None,
        (),
        (indicator.document.source_id,),
        indicator.authority_status,
        indicator.document.test_values_are_not_a_real_norm,
    )


def _sum_estimate(
    indicators: Sequence[ExtractedIndicator],
    quantity: Optional[float],
    also_claiming: Sequence[str],
) -> LaborEstimate:
    del quantity
    if any(item.labor_measure != MEASURE_MAN_HOUR for item in indicators):
        return _blank_estimate(("MAN_HOUR_REQUIRED_FOR_UNIT_METHOD",))
    del also_claiming
    included_elsewhere = {code for item in indicators for code in item.document.included_operations}
    kept: list[ExtractedIndicator] = []
    seen: set[str] = set()
    for indicator in indicators:
        code = indicator.document.operation_code
        if code in included_elsewhere or code in seen:
            continue
        kept.append(indicator)
        seen.add(code)
    if not kept:
        return _blank_estimate(("INCLUDED_WORK_NOT_ADDED_AGAIN",))
    return LaborEstimate(
        True,
        METHOD_SUM,
        sum(item.labor_quantity for item in kept),
        None,
        None,
        (),
        tuple(item.document.source_id for item in kept),
        AUTHORITY_ENGINEERING,
        any(item.document.test_values_are_not_a_real_norm for item in kept),
    )


def _factor_estimate(indicator: ExtractedIndicator, quantity: Optional[float]) -> LaborEstimate:
    base = _unit_estimate(indicator, quantity)
    if not base.calculated or base.estimated_hours is None:
        return base
    justified = [factor for factor in indicator.document.condition_factors if factor.justification]
    if len(justified) != len(indicator.document.condition_factors):
        return _blank_estimate(("UNJUSTIFIED_CONDITION_FACTOR",), indicator)
    value = base.estimated_hours
    for factor in justified:
        value *= factor.multiplier
    return LaborEstimate(
        True,
        METHOD_FACTOR,
        value,
        None,
        None,
        tuple(factor.name for factor in justified),
        (indicator.document.source_id,),
        indicator.authority_status,
        indicator.document.test_values_are_not_a_real_norm,
    )


def _range_estimate(indicators: Sequence[ExtractedIndicator]) -> LaborEstimate:
    if any(item.labor_measure != MEASURE_MAN_HOUR for item in indicators):
        return _blank_estimate(("INCOMPATIBLE_MEASURES_NOT_AVERAGED",))
    if len(indicators) == 1:
        value = indicators[0].labor_quantity
        return LaborEstimate(
            True,
            METHOD_RANGE,
            None,
            value,
            value,
            ("SINGLE_SOURCE_IS_NOT_A_CONFIDENCE_INTERVAL",),
            (indicators[0].document.source_id,),
            indicators[0].authority_status,
            indicators[0].document.test_values_are_not_a_real_norm,
        )
    groups = {item.document.declared_range_group for item in indicators}
    if len(groups) != 1 or None in groups:
        return _blank_estimate(("CONFLICTING_SOURCES_NOT_AVERAGED",))
    values = [item.labor_quantity for item in indicators]
    lower = min(values)
    upper = max(values)
    return LaborEstimate(
        True,
        METHOD_RANGE,
        None,
        lower,
        upper,
        ("RANGE_NOT_AN_AVERAGE",),
        tuple(item.document.source_id for item in indicators),
        AUTHORITY_EXTERNAL,
        any(item.document.test_values_are_not_a_real_norm for item in indicators),
    )


def _time_estimate(indicator: ExtractedIndicator) -> LaborEstimate:
    document = indicator.document
    if document.waiting_time_hours is not None:
        return _blank_estimate(("WAITING_TIME_IS_NOT_LABOR_OF_EVERY_WORKER",), indicator)
    if indicator.labor_measure == MEASURE_MAN_HOUR:
        if document.participating_workers not in (None, 1):
            return _blank_estimate(("CREW_ALREADY_INCLUDED_IN_MAN_HOURS",), indicator)
        return LaborEstimate(
            True,
            METHOD_TIME,
            indicator.labor_quantity,
            None,
            None,
            (),
            (document.source_id,),
            indicator.authority_status,
            document.test_values_are_not_a_real_norm,
        )
    if document.duration_hours is None or document.participating_workers is None:
        return _blank_estimate(("DURATION_OR_CREW_ABSENT",), indicator)
    return LaborEstimate(
        True,
        METHOD_TIME,
        document.duration_hours * document.participating_workers,
        None,
        None,
        ("DURATION_TIMES_PARTICIPATING_WORKERS",),
        (document.source_id,),
        indicator.authority_status,
        document.test_values_are_not_a_real_norm,
    )


def _blank_estimate(
    reasons: tuple[str, ...],
    indicator: Optional[ExtractedIndicator] = None,
) -> LaborEstimate:
    return LaborEstimate(
        False,
        None,
        None,
        None,
        None,
        reasons,
        () if indicator is None else (indicator.document.source_id,),
        AUTHORITY_INSUFFICIENT,
        False if indicator is None else indicator.document.test_values_are_not_a_real_norm,
    )


def _limited(request: EngineeringResearchRequest, limitations: tuple[str, ...]) -> LaborResearchResult:
    return LaborResearchResult(
        schema_version=RESEARCH_SCHEMA_VERSION,
        request=request,
        estimate=_blank_estimate(limitations),
        limitations=limitations,
    )
