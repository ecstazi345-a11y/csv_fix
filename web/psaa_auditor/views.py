"""PSAA local test workspace. Starts work only through Run Control."""

from __future__ import annotations

import uuid

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from agents.production_shift_auditor.history_contracts import ShiftAuditHistoryError
from agents.production_shift_auditor.managed_run_contracts import build_psaa_managed_start_input
from agents.run_control.contracts import RunControlError

from .catalog import authorized_test_shifts, lookup_test_shift
from .runtime import get_workspace


_LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver"}


def _local_test_denial(request: HttpRequest) -> HttpResponse | None:
    if not getattr(settings, "PSAA_LOCAL_TEST_MODE", False):
        return HttpResponse(
            "Локальный тестовый режим PSAA выключен. Промышленная аутентификация не подключена.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    host = request.get_host().split(":")[0]
    if host not in _LOCAL_HOSTS:
        return HttpResponse(
            "Страница PSAA доступна только локальному тестовому режиму.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    return None


def _history_rows():
    workspace = get_workspace()
    rows = []
    for shift in authorized_test_shifts():
        for record in workspace.store.list_for_project(shift.project_code):
            rows.append(record)
    return rows


@require_http_methods(["GET"])
def workspace(request: HttpRequest) -> HttpResponse:
    denied = _local_test_denial(request)
    if denied is not None:
        return denied
    return render(
        request,
        "psaa_auditor/workspace.html",
        {
            "test_mode": True,
            "shifts": authorized_test_shifts(),
            "history": _history_rows(),
            "human_acceptance_decision": "NOT_IN_SCOPE",
        },
    )


@require_http_methods(["POST"])
def start_audit(request: HttpRequest) -> HttpResponse:
    denied = _local_test_denial(request)
    if denied is not None:
        return denied
    shift = lookup_test_shift(str(request.POST.get("shift_key") or ""))
    posted_project = str(request.POST.get("project_code") or "").strip()
    if shift is None or (posted_project and posted_project != shift.project_code):
        return HttpResponse(
            "Смена не входит в серверный каталог тестового режима. Код проекта из браузера не принят.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    workspace = get_workspace()
    token = uuid.uuid4().hex
    try:
        started = workspace.service.start(
            build_psaa_managed_start_input(
                project_code=shift.project_code,
                work_date=shift.work_date,
                crew_id=shift.crew_id,
                shift_type=shift.shift_type,
                requested_mission_id=f"psaa-local-{shift.shift_key}",
                idempotency_key=f"psaa-local-{token}",
                initiator_id="local-test-operator",
                trigger_reason="psaa-local-test-workspace",
                metadata={"source": "psaa_django_local_test", "shift_key": shift.shift_key},
            ),
            launcher=workspace.launcher,
        )
    except (RunControlError, ShiftAuditHistoryError) as exc:
        return render(
            request,
            "psaa_auditor/run.html",
            {
                "test_mode": True,
                "run_id": "",
                "result": None,
                "error_text": str(exc),
                "human_acceptance_decision": "NOT_IN_SCOPE",
            },
            status=200,
        )
    return redirect("psaa_run", run_id=started.agent_run.run_id)


@require_http_methods(["GET"])
def run_status(request: HttpRequest, run_id: str) -> HttpResponse:
    denied = _local_test_denial(request)
    if denied is not None:
        return denied
    posted_project = str(request.GET.get("project_code") or "").strip()
    shifts = authorized_test_shifts()
    if posted_project and posted_project not in {shift.project_code for shift in shifts}:
        return HttpResponse(
            "Чужой проект не входит в полномочия локального тестового режима.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    project_code = shifts[0].project_code if len(shifts) == 1 else ""
    result = get_workspace().launcher.get_result(run_id, project_code=project_code or None)
    return render(
        request,
        "psaa_auditor/run.html",
        {
            "test_mode": True,
            "run_id": run_id,
            "result": result,
            "error_text": "",
            "human_acceptance_decision": "NOT_IN_SCOPE",
        },
    )


@require_http_methods(["GET"])
def artifact_detail(request: HttpRequest, artifact_id: str) -> HttpResponse:
    denied = _local_test_denial(request)
    if denied is not None:
        return denied
    posted_project = str(request.GET.get("project_code") or "").strip()
    shifts = authorized_test_shifts()
    allowed = {shift.project_code for shift in shifts}
    if posted_project and posted_project not in allowed:
        return HttpResponse(
            "Чужой проект не получает сохранённый результат.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    store = get_workspace().store
    record = None
    for project_code in allowed:
        try:
            found = store.get_by_artifact_id(artifact_id, project_code=project_code)
        except ShiftAuditHistoryError:
            return HttpResponse(
                "Чтение артефакта отклонено полномочиями хранилища.",
                status=403,
                content_type="text/plain; charset=utf-8",
            )
        if found is not None:
            record = found
            break
    if record is None:
        return HttpResponse(
            "Сохранённый профессиональный артефакт не найден.",
            status=404,
            content_type="text/plain; charset=utf-8",
        )
    return render(
        request,
        "psaa_auditor/artifact.html",
        {
            "test_mode": True,
            "record": record,
            "criteria": tuple(record.criterion_results),
            "recommendation": record.recommendation,
            "limitations": tuple(record.completeness_limitations),
            "human_acceptance_decision": "NOT_IN_SCOPE",
        },
    )
