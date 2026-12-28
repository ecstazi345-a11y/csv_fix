"""Contracts for Meeting Agent Increment 03 — meeting intelligence."""

from __future__ import annotations

from dataclasses import dataclass, field


CHANGE_FIELDS = (
    "due_date",
    "owner",
    "status",
    "assignment",
    "expected_result",
)


@dataclass(frozen=True)
class TranscriptUtterance:
    speaker: str
    timestamp: str
    text: str


@dataclass(frozen=True)
class Evidence:
    quote: str
    timestamp: str
    speaker: str


@dataclass(frozen=True)
class ProposedChange:
    task_id: str
    field: str
    current_value: str
    proposed_value: str
    quote: str
    timestamp: str
    speaker: str
    requires_manager_confirmation: bool = True


@dataclass(frozen=True)
class NewAssignmentProposal:
    assignment: str
    owner: str
    due_date: str
    expected_result: str
    quote: str
    timestamp: str
    speaker: str
    requires_manager_confirmation: bool = True


@dataclass(frozen=True)
class ClarificationItem:
    reason: str
    quote: str
    timestamp: str
    speaker: str
    candidate_task_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class DiscussedUnchanged:
    task_id: str
    assignment: str
    owner: str
    due_date: str
    status: str
    expected_result: str
    quote: str
    timestamp: str
    speaker: str


@dataclass
class MeetingIntelligenceReport:
    meeting_id: str
    meeting_date: str
    transcript_path: str
    analysis_mode: str
    yandex_used: bool
    discussed_task_ids: list[str] = field(default_factory=list)
    proposed_changes: list[ProposedChange] = field(default_factory=list)
    new_assignments: list[NewAssignmentProposal] = field(default_factory=list)
    clarifications: list[ClarificationItem] = field(default_factory=list)
    discussed_unchanged: list[DiscussedUnchanged] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    validation_rejections: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "meeting_id": self.meeting_id,
            "meeting_date": self.meeting_date,
            "transcript_path": self.transcript_path,
            "analysis_mode": self.analysis_mode,
            "yandex_used": self.yandex_used,
            "google_sheets_write": False,
            "requires_manager_confirmation": True,
            "discussed_task_ids": list(self.discussed_task_ids),
            "proposed_changes": [item.__dict__ for item in self.proposed_changes],
            "new_assignments": [item.__dict__ for item in self.new_assignments],
            "clarifications": [
                {
                    **item.__dict__,
                    "candidate_task_ids": list(item.candidate_task_ids),
                }
                for item in self.clarifications
            ],
            "discussed_unchanged": [item.__dict__ for item in self.discussed_unchanged],
            "notes": list(self.notes),
            "validation_rejections": [dict(item) for item in self.validation_rejections],
        }
