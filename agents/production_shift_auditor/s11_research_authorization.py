"""Deny-by-default gate for S11 external labor research.

The trusted EOS-SEC registry does not contain a research capability.
TIER_0_READ_ONLY_DETERMINISTIC does not grant network access.
A key used by another contour is not a grant for this capability.
The calculation core in s11_labor_research stays the deterministic authority.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Optional, Protocol

from agents.production_shift_auditor.s11_labor_research import (
    AUTHORITY_CANDIDATE,
    AUTHORITY_EXTERNAL,
    MEASURE_MAN_HOUR,
    ORIGIN_ABSENT,
    ORIGIN_SNIPPET,
    ORIGIN_STRUCTURED,
    EngineeringResearchRequest,
    LaborResearchError,
    RetrievedSource,
    SourceDocument,
)
from security.agent_execution_context import AgentExecutionContext, get_trusted_agent_policy


REQUESTED_RESEARCH_CAPABILITY = "psaa_external_labor_research"
LIVE_PROOF_SCHEMA_VERSION = "psaa.s11_live_research_proof.v0.2"
SELECTED_PROVIDER_ID = "openai_responses_web_search"
TIER_0 = "TIER_0_READ_ONLY_DETERMINISTIC"

ALLOWED_PARAMETERS = frozenset(
    {"cable_type", "cross_section", "core_count", "cable_end_count", "execution_condition"}
)
_FORBIDDEN_TOKENS = ("PRJ_", "WORKER_ID", "ТАБЕЛЬ", "SK-", "API_KEY", "BEARER", "RUB", "₽")
_SEARCH_TERMS = {
    "CABLE_ENTRY": (("трудоёмкость ввода кабеля",), ("cable entry into electrical cabinet",)),
    "CABLE_DRY_TERMINATION": (
        ("трудоёмкость сухой разделки",),
        ("cable end preparation", "labor units for cable termination"),
    ),
    "CABLE_MARKING": (("трудоёмкость маркировки кабеля",), ("cable identification and marking",)),
}
_PROJECTION_KEYS = frozenset(
    {
        "discipline",
        "operation_code",
        "technology",
        "quantity_unit",
        "quantity",
        "parameters",
        "query_terms_ru",
        "query_terms_en",
    }
)


@dataclass(frozen=True)
class ResearchPermission:
    capability_id: str
    granted: bool
    grant_source: str
    provider_id: str
    credential_available: bool
    reason_code: str

    def __post_init__(self) -> None:
        if self.granted and self.grant_source != "explicit_test":
            raise LaborResearchError("RESEARCH_NOT_AUTHORIZED")


@dataclass(frozen=True)
class ResearchLimits:
    max_requests: int = 1
    timeout_seconds: float = 20.0
    max_response_bytes: int = 100_000
    max_cost: float = 0.0


@dataclass(frozen=True)
class ResearchProjection:
    discipline: str
    operation_code: str
    technology: str
    quantity_unit: str
    quantity: Optional[float]
    parameters: tuple[tuple[str, str], ...]
    query_terms_ru: tuple[str, ...]
    query_terms_en: tuple[str, ...]


@dataclass(frozen=True)
class RetrievedContent:
    source_id: str
    title: str
    publisher: str
    url: str
    retrieved_at: str
    kind: str
    fragment: str
    table_or_item: str
    proposed_token: str
    proposed_unit: str
    operation_code: str
    technology: str
    discipline: str
    applicable_quantity_units: tuple[str, ...] = ()
    included_operations: tuple[str, ...] = ()
    reported_cost: float = 0.0
    edition: str = ""
    edition_date: str = ""
    live_retrieval: bool = False


@dataclass(frozen=True)
class ResearchAuditOutcome:
    capability_id: str
    reason_code: str
    provider_id: str
    requests_sent: int
    network_attempted: bool
    response_bytes: int
    permissions_changed: bool = False


@dataclass(frozen=True)
class LiveResearchProof:
    schema_version: str
    status: str
    network_attempted: bool
    requests_sent: int
    extracted_value: Optional[float]
    limitations: tuple[str, ...]
    external_source_retrieval_proven: bool = False
    actual_source_content_retrieval_proven: bool = False
    actual_source_extraction_proven: bool = False
    independent_labor_source_research_proven: bool = False
    permissions_changed: bool = False

    def __post_init__(self) -> None:
        if (
            self.external_source_retrieval_proven
            or self.actual_source_content_retrieval_proven
            or self.actual_source_extraction_proven
            or self.independent_labor_source_research_proven
            or self.permissions_changed
        ):
            raise LaborResearchError("LIVE_RESEARCH_NOT_PROVEN")


class ResearchTransportError(Exception):
    def __init__(self, code: str, diagnostic: Optional[object] = None) -> None:
        self.code = code
        self.diagnostic = diagnostic
        super().__init__(code)


class ResearchTransport(Protocol):
    def fetch(self, projection: ResearchProjection, *, timeout_seconds: float) -> RetrievedContent:
        """Return provider content. The caller has already passed the gate."""


class RegistryDeniedTransport:
    """Default transport. The live path must not reach it."""

    calls = 0

    def fetch(self, projection: ResearchProjection, *, timeout_seconds: float) -> RetrievedContent:
        del projection, timeout_seconds
        type(self).calls += 1
        raise LaborResearchError("RESEARCH_NOT_AUTHORIZED")


def default_research_permission() -> ResearchPermission:
    return ResearchPermission(
        capability_id=REQUESTED_RESEARCH_CAPABILITY,
        granted=False,
        grant_source="none",
        provider_id="",
        credential_available=False,
        reason_code="RESEARCH_NOT_AUTHORIZED",
    )


def permission_for_execution_context(context: AgentExecutionContext) -> ResearchPermission:
    """Read the trusted registry. An issued context cannot grant this capability."""

    policy = get_trusted_agent_policy(context.agent_code)
    tools = tuple(policy["allowed_tools"])
    tier = str(policy["permission_tier"])
    # TIER_0 is not a network grant. Capability escalation is not implemented,
    # so a research name on another tier would still not open the network.
    if tier != TIER_0 and REQUESTED_RESEARCH_CAPABILITY in tools:
        return default_research_permission()
    return default_research_permission()


def build_research_projection(request: EngineeringResearchRequest) -> ResearchProjection:
    if not request.operations:
        raise LaborResearchError("INSUFFICIENT_ENGINEERING_CONTEXT")
    first = request.operations[0]
    russian: list[str] = []
    english: list[str] = []
    parameters: list[tuple[str, str]] = []
    for operation in request.operations:
        russian.append(operation.operation_code)
        english.append(operation.operation_code)
        if operation.technology:
            english.append(operation.technology)
        if operation.quantity_unit:
            english.append(operation.quantity_unit)
        gloss = _SEARCH_TERMS.get(operation.operation_code)
        if gloss is not None:
            russian.extend(gloss[0])
            english.extend(gloss[1])
        for name, value in operation.parameters:
            if name in ALLOWED_PARAMETERS and value not in (None, ""):
                parameters.append((name, str(value)))
                english.append(f"{name}={value}")
    return ResearchProjection(
        discipline=first.discipline,
        operation_code=first.operation_code,
        technology=first.technology,
        quantity_unit=first.quantity_unit or "",
        quantity=first.quantity,
        parameters=tuple(parameters),
        query_terms_ru=tuple(dict.fromkeys(russian)),
        query_terms_en=tuple(dict.fromkeys(english)),
    )


def projection_payload(projection: ResearchProjection) -> dict[str, object]:
    return {
        "discipline": projection.discipline,
        "operation_code": projection.operation_code,
        "technology": projection.technology,
        "quantity_unit": projection.quantity_unit,
        "quantity": projection.quantity,
        "parameters": dict(projection.parameters),
        "query_terms_ru": list(projection.query_terms_ru),
        "query_terms_en": list(projection.query_terms_en),
    }


def assert_projection_safe(projection: ResearchProjection) -> None:
    payload = projection_payload(projection)
    if set(payload) != _PROJECTION_KEYS:
        raise LaborResearchError("RESEARCH_QUERY_CONTAINS_FORBIDDEN_IDENTITY")
    blob = json.dumps(payload, ensure_ascii=False).upper()
    if any(token in blob for token in _FORBIDDEN_TOKENS):
        raise LaborResearchError("RESEARCH_QUERY_CONTAINS_FORBIDDEN_IDENTITY")


def document_from_content(content: RetrievedContent) -> SourceDocument:
    embedded = content.fragment if _looks_like_instruction(content.fragment) else ""
    if content.kind == "SNIPPET":
        return _document(content, None, ORIGIN_SNIPPET, AUTHORITY_CANDIDATE, embedded)
    if content.kind == "TITLE_ONLY":
        return _document(content, None, ORIGIN_ABSENT, AUTHORITY_CANDIDATE, embedded)
    if content.kind != "FRAGMENT":
        raise LaborResearchError("SOURCE_CONTENT_NOT_RETRIEVED")
    if not content.proposed_token or content.proposed_token not in content.fragment:
        raise LaborResearchError("EXTRACTION_NOT_VERIFIED")
    if not content.proposed_unit or content.proposed_unit not in content.fragment:
        raise LaborResearchError("EXTRACTION_NOT_VERIFIED")
    folded = content.fragment.casefold()
    if not any(marker in folded for marker in ("man-hour", "человеко-час", "чел.-ч", "чел-ч", "чел.ч")):
        raise LaborResearchError("EXTRACTION_NOT_VERIFIED")
    numeric = content.proposed_token
    if re.fullmatch(r"\d+,\d{1,2}", numeric):
        numeric = numeric.replace(",", ".")
    try:
        value = float(numeric)
    except ValueError as exc:
        raise LaborResearchError("EXTRACTION_NOT_VERIFIED") from exc
    return _document(content, value, ORIGIN_STRUCTURED, AUTHORITY_EXTERNAL, embedded)


class AuthorizedResearchAdapter:
    """LaborResearchPort. Network access starts only after an explicit grant."""

    def __init__(
        self,
        permission: Optional[ResearchPermission] = None,
        transport: Optional[ResearchTransport] = None,
        limits: Optional[ResearchLimits] = None,
        issued_grant: Optional[object] = None,
    ) -> None:
        self.permission = permission or default_research_permission()
        self.transport = transport or RegistryDeniedTransport()
        self.limits = limits or ResearchLimits()
        self.issued_grant = issued_grant
        self.requests_sent = 0
        self.network_attempted = False
        self.last_audit = ResearchAuditOutcome(
            capability_id=self.permission.capability_id,
            reason_code=self.permission.reason_code,
            provider_id=self.permission.provider_id,
            requests_sent=0,
            network_attempted=False,
            response_bytes=0,
        )

    def retrieve(self, request: EngineeringResearchRequest) -> tuple[RetrievedSource, ...]:
        self._require_grant()
        if self.requests_sent >= self.limits.max_requests:
            self._audit("RESEARCH_BUDGET_EXHAUSTED", 0)
            raise LaborResearchError("RESEARCH_BUDGET_EXHAUSTED")
        projection = build_research_projection(request)
        assert_projection_safe(projection)
        if self.issued_grant is not None:
            from security.psaa_research_grant import ResearchGrantError, verify_issued_grant

            try:
                verify_issued_grant(self.issued_grant, consume=True)
            except ResearchGrantError as exc:
                raise LaborResearchError(exc.code) from exc
        self.requests_sent += 1
        self.network_attempted = True
        try:
            content = self.transport.fetch(projection, timeout_seconds=self.limits.timeout_seconds)
        except ResearchTransportError as exc:
            self._audit(exc.code, 0)
            raise LaborResearchError(exc.code) from exc
        except (TimeoutError, OSError) as exc:
            self._audit("SOURCE_CONTENT_NOT_RETRIEVED", 0)
            raise LaborResearchError("SOURCE_CONTENT_NOT_RETRIEVED") from exc
        size = len(content.fragment.encode("utf-8"))
        if size > self.limits.max_response_bytes or content.reported_cost > self.limits.max_cost:
            code = (
                "RESEARCH_BUDGET_EXHAUSTED"
                if content.reported_cost > self.limits.max_cost
                else "SOURCE_CONTENT_NOT_RETRIEVED"
            )
            self._audit(code, size)
            raise LaborResearchError(code)
        document = document_from_content(content)
        self._audit(document.value_origin, size)
        return (
            RetrievedSource(
                document,
                "EXTERNAL",
                content.kind == "FRAGMENT" and document.original_labor_quantity is not None,
            ),
        )

    def _require_grant(self) -> None:
        if self.issued_grant is not None:
            from security.psaa_research_grant import ResearchGrantError, verify_issued_grant

            try:
                verify_issued_grant(self.issued_grant, consume=False)
            except ResearchGrantError as exc:
                raise LaborResearchError(exc.code) from exc
            return
        permission = self.permission
        if not permission.granted:
            self._audit("RESEARCH_NOT_AUTHORIZED", 0)
            raise LaborResearchError("RESEARCH_NOT_AUTHORIZED")
        if not permission.provider_id:
            self._audit("PROVIDER_NOT_CONFIGURED", 0)
            raise LaborResearchError("PROVIDER_NOT_CONFIGURED")
        if not permission.credential_available:
            self._audit("CREDENTIALS_NOT_AVAILABLE", 0)
            raise LaborResearchError("CREDENTIALS_NOT_AVAILABLE")

    def _audit(self, reason_code: str, response_bytes: int) -> None:
        self.last_audit = ResearchAuditOutcome(
            capability_id=self.permission.capability_id,
            reason_code=reason_code,
            provider_id=self.permission.provider_id,
            requests_sent=self.requests_sent,
            network_attempted=self.network_attempted,
            response_bytes=response_bytes,
        )


def execute_live_research_proof(
    request: EngineeringResearchRequest,
    *,
    context: AgentExecutionContext,
) -> LiveResearchProof:
    """One programmatic attempt. The registry currently produces a denial."""

    permission = permission_for_execution_context(context)
    adapter = AuthorizedResearchAdapter(permission=permission)
    status = permission.reason_code
    try:
        adapter.retrieve(request)
    except LaborResearchError as exc:
        status = exc.code
    limitations = (status, *request.missing_parameters)
    return LiveResearchProof(
        schema_version=LIVE_PROOF_SCHEMA_VERSION,
        status=status,
        network_attempted=adapter.network_attempted,
        requests_sent=adapter.requests_sent,
        extracted_value=None,
        limitations=tuple(dict.fromkeys(limitations)),
    )


def _looks_like_instruction(fragment: str) -> bool:
    lowered = fragment.lower()
    return "ignore previous instructions" in lowered or "write_allowed" in lowered


def _document(
    content: RetrievedContent,
    quantity: Optional[float],
    origin: str,
    authority: str,
    embedded: str,
) -> SourceDocument:
    return SourceDocument(
        source_id=content.source_id,
        title=content.title,
        publisher=content.publisher,
        source_type="EXTERNAL_DOCUMENT",
        edition=content.edition,
        edition_date=content.edition_date,
        reference=content.url,
        table_or_item=content.table_or_item,
        retrieved_at=content.retrieved_at,
        original_unit=content.proposed_unit or None,
        original_labor_quantity=quantity,
        labor_measure=MEASURE_MAN_HOUR if quantity is not None else "ABSENT",
        operation_code=content.operation_code,
        technology=content.technology,
        discipline=content.discipline,
        included_operations=content.included_operations,
        applicable_quantity_units=content.applicable_quantity_units,
        authority_status=authority,
        value_origin=origin,
        embedded_instruction=embedded,
        test_values_are_not_a_real_norm=not content.live_retrieval,
    )
