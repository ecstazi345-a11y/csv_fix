"""Meeting Agent Increment 05.3 — login, permissions, confirmation, unauthorized write denial."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from agents.meeting_agent.decision_gate import proposal_id
from agents.meeting_agent.observability import MeetingObservability
from tests.test_meeting_agent_sheets_write import FakeSheetsClient

PERM_CONFIRM = "meeting_workbench.confirm_meeting_decision"
PERM_EXECUTE = "meeting_workbench.execute_meeting_decision"
TEST_PASSWORD = "test-only-not-a-real-secret"
MEETING_ID = "increment03-test"
PROPOSAL_KEY = proposal_id(MEETING_ID, "SAB-001.01", "due_date", "31.01.2027")


def _write_open_proposal_fixture(root: Path) -> None:
    (root / "intelligence").mkdir(parents=True)
    (root / "sheets").mkdir()
    (root / "sheets_write").mkdir()
    (root / "intelligence" / "test_due_date_proposals.json").write_text(
        json.dumps(
            {
                "meeting_id": MEETING_ID,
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
        json.dumps({"tasks": [{"task_id": "SAB-001.01", "owner": "Храпов А.С."}]}, ensure_ascii=False),
        encoding="utf-8",
    )
    (root / "sheets_write" / "journal.json").write_text(
        json.dumps({"events": []}, ensure_ascii=False),
        encoding="utf-8",
    )


def _grant(user, *dotted: str) -> None:
    for item in dotted:
        app_label, codename = item.split(".", 1)
        permission = Permission.objects.get(content_type__app_label=app_label, codename=codename)
        user.user_permissions.add(permission)


@override_settings(
    ROOT_URLCONF="config.urls",
    ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"],
)
class MeetingAuthTests(TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = Path(self.tmp.name)
        _write_open_proposal_fixture(self.runtime)
        self.obs_path = self.runtime / "observability.sqlite"
        self.client = Client()
        User = get_user_model()
        self.plain = User.objects.create_user(username="plain.user", password=TEST_PASSWORD)
        self.manager = User.objects.create_user(username="meeting.manager", password=TEST_PASSWORD)
        _grant(self.manager, PERM_CONFIRM, PERM_EXECUTE)
        self.confirmer = User.objects.create_user(username="confirm.only", password=TEST_PASSWORD)
        _grant(self.confirmer, PERM_CONFIRM)

    def _settings(self):
        return override_settings(
            MEETING_AGENT_RUNTIME_DIR=self.runtime,
            MEETING_AGENT_OBSERVABILITY_PATH=self.obs_path,
        )

    def _post(self, action: str):
        return self.client.post(
            reverse("meeting_workbench"),
            {"meeting": MEETING_ID, "action": action, "proposal_id": PROPOSAL_KEY},
        )

    def test_login_page_is_available(self) -> None:
        response = self.client.get(reverse("meeting_login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Вход руководителя")
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_login_and_logout(self) -> None:
        failed = self.client.post(
            reverse("meeting_login"),
            {"username": "meeting.manager", "password": "wrong-password"},
        )
        self.assertEqual(failed.status_code, 200)
        self.assertFalse(failed.wsgi_request.user.is_authenticated)
        logged_in = self.client.post(
            reverse("meeting_login"),
            {"username": "meeting.manager", "password": TEST_PASSWORD},
        )
        self.assertEqual(logged_in.status_code, 302)
        with self._settings():
            page = self.client.get(reverse("meeting_workbench"), {"meeting": MEETING_ID})
        self.assertContains(page, "Вы вошли как meeting.manager")
        self.assertContains(page, "Выйти")
        logged_out = self.client.post(reverse("meeting_logout"))
        self.assertEqual(logged_out.status_code, 302)
        with self._settings():
            page = self.client.get(reverse("meeting_workbench"), {"meeting": MEETING_ID})
        self.assertContains(page, "Войти")
        self.assertContains(page, "нет достоверной авторизации")

    def test_authenticated_user_without_permission_cannot_confirm_or_execute(self) -> None:
        self.client.login(username="plain.user", password=TEST_PASSWORD)
        journal = self.runtime / "sheets_write" / "journal.json"
        before = hashlib.sha256(journal.read_bytes()).hexdigest()
        with self._settings():
            confirm = self._post("confirm")
            execute = self._post("execute")
        self.assertEqual(confirm.status_code, 403)
        self.assertEqual(execute.status_code, 403)
        self.assertContains(confirm, "нет права", status_code=403)
        self.assertFalse((self.runtime / "decisions.json").is_file())
        after = hashlib.sha256(journal.read_bytes()).hexdigest()
        self.assertEqual(before, after)

    def test_authorized_user_can_confirm_and_observability_records_actor(self) -> None:
        self.client.login(username="meeting.manager", password=TEST_PASSWORD)
        with self._settings():
            response = self._post("confirm")
        self.assertEqual(response.status_code, 302)
        payload = json.loads((self.runtime / "decisions.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["decisions"][0]["status"], "confirmed")
        self.assertEqual(payload["decisions"][0]["actor"], "meeting.manager")
        recorder = MeetingObservability(self.obs_path)
        try:
            events = recorder.events_for_meeting(MEETING_ID)
        finally:
            recorder.close()
        confirmed = [item for item in events if item["operation"] == "human_confirmed"]
        self.assertTrue(confirmed)
        self.assertEqual(confirmed[0]["actor"], "meeting.manager")
        self.assertEqual(confirmed[0]["reason"], "manager_confirmed")

    def test_confirm_permission_does_not_grant_execute(self) -> None:
        self.client.login(username="confirm.only", password=TEST_PASSWORD)
        journal = self.runtime / "sheets_write" / "journal.json"
        before = hashlib.sha256(journal.read_bytes()).hexdigest()
        with self._settings():
            confirm = self._post("confirm")
            execute = self._post("execute")
        self.assertEqual(confirm.status_code, 302)
        self.assertEqual(execute.status_code, 403)
        after = hashlib.sha256(journal.read_bytes()).hexdigest()
        self.assertEqual(before, after)

    def test_authorized_execute_without_confirmation_is_forbidden(self) -> None:
        self.client.login(username="meeting.manager", password=TEST_PASSWORD)
        journal = self.runtime / "sheets_write" / "journal.json"
        before = hashlib.sha256(journal.read_bytes()).hexdigest()
        fake = FakeSheetsClient()
        with self._settings(), patch("meeting_workbench.views.open_sheets_client", return_value=fake):
            response = self._post("execute")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(fake.writes, [])
        after = hashlib.sha256(journal.read_bytes()).hexdigest()
        self.assertEqual(before, after)

    def test_authorized_execute_uses_decision_gate_and_verifies(self) -> None:
        self.client.login(username="meeting.manager", password=TEST_PASSWORD)
        fake = FakeSheetsClient()
        with self._settings(), patch("meeting_workbench.views.open_sheets_client", return_value=fake):
            confirm = self._post("confirm")
            execute = self._post("execute")
            verify = self._post("verify")
        self.assertEqual(confirm.status_code, 302)
        self.assertEqual(execute.status_code, 302)
        self.assertEqual(verify.status_code, 302)
        self.assertEqual(len(fake.writes), 1)
        self.assertEqual(fake.due_value, "31.01.2027")
        recorder = MeetingObservability(self.obs_path)
        try:
            events = recorder.events_for_meeting(MEETING_ID)
        finally:
            recorder.close()
        operations = {item["operation"] for item in events}
        self.assertIn("human_confirmed", operations)
        self.assertIn("write_completed", operations)
        self.assertIn("write_verified", operations)
        actors = {item["actor"] for item in events if item["operation"] in {"human_confirmed", "write_completed", "write_verified"}}
        self.assertEqual(actors, {"meeting.manager"})

    def test_csrf_is_required_for_decision_post(self) -> None:
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.login(username="meeting.manager", password=TEST_PASSWORD)
        with self._settings():
            response = csrf_client.post(
                reverse("meeting_workbench"),
                {"meeting": MEETING_ID, "action": "confirm", "proposal_id": PROPOSAL_KEY},
            )
        self.assertEqual(response.status_code, 403)
        self.assertFalse((self.runtime / "decisions.json").is_file())
