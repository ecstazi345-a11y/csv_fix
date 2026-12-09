"""One short-lived S11 research grant. The caller cannot supply tools or a tier.

TIER_0 remains read-only. This issuer does not edit the trusted agent registry.
A grant file is single-use. A forged permission object does not match the file.
"""

from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional


CAPABILITY_ID = "psaa_external_labor_research"
PROVIDER_ID = "openai_responses_web_search"
MODEL_ID = "gpt-4.1-mini"
TOOL_TYPE = "web_search"
ISSUER_ID = "security.psaa_research_grant"
MAX_RESEARCH_RUNS = 1
MAX_SEARCH_CALLS = 5
TIMEOUT_SECONDS = 180
MAX_COST_USD = 1.0
MAX_INPUT_BYTES = 4000
MAX_OUTPUT_TOKENS = 800
PROMPT_TOKEN_ALLOWANCE = 2000
SEARCH_CALL_USD = 10.0 / 1000.0
CONTENT_TOKENS_PER_CALL = 8000
INPUT_USD_PER_MILLION = 0.40
OUTPUT_USD_PER_MILLION = 1.60
GRANT_TTL_SECONDS = 900


class ResearchGrantError(ValueError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class IssuedResearchGrant:
    capability_id: str
    provider_id: str
    model_id: str
    tool_type: str
    authorization_id: str
    issuer: str
    run_id: str
    issued_at: str
    expires_at: str
    max_search_calls: int
    timeout_seconds: int
    max_cost_usd: float
    state_path: str


@dataclass(frozen=True)
class LimitDecision:
    enforceable: bool
    ceiling_usd: float
    reason_code: str


def published_cost_ceiling_usd(*, search_calls: int = MAX_SEARCH_CALLS) -> float:
    """Upper bound for gpt-4.1-mini plus the non-preview web_search tool.

    The published price card bills that pair as a fixed 8,000-token block per
    search call. Another model does not have that fixed block.
    """

    return (
        search_calls * SEARCH_CALL_USD
        + search_calls * CONTENT_TOKENS_PER_CALL * INPUT_USD_PER_MILLION / 1_000_000
        + PROMPT_TOKEN_ALLOWANCE * INPUT_USD_PER_MILLION / 1_000_000
        + MAX_OUTPUT_TOKENS * OUTPUT_USD_PER_MILLION / 1_000_000
    )


def evaluate_request_limits(
    *,
    model_id: str = MODEL_ID,
    tool_type: str = TOOL_TYPE,
    search_calls: int = MAX_SEARCH_CALLS,
    input_bytes: int = 0,
) -> LimitDecision:
    ceiling = published_cost_ceiling_usd(search_calls=search_calls)
    if model_id != MODEL_ID or tool_type != TOOL_TYPE:
        return LimitDecision(False, ceiling, "RESEARCH_LIMITS_NOT_ENFORCEABLE")
    if search_calls < 1 or search_calls > MAX_SEARCH_CALLS or MAX_RESEARCH_RUNS != 1:
        return LimitDecision(False, ceiling, "RESEARCH_LIMITS_NOT_ENFORCEABLE")
    if input_bytes > MAX_INPUT_BYTES or ceiling > MAX_COST_USD:
        return LimitDecision(False, ceiling, "RESEARCH_BUDGET_EXHAUSTED")
    return LimitDecision(True, ceiling, "LIMITS_ENFORCEABLE")


def default_state_path() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "DYNAMIS" / "psaa_s11_research_grant.json"


def issue_s11_research_grant(*, run_id: str, state_path: Optional[Path] = None) -> IssuedResearchGrant:
    """Issue the one owner-authorized grant. A second issue is refused."""

    path = state_path or default_state_path()
    if path.exists():
        raise ResearchGrantError("RESEARCH_GRANT_EXHAUSTED")
    now = datetime.now(timezone.utc)
    grant = IssuedResearchGrant(
        capability_id=CAPABILITY_ID,
        provider_id=PROVIDER_ID,
        model_id=MODEL_ID,
        tool_type=TOOL_TYPE,
        authorization_id=str(uuid.uuid4()),
        issuer=ISSUER_ID,
        run_id=run_id,
        issued_at=now.isoformat(),
        expires_at=(now + timedelta(seconds=GRANT_TTL_SECONDS)).isoformat(),
        max_search_calls=MAX_SEARCH_CALLS,
        timeout_seconds=TIMEOUT_SECONDS,
        max_cost_usd=MAX_COST_USD,
        state_path=str(path),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_record(grant, consumed=False), ensure_ascii=False), encoding="utf-8")
    return grant


def verify_issued_grant(grant: object, *, consume: bool) -> None:
    if not isinstance(grant, IssuedResearchGrant):
        raise ResearchGrantError("RESEARCH_NOT_AUTHORIZED")
    path = Path(grant.state_path)
    if not path.exists():
        raise ResearchGrantError("RESEARCH_NOT_AUTHORIZED")
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("authorization_id") != grant.authorization_id:
        raise ResearchGrantError("RESEARCH_NOT_AUTHORIZED")
    if record.get("provider_id") != PROVIDER_ID or record.get("capability_id") != CAPABILITY_ID:
        raise ResearchGrantError("RESEARCH_NOT_AUTHORIZED")
    if record.get("issuer") != ISSUER_ID:
        raise ResearchGrantError("RESEARCH_NOT_AUTHORIZED")
    if record.get("consumed"):
        raise ResearchGrantError("RESEARCH_GRANT_EXHAUSTED")
    expires = datetime.fromisoformat(str(record.get("expires_at")))
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) >= expires:
        raise ResearchGrantError("RESEARCH_GRANT_EXHAUSTED")
    if consume:
        record["consumed"] = True
        path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")


def _record(grant: IssuedResearchGrant, *, consumed: bool) -> dict[str, object]:
    return {
        "capability_id": grant.capability_id,
        "provider_id": grant.provider_id,
        "model_id": grant.model_id,
        "tool_type": grant.tool_type,
        "authorization_id": grant.authorization_id,
        "issuer": grant.issuer,
        "run_id": grant.run_id,
        "issued_at": grant.issued_at,
        "expires_at": grant.expires_at,
        "max_search_calls": grant.max_search_calls,
        "timeout_seconds": grant.timeout_seconds,
        "max_cost_usd": grant.max_cost_usd,
        "consumed": consumed,
    }
