"""Meeting Agent workspace. GET is read-only. POST cannot write without Django identity."""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from agents.meeting_agent.decision_gate import AUTH_UNAVAILABLE, django_actor
from agents.meeting_agent.observability import MeetingObservability

from .read_model import load_workspace

_LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver"}


def _local_denial(request: HttpRequest) -> HttpResponse | None:
    host = request.get_host().split(":")[0]
    if host not in _LOCAL_HOSTS:
        return HttpResponse(
            "Рабочее место Meeting Agent доступно только локально.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    return None


def _record_denied(meeting_id: str, action: str) -> None:
    recorder = MeetingObservability(settings.MEETING_AGENT_OBSERVABILITY_PATH)
    try:
        run_id = recorder.start_run(
            meeting_id=meeting_id or "meeting-unknown",
            operation=f"django_{action}",
            initiator_id="django-unidentified",
        )
        recorder.record(
            run_id,
            operation="authorization_denied",
            title="Действие из интерфейса отклонено: нет достоверной авторизации",
            meeting_id=meeting_id,
            reason="django_auth_unavailable",
            detail={"action": action},
        )
        recorder.finish(run_id, meeting_id=meeting_id or "meeting-unknown", failed=True, reason="django_auth_unavailable")
    finally:
        recorder.close()


@require_http_methods(["GET", "POST"])
def workspace(request: HttpRequest) -> HttpResponse:
    denied = _local_denial(request)
    if denied is not None:
        return denied
    selected_id = str(request.GET.get("meeting") or request.POST.get("meeting") or "").strip()
    if request.method == "POST":
        action = str(request.POST.get("action") or "").strip()
        actor = django_actor(request)
        if not actor:
            _record_denied(selected_id, action or "unknown")
            return HttpResponse(
                AUTH_UNAVAILABLE,
                status=403,
                content_type="text/plain; charset=utf-8",
            )
        return HttpResponse(
            "Запись из интерфейса не выполнена.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    context = load_workspace(settings.MEETING_AGENT_RUNTIME_DIR, selected_id)
    return render(request, "meeting_workbench/workspace.html", context)
