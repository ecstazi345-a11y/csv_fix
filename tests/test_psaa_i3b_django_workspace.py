"""I3-B.1 Django workspace. The HTTP response is not the professional audit."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
for path in (str(WEB), str(ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse

from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_WRITE_FAILED,
    ShiftAuditHistoryError,
)
from agents.production_shift_auditor.managed_launcher import PsaaManagedLauncherError
from psaa_auditor.runtime import close_workspace, get_workspace


class _WriteFailStore:
    def __init__(self, inner) -> None:
        self.inner = inner

    def put_if_absent(self, record):
        raise ShiftAuditHistoryError(CODE_HISTORY_WRITE_FAILED, "sqlite write failed")

    def get_by_artifact_id(self, artifact_id, *, project_code):
        return self.inner.get_by_artifact_id(artifact_id, project_code=project_code)

    def list_for_project(self, project_code):
        return self.inner.list_for_project(project_code)

    def close(self) -> None:
        self.inner.close()


def _settings(directory: str, *, sync: bool = True):
    root = Path(directory)
    return override_settings(
        PSAA_LOCAL_TEST_MODE=True,
        PSAA_SYNC_EXECUTION=sync,
        PSAA_HISTORY_BACKEND="sqlite",
        PSAA_HISTORY_DB_PATH=str(root / "history.sqlite"),
        PSAA_OBSERVABILITY_DB_PATH=str(root / "observability.sqlite"),
        ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"],
    )


class DjangoPsaaWorkspaceTests(SimpleTestCase):
    def setUp(self) -> None:
        super().setUp()
        self._tmp = tempfile.TemporaryDirectory()
        self._settings = _settings(self._tmp.name)
        self._settings.enable()
        close_workspace()
        self.client = Client()

    def tearDown(self) -> None:
        close_workspace()
        self._settings.disable()
        self._tmp.cleanup()
        super().tearDown()

    def test_page_is_test_mode_and_get_does_not_start(self) -> None:
        first = self.client.get(reverse("psaa_workspace"))
        self.assertEqual(first.status_code, 200)
        self.assertContains(first, "TEST MODE")
        self.assertContains(first, "FIXTURE_INSULATION_DEMO")
        self.assertContains(first, "NOT_IN_SCOPE")
        self.assertNotContains(first, "Принять")
        second = self.client.get(reverse("psaa_workspace"))
        self.assertEqual(second.status_code, 200)
        self.assertEqual(len(get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")), 0)
        source = (WEB / "psaa_auditor" / "views.py").read_text(encoding="utf-8")
        self.assertNotIn("assess_shift", source)

    def test_start_uses_run_control_and_reads_the_saved_artifact(self) -> None:
        with patch(
            "agents.production_shift_auditor.s11_openai_research.run_owner_authorized_research"
        ) as research, patch(
            "agents.production_shift_auditor.s11_openai_research._openai_client"
        ) as client:
            started = self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        research.assert_not_called()
        client.assert_not_called()
        self.assertEqual(started.status_code, 302)
        status = self.client.get(started["Location"])
        self.assertContains(status, "Ответ HTTP не является завершением")
        self.assertContains(status, "COMPLETED")
        self.assertContains(status, "CONFIRMED")
        artifact_url = reverse(
            "psaa_artifact",
            args=[get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")[0].artifact_id],
        )
        page = self.client.get(artifact_url)
        self.assertEqual(page.status_code, 200)
        for number in range(1, 17):
            self.assertContains(page, f"K{number:02d}")
        self.assertContains(page, "NOT_IN_SCOPE")
        self.assertContains(page, "не получен")
        self.assertNotContains(page, "Принять")
        record = get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")[0]
        self.assertEqual(len(record.criterion_results), 16)
        self.assertFalse(record.recommendation["managerial_acceptance_issued"])

    def test_reopen_after_workspace_restart_does_not_rerun(self) -> None:
        self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        artifact_id = get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")[0].artifact_id
        history_path = get_workspace().history_path
        close_workspace()
        script = (
            "import os, sys\n"
            f"sys.path[:0] = [{str(WEB)!r}, {str(ROOT)!r}]\n"
            "os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'\n"
            f"os.environ['PSAA_HISTORY_DB_PATH'] = {str(history_path)!r}\n"
            "import django\n"
            "django.setup()\n"
            "from pathlib import Path\n"
            "from agents.production_shift_auditor.professional_history_store import "
            "open_sqlite_professional_history_store\n"
            f"store = open_sqlite_professional_history_store(Path({str(history_path)!r}))\n"
            f"row = store.get_by_artifact_id({artifact_id!r}, project_code='FIXTURE_INSULATION_DEMO')\n"
            "print(len(row.criterion_results))\n"
            "store.close()\n"
        )
        completed = subprocess.run(
            [sys.executable, "-c", script],
            cwd=str(ROOT),
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stdout.strip(), "16")
        reopened = self.client.get(reverse("psaa_workspace"))
        self.assertEqual(reopened.status_code, 200)
        self.assertContains(reopened, artifact_id)
        self.assertEqual(len(get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")), 1)
        again = self.client.get(reverse("psaa_artifact", args=[artifact_id]))
        self.assertEqual(again.status_code, 200)
        self.assertContains(again, "K01")

    def test_foreign_project_and_unknown_shift_are_denied(self) -> None:
        unknown = self.client.post(reverse("psaa_start"), {"shift_key": "live-shift"})
        self.assertEqual(unknown.status_code, 403)
        foreign = self.client.post(
            reverse("psaa_start"),
            {"shift_key": "fixture-insulation", "project_code": "OTHER_PROJECT"},
        )
        self.assertEqual(foreign.status_code, 403)
        self.assertEqual(len(get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")), 0)
        self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        artifact_id = get_workspace().store.list_for_project("FIXTURE_INSULATION_DEMO")[0].artifact_id
        denied = self.client.get(
            reverse("psaa_artifact", args=[artifact_id]),
            {"project_code": "OTHER_PROJECT"},
        )
        self.assertEqual(denied.status_code, 403)
        self.assertNotContains(denied, "K01", status_code=403)

    def test_source_and_write_failures_stay_visible(self) -> None:
        workspace = get_workspace()

        def fail_source(run_request, agent_run, context):
            raise PsaaManagedLauncherError("PSAA_MISSING_SOURCE", "source unavailable")

        workspace.launcher._audit_input_resolver = fail_source
        failed = self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        self.assertEqual(failed.status_code, 302)
        page = self.client.get(failed["Location"])
        self.assertContains(page, "PSAA_MISSING_SOURCE")
        self.assertContains(page, "не выдан")
        close_workspace()
        workspace = get_workspace()
        workspace.launcher._professional_history_store = _WriteFailStore(workspace.store)
        written = self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        status = self.client.get(written["Location"])
        self.assertContains(status, "FAILED")
        self.assertContains(status, "не выдан")

    def test_detached_launch_is_not_an_http_completion(self) -> None:
        self._settings.disable()
        self._settings = _settings(self._tmp.name, sync=False)
        self._settings.enable()
        close_workspace()
        started = self.client.post(reverse("psaa_start"), {"shift_key": "fixture-insulation"})
        self.assertEqual(started.status_code, 302)
        self.assertNotIn("COMPLETED", started.content.decode("utf-8", errors="ignore"))
        get_workspace().launcher.wait(timeout=10)
        status = self.client.get(started["Location"])
        self.assertContains(status, "Ответ HTTP не является завершением")
        self.assertContains(status, "COMPLETED")

    def test_postgresql_backend_is_not_connected(self) -> None:
        close_workspace()
        with override_settings(PSAA_HISTORY_BACKEND="postgresql"):
            with self.assertRaises(ShiftAuditHistoryError):
                get_workspace()
        close_workspace()

    def test_django_database_is_refused_as_history(self) -> None:
        from django.conf import settings as django_settings

        close_workspace()
        with override_settings(PSAA_HISTORY_DB_PATH=str(django_settings.DATABASES["default"]["NAME"])):
            with self.assertRaises(ShiftAuditHistoryError):
                get_workspace()
        close_workspace()
