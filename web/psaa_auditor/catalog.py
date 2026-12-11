"""Server-side test shift catalog.

The browser submits a shift key. The project, date, crew, and source come
from this catalog. A later trusted production source or a narrow Excel
ingestion can replace the catalog entry. This module does not parse workbooks
and does not call the professional engine.
"""

from __future__ import annotations

from dataclasses import dataclass

from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture


@dataclass(frozen=True)
class TestShift:
    shift_key: str
    project_code: str
    work_date: str
    shift_type: str
    crew_id: str
    source_kind: str
    source_record_id: str
    engineering_context: str
    label: str


def authorized_test_shifts() -> tuple[TestShift, ...]:
    fixture = build_insulation_pipeline_fixture()
    source_ids = tuple(fixture.source_record_ids)
    return (
        TestShift(
            shift_key="fixture-insulation",
            project_code=fixture.project_code,
            work_date=fixture.work_date,
            shift_type=fixture.shift_type or "",
            crew_id=fixture.crew_id,
            source_kind=str(fixture.source_kind.value if hasattr(fixture.source_kind, "value") else fixture.source_kind),
            source_record_id=source_ids[0] if source_ids else "",
            engineering_context=fixture.labor_semantics_note or "",
            label="Обезличенная фикстура изоляции. Не производственная смена.",
        ),
    )


def lookup_test_shift(shift_key: str) -> TestShift | None:
    key = (shift_key or "").strip()
    for shift in authorized_test_shifts():
        if shift.shift_key == key:
            return shift
    return None
