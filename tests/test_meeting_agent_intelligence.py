"""
Meeting Agent Increment 03 — meeting intelligence tests.

No live YandexGPT and no Google writes. Run:
  python -m unittest tests.test_meeting_agent_intelligence -v
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from agents.meeting_agent.intelligence import analyze_meeting
from agents.meeting_agent.intelligence_cli import main
from agents.meeting_agent.intelligence_normalize import parse_spoken_or_numeric_date, surname
from agents.meeting_agent.intelligence_yandex import (
    STANDARD_PATH,
    YandexTransportError,
    format_yandex_diagnostic,
    load_meeting_standard,
    public_model_label,
    request_size_facts,
    yandex_failure_facts,
    yandex_meeting_available,
)

TEST_TRANSCRIPT_PATH = Path("agents/meeting_agent/fixtures/increment03_due_date_decision.txt")
REAL_REGISTRY_SNAPSHOT = Path(".runtime/meeting_agent/sheets/assignment_registry.json")
from agents.meeting_agent.sheets_contracts import AssignmentTask
from agents.meeting_agent.transcript_parse import parse_transcript

TRANSCRIPT = """\
Встреча проходила 24.12.2026.

Андрей Oлейник:
[00:00:13] Так, контракты и коммерческие условия.
[00:00:15] Храпов Алексей.
[00:00:16] Разработка и передача факторного анализа.
[00:00:19] Срок тридцатое, ноль первое, две тысячи двадцать семь.
[00:00:23] На выходе ожидаемый результат.
[00:00:27] Передано КХМ, имеется подтверждение передачи.
[00:00:32] Дальше.
[00:00:35] Храпов Алексей.
[00:00:36] Расценка.
[00:00:37] Ведомости объемов работ.
[00:00:40] Восемнадцатое, ноль, первое, две тысячи двадцать семь.
[00:00:44] Передано в проектирование.
"""


def _task(**kwargs: str) -> AssignmentTask:
    payload = {
        "task_id": "SAB-001.01",
        "project": "SAB",
        "block": "01 CONTRACT",
        "owner": "Храпов А.С.",
        "assignment": "Разработка и передача ФА",
        "due_date": "30.01.2027",
        "status": "Назначено",
        "expected_result": "ФА разработана и передана КХМ, имеется подтверждение передачи.",
        "control_auto": "",
        "technical_spec": "",
        "operation_code": "OP-01-01",
        "meeting_date": "23.12.2026",
        "accepted_by": "",
        "acceptance_date": "",
        "fact_confirmation": "",
        "fact_hours": "",
        "accepted_hours": "",
        "constraint_reason": "",
        "evidence_link": "",
    }
    payload.update(kwargs)
    return AssignmentTask(**payload)


TASKS = [
    _task(),
    _task(
        task_id="SAB-001.02",
        assignment="Расценки в ВОР",
        due_date="18.01.2027",
        expected_result="Стоимостная ВОР передана в проектирование производства.",
        operation_code="OP-01-02",
    ),
    _task(
        task_id="SAB-003.01",
        owner="Снигур Г.А.",
        assignment="Полнота ВОР",
        due_date="18.01.2027",
        expected_result="Полная ВОР передана в блок 05.",
        operation_code="OP-02-01",
    ),
]


class IntelligenceParseTests(unittest.TestCase):
    def test_parses_speaker_and_timestamps(self) -> None:
        items = parse_transcript(TRANSCRIPT)
        self.assertGreaterEqual(len(items), 8)
        self.assertEqual(items[0].speaker, "Андрей Oлейник")
        self.assertEqual(items[0].timestamp, "00:00:13")

    def test_parses_spoken_dates(self) -> None:
        self.assertEqual(
            parse_spoken_or_numeric_date("Срок тридцатое, ноль первое, две тысячи двадцать семь."),
            "30.01.2027",
        )
        self.assertEqual(
            parse_spoken_or_numeric_date("Восемнадцатое, ноль, первое, две тысячи двадцать семь."),
            "18.01.2027",
        )

    def test_surname_normalizes_latin_o(self) -> None:
        self.assertEqual(surname("Андрей Oлейник"), "андрей")
        self.assertEqual(surname("Олейник А.И."), "олейник")


class IntelligenceMatchTests(unittest.TestCase):
    def test_matches_existing_tasks_without_inventing_changes(self) -> None:
        report = analyze_meeting(
            transcript_text=TRANSCRIPT,
            tasks=TASKS,
            meeting_id="4701733774",
            meeting_date="2026-12-24",
            transcript_path="fixture.txt",
        )
        self.assertEqual(report.discussed_task_ids, ["SAB-001.01", "SAB-001.02"])
        self.assertEqual(report.proposed_changes, [])
        self.assertEqual(report.new_assignments, [])
        unchanged_ids = [item.task_id for item in report.discussed_unchanged]
        self.assertEqual(unchanged_ids, ["SAB-001.01", "SAB-001.02"])
        self.assertTrue(all(item.owner == "Храпов А.С." for item in report.discussed_unchanged))
        self.assertNotIn("Олейник", "".join(item.owner for item in report.discussed_unchanged))

    def test_expected_result_is_not_treated_as_completion(self) -> None:
        report = analyze_meeting(
            transcript_text=TRANSCRIPT,
            tasks=TASKS,
            meeting_id="4701733774",
            meeting_date="2026-12-24",
            transcript_path="fixture.txt",
        )
        self.assertFalse(any(item.field == "status" for item in report.proposed_changes))
        self.assertTrue(all(item.status == "Назначено" for item in report.discussed_unchanged))

    def test_due_date_change_requires_confirmation(self) -> None:
        changed = TRANSCRIPT.replace(
            "Срок тридцатое, ноль первое, две тысячи двадцать семь.",
            "Срок двадцать пятое, ноль первое, две тысячи двадцать семь.",
        )
        report = analyze_meeting(
            transcript_text=changed,
            tasks=TASKS,
            meeting_id="4701733774",
            meeting_date="2026-12-24",
            transcript_path="fixture.txt",
        )
        self.assertEqual(len(report.proposed_changes), 1)
        change = report.proposed_changes[0]
        self.assertEqual(change.task_id, "SAB-001.01")
        self.assertEqual(change.field, "due_date")
        self.assertEqual(change.current_value, "30.01.2027")
        self.assertEqual(change.proposed_value, "25.01.2027")
        self.assertTrue(change.requires_manager_confirmation)
        self.assertTrue(change.quote)
        self.assertTrue(change.timestamp)

    def test_llm_duplicate_and_invented_date_are_rejected(self) -> None:
        report = analyze_meeting(
            transcript_text=TRANSCRIPT,
            tasks=TASKS,
            meeting_id="4701733774",
            meeting_date="2026-12-24",
            transcript_path="fixture.txt",
            llm_payload={
                "proposed_changes": [
                    {
                        "task_id": "SAB-001.01",
                        "field": "due_date",
                        "proposed_value": "01.01.2030",
                        "quote": "этой фразы нет в стенограмме",
                        "timestamp": "00:00:19",
                    }
                ],
                "new_assignments": [
                    {
                        "assignment": "Разработка и передача ФА",
                        "owner": "Храпов А.С.",
                        "quote": "Разработка и передача факторного анализа.",
                    }
                ],
            },
            yandex_used=True,
        )
        self.assertEqual(report.proposed_changes, [])
        self.assertEqual(report.new_assignments, [])
        reasons = {item.reason for item in report.clarifications}
        self.assertIn("llm_quote_not_found_in_transcript", reasons)
        self.assertIn("duplicate_assignment_rejected", reasons)

    def test_standard_v01_is_loaded_by_agent(self) -> None:
        source = Path("agents/meeting_agent/intelligence_yandex.py").read_text(encoding="utf-8")
        self.assertTrue(STANDARD_PATH.is_file())
        self.assertIn("load_meeting_standard", source)
        self.assertIn("MEETING_AGENT_STANDARD_v0.1.md", source)
        text = load_meeting_standard()
        self.assertIn("Meeting Agent Standard v0.1", text)
        self.assertIn("requires_manager_confirmation=true", text)
        self.assertIn("решения не приняли", text)

    def test_due_date_decision_fixture_against_real_registry_snapshot(self) -> None:
        if not REAL_REGISTRY_SNAPSHOT.is_file():
            self.skipTest("real registry snapshot is missing")
        from agents.meeting_agent.intelligence_cli import _tasks_from_snapshot

        tasks = _tasks_from_snapshot(REAL_REGISTRY_SNAPSHOT)
        transcript = TEST_TRANSCRIPT_PATH.read_text(encoding="utf-8")
        report = analyze_meeting(
            transcript_text=transcript,
            tasks=tasks,
            meeting_id="increment03-test",
            meeting_date="2026-12-25",
            transcript_path=str(TEST_TRANSCRIPT_PATH),
        )
        self.assertEqual(len(report.proposed_changes), 1)
        change = report.proposed_changes[0]
        self.assertEqual(change.task_id, "SAB-001.01")
        self.assertEqual(change.field, "due_date")
        self.assertEqual(change.current_value, "30.01.2027")
        self.assertEqual(change.proposed_value, "31.01.2027")
        self.assertTrue(change.requires_manager_confirmation)
        self.assertEqual(report.new_assignments, [])
        self.assertFalse(any(item.task_id == "SAB-001.02" for item in report.proposed_changes))
        self.assertIn("SAB-001.02", report.discussed_task_ids)


class IntelligenceCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self._obs = tempfile.TemporaryDirectory()
        self.addCleanup(self._obs.cleanup)
        self._obs_patch = patch.dict(
            "os.environ",
            {"MEETING_AGENT_OBSERVABILITY_PATH": str(Path(self._obs.name) / "observability.sqlite")},
        )
        self._obs_patch.start()
        self.addCleanup(self._obs_patch.stop)

    def test_cli_writes_json_and_does_not_require_yandex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transcript = root / "meet.txt"
            registry = root / "registry.json"
            report_path = root / "out.json"
            transcript.write_text(TRANSCRIPT, encoding="utf-8")
            registry.write_text(
                json.dumps({"tasks": [task.__dict__ for task in TASKS]}, ensure_ascii=False),
                encoding="utf-8",
            )
            code = main(
                [
                    "--transcript",
                    str(transcript),
                    "--registry-snapshot",
                    str(registry),
                    "--report-path",
                    str(report_path),
                    "--no-yandex",
                ]
            )
            self.assertEqual(code, 0)
            payload = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["discussed_task_ids"], ["SAB-001.01", "SAB-001.02"])
            self.assertFalse(payload["google_sheets_write"])
            self.assertFalse(payload["yandex_used"])

    def test_yandex_adapter_reuse_and_unconfigured_by_default(self) -> None:
        source = Path("agents/meeting_agent/intelligence_yandex.py").read_text(encoding="utf-8")
        self.assertIn("yandex_client", source)
        self.assertIn("yandex_configuration", source)
        self.assertNotIn("openai_command_interpreter", source)
        with patch(
            "agents.meeting_agent.intelligence_yandex.yandex_configuration",
            return_value=None,
        ):
            self.assertFalse(yandex_meeting_available())

    def test_safe_diagnostic_redacts_secrets(self) -> None:
        fake_key = "AQVN1234567890SECRET"
        error = YandexTransportError(
            {
                "configured": True,
                "https": True,
                "tcp_ok": True,
                "tls_ok": False,
                "stage": "tls_handshake",
                "error_type": "TimeoutError",
                "elapsed_ms": 8001,
            }
        )
        with patch.dict(
            "os.environ",
            {
                "YANDEX_API_KEY": fake_key,
                "YANDEX_FOLDER_ID": "folderfolderfolder12",
                "YANDEX_BASE_URL": "https://llm.example.test/v1",
                "YANDEX_MODEL_URI": "gpt://folderfolderfolder12/yandexgpt/latest",
            },
            clear=False,
        ):
            lines = format_yandex_diagnostic(error, 8001)
        text = "\n".join(lines)
        self.assertIn("Диагностика YandexGPT:", text)
        self.assertIn("tls_handshake", text)
        self.assertIn("TCP-соединение есть", text)
        self.assertNotIn(fake_key, text)
        self.assertNotIn("folderfolderfolder12", text)
        self.assertNotIn("llm.example.test", text)
        self.assertNotIn("gpt://", text)

    def test_http_400_diagnostic_keeps_provider_reason_and_request_facts(self) -> None:
        reason = "provider rejected the request for a reason that must remain visible " * 4
        body_message = (
            "Error in session internal_id=a0ff1175-a73e81b3-d62a1851-d2f2a8d0"
            "&request_id=575f666a-8e92-4483-b1b3-35b60dd840d9"
            "&client_request_id=undefined: "
            + reason
        )

        class BadRequestError(Exception):
            status_code = 400
            code = "3"
            request_id = ""
            body = {"error": {"message": body_message + " AQVN1234567890SECRET", "grpcCode": 3}}
            message = "Error code: 400 - " + body_message

        error = BadRequestError()
        facts = yandex_failure_facts(
            error,
            elapsed_ms=2231,
            model="gpt://folderfolderfolder12/yandexgpt/latest",
            sizes=request_size_facts(transcript="x" * 1000, registry_compact=[{"task_id": "SAB-001.01"}]),
        )
        error.meeting_agent_facts = facts
        with patch.dict(
            "os.environ",
            {
                "YANDEX_API_KEY": "AQVN1234567890SECRET",
                "YANDEX_FOLDER_ID": "folderfolderfolder12",
                "YANDEX_BASE_URL": "https://llm.example.test/v1",
                "YANDEX_MODEL_URI": "gpt://folderfolderfolder12/yandexgpt/latest",
            },
            clear=False,
        ):
            lines = format_yandex_diagnostic(error, 2231)
        text = "\n".join(lines)
        self.assertGreater(len(str(facts["provider_message"])), 180)
        self.assertIn(reason.strip(), text)
        self.assertIn("575f666a-8e92-4483-b1b3-35b60dd840d9", text)
        self.assertIn("a0ff1175-a73e81b3-d62a1851-d2f2a8d0", text)
        self.assertEqual(facts["http_status"], 400)
        self.assertEqual(facts["error_code"], "3")
        self.assertEqual(facts["model_label"], "yandexgpt/latest")
        self.assertGreater(int(facts["request_chars"]), 1000)
        self.assertNotIn("AQVN1234567890SECRET", text)
        self.assertNotIn("folderfolderfolder12", text)
        self.assertNotIn("gpt://", text)
        self.assertNotIn("llm.example.test", text)
        self.assertEqual(public_model_label("gpt://folderfolderfolder12/yandexgpt/latest"), "yandexgpt/latest")

    def test_require_llm_blocks_hidden_deterministic_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transcript = root / "meet.txt"
            registry = root / "registry.json"
            report_path = root / "out.json"
            transcript.write_text(TRANSCRIPT, encoding="utf-8")
            registry.write_text(
                json.dumps({"tasks": [task.__dict__ for task in TASKS]}, ensure_ascii=False),
                encoding="utf-8",
            )
            error = YandexTransportError(
                {
                    "configured": True,
                    "https": True,
                    "tcp_ok": True,
                    "tls_ok": False,
                    "stage": "tls_handshake",
                    "error_type": "TimeoutError",
                    "elapsed_ms": 8001,
                }
            )
            buffer = io.StringIO()
            with patch(
                "agents.meeting_agent.intelligence_cli.yandex_meeting_available",
                return_value=True,
            ), patch(
                "agents.meeting_agent.intelligence_cli.propose_with_yandex",
                side_effect=error,
            ), redirect_stdout(buffer):
                code = main(
                    [
                        "--transcript",
                        str(transcript),
                        "--registry-snapshot",
                        str(registry),
                        "--report-path",
                        str(report_path),
                        "--require-llm",
                    ]
                )
            output = buffer.getvalue()
            self.assertEqual(code, 3)
            self.assertIn("Диагностика YandexGPT:", output)
            self.assertIn("--require-llm", output)
            self.assertNotIn("Режим: deterministic", output)
            payload = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertFalse(payload["yandex_used"])
            self.assertTrue(any("tls_handshake" in note for note in payload["notes"]))

    def test_failed_yandex_prints_diagnostic_without_require_llm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transcript = root / "meet.txt"
            registry = root / "registry.json"
            report_path = root / "out.json"
            transcript.write_text(TRANSCRIPT, encoding="utf-8")
            registry.write_text(
                json.dumps({"tasks": [task.__dict__ for task in TASKS]}, ensure_ascii=False),
                encoding="utf-8",
            )
            buffer = io.StringIO()
            with patch(
                "agents.meeting_agent.intelligence_cli.yandex_meeting_available",
                return_value=True,
            ), patch(
                "agents.meeting_agent.intelligence_cli.propose_with_yandex",
                side_effect=TimeoutError("Request timed out."),
            ), redirect_stdout(buffer):
                code = main(
                    [
                        "--transcript",
                        str(transcript),
                        "--registry-snapshot",
                        str(registry),
                        "--report-path",
                        str(report_path),
                    ]
                )
            output = buffer.getvalue()
            self.assertEqual(code, 0)
            self.assertIn("Диагностика YandexGPT:", output)
            self.assertIn("Режим: deterministic", output)


if __name__ == "__main__":
    unittest.main()
