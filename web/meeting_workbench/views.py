"""Read-only Meeting Agent workspace. Opening the page does not write Google Sheets."""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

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


@require_http_methods(["GET"])
def workspace(request: HttpRequest) -> HttpResponse:
    denied = _local_denial(request)
    if denied is not None:
        return denied
    selected_id = str(request.GET.get("meeting") or "").strip()
    context = load_workspace(settings.MEETING_AGENT_RUNTIME_DIR, selected_id)
    return render(request, "meeting_workbench/workspace.html", context)
