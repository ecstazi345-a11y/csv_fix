"""Contracts for Meeting Agent Increment 02 — assignment registry read."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AssignmentTask:
    task_id: str
    project: str
    block: str
    owner: str
    assignment: str
    due_date: str
    status: str
    expected_result: str
    control_auto: str
    technical_spec: str
    operation_code: str
    meeting_date: str
    accepted_by: str
    acceptance_date: str
    fact_confirmation: str
    fact_hours: str
    accepted_hours: str
    constraint_reason: str
    evidence_link: str
    depends_on: tuple[str, ...] = ()
    feeds: tuple[str, ...] = ()


@dataclass(frozen=True)
class AssignmentRelation:
    relation_id: str
    project: str
    source_id: str
    dependent_id: str
    relation_type: str
    condition: str
    status: str


@dataclass
class AssignmentRegistrySnapshot:
    spreadsheet_id: str
    tasks_sheet: str
    relations_sheet: str
    read_mode: str
    tasks: list[AssignmentTask] = field(default_factory=list)
    relations: list[AssignmentRelation] = field(default_factory=list)

    def to_public_dict(self, *, include_details: bool = False) -> dict[str, object]:
        tasks: list[dict[str, object]] = []
        for task in self.tasks:
            item: dict[str, object] = {
                "task_id": task.task_id,
                "assignment": task.assignment,
                "owner": task.owner,
                "due_date": task.due_date,
                "status": task.status,
                "expected_result": task.expected_result,
                "operation_code": task.operation_code,
                "depends_on": list(task.depends_on),
                "feeds": list(task.feeds),
            }
            if include_details:
                item.update(
                    {
                        "project": task.project,
                        "block": task.block,
                        "control_auto": task.control_auto,
                        "technical_spec": task.technical_spec,
                        "meeting_date": task.meeting_date,
                        "accepted_by": task.accepted_by,
                        "acceptance_date": task.acceptance_date,
                        "fact_confirmation": task.fact_confirmation,
                        "fact_hours": task.fact_hours,
                        "accepted_hours": task.accepted_hours,
                        "constraint_reason": task.constraint_reason,
                        "evidence_link": task.evidence_link,
                    }
                )
            tasks.append(item)
        return {
            "spreadsheet_id": self.spreadsheet_id,
            "tasks_sheet": self.tasks_sheet,
            "relations_sheet": self.relations_sheet,
            "read_mode": self.read_mode,
            "task_count": len(self.tasks),
            "relation_count": len(self.relations),
            "tasks": tasks,
            "relations": [
                {
                    "relation_id": rel.relation_id,
                    "source_id": rel.source_id,
                    "dependent_id": rel.dependent_id,
                    "relation_type": rel.relation_type,
                    "condition": rel.condition,
                    "status": rel.status,
                }
                for rel in self.relations
            ],
        }
