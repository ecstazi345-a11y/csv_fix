"""Read-only Meeting Agent workbench tests. No Google writes."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse

from meeting_workbench.read_model import load_workspace

REPO = Path(__file__).resolve().parents[2]
REAL_RUNTIME = REPO / ".runtime" / "meeting_agent"


def _write_fixture(root: Path) -> None:
    (root / "intelligence").mkdir(parents=True)
    (root / "sheets").mkdir()
    (root / "sheets_write").mkdir()
    (root / "intelligence" / "meeting_proposals.json").write_text(
        json.dumps(
            {
                "meeting_id": "4701733774",
                "meeting_date": "2026-12-24",
                "analysis_mode": "deterministic+yandexgpt",
                "yandex_used": True,
                "google_sheets_write": False,
                "requires_manager_confirmation": True,
                "discussed_task_ids": ["SAB-001.01", "SAB-001.02"],
                "proposed_changes": [],
                "new_assignments": [],
                "clarifications": [],
                "discussed_unchanged": [
                    {
                        "task_id": "SAB-001.01",
                        "assignment": "Разработка и передача ФА",
                        "owner": "Храпов А.С.",
                        "due_date": "30.01.2027",
                        "status": "Назначено",
                        "expected_result": "ФА передана КХМ",
                        "quote": "Так, контракты и коммерческие условия.",
                        "timestamp": "00:00:13",
                        "speaker": "Андрей Oлейник",
                    }
                ],
                "notes": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / "intelligence" / "test_due_date_proposals.json").write_text(
        json.dumps(
            {
                "meeting_id": "increment03-test",
                "meeting_date": "2026-12-25",
                "analysis_mode": "deterministic+yandexgpt",
                "yandex_used": True,
                "google_sheets_write": False,
                "requires_manager_confirmation": True,
                "discussed_task_ids": ["SAB-001.01"],
                "proposed_changes": [
                    {
                        "task_id": "SAB-001.01",
                        "field": "due_date",
                        "current_value": "30.01.2027",
                        "proposed_value": "31.01.2027",
                        "quote": "По поручению SAB-001.01 принимаю решение перенести срок с 30.01.2027 на 31.01.2027.",
                        "timestamp": "00:00:01",
                        "speaker": "Руководитель",
                        "requires_manager_confirmation": True,
                    }
                ],
                "new_assignments": [],
                "clarifications": [],
                "discussed_unchanged": [],
                "notes": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / "sheets" / "assignment_registry.json").write_text(
        json.dumps(
            {
                "tasks": [
                    {
                        "task_id": "SAB-001.01",
                        "owner": "Храпов А.С.",
                        "assignment": "Разработка и передача ФА",
                        "expected_result": "ФА передана КХМ",
                        "technical_spec": "Передать ФА в КХМ до 30.01.2027.",
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / "sheets_write" / "journal.json").write_text(
        json.dumps(
            {
                "events": [
                    {
                        "status": "written",
                        "task_id": "SAB-001.01",
                        "old_value": "30.01.2027",
                        "new_value": "31.01.2027",
                        "verified_value": "31.01.2027",
                        "written": True,
                        "quote": "По поручению SAB-001.01 принимаю решение перенести срок с 30.01.2027 на 31.01.2027.",
                        "cell": "'01 Задачи'!G7",
                        "spreadsheet_id": "1DAY0fJD8onR5FWhoRk_HJcixmDddRkbtR3_9sGEJqew",
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / "processed_registry.json").write_text(
        json.dumps(
            {
                "items": [
                    {
                        "meeting_id": "4701733774",
                        "source_filename": "real.txt",
                        "processed_at_utc": "2026-12-25T11:07:25+00:00",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )


@override_settings(
    ROOT_URLCONF="config.urls",
    ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"],
)
class MeetingWorkbenchTests(SimpleTestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        _write_fixture(self.runtime)
        self.client = Client()

    def test_workspace_shows_real_and_test_meetings(self) -> None:
        with override_settings(MEETING_AGENT_RUNTIME_DIR=self.runtime):
            response = self.client.get(reverse("meeting_workbench"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "4701733774")
        self.assertContains(response, "24.12.2026")
        self.assertContains(response, "реальное совещание")
        self.assertContains(response, "increment03-test")
        self.assertContains(response, "тестовое совещание")

    def test_test_meeting_shows_due_date_history_and_contradiction(self) -> None:
        with override_settings(MEETING_AGENT_RUNTIME_DIR=self.runtime):
            response = self.client.get(reverse("meeting_workbench"), {"meeting": "increment03-test"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "30.01.2027")
        self.assertContains(response, "31.01.2027")
        self.assertContains(response, "old-value")
        self.assertContains(response, "Техническое задание")
        self.assertContains(response, "запись срока в Google Sheets")
        self.assertContains(response, "Время: не сохранено")
        self.assertContains(response, "run_id")
        self.assertNotContains(response, "YANDEX_API_KEY")

    def test_page_does_not_modify_journal(self) -> None:
        journal = self.runtime / "sheets_write" / "journal.json"
        before = hashlib.sha256(journal.read_bytes()).hexdigest()
        with override_settings(MEETING_AGENT_RUNTIME_DIR=self.runtime):
            self.client.get(reverse("meeting_workbench"), {"meeting": "increment03-test"})
        after = hashlib.sha256(journal.read_bytes()).hexdigest()
        self.assertEqual(before, after)

    def test_missing_runtime_does_not_invent_meetings(self) -> None:
        missing = self.runtime / "absent"
        model = load_workspace(missing)
        self.assertEqual(model["meetings"], [])
        self.assertIsNone(model["selected"])

    def test_saved_runtime_page_if_present(self) -> None:
        if not REAL_RUNTIME.is_dir():
            self.skipTest("saved meeting runtime is missing")
        response = self.client.get(reverse("meeting_workbench"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "4701733774")
        self.assertContains(response, "24.12.2026")
        test_page = self.client.get(reverse("meeting_workbench"), {"meeting": "increment03-test"})
        self.assertContains(test_page, "31.01.2027")
        self.assertContains(test_page, "Техническое задание")
        self.assertContains(test_page, "запись срока в Google Sheets")

    def test_navigation_includes_meeting_agent(self) -> None:
        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("meeting_workbench"))

    def test_workbench_modules_do_not_import_write_path(self) -> None:
        for name in ("views.py", "read_model.py"):
            source = (Path(__file__).resolve().parent / name).read_text(encoding="utf-8")
            self.assertNotIn("authorized_session", source)
            self.assertNotIn("update_cell", source)

    def test_post_without_django_identity_is_denied(self) -> None:
        journal = self.runtime / "sheets_write" / "journal.json"
        before = hashlib.sha256(journal.read_bytes()).hexdigest()
        with override_settings(
            MEETING_AGENT_RUNTIME_DIR=self.runtime,
            MEETING_AGENT_OBSERVABILITY_PATH=self.runtime / "observability.sqlite",
        ):
            response = self.client.post(
                reverse("meeting_workbench"),
                {"meeting": "increment03-test", "action": "execute"},
            )
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "нет достоверной авторизации", status_code=403)
        after = hashlib.sha256(journal.read_bytes()).hexdigest()
        self.assertEqual(before, after)
