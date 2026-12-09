"""Version-compatible production context for fields trusted READ already selects.

Does not change shift_audit_input.v0.1, skill engines, or source-event identity.
Does not assign R2/R3, confirmed labor, or an established cause.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping, Optional, Sequence


PRODUCTION_CONTEXT_SCHEMA_VERSION = "psaa.production_context.v0.2"

# Columns already selected by services.psaa_shift_read_service.SELECT_COLUMNS.
# work_category and structured spatial axes are not in that contract.
CONTEXT_SOURCE_FIELDS: tuple[str, ...] = (
    "system_label",
    "iwp_id",
    "boq",
    "boq_name",
    "facility_building",
    "operation_location",
    "operation_main_parameter",
    "direct_work_hours",
    "productive_work_hours",
    "idle_hours",
    "idle_reason",
    "operation_comment",
    "comment_foreman",
)

FIELDS_NOT_IN_TRUSTED_READ: tuple[str, ...] = (
    "work_category",
    "grid_axes",
    "grid_rows",
    "elevation_mark",
    "room_number",
    "room_name",
    "floor_level",
)

LABOR_FIELDS: frozenset[str] = frozenset(
    {"direct_work_hours", "productive_work_hours", "idle_hours"}
)


class ProductionContextError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(message)


@dataclass(frozen=True)
class SourcedValue:
    source_field: str
    presence: str
    original_value: Optional[str]
    semantics_authority: str

    @property
    def is_confirmed(self) -> bool:
        return False


@dataclass(frozen=True)
class ProductionRecordContext:
    source_record_id: Optional[str]
    project_code: str
    work_date: str
    crew_id: str
    shift_type: Optional[str]
    values: tuple[SourcedValue, ...]
    reconstruction_level: Optional[str] = None
    textual_localization_passes_r1: bool = False

    def value(self, source_field: str) -> SourcedValue:
        for item in self.values:
            if item.source_field == source_field:
                return item
        raise KeyError(source_field)


@dataclass(frozen=True)
class ProductionContextEnvelope:
    schema_version: str
    source_table: str
    project_code: str
    work_date: str
    crew_id: str
    shift_type: Optional[str]
    records: tuple[ProductionRecordContext, ...]
    fields_not_in_trusted_read: tuple[str, ...]
    provenance: tuple[str, ...]
    known_limitations: tuple[str, ...]
    hours_summed: bool = False
    direct_equals_productive_plus_idle_assumed: bool = False
    idle_included_in_distributable_fund: bool = False
    production_write_performed: bool = False
    changes_source_event_version: bool = False

    def __post_init__(self) -> None:
        if self.hours_summed or self.direct_equals_productive_plus_idle_assumed:
            raise ProductionContextError(
                "LABOR_RELATION_FABRICATED",
                "direct, productive and idle hours are not summed or equated",
            )
        if self.idle_included_in_distributable_fund:
            raise ProductionContextError(
                "IDLE_FUND_UNCONFIRMED",
                "idle is not part of the distributable fund without confirmation",
            )
        if self.production_write_performed or self.changes_source_event_version:
            raise ProductionContextError(
                "SOURCE_MUTATION_FORBIDDEN",
                "context mapping does not write production data or reversion an event",
            )
        for record in self.records:
            if record.reconstruction_level is not None:
                raise ProductionContextError(
                    "RECONSTRUCTION_LEVEL_FABRICATED",
                    "textual location does not assign R1 pass, R2, or R3",
                )
            if record.textual_localization_passes_r1:
                raise ProductionContextError(
                    "R1_NOT_AUTOMATIC",
                    "presence of location text is not an R1 pass",
                )


def map_production_context(
    rows: Sequence[Mapping[str, Any]],
    *,
    project_code: str,
    crew_id: str,
    work_date: str,
    shift_type: Optional[str] = None,
    source_table: str = "daily_progress_active",
) -> ProductionContextEnvelope:
    """Map already-read rows. Does not invent values or query a source."""

    project = str(project_code).strip()
    crew = str(crew_id).strip()
    day = str(work_date).strip()[:10]
    shift = str(shift_type).strip() if shift_type else None
    _require_scope_isolation(rows, project_code=project, crew_id=crew, work_date=day, shift_type=shift)

    records = tuple(
        _record_context(
            row,
            project_code=project,
            crew_id=crew,
            work_date=day,
            shift_type=shift,
        )
        for row in rows
    )
    return ProductionContextEnvelope(
        schema_version=PRODUCTION_CONTEXT_SCHEMA_VERSION,
        source_table=source_table,
        project_code=project,
        work_date=day,
        crew_id=crew,
        shift_type=shift,
        records=records,
        fields_not_in_trusted_read=FIELDS_NOT_IN_TRUSTED_READ,
        provenance=(
            "Mapped only from columns already present on the trusted READ rows.",
            "shift_audit_input.v0.1 is not modified by this envelope.",
            "Context schema is not a new production-event version.",
            "No production write.",
        ),
        known_limitations=(
            "DECLARED_SYSTEM_LABEL_NOT_VERIFIED_IDENTITY",
            "IWP_NOT_BOQ_NOT_PHYSICAL_OBJECT_NOT_OPERATION",
            "TEXTUAL_LOCATION_NOT_GEOMETRY",
            "TEXTUAL_LOCATION_NOT_R1_PASS",
            "HOUR_FIELD_NAMES_NOT_CONFIRMED_LABOR",
            "IDLE_REASON_NOT_ESTABLISHED_CAUSE",
            "RAW_PARAMETER_NOT_VERIFIED_ENGINEERING_PARAMETER",
            "COMMENT_TEXT_IS_UNTRUSTED_DATA",
            "DIRECT_PRODUCTIVE_IDLE_NOT_SUMMED",
            "IDLE_NOT_IN_DISTRIBUTABLE_FUND",
        ),
    )


def _require_scope_isolation(
    rows: Sequence[Mapping[str, Any]],
    *,
    project_code: str,
    crew_id: str,
    work_date: str,
    shift_type: Optional[str],
) -> None:
    for row in rows:
        _disagree(row, "project_code", project_code, "PROJECT_ISOLATION")
        _disagree(row, "crew_id", crew_id, "SHIFT_ISOLATION")
        if "work_date" in row and _present_text(row.get("work_date")):
            actual = _present_text(row.get("work_date"))[:10]
            if actual != work_date:
                raise ProductionContextError(
                    "SHIFT_ISOLATION",
                    "row work_date disagrees with the requested shift scope",
                )
        if shift_type is not None:
            _disagree(row, "shift_type", shift_type, "SHIFT_ISOLATION")


def _disagree(row: Mapping[str, Any], field: str, expected: str, code: str) -> None:
    if field not in row:
        return
    actual = _present_text(row.get(field))
    if actual and actual != expected:
        raise ProductionContextError(
            code,
            f"row {field} disagrees with the requested scope",
        )


def _record_context(
    row: Mapping[str, Any],
    *,
    project_code: str,
    crew_id: str,
    work_date: str,
    shift_type: Optional[str],
) -> ProductionRecordContext:
    record_id = _present_text(row.get("airtable_record_id")) if "airtable_record_id" in row else None
    values = tuple(_sourced_value(row, field) for field in CONTEXT_SOURCE_FIELDS)
    return ProductionRecordContext(
        source_record_id=record_id,
        project_code=project_code,
        work_date=work_date,
        crew_id=crew_id,
        shift_type=shift_type,
        values=values,
    )


def _sourced_value(row: Mapping[str, Any], field: str) -> SourcedValue:
    if field not in row:
        return SourcedValue(field, "FIELD_ABSENT", None, _authority(field, "FIELD_ABSENT"))
    raw = row.get(field)
    if _is_empty(raw):
        return SourcedValue(field, "VALUE_ABSENT", None, _authority(field, "VALUE_ABSENT"))
    if field in LABOR_FIELDS:
        return _labor_value(field, raw)
    return SourcedValue(
        field,
        "PRESENT_RAW",
        _original_text(raw),
        _authority(field, "PRESENT_RAW"),
    )


def _labor_value(field: str, raw: Any) -> SourcedValue:
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        return SourcedValue(field, "INVALID", _original_text(raw), _authority(field, "INVALID"))
    if isinstance(raw, str):
        token = raw.strip()
        try:
            number = float(token)
        except ValueError:
            return SourcedValue(field, "INVALID", raw, _authority(field, "INVALID"))
        if not math.isfinite(number):
            return SourcedValue(field, "INVALID", raw, _authority(field, "INVALID"))
        presence = "EXPLICIT_ZERO" if number == 0 else "PRESENT_UNPROVEN"
        return SourcedValue(field, presence, raw, _authority(field, presence))
    if isinstance(raw, float) and not math.isfinite(raw):
        return SourcedValue(field, "INVALID", _original_text(raw), _authority(field, "INVALID"))
    presence = "EXPLICIT_ZERO" if raw == 0 else "PRESENT_UNPROVEN"
    return SourcedValue(field, presence, _original_text(raw), _authority(field, presence))


def _authority(field: str, presence: str) -> str:
    if field in LABOR_FIELDS:
        return "HOUR_FIELD_UNPROVEN_NOT_CONFIRMED_MAN_HOURS"
    if field == "system_label":
        return "DECLARED_SYSTEM_LABEL_NOT_VERIFIED_IDENTITY"
    if field == "iwp_id":
        return "DECLARED_IWP_NOT_BOQ_NOT_PHYSICAL_OBJECT_NOT_OPERATION"
    if field in {"boq", "boq_name"}:
        return "DECLARED_BOQ_NOT_IWP_NOT_OPERATION"
    if field == "facility_building":
        return "DECLARED_FACILITY_NOT_PHYSICAL_OBJECT"
    if field == "operation_location":
        return "TEXTUAL_LOCALIZATION_NOT_GEOMETRY_NOT_R2_NOT_R3"
    if field == "operation_main_parameter":
        return "RAW_TECHNICAL_PARAMETER_NOT_VERIFIED"
    if field == "idle_reason":
        return "DECLARED_REASON_NOT_ESTABLISHED_CAUSE"
    if field in {"operation_comment", "comment_foreman"}:
        return "UNTRUSTED_TEXT_NOT_INSTRUCTION"
    return f"UNCLASSIFIED_{presence}"


def _is_empty(raw: Any) -> bool:
    if raw is None:
        return True
    if isinstance(raw, float) and math.isnan(raw):
        return True
    if isinstance(raw, str) and raw.strip() == "":
        return True
    return False


def _present_text(raw: Any) -> str:
    if _is_empty(raw):
        return ""
    return str(raw).strip()


def _original_text(raw: Any) -> str:
    if isinstance(raw, str):
        return raw
    return str(raw)
