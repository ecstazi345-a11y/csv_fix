"""Trusted S11 research grant. These tests do not call OpenAI or the owner lock file."""

from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from agents.human_surface.openai_command_interpreter import request_arguments
from agents.production_shift_auditor.fixtures.insulation_pipeline_shift_case import (
    build_insulation_pipeline_fixture,
)
from agents.production_shift_auditor.professional_assessment import assess_shift
from agents.production_shift_auditor.s11_labor_research import estimate_required_labor, k08_from_research
from agents.production_shift_auditor.s11_openai_research import (
    OpenAIWebSearchTransport,
    _assert_public_https,
    applicability_of_fragment,
    build_openai_request,
    labor_match_in_fragment,
    labeled_test_request,
    run_owner_authorized_research,
)
from agents.production_shift_auditor.s11_research_authorization import (
    ResearchPermission,
    RetrievedContent,
    document_from_content,
    execute_live_research_proof,
    projection_payload,
    build_research_projection,
)
from security.agent_execution_context import (
    MPCA_ALLOWED_TOOLS,
    PSAA_ALLOWED_TOOLS,
    get_trusted_agent_policy,
    issue_read_only_agent_context,
)
from security.psaa_research_grant import (
    CAPABILITY_ID,
    PROVIDER_ID,
    IssuedResearchGrant,
    evaluate_request_limits,
    issue_s11_research_grant,
    published_cost_ceiling_usd,
    verify_issued_grant,
)


class _Responses:
    def __init__(self) -> None:
        self.calls = 0

    def create(self, **kwargs):
        del kwargs
        self.calls += 1
        raise TimeoutError("slow")


class _Client:
    def __init__(self) -> None:
        self.responses = _Responses()


class TrustedResearchGrantTests(unittest.TestCase):
    def _context(self):
        return issue_read_only_agent_context(
            agent_code="PRODUCTION_SHIFT_AUDITOR",
            project_code="RESEARCH_GRANT_CHECK",
            run_id="grant-test",
        )

    def test_a_execution_context_alone_does_not_authorize_research(self) -> None:
        context = self._context()
        proof = execute_live_research_proof(labeled_test_request(), context=context)
        self.assertEqual(proof.status, "RESEARCH_NOT_AUTHORIZED")
        self.assertFalse(proof.network_attempted)
        self.assertNotIn(CAPABILITY_ID, context.allowed_tools)

    def test_b_agent_cannot_grant_the_capability_to_itself(self) -> None:
        context = self._context()
        stuffed = replace(context, allowed_tools=context.allowed_tools + (CAPABILITY_ID,))
        self.assertNotIn(CAPABILITY_ID, get_trusted_agent_policy(stuffed.agent_code)["allowed_tools"])
        with self.assertRaises(Exception) as raised:
            ResearchPermission(
                capability_id=CAPABILITY_ID,
                granted=True,
                grant_source="trusted_issuer",
                provider_id=PROVIDER_ID,
                credential_available=True,
                reason_code="RESEARCH_NOT_AUTHORIZED",
            )
        self.assertEqual(raised.exception.code, "RESEARCH_NOT_AUTHORIZED")

    def test_c_grant_is_locked_to_s11_and_the_openai_provider(self) -> None:
        path = Path(self._path("provider"))
        grant = issue_s11_research_grant(run_id="provider", state_path=path)
        self.assertEqual(grant.capability_id, CAPABILITY_ID)
        self.assertEqual(grant.provider_id, PROVIDER_ID)
        forged = replace(grant, provider_id="yandex_search_api")
        record = json.loads(path.read_text(encoding="utf-8"))
        record["provider_id"] = "yandex_search_api"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(Exception) as raised:
            verify_issued_grant(forged, consume=False)
        self.assertEqual(raised.exception.code, "RESEARCH_NOT_AUTHORIZED")

    def test_d_used_or_expired_grant_cannot_run_again(self) -> None:
        path = Path(self._path("once"))
        grant = issue_s11_research_grant(run_id="once", state_path=path)
        with self.assertRaises(Exception) as second:
            issue_s11_research_grant(run_id="twice", state_path=path)
        self.assertEqual(second.exception.code, "RESEARCH_GRANT_EXHAUSTED")
        verify_issued_grant(grant, consume=True)
        with self.assertRaises(Exception) as used:
            verify_issued_grant(grant, consume=False)
        self.assertEqual(used.exception.code, "RESEARCH_GRANT_EXHAUSTED")
        expired_path = Path(self._path("expired"))
        expired = issue_s11_research_grant(run_id="expired", state_path=expired_path)
        record = json.loads(expired_path.read_text(encoding="utf-8"))
        record["expires_at"] = "2000-01-01T00:00:00+00:00"
        expired_path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(Exception) as old:
            verify_issued_grant(expired, consume=False)
        self.assertEqual(old.exception.code, "RESEARCH_GRANT_EXHAUSTED")

    def test_e_projection_and_provider_request_omit_confidential_fields(self) -> None:
        request = labeled_test_request()
        payload = projection_payload(build_research_projection(request))
        rendered = json.dumps(payload, ensure_ascii=False)
        self.assertNotIn("claimed_labor_hours", payload)
        self.assertNotIn("8.0", rendered)
        self.assertNotIn("PRJ_", rendered)
        self.assertNotIn("WORKER", rendered)
        self.assertEqual(payload["parameters"]["cross_section"], "1.5 mm2")
        body = build_openai_request(build_research_projection(request))
        serialized = json.dumps(body, ensure_ascii=False)
        self.assertNotIn("claimed_labor_hours", serialized)
        self.assertNotIn("3000", serialized)
        self.assertEqual(body["model"], "gpt-4.1-mini")
        self.assertEqual(body["max_tool_calls"], 5)
        self.assertEqual(body["max_output_tokens"], 800)
        self.assertEqual(body["tools"], [{"type": "web_search", "search_context_size": "low"}])
        self.assertNotIn("tools", request_arguments("сформируй кандидатный состав"))

    def test_f_limits_are_rejected_before_a_client_call(self) -> None:
        self.assertLess(published_cost_ceiling_usd(), 1.0)
        self.assertTrue(evaluate_request_limits(input_bytes=100).enforceable)
        blocked = evaluate_request_limits(search_calls=500, input_bytes=100)
        self.assertFalse(blocked.enforceable)
        self.assertGreater(blocked.ceiling_usd, 1.0)
        other_model = evaluate_request_limits(model_id="gpt-6.2-astra", input_bytes=100)
        self.assertFalse(other_model.enforceable)
        path = Path(self._path("preflight"))
        grant = issue_s11_research_grant(run_id="preflight", state_path=path)
        client = _Client()
        transport = OpenAIWebSearchTransport(grant, client=client)
        with self.assertRaises(Exception) as raised:
            transport.fetch(build_research_projection(labeled_test_request()), timeout_seconds=180)
        self.assertEqual(raised.exception.code, "RESEARCH_NOT_AUTHORIZED")
        self.assertEqual(client.responses.calls, 0)

    def test_g_provider_failure_is_contained(self) -> None:
        path = Path(self._path("failure"))
        grant = issue_s11_research_grant(run_id="failure", state_path=path)
        verify_issued_grant(grant, consume=True)
        client = _Client()
        transport = OpenAIWebSearchTransport(grant, client=client)
        with self.assertRaises(Exception) as raised:
            transport.fetch(build_research_projection(labeled_test_request()), timeout_seconds=180)
        self.assertEqual(raised.exception.code, "SOURCE_CONTENT_NOT_RETRIEVED")
        self.assertEqual(client.responses.calls, 1)
        with self.assertRaises(Exception) as repeat:
            transport.fetch(build_research_projection(labeled_test_request()), timeout_seconds=180)
        self.assertEqual(repeat.exception.code, "RESEARCH_GRANT_EXHAUSTED")
        self.assertEqual(client.responses.calls, 1)

    def test_h_model_text_without_primary_content_is_not_a_norm(self) -> None:
        self.assertIsNone(labor_match_in_fragment("The model says the norm is 1 man-hour."))

    def test_i_extracted_value_must_occur_in_the_source_fragment(self) -> None:
        fragment = "Control cable dry termination requires 2.75 man-hours per cable end."
        self.assertEqual(labor_match_in_fragment(fragment), ("2.75", "man-hours"))
        self.assertIn("2.75", fragment)

    def test_j_unlinked_meter_norm_is_not_used(self) -> None:
        fragment = "Cable pulling requires 0.4 man-hours per meter of cable."
        self.assertIsNone(labor_match_in_fragment(fragment))
        russian = "Сухая разделка кабеля 1,5 мм2, 4 жилы: 2,75 человеко-часа на 1 конец."
        self.assertEqual(labor_match_in_fragment(russian), ("2,75", "человеко-часа"))
        self.assertEqual(applicability_of_fragment(russian), "APPLICABLE")
        unconfirmed = "Control cable dry termination requires 2.75 man-hours per cable end."
        self.assertEqual(applicability_of_fragment(unconfirmed), "PARAMETER_NOT_CONFIRMED_IN_SOURCE")
        other_section = "Dry termination of 10 mm2 4 core cable requires 2.75 man-hours per cable end."
        self.assertEqual(applicability_of_fragment(other_section), "SOURCE_NOT_APPLICABLE")
        content = RetrievedContent(
            source_id="fragment",
            title="fragment",
            publisher="fragment",
            url="https://example.test/source",
            retrieved_at="2026-12-09T00:00:00+00:00",
            kind="FRAGMENT",
            fragment=russian,
            table_or_item="",
            proposed_token="2,75",
            proposed_unit="человеко-часа",
            operation_code="CABLE_DRY_TERMINATION",
            technology="DRY_TERMINATION",
            discipline="ELECTRICAL",
            applicable_quantity_units=("cable_end",),
            live_retrieval=True,
        )
        document = document_from_content(content)
        self.assertEqual(document.original_labor_quantity, 2.75)
        self.assertNotEqual(document.authority_status, "APPROVED_PRODUCTION_NORM")

    def test_l_k08_still_receives_a_local_engineering_result(self) -> None:
        handoff = k08_from_research(
            claimed_labor_hours=8.0,
            estimated_hours=2.75,
            operation_id="CABLE_DRY_TERMINATION",
            source_id="fragment",
            direct_rate_per_man_hour=3000.0,
            burdened_rate_per_man_hour=5400.0,
        )
        self.assertEqual(handoff.math.estimated_hours, 2.75)
        self.assertEqual(handoff.recommendation.decisions[0].recommended_quantity, 0.0)
        self.assertEqual(handoff.recommendation.decisions[0].rejected_quantity, 0.0)
        self.assertIsNone(handoff.recommendation.approved_labor_hours)

    def test_m_s09_does_not_perform_acceptance_or_payroll(self) -> None:
        joint = assess_shift(build_insulation_pipeline_fixture(), audit_id="grant-s09")
        self.assertEqual(joint.s09.managerial_acceptance_performed_status, "MANAGERIAL_ACCEPTANCE_PERFORMED_NO")
        self.assertEqual(joint.s09.payroll_decision_status, "NOT_PERFORMED")

    def test_k_existing_math_module_remains_the_calculator(self) -> None:
        self.assertEqual(estimate_required_labor.__module__, "agents.production_shift_auditor.s11_labor_research")

    def test_n_constructor_and_human_command_permissions_stay_unchanged(self) -> None:
        self.assertNotIn(CAPABILITY_ID, MPCA_ALLOWED_TOOLS)
        self.assertNotIn(CAPABILITY_ID, PSAA_ALLOWED_TOOLS)
        constructor = get_trusted_agent_policy("MONTHLY_PLAN_CONSTRUCTOR")
        auditor = get_trusted_agent_policy("PRODUCTION_SHIFT_AUDITOR")
        self.assertEqual(constructor["permission_tier"], "TIER_0_READ_ONLY_DETERMINISTIC")
        self.assertEqual(auditor["permission_tier"], "TIER_0_READ_ONLY_DETERMINISTIC")
        self.assertNotIn(CAPABILITY_ID, constructor["allowed_tools"])
        self.assertNotIn(CAPABILITY_ID, auditor["allowed_tools"])
        self.assertNotIn("tools", request_arguments("покажи план"))

    def test_o_live_runner_is_separate_from_the_fixture_denial(self) -> None:
        proof = execute_live_research_proof(labeled_test_request(), context=self._context())
        self.assertFalse(proof.network_attempted)
        self.assertIsNone(proof.extracted_value)
        self.assertTrue(callable(run_owner_authorized_research))

    def test_public_document_reader_rejects_local_targets(self) -> None:
        for url in ("http://example.com/a", "https://127.0.0.1/a", "https://localhost/a", "https://10.1.1.1/a"):
            with self.assertRaises(Exception):
                _assert_public_https(url)

    def test_forged_grant_does_not_match_the_issuer_record(self) -> None:
        path = Path(self._path("forged"))
        grant = issue_s11_research_grant(run_id="forged", state_path=path)
        forged = replace(grant, authorization_id="forged-by-agent")
        with self.assertRaises(Exception) as raised:
            verify_issued_grant(forged, consume=False)
        self.assertEqual(raised.exception.code, "RESEARCH_NOT_AUTHORIZED")
        self.assertIsInstance(grant, IssuedResearchGrant)

    def _path(self, name: str) -> str:
        directory = Path(tempfile.mkdtemp(prefix="psaa-grant-"))
        return str(directory / f"{name}.json")


if __name__ == "__main__":
    unittest.main()
