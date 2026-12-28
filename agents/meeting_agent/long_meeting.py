"""Split a long transcript into utterance parts and merge the model results.

A short transcript that fits the token budget stays one request.
A failed or truncated part is not treated as a successful analysis.
This module does not write Google Sheets and does not choose another model.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from agents.meeting_agent.intelligence import quote_is_explicit_decision
from agents.meeting_agent.intelligence_normalize import normalize_text
from agents.meeting_agent.intelligence_contracts import TranscriptUtterance
from agents.meeting_agent.intelligence_yandex import (
    MAX_OUTPUT_TOKENS,
    request_size_facts,
)
from agents.meeting_agent.transcript_parse import parse_transcript

INPUT_TOKEN_LIMIT = 32768
OUTPUT_RESERVE_TOKENS = MAX_OUTPUT_TOKENS
SAFETY_TOKENS = 2048
CHARS_PER_TOKEN = 2
OVERLAP_UTTERANCES = 2

_SLICE_NOTE = (
    "Это часть длительной расшифровки, а не всё совещание. "
    "Промежуточное предложение без явного решения не является решением. "
    "Цитаты и таймкоды сохраняй дословно."
)
_CONTEXT_NOTE = (
    "Реплики в блоке «Контекст границы» уже относятся к предыдущей части. "
    "Не создавай по ним новое решение и не повторяй уже извлечённые изменения."
)
_TOKEN_LIMIT_TEXT = "number of input tokens must be no more than"


class PartAnalysisError(RuntimeError):
    """A part failed and the meeting analysis must not be published as success."""

    def __init__(self, message: str, *, part_id: str = "", facts: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.part_id = part_id
        self.meeting_agent_facts = dict(facts or {})


@dataclass
class TranscriptPart:
    part_id: str
    utterances: list[TranscriptUtterance]
    context_utterances: list[TranscriptUtterance] = field(default_factory=list)
    preamble: str = ""

    @property
    def timestamp_from(self) -> str:
        return self.utterances[0].timestamp if self.utterances else ""

    @property
    def timestamp_to(self) -> str:
        return self.utterances[-1].timestamp if self.utterances else ""

    def model_text(self) -> str:
        return render_part(
            self.context_utterances,
            self.utterances,
            preamble=self.preamble,
        )


def input_budget_chars(
    *,
    max_input_tokens: int = INPUT_TOKEN_LIMIT,
    output_reserve: int = OUTPUT_RESERVE_TOKENS,
    safety_tokens: int = SAFETY_TOKENS,
    chars_per_token: int = CHARS_PER_TOKEN,
) -> int:
    usable = max_input_tokens - output_reserve - safety_tokens
    if usable < 1:
        usable = 1
    return usable * max(chars_per_token, 1)


def estimate_tokens(char_count: int, *, chars_per_token: int = CHARS_PER_TOKEN) -> int:
    if char_count <= 0:
        return 0
    width = max(chars_per_token, 1)
    return (char_count + width - 1) // width


def render_utterance_lines(items: list[TranscriptUtterance]) -> list[str]:
    lines: list[str] = []
    speaker = None
    for item in items:
        name = item.speaker or "Реплика"
        if name != speaker:
            if lines:
                lines.append("")
            lines.append(f"{name}:")
            speaker = name
        lines.append(f"[{item.timestamp}] {item.text}")
    return lines


def render_utterances(items: list[TranscriptUtterance]) -> str:
    return "\n".join(render_utterance_lines(items)).strip() + ("\n" if items else "")


def render_part(
    context: list[TranscriptUtterance],
    utterances: list[TranscriptUtterance],
    *,
    preamble: str = "",
) -> str:
    lines: list[str] = []
    if preamble.strip():
        lines.extend([preamble.strip(), ""])
    lines.extend([_SLICE_NOTE, ""])
    if context:
        lines.extend([_CONTEXT_NOTE, "Контекст границы"])
        lines.extend(render_utterance_lines(context))
        lines.extend(["", "Новые реплики"])
    lines.extend(render_utterance_lines(utterances))
    return "\n".join(lines).strip() + "\n"


def plan_transcript_parts(
    transcript: str,
    registry_compact: list[dict[str, str]],
    *,
    max_input_tokens: int = INPUT_TOKEN_LIMIT,
    output_reserve: int = OUTPUT_RESERVE_TOKENS,
    safety_tokens: int = SAFETY_TOKENS,
    chars_per_token: int = CHARS_PER_TOKEN,
    overlap_utterances: int = OVERLAP_UTTERANCES,
) -> list[TranscriptPart]:
    """Pack whole utterances under the conservative request budget."""
    utterances = parse_transcript(transcript)
    if not utterances:
        return []
    budget = input_budget_chars(
        max_input_tokens=max_input_tokens,
        output_reserve=output_reserve,
        safety_tokens=safety_tokens,
        chars_per_token=chars_per_token,
    )
    preamble = _leading_preamble(transcript)
    parts: list[TranscriptPart] = []
    current: list[TranscriptUtterance] = []
    context: list[TranscriptUtterance] = []
    current_preamble = preamble

    def close() -> None:
        nonlocal current, context, current_preamble
        if not current:
            return
        fitted = _context_that_fits(
            context,
            current,
            registry_compact=registry_compact,
            budget_chars=budget,
            preamble=current_preamble,
        )
        parts.append(
            TranscriptPart(
                part_id="",
                utterances=list(current),
                context_utterances=fitted,
                preamble=current_preamble,
            )
        )
        context = list(current[-max(overlap_utterances, 0) :])
        current = []
        current_preamble = ""

    for utterance in utterances:
        trial = current + [utterance]
        fitted = _context_that_fits(
            context,
            trial,
            registry_compact=registry_compact,
            budget_chars=budget,
            preamble=current_preamble,
        )
        request_chars = _request_chars(
            render_part(fitted, trial, preamble=current_preamble),
            registry_compact,
        )
        if current and request_chars > budget:
            close()
            current_preamble = ""
            current = [utterance]
            continue
        current.append(utterance)
    close()
    for index, part in enumerate(parts, start=1):
        part.part_id = f"part-{index:03d}"
    return parts


def merge_part_payloads(
    part_payloads: list[dict[str, Any]],
    *,
    transcript: str = "",
) -> dict[str, Any]:
    """Merge part extracts in time order. A proposal is not a decision."""
    discussed: list[str] = []
    seen_ids: set[str] = set()
    clarifications: list[dict[str, str]] = []
    validation_rejections: list[dict[str, str]] = []
    seen_clarifications: set[tuple[str, str, str, str]] = set()
    grouped: dict[tuple[str, str], list[tuple[int, dict[str, Any]]]] = {}
    new_assignments: list[dict[str, Any]] = []
    seen_assignments: set[tuple[str, str]] = set()

    def add_clarification(item: dict[str, str]) -> None:
        key = (
            item.get("task_id", ""),
            item.get("reason", ""),
            normalize_text(item.get("quote", "")),
            item.get("timestamp", ""),
        )
        if key in seen_clarifications:
            return
        seen_clarifications.add(key)
        clarifications.append(item)

    def add_rejection(item: dict[str, str]) -> None:
        key = tuple(item.get(name, "") for name in ("part_id", "task_id", "field", "expected_type", "actual_type", "reason"))
        if key in {tuple(existing.get(name, "") for name in ("part_id", "task_id", "field", "expected_type", "actual_type", "reason")) for existing in validation_rejections}:
            return
        validation_rejections.append(item)

    for part_index, payload in enumerate(part_payloads):
        if not isinstance(payload, dict):
            continue
        part_id = str(payload.get("_part_id") or "")
        for task_id in payload.get("discussed_task_ids") or []:
            ident = str(task_id or "").strip()
            if ident and ident not in seen_ids:
                seen_ids.add(ident)
                discussed.append(ident)
        for raw in payload.get("proposed_changes") or []:
            if not isinstance(raw, dict):
                continue
            change = {
                "task_id": str(raw.get("task_id") or ""),
                "field": str(raw.get("field") or ""),
                "current_value": str(raw.get("current_value") or ""),
                "proposed_value": str(raw.get("proposed_value") or ""),
                "quote": str(raw.get("quote") or ""),
                "timestamp": str(raw.get("timestamp") or ""),
                "requires_manager_confirmation": True,
                "_part_id": part_id,
            }
            rejection = _timestamp_rejection(change["timestamp"], part_id=part_id, task_id=change["task_id"], field_name=change["field"])
            if rejection is not None:
                add_rejection(rejection)
            if not change["task_id"] or not change["field"] or not change["proposed_value"]:
                continue
            if transcript and not _quote_in_transcript(change["quote"], transcript):
                add_clarification(
                    {
                        "task_id": change["task_id"],
                        "reason": "llm_quote_not_found_in_transcript",
                        "quote": change["quote"],
                        "timestamp": change["timestamp"],
                    }
                )
                continue
            key = (change["task_id"].upper(), change["field"])
            grouped.setdefault(key, []).append((part_index, change))
        for raw in payload.get("new_assignments") or []:
            if not isinstance(raw, dict):
                continue
            assignment = str(raw.get("assignment") or "").strip()
            if not assignment:
                continue
            ident = (normalize_text(assignment), str(raw.get("timestamp") or ""))
            if ident in seen_assignments:
                continue
            seen_assignments.add(ident)
            item = dict(raw)
            item["assignment"] = assignment
            item["requires_manager_confirmation"] = True
            item["_part_id"] = part_id
            if not str(raw.get("quote") or "").strip():
                add_rejection(
                    {
                        "part_id": part_id,
                        "task_id": str(raw.get("task_id") or ""),
                        "field": "new_assignment",
                        "expected_type": "transcript_quote",
                        "actual_type": "missing",
                        "reason": "evidence_quote_missing",
                    }
                )
            timestamp_rejection = _timestamp_rejection(
                raw.get("timestamp"),
                part_id=part_id,
                task_id=str(raw.get("task_id") or ""),
                field_name="new_assignment",
            )
            if timestamp_rejection is not None:
                add_rejection(timestamp_rejection)
            new_assignments.append(item)
        for raw in payload.get("clarifications") or []:
            if isinstance(raw, dict):
                quote = str(raw.get("quote") or "")
                if not quote and str(raw.get("clarification") or "").strip():
                    add_rejection(
                        {
                            "part_id": part_id,
                            "task_id": str(raw.get("task_id") or ""),
                            "field": "clarification",
                            "expected_type": "transcript_quote",
                            "actual_type": "missing",
                            "reason": "evidence_quote_missing",
                        }
                    )
                add_clarification(
                    {
                        "task_id": str(raw.get("task_id") or ""),
                        "reason": str(raw.get("reason") or "needs_manager_review")[:120],
                        "quote": quote,
                        "timestamp": str(raw.get("timestamp") or ""),
                        "_part_id": part_id,
                    }
                )
        for raw in payload.get("constraints") or []:
            if isinstance(raw, dict):
                add_clarification(
                    {
                        "task_id": str(raw.get("task_id") or ""),
                        "reason": "constraint",
                        "quote": str(raw.get("quote") or raw.get("text") or ""),
                        "timestamp": str(raw.get("timestamp") or ""),
                    }
                )
            elif isinstance(raw, str) and raw.strip():
                add_clarification({"task_id": "", "reason": "constraint", "quote": raw.strip(), "timestamp": ""})

    proposed: list[dict[str, Any]] = []
    for items in grouped.values():
        items.sort(key=lambda pair: (pair[1].get("timestamp") or "", pair[0]))
        unique: list[dict[str, Any]] = []
        seen_change: set[tuple[str, str, str, str, str]] = set()
        for _, change in items:
            ident = (
                change["task_id"],
                change["field"],
                change["proposed_value"],
                normalize_text(change["quote"]),
                change["timestamp"],
            )
            if ident in seen_change:
                continue
            seen_change.add(ident)
            unique.append(change)
        decisions = [item for item in unique if quote_is_explicit_decision(item["quote"])]
        if not decisions:
            for item in unique:
                add_clarification(
                    {
                        "task_id": item["task_id"],
                        "reason": "intermediate_proposal_not_a_decision"
                        if len({entry["proposed_value"] for entry in unique}) == 1
                        else "ambiguous_change_needs_manager_review",
                        "quote": item["quote"],
                        "timestamp": item["timestamp"],
                    }
                )
            continue
        ranked = sorted(decisions, key=lambda item: (item.get("timestamp") or "",))
        chosen = ranked[-1]
        if (
            len(ranked) >= 2
            and chosen.get("timestamp")
            and ranked[-2].get("timestamp") == chosen.get("timestamp")
            and ranked[-2].get("proposed_value") != chosen.get("proposed_value")
        ):
            add_clarification(
                {
                    "task_id": chosen["task_id"],
                    "reason": "conflicting_decisions_need_review",
                    "quote": chosen["quote"],
                    "timestamp": chosen["timestamp"],
                }
            )
            continue
        proposed.append(chosen)
        for item in unique:
            if item["proposed_value"] == chosen["proposed_value"]:
                continue
            add_clarification(
                {
                    "task_id": item["task_id"],
                    "reason": "earlier_position_replaced_by_later_decision"
                    if quote_is_explicit_decision(item["quote"])
                    else "intermediate_proposal_not_a_decision",
                    "quote": item["quote"],
                    "timestamp": item["timestamp"],
                }
            )
    proposed.sort(key=lambda item: item.get("timestamp") or "")
    return {
        "discussed_task_ids": discussed,
        "proposed_changes": proposed,
        "new_assignments": new_assignments,
        "clarifications": clarifications,
        "discussed_unchanged": [],
        "validation_rejections": validation_rejections,
    }


def _timestamp_rejection(value: object, *, part_id: str, task_id: str, field_name: str) -> dict[str, str] | None:
    if value is None or value == "":
        return None
    if isinstance(value, str) and re.fullmatch(r"\d{2}:\d{2}:\d{2}", value.strip()):
        return None
    if not isinstance(value, str):
        actual_type = type(value).__name__
        reason = "timestamp_not_a_single_utterance"
    else:
        actual_type = "str"
        reason = "timestamp_not_a_single_utterance"
    return {
        "part_id": part_id,
        "task_id": task_id,
        "field": field_name,
        "expected_type": "utterance_timestamp",
        "actual_type": actual_type,
        "reason": reason,
    }


def analyze_transcript_parts(
    *,
    transcript: str,
    registry_compact: list[dict[str, str]],
    caller: Callable[[str], dict[str, Any]],
    record: Callable[..., None] | None = None,
    save_part: Callable[[dict[str, Any]], None] | None = None,
    max_input_tokens: int = INPUT_TOKEN_LIMIT,
    output_reserve: int = OUTPUT_RESERVE_TOKENS,
    safety_tokens: int = SAFETY_TOKENS,
    chars_per_token: int = CHARS_PER_TOKEN,
    overlap_utterances: int = OVERLAP_UTTERANCES,
) -> dict[str, Any]:
    """Run one request for a short transcript, or one request per safe part."""
    budget_kwargs = {
        "max_input_tokens": max_input_tokens,
        "output_reserve": output_reserve,
        "safety_tokens": safety_tokens,
        "chars_per_token": chars_per_token,
    }
    budget = input_budget_chars(**budget_kwargs)
    utterances = parse_transcript(transcript)
    full_chars = request_size_facts(transcript=transcript, registry_compact=registry_compact)["request_chars"]
    state: dict[str, Any] = {
        "saved": [],
        "calls": 0,
        "overlap": overlap_utterances,
        "budget_kwargs": budget_kwargs,
        "registry": registry_compact,
        "chars_per_token": chars_per_token,
    }

    def emit(meta: dict[str, Any]) -> None:
        state["saved"].append(meta)
        if save_part is not None:
            save_part(meta)
        if record is None:
            return
        detail = {
            "part_id": meta.get("part_id", ""),
            "part_count": meta.get("part_count", 0),
            "timestamp_from": meta.get("timestamp_from", ""),
            "timestamp_to": meta.get("timestamp_to", ""),
            "request_chars": meta.get("request_chars", 0),
            "estimated_tokens": meta.get("estimated_tokens", 0),
            "elapsed_ms": meta.get("elapsed_ms", 0),
            "result": meta.get("result", ""),
        }
        if meta.get("prompt_tokens") is not None:
            detail["prompt_tokens"] = meta["prompt_tokens"]
        if meta.get("error"):
            detail["error"] = meta["error"]
        operation = "llm_analysis" if meta.get("result") == "success" else "error"
        title = "Часть расшифровки проанализирована" if operation == "llm_analysis" else "Часть расшифровки не проанализирована"
        record(operation, title, str(meta.get("result") or ""), detail)

    if not utterances and full_chars > budget:
        raise PartAnalysisError("no_utterance_boundary", part_id="part-001")
    if full_chars <= budget:
        try:
            payload = _execute_text(
                text=transcript,
                part=TranscriptPart(
                    part_id="part-001",
                    utterances=utterances,
                    preamble=_leading_preamble(transcript),
                ),
                caller=caller,
                emit=emit,
                state=state,
                planned_count=1,
                allow_split=len(utterances) > 1,
                use_model_text=False,
            )
        except _SplitRequired:
            payload = None
        else:
            mode = "parts" if state.get("split") else "single"
            merged = merge_part_payloads(payload, transcript=transcript)
            _record_merge(record, saved=state["saved"], merged=merged, mode=mode)
            return _result(merged, state["saved"], mode=mode)

    parts = plan_transcript_parts(transcript, registry_compact, overlap_utterances=overlap_utterances, **budget_kwargs)
    if not parts:
        raise PartAnalysisError("empty_transcript", part_id="part-001")
    payloads: list[dict[str, Any]] = []
    for part in parts:
        payloads.extend(
            _execute_text(
                text=part.model_text(),
                part=part,
                caller=caller,
                emit=emit,
                state=state,
                planned_count=len(parts),
                allow_split=True,
                use_model_text=True,
            )
        )
    merged = merge_part_payloads(payloads, transcript=transcript)
    _record_merge(record, saved=state["saved"], merged=merged, mode="parts")
    return _result(merged, state["saved"], mode="parts")


class _SplitRequired(RuntimeError):
    pass


def _result(merged: dict[str, Any], saved: list[dict[str, Any]], *, mode: str) -> dict[str, Any]:
    successful = [item for item in saved if item.get("result") == "success"]
    return {
        "payload": merged,
        "parts": saved,
        "part_count": len(successful),
        "mode": mode,
        "merge_result": "merged" if mode == "parts" else "single",
    }


def _record_merge(
    record: Callable[..., None] | None,
    *,
    saved: list[dict[str, Any]],
    merged: dict[str, Any],
    mode: str,
) -> None:
    if record is None:
        return
    successful = [item for item in saved if item.get("result") == "success"]
    record(
        "validation",
        "Части расшифровки объединены",
        "parts_merged" if mode == "parts" else "single_request",
        {
            "part_count": len(successful),
            "merge_result": "merged" if mode == "parts" else "single",
            "proposed_change_count": len(merged.get("proposed_changes") or []),
            "clarification_count": len(merged.get("clarifications") or []),
            "result": "merged" if mode == "parts" else "single",
        },
    )


def _execute_text(
    *,
    text: str,
    part: TranscriptPart,
    caller: Callable[[str], dict[str, Any]],
    emit: Callable[[dict[str, Any]], None],
    state: dict[str, Any],
    planned_count: int,
    allow_split: bool,
    use_model_text: bool,
) -> list[dict[str, Any]]:
    state["calls"] = int(state["calls"]) + 1
    if int(state["calls"]) > 4096:
        raise PartAnalysisError(f"{part.part_id}: too_many_part_calls", part_id=part.part_id)
    started = time.perf_counter()
    try:
        result = caller(text)
    except Exception as exc:
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        code = "input_token_limit" if is_input_token_limit_error(exc) else "model_error"
        _emit_failure(
            emit,
            part=part,
            text=text,
            registry=state["registry"],
            chars_per_token=state["chars_per_token"],
            planned_count=planned_count,
            elapsed_ms=elapsed_ms,
            code=code,
        )
        if code == "input_token_limit" and allow_split:
            return _recover_split(part, caller, emit, state, planned_count, use_model_text)
        facts = getattr(exc, "meeting_agent_facts", None)
        raise PartAnalysisError(
            f"{part.part_id}: {code}",
            part_id=part.part_id,
            facts=facts if isinstance(facts, dict) else {},
        ) from exc
    if not isinstance(result, dict):
        _emit_failure(
            emit,
            part=part,
            text=text,
            registry=state["registry"],
            chars_per_token=state["chars_per_token"],
            planned_count=planned_count,
            elapsed_ms=int((time.perf_counter() - started) * 1000),
            code="model_error",
        )
        raise PartAnalysisError(f"{part.part_id}: model_error", part_id=part.part_id)
    elapsed_ms = _int_value(result.get("elapsed_ms"))
    if elapsed_ms is None:
        elapsed_ms = int((time.perf_counter() - started) * 1000)
    request_chars = _int_value(result.get("request_chars"))
    if request_chars is None:
        request_chars = _request_chars(text, state["registry"])
    if not result.get("complete") or not isinstance(result.get("payload"), dict):
        _emit_failure(
            emit,
            part=part,
            text=text,
            registry=state["registry"],
            chars_per_token=state["chars_per_token"],
            planned_count=planned_count,
            elapsed_ms=elapsed_ms,
            code="response_truncated",
            request_chars=request_chars,
            prompt_tokens=_int_value(result.get("prompt_tokens")),
            completion_tokens=_int_value(result.get("completion_tokens")),
            finish_reason=str(result.get("finish_reason") or ""),
        )
        if allow_split and len(part.utterances) > 1:
            return _split_children(part, caller, emit, state, planned_count, use_model_text)
        if allow_split and not use_model_text and len(part.utterances) > 1:
            raise _SplitRequired()
        raise PartAnalysisError(f"{part.part_id}: response_truncated", part_id=part.part_id)
    prompt_tokens = _int_value(result.get("prompt_tokens"))
    meta = _base_meta(
        part,
        text=text,
        registry=state["registry"],
        chars_per_token=state["chars_per_token"],
        planned_count=planned_count,
        elapsed_ms=elapsed_ms,
        request_chars=request_chars,
        result="success",
        error="",
        prompt_tokens=prompt_tokens,
    )
    meta["finish_reason"] = str(result.get("finish_reason") or "")
    completion_tokens = _int_value(result.get("completion_tokens"))
    if completion_tokens is not None:
        meta["completion_tokens"] = completion_tokens
    meta["payload"] = result["payload"]
    emit(meta)
    payload = dict(result["payload"])
    payload["_part_id"] = part.part_id
    return [payload]


def _recover_split(
    part: TranscriptPart,
    caller: Callable[[str], dict[str, Any]],
    emit: Callable[[dict[str, Any]], None],
    state: dict[str, Any],
    planned_count: int,
    use_model_text: bool,
) -> list[dict[str, Any]]:
    if part.context_utterances:
        stripped = TranscriptPart(
            part_id=part.part_id,
            utterances=list(part.utterances),
            context_utterances=[],
            preamble=part.preamble,
        )
        return _execute_text(
            text=stripped.model_text() if use_model_text else render_part([], stripped.utterances, preamble=stripped.preamble),
            part=stripped,
            caller=caller,
            emit=emit,
            state=state,
            planned_count=planned_count,
            allow_split=True,
            use_model_text=True,
        )
    if len(part.utterances) > 1:
        return _split_children(part, caller, emit, state, planned_count, use_model_text=True)
    if not use_model_text and len(part.utterances) > 1:
        raise _SplitRequired()
    raise PartAnalysisError(f"{part.part_id}: input_token_limit", part_id=part.part_id)


def _split_children(
    part: TranscriptPart,
    caller: Callable[[str], dict[str, Any]],
    emit: Callable[[dict[str, Any]], None],
    state: dict[str, Any],
    planned_count: int,
    use_model_text: bool,
) -> list[dict[str, Any]]:
    if len(part.utterances) < 2:
        raise PartAnalysisError(f"{part.part_id}: cannot_split", part_id=part.part_id)
    state["split"] = True
    payloads: list[dict[str, Any]] = []
    for child in split_part(part, overlap=int(state["overlap"])):
        payloads.extend(
            _execute_text(
                text=child.model_text(),
                part=child,
                caller=caller,
                emit=emit,
                state=state,
                planned_count=planned_count,
                allow_split=True,
                use_model_text=True,
            )
        )
    return payloads


def split_part(part: TranscriptPart, *, overlap: int = OVERLAP_UTTERANCES) -> list[TranscriptPart]:
    items = list(part.utterances)
    if len(items) < 2:
        raise PartAnalysisError(f"{part.part_id}: cannot_split", part_id=part.part_id)
    mid = len(items) // 2
    left_items = items[:mid]
    right_items = items[mid:]
    left = TranscriptPart(
        part_id=f"{part.part_id}-1",
        utterances=left_items,
        context_utterances=list(part.context_utterances),
        preamble=part.preamble,
    )
    right = TranscriptPart(
        part_id=f"{part.part_id}-2",
        utterances=right_items,
        context_utterances=left_items[-max(overlap, 0) :],
        preamble="",
    )
    return [left, right]


def is_input_token_limit_error(exc: BaseException) -> bool:
    chunks = [str(exc)]
    message = getattr(exc, "message", None)
    if isinstance(message, str):
        chunks.append(message)
    body = getattr(exc, "body", None)
    if isinstance(body, dict):
        chunks.append(json.dumps(body, ensure_ascii=False))
    facts = getattr(exc, "meeting_agent_facts", None)
    if isinstance(facts, dict):
        chunks.append(str(facts.get("provider_message") or ""))
    return _TOKEN_LIMIT_TEXT in " ".join(chunks).lower()


def _emit_failure(
    emit: Callable[[dict[str, Any]], None],
    *,
    part: TranscriptPart,
    text: str,
    registry: list[dict[str, str]],
    chars_per_token: int,
    planned_count: int,
    elapsed_ms: int,
    code: str,
    request_chars: int | None = None,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
    finish_reason: str = "",
) -> None:
    meta = _base_meta(
        part,
        text=text,
        registry=registry,
        chars_per_token=chars_per_token,
        planned_count=planned_count,
        elapsed_ms=elapsed_ms,
        request_chars=request_chars if request_chars is not None else _request_chars(text, registry),
        result=code,
        error=code,
        prompt_tokens=prompt_tokens,
    )
    if finish_reason:
        meta["finish_reason"] = finish_reason
    if completion_tokens is not None:
        meta["completion_tokens"] = completion_tokens
    meta["payload"] = None
    emit(meta)


def _base_meta(
    part: TranscriptPart,
    *,
    text: str,
    registry: list[dict[str, str]],
    chars_per_token: int,
    planned_count: int,
    elapsed_ms: int,
    request_chars: int,
    result: str,
    error: str,
    prompt_tokens: int | None,
) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "part_id": part.part_id,
        "part_count": planned_count,
        "timestamp_from": part.timestamp_from,
        "timestamp_to": part.timestamp_to,
        "utterance_count": len(part.utterances),
        "context_utterance_count": len(part.context_utterances),
        "request_chars": request_chars,
        "estimated_tokens": estimate_tokens(request_chars, chars_per_token=chars_per_token),
        "elapsed_ms": elapsed_ms,
        "result": result,
        "error": error,
        "status": "success" if result == "success" else "failed",
    }
    if part.context_utterances:
        meta["context_timestamp_from"] = part.context_utterances[0].timestamp
        meta["context_timestamp_to"] = part.context_utterances[-1].timestamp
    if prompt_tokens is not None:
        meta["prompt_tokens"] = prompt_tokens
    if text and meta["request_chars"] <= 0:
        meta["request_chars"] = _request_chars(text, registry)
    return meta


def _context_that_fits(
    context: list[TranscriptUtterance],
    utterances: list[TranscriptUtterance],
    *,
    registry_compact: list[dict[str, str]],
    budget_chars: int,
    preamble: str,
) -> list[TranscriptUtterance]:
    chosen = list(context)
    while chosen:
        if _request_chars(render_part(chosen, utterances, preamble=preamble), registry_compact) <= budget_chars:
            return chosen
        chosen = chosen[1:]
    return []


def _request_chars(text: str, registry_compact: list[dict[str, str]]) -> int:
    return request_size_facts(transcript=text, registry_compact=registry_compact)["request_chars"]


def _leading_preamble(transcript: str) -> str:
    from agents.meeting_agent.transcript_parse import _SPEAKER_RE, _UTTER_RE

    lines: list[str] = []
    for raw in (transcript or "").splitlines():
        line = raw.strip()
        if _UTTER_RE.match(line):
            break
        if _SPEAKER_RE.match(line) and not line.startswith("["):
            break
        lines.append(raw)
    return "\n".join(lines).strip()


def _quote_in_transcript(quote: str, transcript: str) -> bool:
    if not quote:
        return False
    if quote in transcript:
        return True
    return normalize_text(quote) in normalize_text(transcript)


def _int_value(value: object) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    return None
