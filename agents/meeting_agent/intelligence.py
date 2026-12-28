"""Deterministic meeting intelligence with fail-closed validation.

LLM proposals, when present, are untrusted and must pass these rules.
Expected results are not treated as completed work.
The speaker is not treated as the assignment owner.
"""

from __future__ import annotations

import re

from agents.meeting_agent.intelligence_contracts import (
    CHANGE_FIELDS,
    ClarificationItem,
    DiscussedUnchanged,
    MeetingIntelligenceReport,
    NewAssignmentProposal,
    ProposedChange,
    TranscriptUtterance,
)
from agents.meeting_agent.intelligence_normalize import (
    normalize_text,
    parse_spoken_or_numeric_date,
    surname,
)
from agents.meeting_agent.sheets_contracts import AssignmentTask
from agents.meeting_agent.transcript_parse import parse_transcript, transcript_plain_text

_DONE_MARKERS = (
    "принято",
    "выполнен",
    "сделано",
    "закрыт",
    "готово и принято",
)
_EXPECTED_MARKERS = (
    "ожидаемый результат",
    "на выходе",
    "должен",
    "нужно получить",
)
_NEW_MARKERS = (
    "новое поручение",
    "новая задача",
    "поставить задачу",
    "нужно поручить",
)
_NO_DECISION_MARKERS = (
    "решения не приняли",
    "решение не принято",
    "решение не приняли",
    "без решения",
    "возможный перенос",
)
_DECISION_MARKERS = (
    "принимаю решение",
    "утверждаю",
)
_OBJECTION_MARKERS = (
    "возражаю",
    "не согласен",
    "не согласна",
)
_TASK_ID_RE = re.compile(r"\b([A-Za-z]{2,}-\d{3}(?:\.\d{2})?)\b")
_UTTERANCE_TIMESTAMP_RE = re.compile(r"^\d{2}:\d{2}:\d{2}$")
_REJECTION_KEYS = ("part_id", "task_id", "field", "expected_type", "actual_type", "reason")
_TRANSFER_TO_DATE_RE = re.compile(
    r"\bна\s+(\d{1,2}[./]\d{1,2}[./]\d{2,4})\b",
    re.IGNORECASE,
)


def analyze_meeting(
    *,
    transcript_text: str,
    tasks: list[AssignmentTask],
    meeting_id: str,
    meeting_date: str,
    transcript_path: str,
    llm_payload: dict | None = None,
    yandex_used: bool = False,
) -> MeetingIntelligenceReport:
    utterances = parse_transcript(transcript_text)
    report = MeetingIntelligenceReport(
        meeting_id=meeting_id,
        meeting_date=meeting_date,
        transcript_path=transcript_path,
        analysis_mode="deterministic+yandexgpt" if yandex_used else "deterministic",
        yandex_used=yandex_used,
    )
    blocks = _split_blocks(utterances)
    mentioned_owners = _mentioned_owners(utterances, tasks)
    for block in blocks:
        _analyze_block(block, tasks, mentioned_owners, report)
    if llm_payload:
        _merge_llm_payload(llm_payload, tasks, utterances, report)
    _finalize(report, tasks)
    if not report.discussed_task_ids and not report.clarifications:
        report.notes.append("В расшифровке не найдено уверенного совпадения с реестром поручений.")
    report.notes.append("Изменения в Google Sheets не вносились.")
    report.notes.append("Все предложения требуют подтверждения руководителем.")
    return report


def compact_registry(tasks: list[AssignmentTask]) -> list[dict[str, str]]:
    return [
        {
            "task_id": task.task_id,
            "assignment": task.assignment,
            "owner": task.owner,
            "due_date": task.due_date,
            "status": task.status,
            "expected_result": task.expected_result,
        }
        for task in tasks
    ]


def _split_blocks(utterances: list[TranscriptUtterance]) -> list[list[TranscriptUtterance]]:
    blocks: list[list[TranscriptUtterance]] = []
    current: list[TranscriptUtterance] = []
    current_ids: set[str] = set()
    for item in utterances:
        text = normalize_text(item.text).strip(".")
        item_ids = _task_ids_in(item.text)
        starts_new = text in {"дальше", "следующее"} or text.startswith("так ")
        switched_task = bool(item_ids and current_ids and item_ids.isdisjoint(current_ids))
        if (starts_new or switched_task) and current:
            blocks.append(current)
            current = [item]
            current_ids = set(item_ids)
            continue
        current.append(item)
        current_ids.update(item_ids)
    if current:
        blocks.append(current)
    return blocks or [utterances]


def _analyze_block(
    block: list[TranscriptUtterance],
    tasks: list[AssignmentTask],
    mentioned_owners: set[str],
    report: MeetingIntelligenceReport,
) -> None:
    blob = " ".join(item.text for item in block)
    if not blob.strip():
        return
    scored = sorted(
        ((_score_task(task, blob), task) for task in tasks),
        key=lambda item: item[0],
        reverse=True,
    )
    best_score, best_task = scored[0]
    second_score = scored[1][0] if len(scored) > 1 else 0
    evidence = _best_evidence(block)
    if best_score < 3:
        if any(marker in normalize_text(blob) for marker in _NEW_MARKERS):
            report.clarifications.append(
                ClarificationItem(
                    reason="possible_new_assignment_needs_confirmation",
                    quote=evidence.text,
                    timestamp=evidence.timestamp,
                    speaker=evidence.speaker,
                )
            )
        return
    if best_score - second_score < 2 and second_score >= 3:
        report.clarifications.append(
            ClarificationItem(
                reason="ambiguous_task_match",
                quote=evidence.text,
                timestamp=evidence.timestamp,
                speaker=evidence.speaker,
                candidate_task_ids=(best_task.task_id, scored[1][1].task_id),
            )
        )
        return

    spoken_owner = _extract_owner_mention(block, mentioned_owners)
    speaker_surname = surname(evidence.speaker)
    if spoken_owner and speaker_surname and spoken_owner == speaker_surname:
        # Speaker may also be an owner of other tasks; do not auto-assign from speaker identity.
        spoken_owner = spoken_owner
    due = _extract_due(block)
    status = _extract_status(blob)
    changes: list[ProposedChange] = []
    if due and _objection_without_decision(blob):
        report.clarifications.append(
            ClarificationItem(
                reason="due_date_disputed_needs_manager_confirmation",
                quote=evidence.text,
                timestamp=evidence.timestamp,
                speaker=evidence.speaker,
                candidate_task_ids=(best_task.task_id,),
            )
        )
        due = ""
    if due and best_task.due_date and due != best_task.due_date and not _no_decision(blob):
        changes.append(_change(best_task, "due_date", best_task.due_date, due, _due_evidence(block, due, evidence)))
    elif due and not best_task.due_date and not _no_decision(blob):
        changes.append(_change(best_task, "due_date", best_task.due_date, due, _due_evidence(block, due, evidence)))
    if spoken_owner and surname(best_task.owner) and spoken_owner != surname(best_task.owner):
        changes.append(_change(best_task, "owner", best_task.owner, spoken_owner, evidence))
    if status and status != normalize_text(best_task.status):
        if _looks_like_expected_result_only(blob) and status in {"принято", "выполнен"}:
            report.clarifications.append(
                ClarificationItem(
                    reason="expected_result_is_not_completed_work",
                    quote=evidence.text,
                    timestamp=evidence.timestamp,
                    speaker=evidence.speaker,
                    candidate_task_ids=(best_task.task_id,),
                )
            )
        else:
            changes.append(_change(best_task, "status", best_task.status, status, evidence))

    report.discussed_task_ids.append(best_task.task_id)
    if changes:
        report.proposed_changes.extend(changes)
        return
    report.discussed_unchanged.append(
        DiscussedUnchanged(
            task_id=best_task.task_id,
            assignment=best_task.assignment,
            owner=best_task.owner,
            due_date=best_task.due_date,
            status=best_task.status,
            expected_result=best_task.expected_result,
            quote=evidence.text,
            timestamp=evidence.timestamp,
            speaker=evidence.speaker,
        )
    )


def _score_task(task: AssignmentTask, blob: str) -> int:
    text = normalize_text(blob)
    score = 0
    assignment = normalize_text(task.assignment)
    for token in assignment.split():
        if len(token) >= 4 and token in text:
            score += 2
    aliases = _aliases(task)
    for alias in aliases:
        if alias in text:
            score += 3
    owner_surname = surname(task.owner)
    if owner_surname and owner_surname in text:
        score += 2
    due = parse_spoken_or_numeric_date(blob)
    if due and task.due_date and due == task.due_date:
        score += 2
    elif due and task.due_date and due != task.due_date:
        score -= 1
    if normalize_text(task.operation_code) and normalize_text(task.operation_code) in text:
        score += 3
    task_id = normalize_text(task.task_id)
    if task_id and task_id in text:
        score += 5
    return score


def _aliases(task: AssignmentTask) -> tuple[str, ...]:
    assignment = normalize_text(task.assignment)
    aliases = [assignment]
    if "фа" in assignment.split() or assignment.endswith(" фа") or " фа" in f" {assignment}":
        aliases.extend(["факторн", "факторного анализа", "фа"])
    if "вор" in assignment or "расцен" in assignment:
        aliases.extend(["вор", "расцен", "ведомост", "объемов работ", "объёмов работ"])
    expected = normalize_text(task.expected_result)
    if "факторн" in expected or "фа " in f"{expected} ":
        aliases.append("факторн")
    return tuple(dict.fromkeys(aliases))


def _mentioned_owners(utterances: list[TranscriptUtterance], tasks: list[AssignmentTask]) -> set[str]:
    known = {surname(task.owner) for task in tasks if surname(task.owner)}
    found: set[str] = set()
    for item in utterances:
        token = surname(item.text)
        if token in known:
            found.add(token)
    return found


def _extract_owner_mention(block: list[TranscriptUtterance], known: set[str]) -> str:
    for item in block:
        token = surname(item.text)
        if token in known:
            return token
    return ""


def quote_is_explicit_decision(quote: str) -> bool:
    """True only when the quote itself states a decision and does not retract it."""
    if _no_decision(quote) or _objection_without_decision(quote):
        return False
    return _has_manager_decision(quote)


def _explicit_decision_due(block: list[TranscriptUtterance]) -> str:
    found = ""
    for item in block:
        if not quote_is_explicit_decision(item.text):
            continue
        due = _extract_transfer_target(item.text) or parse_spoken_or_numeric_date(item.text)
        if due:
            found = due
    return found


def _extract_due(block: list[TranscriptUtterance]) -> str:
    decision_due = _explicit_decision_due(block)
    if decision_due:
        return decision_due
    blob = " ".join(item.text for item in block)
    if _no_decision(blob):
        return ""
    transferred = _extract_transfer_target(blob)
    if transferred:
        return transferred
    window = ""
    for item in block:
        window = f"{window} {item.text}".strip()
        parsed = parse_spoken_or_numeric_date(window)
        if parsed:
            return parsed
    return parse_spoken_or_numeric_date(blob)


def _extract_transfer_target(blob: str) -> str:
    match = _TRANSFER_TO_DATE_RE.search(blob or "")
    if not match:
        return ""
    return parse_spoken_or_numeric_date(match.group(1))


def _no_decision(blob: str) -> bool:
    text = normalize_text(blob)
    return any(marker in text for marker in _NO_DECISION_MARKERS)


def _has_manager_decision(blob: str) -> bool:
    text = normalize_text(blob)
    return any(marker in text for marker in _DECISION_MARKERS)


def _objection_without_decision(blob: str) -> bool:
    text = normalize_text(blob)
    return any(marker in text for marker in _OBJECTION_MARKERS) and not _has_manager_decision(blob)


def _task_ids_in(text: str) -> set[str]:
    return {match.group(1).upper() for match in _TASK_ID_RE.finditer(text or "")}


def _due_evidence(
    block: list[TranscriptUtterance],
    due: str,
    fallback: TranscriptUtterance,
) -> TranscriptUtterance:
    decision_match: TranscriptUtterance | None = None
    date_match: TranscriptUtterance | None = None
    for item in block:
        text = normalize_text(item.text)
        has_date = bool(due and due in item.text) or _extract_transfer_target(item.text) == due
        if has_date and any(marker in text for marker in _DECISION_MARKERS):
            decision_match = item
        elif has_date and date_match is None:
            date_match = item
    return decision_match or date_match or fallback


def _extract_status(blob: str) -> str:
    text = normalize_text(blob)
    if _looks_like_expected_result_only(blob):
        return ""
    for marker in _DONE_MARKERS:
        if marker in text:
            return marker
    if "в работе" in text:
        return "в работе"
    return ""


def _looks_like_expected_result_only(blob: str) -> bool:
    text = normalize_text(blob)
    return any(marker in text for marker in _EXPECTED_MARKERS) and not any(
        marker in text for marker in ("работа выполнена", "поручение принято", "закрыли задачу")
    )


def _best_evidence(block: list[TranscriptUtterance]) -> TranscriptUtterance:
    for item in block:
        if len(item.text) > 12:
            return item
    return block[0]


def _change(
    task: AssignmentTask,
    field: str,
    current: str,
    proposed: str,
    evidence: TranscriptUtterance,
) -> ProposedChange:
    return ProposedChange(
        task_id=task.task_id,
        field=field,
        current_value=current,
        proposed_value=proposed,
        quote=evidence.text,
        timestamp=evidence.timestamp,
        speaker=evidence.speaker,
        requires_manager_confirmation=True,
    )


def _add_validation_rejection(
    report: MeetingIntelligenceReport,
    *,
    part_id: str,
    task_id: str,
    field_name: str,
    expected_type: str,
    actual_type: str,
    reason: str,
) -> None:
    item = {
        "part_id": part_id,
        "task_id": task_id,
        "field": field_name,
        "expected_type": expected_type,
        "actual_type": actual_type,
        "reason": reason,
    }
    key = tuple(item[name] for name in _REJECTION_KEYS)
    seen = {tuple(existing.get(name, "") for name in _REJECTION_KEYS) for existing in report.validation_rejections}
    if key in seen:
        return
    report.validation_rejections.append(item)


def _quote_in_transcript(quote: str, transcript: str) -> bool:
    if not quote:
        return False
    if quote in transcript:
        return True
    return normalize_text(quote) in normalize_text(transcript)


def _quote_utterances(quote: str, utterances: list[TranscriptUtterance]) -> list[TranscriptUtterance]:
    if not quote:
        return []
    normalized = normalize_text(quote)
    return [
        item
        for item in utterances
        if quote in item.text or (normalized and normalized in normalize_text(item.text))
    ]


def _resolve_evidence_timestamp(
    raw_timestamp: object,
    quote: str,
    utterances: list[TranscriptUtterance],
) -> tuple[str, str, dict[str, str] | None]:
    """Accept only a timestamp of an utterance that contains the quote."""
    matches = _quote_utterances(quote, utterances)
    if raw_timestamp is None or (isinstance(raw_timestamp, str) and not raw_timestamp.strip()):
        if len(matches) == 1:
            return matches[0].timestamp, matches[0].speaker, None
        return "", "", {
            "expected_type": "utterance_timestamp",
            "actual_type": "missing",
            "reason": "evidence_timestamp_missing",
        }
    if not isinstance(raw_timestamp, str) or not _UTTERANCE_TIMESTAMP_RE.fullmatch(raw_timestamp.strip()):
        return "", "", {
            "expected_type": "utterance_timestamp",
            "actual_type": type(raw_timestamp).__name__,
            "reason": "timestamp_not_a_single_utterance",
        }
    timestamp = raw_timestamp.strip()
    timed = [item for item in matches if item.timestamp == timestamp]
    if not timed:
        return "", "", {
            "expected_type": "utterance_timestamp",
            "actual_type": "str",
            "reason": "timestamp_quote_mismatch",
        }
    return timestamp, timed[-1].speaker, None


def _merge_llm_payload(
    payload: dict,
    tasks: list[AssignmentTask],
    utterances: list[TranscriptUtterance],
    report: MeetingIntelligenceReport,
) -> None:
    known_ids = {task.task_id for task in tasks}
    transcript = transcript_plain_text(utterances)
    for raw in payload.get("validation_rejections") or []:
        if not isinstance(raw, dict):
            continue
        _add_validation_rejection(
            report,
            part_id=str(raw.get("part_id") or ""),
            task_id=str(raw.get("task_id") or ""),
            field_name=str(raw.get("field") or ""),
            expected_type=str(raw.get("expected_type") or ""),
            actual_type=str(raw.get("actual_type") or ""),
            reason=str(raw.get("reason") or ""),
        )
    for raw in payload.get("proposed_changes") or []:
        if not isinstance(raw, dict):
            continue
        task_id = str(raw.get("task_id") or "")
        field = str(raw.get("field") or "")
        proposed = str(raw.get("proposed_value") or "")
        quote = str(raw.get("quote") or "")
        if task_id not in known_ids or field not in CHANGE_FIELDS:
            report.clarifications.append(
                ClarificationItem(
                    reason="llm_change_rejected_unknown_task_or_field",
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,) if task_id else (),
                )
            )
            continue
        if quote and not _quote_in_transcript(quote, transcript):
            _add_validation_rejection(
                report,
                part_id=str(raw.get("_part_id") or ""),
                task_id=task_id,
                field_name=field,
                expected_type="transcript_quote",
                actual_type=type(raw.get("quote")).__name__,
                reason="llm_quote_not_found_in_transcript",
            )
            report.clarifications.append(
                ClarificationItem(
                    reason="llm_quote_not_found_in_transcript",
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,),
                )
            )
            continue
        task = next(item for item in tasks if item.task_id == task_id)
        current = str(getattr(task, field))
        if not proposed or proposed == current:
            continue
        mentioned_ids = [
            known_id
            for known_id in known_ids
            if normalize_text(known_id) and normalize_text(known_id) in normalize_text(quote)
        ]
        if mentioned_ids and task_id not in mentioned_ids:
            report.clarifications.append(
                ClarificationItem(
                    reason="llm_quote_task_mismatch",
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,),
                )
            )
            continue
        if field == "due_date" and _no_decision(quote):
            report.clarifications.append(
                ClarificationItem(
                    reason="due_date_discussed_without_decision",
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,),
                )
            )
            continue
        if field == "due_date" and parse_spoken_or_numeric_date(proposed) == "":
            if proposed not in transcript:
                report.clarifications.append(
                    ClarificationItem(
                        reason="invented_or_unconfirmed_due_date",
                        quote=quote,
                        timestamp=str(raw.get("timestamp") or ""),
                        speaker="",
                        candidate_task_ids=(task_id,),
                    )
                )
                continue
        timestamp, speaker, rejection = _resolve_evidence_timestamp(raw.get("timestamp"), quote, utterances)
        if rejection is not None:
            _add_validation_rejection(
                report,
                part_id=str(raw.get("_part_id") or ""),
                task_id=task_id,
                field_name=field,
                expected_type=rejection["expected_type"],
                actual_type=rejection["actual_type"],
                reason=rejection["reason"],
            )
            report.clarifications.append(
                ClarificationItem(
                    reason=rejection["reason"],
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,),
                )
            )
            continue
        already = {
            (item.task_id, item.field, item.proposed_value) for item in report.proposed_changes
        }
        if (task_id, field, proposed) in already:
            continue
        report.proposed_changes.append(
            ProposedChange(
                task_id=task_id,
                field=field,
                current_value=current,
                proposed_value=proposed,
                quote=quote,
                timestamp=timestamp,
                speaker=speaker,
                requires_manager_confirmation=True,
            )
        )
    for raw in payload.get("new_assignments") or []:
        if not isinstance(raw, dict):
            continue
        assignment = str(raw.get("assignment") or "").strip()
        if not assignment:
            continue
        if _is_duplicate(assignment, tasks):
            report.clarifications.append(
                ClarificationItem(
                    reason="duplicate_assignment_rejected",
                    quote=str(raw.get("quote") or assignment),
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                )
            )
            continue
        quote = str(raw.get("quote") or "").strip()
        part_id = str(raw.get("_part_id") or "")
        task_id = str(raw.get("task_id") or "")
        if not quote or not _quote_in_transcript(quote, transcript):
            _add_validation_rejection(
                report,
                part_id=part_id,
                task_id=task_id,
                field_name="new_assignment",
                expected_type="transcript_quote",
                actual_type="missing" if not quote else type(raw.get("quote")).__name__,
                reason="evidence_quote_missing" if not quote else "llm_quote_not_found_in_transcript",
            )
            report.clarifications.append(
                ClarificationItem(
                    reason="evidence_quote_missing" if not quote else "llm_quote_not_found_in_transcript",
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,) if task_id else (),
                )
            )
            continue
        timestamp, speaker, rejection = _resolve_evidence_timestamp(raw.get("timestamp"), quote, utterances)
        if rejection is not None:
            _add_validation_rejection(
                report,
                part_id=part_id,
                task_id=task_id,
                field_name="new_assignment",
                expected_type=rejection["expected_type"],
                actual_type=rejection["actual_type"],
                reason=rejection["reason"],
            )
            report.clarifications.append(
                ClarificationItem(
                    reason=rejection["reason"],
                    quote=quote,
                    timestamp=str(raw.get("timestamp") or ""),
                    speaker="",
                    candidate_task_ids=(task_id,) if task_id else (),
                )
            )
            continue
        report.new_assignments.append(
            NewAssignmentProposal(
                assignment=assignment,
                owner=str(raw.get("owner") or ""),
                due_date=str(raw.get("due_date") or ""),
                expected_result=str(raw.get("expected_result") or ""),
                quote=quote,
                timestamp=timestamp,
                speaker=speaker,
                requires_manager_confirmation=True,
            )
        )
    seen_clarifications = {
        (item.reason, item.quote, item.timestamp) for item in report.clarifications
    }
    for raw in payload.get("clarifications") or []:
        if not isinstance(raw, dict):
            continue
        quote = str(raw.get("quote") or "")
        part_id = str(raw.get("_part_id") or "")
        task_id = str(raw.get("task_id") or "")
        if not quote and str(raw.get("clarification") or "").strip():
            _add_validation_rejection(
                report,
                part_id=part_id,
                task_id=task_id,
                field_name="clarification",
                expected_type="transcript_quote",
                actual_type="missing",
                reason="evidence_quote_missing",
            )
        if quote and not _quote_in_transcript(quote, transcript):
            _add_validation_rejection(
                report,
                part_id=part_id,
                task_id=task_id,
                field_name="clarification",
                expected_type="transcript_quote",
                actual_type=type(raw.get("quote")).__name__,
                reason="llm_quote_not_found_in_transcript",
            )
            continue
        reason = str(raw.get("reason") or "needs_manager_review")[:120]
        if not quote and str(raw.get("clarification") or "").strip():
            reason = "evidence_quote_missing"
        timestamp = str(raw.get("timestamp") or "")
        key = (reason, quote, timestamp)
        if key in seen_clarifications:
            continue
        seen_clarifications.add(key)
        task_id = str(raw.get("task_id") or "")
        report.clarifications.append(
            ClarificationItem(
                reason=reason,
                quote=quote,
                timestamp=timestamp,
                speaker="",
                candidate_task_ids=(task_id,) if task_id else (),
            )
        )


def _is_duplicate(assignment: str, tasks: list[AssignmentTask]) -> bool:
    needle = normalize_text(assignment)
    for task in tasks:
        current = normalize_text(task.assignment)
        if needle == current or needle in current or current in needle:
            return True
        if _score_task(task, assignment) >= 5:
            return True
    return False


def _collapse_proposed_changes(report: MeetingIntelligenceReport) -> None:
    """Keep the latest explicit decision when the same task field was discussed more than once."""
    groups: dict[tuple[str, str], list[ProposedChange]] = {}
    order: list[tuple[str, str]] = []
    for item in report.proposed_changes:
        key = (item.task_id, item.field)
        if key not in groups:
            order.append(key)
            groups[key] = []
        groups[key].append(item)
    kept: list[ProposedChange] = []
    for key in order:
        unique: list[ProposedChange] = []
        seen: set[tuple[str, str, str, str, str]] = set()
        for item in groups[key]:
            ident = (item.task_id, item.field, item.proposed_value, item.timestamp, item.quote)
            if ident in seen:
                continue
            seen.add(ident)
            unique.append(item)
        decisions = [item for item in unique if quote_is_explicit_decision(item.quote)]
        if not decisions:
            value_seen: set[tuple[str, str, str]] = set()
            for item in unique:
                value_key = (item.task_id, item.field, item.proposed_value)
                if value_key in value_seen:
                    continue
                value_seen.add(value_key)
                kept.append(item)
            continue
        ranked = sorted(decisions, key=lambda item: item.timestamp or "")
        chosen = ranked[-1]
        if (
            len(ranked) >= 2
            and chosen.timestamp
            and ranked[-2].timestamp == chosen.timestamp
            and ranked[-2].proposed_value != chosen.proposed_value
        ):
            report.clarifications.append(
                ClarificationItem(
                    reason="conflicting_decisions_need_review",
                    quote=chosen.quote,
                    timestamp=chosen.timestamp,
                    speaker=chosen.speaker,
                    candidate_task_ids=(chosen.task_id,),
                )
            )
            continue
        kept.append(chosen)
        for item in unique:
            if item.proposed_value == chosen.proposed_value:
                continue
            reason = (
                "earlier_position_replaced_by_later_decision"
                if quote_is_explicit_decision(item.quote)
                else "intermediate_proposal_not_a_decision"
            )
            report.clarifications.append(
                ClarificationItem(
                    reason=reason,
                    quote=item.quote,
                    timestamp=item.timestamp,
                    speaker=item.speaker,
                    candidate_task_ids=(item.task_id,),
                )
            )
    report.proposed_changes = kept


def _finalize(report: MeetingIntelligenceReport, tasks: list[AssignmentTask]) -> None:
    seen: set[str] = set()
    unique_ids: list[str] = []
    for task_id in report.discussed_task_ids:
        if task_id not in seen:
            unique_ids.append(task_id)
            seen.add(task_id)
    report.discussed_task_ids = unique_ids
    _collapse_proposed_changes(report)
    unique_clarifications: list[ClarificationItem] = []
    seen_clarifications: set[tuple[str, str, str]] = set()
    for item in report.clarifications:
        key = (item.reason, item.quote, item.timestamp)
        if key in seen_clarifications:
            continue
        seen_clarifications.add(key)
        unique_clarifications.append(item)
    report.clarifications = unique_clarifications
    changed_ids = {item.task_id for item in report.proposed_changes}
    report.discussed_unchanged = [
        item for item in report.discussed_unchanged if item.task_id not in changed_ids
    ]
    # Drop new assignments that duplicate registry tasks.
    kept: list[NewAssignmentProposal] = []
    for item in report.new_assignments:
        if _is_duplicate(item.assignment, tasks):
            report.clarifications.append(
                ClarificationItem(
                    reason="duplicate_assignment_rejected",
                    quote=item.quote,
                    timestamp=item.timestamp,
                    speaker=item.speaker,
                )
            )
            continue
        kept.append(item)
    report.new_assignments = kept
