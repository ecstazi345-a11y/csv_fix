"""PSAA I2-B durable professional audit artifact.

Extends the existing history contour. Does not rewrite psaa_shift_audit_history.v0.1.
Does not invent missing skill results, geometry, norms, or event lineage.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from enum import Enum
from typing import Any, Mapping, Optional

from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_BLOCKER,
    ShiftAuditHistoryError,
    content_hash,
)
from agents.production_shift_auditor.v02_labor_recommendation import (
    JointProfessionalExecution,
    PartialLaborRecommendation,
)


PROFESSIONAL_HISTORY_SCHEMA_VERSION = "psaa.professional_audit_history.v0.2"
LINEAGE_UNSTATED = "UNSTATED"
LINEAGE_KINDS = frozenset(
    {
        "FIRST_AUDIT",
        "EXISTING_RESULT_READBACK",
        "SOURCE_CORRECTION",
        "SOURCE_RECORD_REVISION",
        "REAUDIT",
        "POLICY_CHANGE",
        "NEW_EVIDENCE",
        "NEW_INDEPENDENT_SOURCE",
        LINEAGE_UNSTATED,
    }
)
DIAGNOSTIC_FIELDS = frozenset(
    {
        "provider_error_class",
        "http_status",
        "provider_error_code",
        "stage",
        "refusal_category",
        "retry_with_new_grant",
    }
)
CODE_HISTORY_CORRUPT = "PSAA_HISTORY_CORRUPT"
STORAGE_SCOPE = "LOCAL_SQLITE_NOT_PRODUCTION"
PRODUCTION_PERSISTENCE = "NOT_IMPLEMENTED"


def to_plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value) and not isinstance(value, type):
        return {item.name: to_plain(getattr(value, item.name)) for item in fields(value)}
    if isinstance(value, Mapping):
        return {str(key): to_plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_plain(item) for item in value]
    raise TypeError(f"unsupported history value {type(value)!r}")


def _screen_diagnostic(diagnostic: Optional[Mapping[str, Any]]) -> Optional[dict[str, Any]]:
    if diagnostic is None:
        return None
    plain = to_plain(dict(diagnostic))
    if not isinstance(plain, dict) or set(plain) - DIAGNOSTIC_FIELDS:
        raise ShiftAuditHistoryError(
            CODE_HISTORY_BLOCKER,
            "research diagnostic contains fields that are not safe to store",
        )
    blob = str(plain).casefold()
    if "sk-" in blob or "bearer" in blob or "api_key" in blob:
        raise ShiftAuditHistoryError(
            CODE_HISTORY_BLOCKER,
            "research diagnostic contains credential material",
        )
    return plain


@dataclass(frozen=True)
class ProfessionalAuditRecord:
    """One immutable professional result. A later audit is a new row."""

    schema_version: str
    artifact_id: str
    project_code: str
    work_date: str
    shift_type: Optional[str]
    crew_id: str
    source_record_ids: tuple[str, ...]
    source_version: Optional[str]
    execution_event_id: Optional[str]
    audit_run_id: Optional[str]
    audited_at_utc: str
    policy_version: str
    input_schema_version: str
    input_content_hash: str
    source_snapshot: Mapping[str, Any]
    production_context: Optional[Mapping[str, Any]]
    labor_semantics_authority: str
    completeness_limitations: tuple[str, ...]
    skill_results: Mapping[str, Any]
    criterion_results: tuple[Mapping[str, Any], ...]
    labor_assessments: tuple[Mapping[str, Any], ...]
    evaluation_boundaries: Mapping[str, Any]
    recommendation: Mapping[str, Any]
    proven_fund_recommendation: Optional[Mapping[str, Any]]
    research_diagnostic: Optional[Mapping[str, Any]]
    lineage_kind: str
    prior_artifact_id: Optional[str]
    artifact_content_hash: str
    record_content_hash: str
    persisted_at_utc: str
    storage_scope: str
    production_persistence: str
    supabase_migration_applied: bool
    automatic_reuse_authorized: bool

    def to_dict(self) -> dict[str, Any]:
        return to_plain(self)


def identity_body(record: ProfessionalAuditRecord) -> dict[str, Any]:
    body = record.to_dict()
    body.pop("artifact_id", None)
    body.pop("record_content_hash", None)
    body.pop("persisted_at_utc", None)
    return body


def build_professional_audit_record(
    execution: JointProfessionalExecution,
    *,
    persisted_at_utc: str,
    production_context: Optional[object] = None,
    research_diagnostic: Optional[Mapping[str, Any]] = None,
    proven_fund_recommendation: Optional[PartialLaborRecommendation] = None,
    lineage_kind: str = LINEAGE_UNSTATED,
    prior_artifact_id: Optional[str] = None,
    execution_event_id: Optional[str] = None,
    additional_limitations: tuple[str, ...] = (),
) -> ProfessionalAuditRecord:
    """Serialize the available result. Missing lineage stays unstated."""

    if lineage_kind not in LINEAGE_KINDS:
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "lineage kind is not a known relationship")
    if execution.managed_runtime_integration or execution.criterion_execution.evaluation.durable_history_persisted:
        raise ShiftAuditHistoryError(
            CODE_HISTORY_BLOCKER,
            "the evaluator must not claim persistence or managed-runtime integration",
        )
    assessment = execution.criterion_execution.assessment
    audit_input = assessment.audit_input
    if not audit_input.project_code.strip():
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "project_code is required")
    skills = {
        "s01": to_plain(assessment.s01),
        "s02": to_plain(assessment.s02),
        "s03": to_plain(assessment.s03),
        "s04": to_plain(assessment.s04),
        "s05": to_plain(assessment.s05),
        "s06": to_plain(assessment.s06),
        "s07": to_plain(assessment.s07),
        "s08": to_plain(assessment.s08),
        "s09": to_plain(assessment.s09),
        "s10": to_plain(assessment.s10),
        "s11": to_plain(assessment.s11),
        "s12": to_plain(assessment.s12),
    }
    criteria = tuple(to_plain(item) for item in execution.criterion_execution.evaluation.criteria.results)
    assessments = tuple(to_plain(item) for item in execution.criterion_execution.evaluation.labor_assessments)
    recommendation = to_plain(execution.recommendation)
    proven = None if proven_fund_recommendation is None else to_plain(proven_fund_recommendation)
    diagnostic = _screen_diagnostic(research_diagnostic)
    source_snapshot = to_plain(audit_input)
    context_plain = None if production_context is None else to_plain(production_context)
    limitations = tuple(
        dict.fromkeys(
            tuple(execution.criterion_execution.evaluation.shared_limitations)
            + tuple(additional_limitations)
        )
    )
    evaluation = execution.criterion_execution.evaluation
    boundaries = {
        "work_authorization_issued": evaluation.work_authorization_issued,
        "payroll_entitlement_modified": evaluation.payroll_entitlement_modified,
        "managerial_acceptance_issued": evaluation.managerial_acceptance_issued,
        "partial_labor_acceptance_algorithm_implemented": (
            evaluation.partial_labor_acceptance_algorithm_implemented
        ),
        "durable_history_persisted": evaluation.durable_history_persisted,
        "production_readiness_proven": evaluation.production_readiness_proven,
        "managed_runtime_integration": execution.managed_runtime_integration,
    }
    content = {
        "skills": skills,
        "criteria": list(criteria),
        "labor_assessments": list(assessments),
        "evaluation_boundaries": boundaries,
        "recommendation": recommendation,
        "proven_fund_recommendation": proven,
        "research_diagnostic": diagnostic,
        "limitations": list(limitations),
    }
    content_digest = content_hash(content)
    policy_version = str(assessment.s01.rules_version)
    semantics = (
        audit_input.labor_semantics_status.value
        if isinstance(audit_input.labor_semantics_status, Enum)
        else str(audit_input.labor_semantics_status)
    )
    skeleton = {
        "schema_version": PROFESSIONAL_HISTORY_SCHEMA_VERSION,
        "project_code": audit_input.project_code,
        "work_date": audit_input.work_date,
        "shift_type": audit_input.shift_type,
        "crew_id": audit_input.crew_id,
        "source_record_ids": list(audit_input.source_record_ids),
        "source_version": audit_input.source_version_ref,
        "execution_event_id": execution_event_id,
        "audit_run_id": assessment.s01.run_id,
        "audited_at_utc": assessment.s01.created_at_utc,
        "policy_version": policy_version,
        "input_schema_version": audit_input.schema_version,
        "input_content_hash": content_hash(source_snapshot),
        "source_snapshot": source_snapshot,
        "production_context": context_plain,
        "labor_semantics_authority": semantics,
        "completeness_limitations": list(limitations),
        "skill_results": skills,
        "criterion_results": list(criteria),
        "labor_assessments": list(assessments),
        "evaluation_boundaries": boundaries,
        "recommendation": recommendation,
        "proven_fund_recommendation": proven,
        "research_diagnostic": diagnostic,
        "lineage_kind": lineage_kind,
        "prior_artifact_id": prior_artifact_id,
        "artifact_content_hash": content_digest,
        "storage_scope": STORAGE_SCOPE,
        "production_persistence": PRODUCTION_PERSISTENCE,
        "supabase_migration_applied": False,
        "automatic_reuse_authorized": False,
    }
    artifact_id = content_hash(skeleton)
    record_hash = content_hash({**skeleton, "artifact_id": artifact_id})
    return ProfessionalAuditRecord(
        schema_version=PROFESSIONAL_HISTORY_SCHEMA_VERSION,
        artifact_id=artifact_id,
        project_code=audit_input.project_code,
        work_date=audit_input.work_date,
        shift_type=audit_input.shift_type,
        crew_id=audit_input.crew_id,
        source_record_ids=tuple(audit_input.source_record_ids),
        source_version=audit_input.source_version_ref,
        execution_event_id=execution_event_id,
        audit_run_id=assessment.s01.run_id,
        audited_at_utc=str(assessment.s01.created_at_utc),
        policy_version=policy_version,
        input_schema_version=audit_input.schema_version,
        input_content_hash=str(skeleton["input_content_hash"]),
        source_snapshot=source_snapshot,
        production_context=context_plain,
        labor_semantics_authority=semantics,
        completeness_limitations=limitations,
        skill_results=skills,
        criterion_results=criteria,
        labor_assessments=assessments,
        evaluation_boundaries=boundaries,
        recommendation=recommendation,
        proven_fund_recommendation=proven,
        research_diagnostic=diagnostic,
        lineage_kind=lineage_kind,
        prior_artifact_id=prior_artifact_id,
        artifact_content_hash=content_digest,
        record_content_hash=record_hash,
        persisted_at_utc=persisted_at_utc,
        storage_scope=STORAGE_SCOPE,
        production_persistence=PRODUCTION_PERSISTENCE,
        supabase_migration_applied=False,
        automatic_reuse_authorized=False,
    )


def record_from_dict(payload: Mapping[str, Any]) -> ProfessionalAuditRecord:
    return ProfessionalAuditRecord(
        schema_version=str(payload["schema_version"]),
        artifact_id=str(payload["artifact_id"]),
        project_code=str(payload["project_code"]),
        work_date=str(payload["work_date"]),
        shift_type=payload.get("shift_type"),
        crew_id=str(payload["crew_id"]),
        source_record_ids=tuple(payload.get("source_record_ids") or ()),
        source_version=payload.get("source_version"),
        execution_event_id=payload.get("execution_event_id"),
        audit_run_id=payload.get("audit_run_id"),
        audited_at_utc=str(payload["audited_at_utc"]),
        policy_version=str(payload["policy_version"]),
        input_schema_version=str(payload["input_schema_version"]),
        input_content_hash=str(payload["input_content_hash"]),
        source_snapshot=dict(payload.get("source_snapshot") or {}),
        production_context=payload.get("production_context"),
        labor_semantics_authority=str(payload["labor_semantics_authority"]),
        completeness_limitations=tuple(payload.get("completeness_limitations") or ()),
        skill_results=dict(payload.get("skill_results") or {}),
        criterion_results=tuple(dict(item) for item in payload.get("criterion_results") or ()),
        labor_assessments=tuple(dict(item) for item in payload.get("labor_assessments") or ()),
        evaluation_boundaries=dict(payload.get("evaluation_boundaries") or {}),
        recommendation=dict(payload.get("recommendation") or {}),
        proven_fund_recommendation=payload.get("proven_fund_recommendation"),
        research_diagnostic=payload.get("research_diagnostic"),
        lineage_kind=str(payload["lineage_kind"]),
        prior_artifact_id=payload.get("prior_artifact_id"),
        artifact_content_hash=str(payload["artifact_content_hash"]),
        record_content_hash=str(payload["record_content_hash"]),
        persisted_at_utc=str(payload["persisted_at_utc"]),
        storage_scope=str(payload["storage_scope"]),
        production_persistence=str(payload["production_persistence"]),
        supabase_migration_applied=bool(payload["supabase_migration_applied"]),
        automatic_reuse_authorized=bool(payload["automatic_reuse_authorized"]),
    )


def assert_record_integrity(record: ProfessionalAuditRecord) -> None:
    """Reject a forged identity or a source hash that does not match the snapshot."""

    body = identity_body(record)
    if record.schema_version != PROFESSIONAL_HISTORY_SCHEMA_VERSION:
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "professional history schema is not v0.2")
    if record.artifact_id != content_hash(body):
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "artifact identity does not match its body")
    if record.record_content_hash != content_hash({**body, "artifact_id": record.artifact_id}):
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "record hash does not match its body")
    if record.input_content_hash != content_hash(record.source_snapshot):
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "source hash does not match the stored snapshot")
    if record.automatic_reuse_authorized or record.supabase_migration_applied:
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "reuse and production migration are not claimed")
    if record.storage_scope != STORAGE_SCOPE or record.production_persistence != PRODUCTION_PERSISTENCE:
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "storage scope is local sqlite, not production")


def reuse_decision(
    record: ProfessionalAuditRecord,
    *,
    source_content_hash: Optional[str],
    policy_version: Optional[str],
) -> str:
    """A stored row is not a new evaluation. Shift identity alone is not reuse."""

    if record.automatic_reuse_authorized:
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "automatic reuse is not authorized")
    if not source_content_hash or not policy_version:
        return "COMPARABILITY_NOT_PROVEN"
    if (
        source_content_hash == record.input_content_hash
        and policy_version == record.policy_version
    ):
        return "STORED_ARTIFACT_RETRIEVAL"
    return "NOT_A_CURRENT_REEVALUATION"
