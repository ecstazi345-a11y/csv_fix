"""S11 research diagnostics. These tests do not call OpenAI or the owner lock file."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents.production_shift_auditor.fixtures.insulation_pipeline_shift_case import (
    build_insulation_pipeline_fixture,
)
from agents.production_shift_auditor.professional_assessment import assess_shift
from agents.production_shift_auditor.s11_labor_research import (
    METHOD_UNIT,
    UnauthorizedExternalResearchAdapter,
    k08_from_research,
    research_and_estimate,
)
from agents.production_shift_auditor.s11_openai_research import (
    OpenAIWebSearchTransport,
    applicability_of_fragment,
    assemble_owner_research_run,
    classify_provider_failure,
    estimated_provider_cost_usd,
    labeled_test_request,
)
from agents.production_shift_auditor.s11_research_authorization import (
    AuthorizedResearchAdapter,
    ResearchLimits,
    build_research_projection,
    execute_live_research_proof,
)
from security.agent_execution_context import issue_read_only_agent_context
from security.psaa_research_grant import (
    MAX_COST_USD,
    MAX_SEARCH_CALLS,
    IssuedResearchGrant,
    evaluate_request_limits,
    issue_s11_research_grant,
    verify_issued_grant,
)


_SECRET = "sk-live-secretvalue"
_BEARER = "Bearer super-secret-token"


class _Responses:
    def __init__(self, outcome: object) -> None:
        self.outcome = outcome
        self.calls = 0

    def create(self, **kwargs):
        del kwargs
        self.calls += 1
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return self.outcome


class _Client:
    def __init__(self, outcome: object) -> None:
        self.responses = _Responses(outcome)


class _Usage:
    def __init__(self, **kwargs: object) -> None:
        for name, value in kwargs.items():
            setattr(self, name, value)


class _Response:
    def __init__(self, *, output: object = None, include_output: bool = True, usage: object = None) -> None:
        if include_output:
            self.output = output
        self.usage = usage
        self.output_text = ""


class _AuthenticationError(Exception):
    def __init__(self) -> None:
        super().__init__(f"rejected {_SECRET} Authorization: {_BEARER}")
        self.status_code = 401
        self.code = "invalid_api_key"
        self.headers = {"Authorization": _BEARER}
        self.body = {"error": {"message": _SECRET, "code": "invalid_api_key"}}


class _StatusError(Exception):
    def __init__(self, status: int, code: str = "") -> None:
        super().__init__(f"provider said {_SECRET}")
        self.status_code = status
        self.body = {"error": {"message": _SECRET}}
        if code:
            self.code = code


def _consumed_grant(name: str) -> tuple[IssuedResearchGrant, Path]:
    directory = Path(tempfile.mkdtemp(prefix="psaa-s11-diag-"))
    path = directory / f"{name}.json"
    grant = issue_s11_research_grant(run_id=name, state_path=path)
    verify_issued_grant(grant, consume=True)
    return grant, path


def _projection():
    return build_research_projection(labeled_test_request())


def _record_blob(record: object) -> str:
    return json.dumps(record, ensure_ascii=False, default=str).casefold()


class ResearchDiagnosticsTests(unittest.TestCase):
    def test_error_class_and_code_are_kept_without_secrets(self) -> None:
        diagnostic = classify_provider_failure(_AuthenticationError(), stage="provider_request")
        self.assertEqual(diagnostic.provider_error_class, "_AuthenticationError")
        self.assertEqual(diagnostic.http_status, 401)
        self.assertEqual(diagnostic.provider_error_code, "invalid_api_key")
        self.assertEqual(diagnostic.stage, "provider_request")
        self.assertEqual(diagnostic.refusal_category, "authentication_failure")
        self.assertIs(diagnostic.retry_with_new_grant, False)
        blob = _record_blob(diagnostic.public_record())
        self.assertNotIn("sk-live", blob)
        self.assertNotIn("bearer", blob)
        self.assertNotIn("super-secret", blob)

    def test_refusal_categories_follow_only_observed_facts(self) -> None:
        timeout = classify_provider_failure(TimeoutError(f"slow {_SECRET}"), stage="provider_request")
        self.assertEqual(timeout.refusal_category, "timeout")
        self.assertIsNone(timeout.http_status)
        self.assertIsNone(timeout.provider_error_code)
        self.assertIs(timeout.retry_with_new_grant, True)
        rate = classify_provider_failure(_StatusError(429, "rate_limit_exceeded"), stage="provider_request")
        self.assertEqual(rate.refusal_category, "rate_limit")
        quota = classify_provider_failure(_StatusError(429, "insufficient_quota"), stage="provider_request")
        self.assertEqual(quota.refusal_category, "quota_or_billing_restriction")
        self.assertIs(quota.retry_with_new_grant, False)
        bare = classify_provider_failure(_StatusError(429), stage="provider_request")
        self.assertEqual(bare.http_status, 429)
        self.assertEqual(bare.refusal_category, "unknown_error")
        self.assertIsNone(bare.retry_with_new_grant)
        self.assertEqual(
            classify_provider_failure(_StatusError(400), stage="provider_request").refusal_category,
            "invalid_request",
        )
        self.assertEqual(
            classify_provider_failure(_StatusError(404, "model_not_found"), stage="provider_request").refusal_category,
            "unsupported_model_or_tool",
        )
        self.assertEqual(
            classify_provider_failure(ConnectionError("down"), stage="provider_request").refusal_category,
            "network_connection_failure",
        )
        self.assertEqual(
            classify_provider_failure(_StatusError(503), stage="provider_request").refusal_category,
            "provider_internal_failure",
        )
        self.assertEqual(
            classify_provider_failure(RuntimeError("odd"), stage="provider_request").refusal_category,
            "unknown_error",
        )

    def test_failed_attempt_is_not_a_successful_response_or_a_norm(self) -> None:
        grant, path = _consumed_grant("timeout")
        client = _Client(TimeoutError(f"slow {_SECRET} {_BEARER}"))
        transport = OpenAIWebSearchTransport(grant, client=client)
        with self.assertRaises(Exception) as raised:
            transport.fetch(_projection(), timeout_seconds=180)
        self.assertEqual(raised.exception.code, "SOURCE_CONTENT_NOT_RETRIEVED")
        self.assertEqual(transport.network_attempts, 1)
        self.assertEqual(transport.requests_sent, 1)
        self.assertEqual(transport.responses_received, 0)
        self.assertEqual(transport.successful_responses, 0)
        self.assertIsNotNone(transport.elapsed_seconds)
        self.assertGreaterEqual(transport.elapsed_seconds, 0.0)
        self.assertIsNone(transport.last_usage)
        run = assemble_owner_research_run(
            authorization_id=grant.authorization_id,
            issuer=grant.issuer,
            ceiling=MAX_COST_USD,
            s09_status="MANAGERIAL_ACCEPTANCE_PERFORMED_NO",
            transport=transport,
            status=raised.exception.code,
            limitations=(raised.exception.code,),
        )
        self.assertEqual(run.network_attempts, 1)
        self.assertEqual(run.requests_sent, 1)
        self.assertEqual(run.responses_received, 0)
        self.assertEqual(run.successful_responses, 0)
        self.assertIsNone(run.search_calls)
        self.assertIsNotNone(run.elapsed_seconds)
        self.assertEqual(run.provider_error_class, "TimeoutError")
        self.assertEqual(run.provider_refusal_category, "timeout")
        self.assertEqual(run.applicability, "NOT_EVALUATED")
        self.assertFalse(run.applicability_evaluated)
        self.assertFalse(run.engineering_calculation_performed)
        self.assertIsNone(run.estimate_hours)
        self.assertIsNone(run.extracted_value)
        self.assertEqual(run.k08_status, "NOT_CALCULATED")
        self.assertIsNone(run.estimated_cost_usd)
        self.assertIsNone(run.confirmed_cost_usd)
        self.assertIsNone(run.cost_usd_invoice)
        blob = _record_blob(run)
        self.assertNotIn("sk-live", blob)
        self.assertNotIn("bearer", blob)
        self.assertTrue(json.loads(path.read_text(encoding="utf-8"))["consumed"])
        with self.assertRaises(Exception) as repeat:
            transport.fetch(_projection(), timeout_seconds=180)
        self.assertEqual(repeat.exception.code, "RESEARCH_GRANT_EXHAUSTED")
        self.assertEqual(client.responses.calls, 1)
        with self.assertRaises(Exception) as issued:
            issue_s11_research_grant(run_id="again", state_path=path)
        self.assertEqual(issued.exception.code, "RESEARCH_GRANT_EXHAUSTED")

    def test_unknown_search_calls_stay_unknown_and_known_zero_stays_zero(self) -> None:
        unknown = _usage_run(_Response(include_output=False, usage=_Usage(input_tokens=100, output_tokens=20)))
        self.assertIsNone(unknown.search_calls)
        self.assertEqual(unknown.usage_input_tokens, 100)
        self.assertEqual(unknown.usage_output_tokens, 20)
        self.assertIsNone(unknown.estimated_cost_usd)
        self.assertIsNone(unknown.confirmed_cost_usd)
        known = _usage_run(
            _Response(output=[], usage=_Usage(input_tokens=100, output_tokens=20, total_tokens=120))
        )
        self.assertEqual(known.search_calls, 0)
        self.assertEqual(known.responses_received, 1)
        self.assertEqual(known.successful_responses, 1)
        self.assertEqual(known.usage_metrics, (("total_tokens", 120.0),))
        self.assertEqual(known.estimated_cost_usd, estimated_provider_cost_usd(0, 100, 20))
        self.assertIsNone(known.confirmed_cost_usd)
        self.assertIsNone(known.cost_usd_invoice)
        self.assertNotEqual(known.estimated_cost_usd, known.confirmed_cost_usd)
        absent = _usage_run(_Response(output=[]))
        self.assertIsNone(absent.usage_input_tokens)
        self.assertIsNone(absent.usage_output_tokens)
        self.assertIsNone(absent.usage_metrics)
        self.assertIsNone(absent.estimated_cost_usd)
        confirmed = _usage_run(
            _Response(output=[], usage=_Usage(input_tokens=100, output_tokens=20, cost=0.0123))
        )
        self.assertEqual(confirmed.confirmed_cost_usd, 0.0123)
        self.assertEqual(confirmed.cost_usd_invoice, 0.0123)
        self.assertNotEqual(confirmed.estimated_cost_usd, confirmed.confirmed_cost_usd)

    def test_elapsed_time_is_retained_for_a_returned_response(self) -> None:
        grant, _path = _consumed_grant("elapsed")
        transport = OpenAIWebSearchTransport(grant, client=_Client(_Response(output=[])))
        ticks = iter((10.0, 20.0, 20.4))

        def clock() -> float:
            return next(ticks)

        with patch(
            "agents.production_shift_auditor.s11_openai_research.time.monotonic",
            clock,
        ):
            transport.fetch(_projection(), timeout_seconds=180)
        self.assertAlmostEqual(transport.elapsed_seconds, 0.4)

    def test_applicability_is_not_declared_when_the_check_did_not_run(self) -> None:
        self.assertEqual(applicability_of_fragment(""), "NOT_EVALUATED")
        self.assertEqual(applicability_of_fragment("   "), "NOT_EVALUATED")
        self.assertEqual(
            applicability_of_fragment("The model says the norm is 1 man-hour."),
            "INSUFFICIENT_DATA",
        )
        self.assertEqual(
            applicability_of_fragment(
                "Dry termination of 10 mm2 4 core cable requires 2.75 man-hours per cable end."
            ),
            "SOURCE_NOT_APPLICABLE",
        )
        self.assertEqual(
            applicability_of_fragment("Сухая разделка кабеля 1,5 мм2, 4 жилы: 2,75 человеко-часа на 1 конец."),
            "APPLICABLE",
        )
        grant, _path = _consumed_grant("empty-source")
        transport = OpenAIWebSearchTransport(grant, client=_Client(_Response(output=[])))
        transport.fetch(_projection(), timeout_seconds=180)
        self.assertEqual(transport.applicability, "NOT_EVALUATED")
        self.assertIsNone(transport.extracted_value)

    def test_existing_s11_k08_and_s09_results_remain_closed(self) -> None:
        handoff = k08_from_research(
            claimed_labor_hours=8.0,
            estimated_hours=2.75,
            operation_id="CABLE_DRY_TERMINATION",
            source_id="fragment",
            direct_rate_per_man_hour=3000.0,
            burdened_rate_per_man_hour=5400.0,
        )
        self.assertEqual(handoff.math.estimated_hours, 2.75)
        self.assertEqual(handoff.recommendation.decisions[0].rejected_quantity, 0.0)
        self.assertIsNone(handoff.recommendation.approved_labor_hours)
        joint = assess_shift(build_insulation_pipeline_fixture(), audit_id="diag-s09")
        self.assertEqual(joint.s09.managerial_acceptance_performed_status, "MANAGERIAL_ACCEPTANCE_PERFORMED_NO")
        self.assertEqual(joint.s09.payroll_decision_status, "NOT_PERFORMED")
        denied = research_and_estimate(
            labeled_test_request(),
            UnauthorizedExternalResearchAdapter(),
            method=METHOD_UNIT,
        )
        self.assertIsNone(denied.estimate.estimated_hours)
        self.assertIn("EXTERNAL_RETRIEVAL_NOT_AUTHORIZED", denied.limitations)

    def test_provider_failure_through_the_adapter_does_not_open_a_consumed_grant(self) -> None:
        directory = Path(tempfile.mkdtemp(prefix="psaa-s11-diag-"))
        path = directory / "adapter.json"
        grant = issue_s11_research_grant(run_id="adapter", state_path=path)
        client = _Client(TimeoutError("slow"))
        transport = OpenAIWebSearchTransport(grant, client=client)
        adapter = AuthorizedResearchAdapter(
            transport=transport,
            limits=ResearchLimits(max_requests=1, timeout_seconds=30, max_response_bytes=200_000, max_cost=MAX_COST_USD),
            issued_grant=grant,
        )
        result = research_and_estimate(labeled_test_request(), adapter, method=METHOD_UNIT)
        run = assemble_owner_research_run(
            authorization_id=grant.authorization_id,
            issuer=grant.issuer,
            ceiling=MAX_COST_USD,
            s09_status="MANAGERIAL_ACCEPTANCE_PERFORMED_NO",
            transport=transport,
            result=result,
        )
        self.assertIsNone(run.estimate_hours)
        self.assertEqual(run.k08_status, "NOT_CALCULATED")
        self.assertEqual(run.applicability, "NOT_EVALUATED")
        self.assertEqual(run.status, "SOURCE_CONTENT_NOT_RETRIEVED")
        self.assertIsNone(run.search_calls)
        self.assertTrue(json.loads(path.read_text(encoding="utf-8"))["consumed"])
        with self.assertRaises(Exception) as repeat:
            adapter.retrieve(labeled_test_request())
        self.assertEqual(repeat.exception.code, "RESEARCH_GRANT_EXHAUSTED")
        self.assertEqual(client.responses.calls, 1)

    def test_fail_closed_limits_and_default_denial_remain(self) -> None:
        self.assertEqual(MAX_COST_USD, 1.0)
        self.assertEqual(MAX_SEARCH_CALLS, 5)
        blocked = evaluate_request_limits(search_calls=500, input_bytes=100)
        self.assertFalse(blocked.enforceable)
        context = issue_read_only_agent_context(
            agent_code="PRODUCTION_SHIFT_AUDITOR",
            project_code="RESEARCH_DIAGNOSTIC_CHECK",
            run_id="diag-deny",
        )
        proof = execute_live_research_proof(labeled_test_request(), context=context)
        self.assertEqual(proof.status, "RESEARCH_NOT_AUTHORIZED")
        self.assertFalse(proof.network_attempted)
        self.assertEqual(proof.requests_sent, 0)
        self.assertIsNone(proof.extracted_value)


def _usage_run(response: _Response):
    grant, _path = _consumed_grant("usage")
    transport = OpenAIWebSearchTransport(grant, client=_Client(response))
    transport.fetch(_projection(), timeout_seconds=180)
    return assemble_owner_research_run(
        authorization_id=grant.authorization_id,
        issuer=grant.issuer,
        ceiling=MAX_COST_USD,
        s09_status="MANAGERIAL_ACCEPTANCE_PERFORMED_NO",
        transport=transport,
    )


if __name__ == "__main__":
    unittest.main()
