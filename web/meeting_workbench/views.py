"""Meeting Agent workspace. Decisions require an identified Django user with explicit rights."""

from __future__ import annotations

from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from agents.meeting_agent.decision_gate import (
    AUTH_UNAVAILABLE,
    DecisionGateError,
    confirm_proposal,
    django_actor,
    execute_confirmed_change,
    open_sheets_client,
    reject_proposal,
    verify_written_result,
)
from agents.meeting_agent.observability import MeetingObservability

from .read_model import TEST_MEETING_IDS, load_workspace

_LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver"}
PERM_CONFIRM = "meeting_workbench.confirm_meeting_decision"
PERM_EXECUTE = "meeting_workbench.execute_meeting_decision"


class MeetingLoginView(LoginView):
    template_name = "meeting_workbench/login.html"
    redirect_authenticated_user = True


class MeetingLogoutView(LogoutView):
    next_page = "/meeting/login/"


def _local_denial(request: HttpRequest) -> HttpResponse | None:
    host = request.get_host().split(":")[0]
    if host not in _LOCAL_HOSTS:
        return HttpResponse(
            "Рабочее место Meeting Agent доступно только локально.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    return None


def _record_denied(meeting_id: str, action: str, reason: str, actor: str = "") -> None:
    recorder = MeetingObservability(settings.MEETING_AGENT_OBSERVABILITY_PATH)
    try:
        run_id = recorder.start_run(
            meeting_id=meeting_id or "meeting-unknown",
            operation=f"django_{action}",
            initiator_id=actor or "django-unidentified",
        )
        recorder.record(
            run_id,
            operation="authorization_denied",
            title="Действие из интерфейса отклонено",
            meeting_id=meeting_id,
            reason=reason,
            actor=actor,
            detail={"action": action},
        )
        recorder.finish(run_id, meeting_id=meeting_id or "meeting-unknown", failed=True, reason=reason)
    finally:
        recorder.close()


def _auth_context(request: HttpRequest) -> dict[str, object]:
    actor = django_actor(request)
    can_confirm = bool(actor and request.user.has_perm(PERM_CONFIRM))
    can_execute = bool(actor and request.user.has_perm(PERM_EXECUTE))
    if not actor:
        notice = AUTH_UNAVAILABLE
    elif not can_confirm and not can_execute:
        notice = "Вы вошли, но у этой учётной записи нет права подтверждать или исполнять решения Meeting Agent."
    else:
        notice = f"Вы вошли как {actor}."
    return {
        "auth_available": bool(actor),
        "can_confirm": can_confirm,
        "can_execute": can_execute,
        "write_from_ui_allowed": can_execute,
        "auth_notice": notice,
        "actor": actor,
    }


def _find_change(context: dict, proposal_key: str) -> dict | None:
    selected = context.get("selected") or {}
    for change in selected.get("changes") or []:
        if change.get("proposal_id") == proposal_key:
            return change
    return None


def _runtime_paths(runtime_dir: Path, source_file: str) -> dict[str, Path]:
    return {
        "proposal_path": runtime_dir / "intelligence" / source_file if source_file else runtime_dir / "intelligence" / "missing.json",
        "journal_path": runtime_dir / "sheets_write" / "journal.json",
        "decisions_path": runtime_dir / "decisions.json",
    }


@require_http_methods(["GET", "POST"])
def workspace(request: HttpRequest) -> HttpResponse:
    denied = _local_denial(request)
    if denied is not None:
        return denied
    selected_id = str(request.GET.get("meeting") or request.POST.get("meeting") or "").strip()
    runtime_dir = Path(settings.MEETING_AGENT_RUNTIME_DIR)
    if request.method == "POST":
        return _handle_decision(request, selected_id, runtime_dir)
    context = load_workspace(runtime_dir, selected_id)
    context.update(_auth_context(request))
    return render(request, "meeting_workbench/workspace.html", context)


def _handle_decision(request: HttpRequest, selected_id: str, runtime_dir: Path) -> HttpResponse:
    action = str(request.POST.get("action") or "").strip()
    actor = django_actor(request)
    if not actor:
        _record_denied(selected_id, action or "unknown", "django_auth_unavailable")
        return HttpResponse(
            AUTH_UNAVAILABLE,
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    needed = PERM_CONFIRM if action in {"confirm", "reject"} else PERM_EXECUTE
    if action not in {"confirm", "reject", "execute", "verify"} or not request.user.has_perm(needed):
        _record_denied(selected_id, action or "unknown", "meeting_permission_missing", actor=actor)
        return HttpResponse(
            "У этой учётной записи нет права на действие Meeting Agent.",
            status=403,
            content_type="text/plain; charset=utf-8",
        )
    context = load_workspace(runtime_dir, selected_id)
    selected = context.get("selected") or {}
    proposal_key = str(request.POST.get("proposal_id") or "").strip()
    change = _find_change(context, proposal_key) if proposal_key else None
    if change is None and selected.get("changes"):
        change = selected["changes"][0]
    if change is None:
        messages.error(request, "Предложение не найдено.")
        return redirect(f"{request.path}?meeting={selected_id}")
    paths = _runtime_paths(runtime_dir, str(selected.get("source_file") or "test_due_date_proposals.json"))
    recorder = MeetingObservability(settings.MEETING_AGENT_OBSERVABILITY_PATH)
    try:
        if action == "confirm":
            confirm_proposal(
                actor=actor,
                meeting_id=selected_id,
                task_id=change["task_id"],
                field=change["field"],
                current_value=change["current_value"],
                proposed_value=change["proposed_value"],
                quote=change["quote"],
                decisions_path=paths["decisions_path"],
                observability=recorder,
            )
            messages.success(request, "Предложение подтверждено.")
        elif action == "reject":
            reject_proposal(
                actor=actor,
                meeting_id=selected_id,
                task_id=change["task_id"],
                field=change["field"],
                current_value=change["current_value"],
                proposed_value=change["proposed_value"],
                quote=change["quote"],
                decisions_path=paths["decisions_path"],
                observability=recorder,
            )
            messages.success(request, "Предложение отклонено.")
        elif action == "execute":
            if selected_id not in TEST_MEETING_IDS and not selected_id.endswith("-test"):
                raise DecisionGateError("only_test_spreadsheet_write_allowed")
            execute_confirmed_change(
                open_sheets_client(),
                actor=actor,
                meeting_id=selected_id,
                task_id=change["task_id"],
                field=change["field"],
                expected_current=change["current_value"],
                proposed_value=change["proposed_value"],
                proposal_path=paths["proposal_path"],
                journal_path=paths["journal_path"],
                decisions_path=paths["decisions_path"],
                observability=recorder,
            )
            messages.success(request, "Подтверждённое изменение выполнено и проверено.")
        else:
            if selected_id not in TEST_MEETING_IDS and not selected_id.endswith("-test"):
                raise DecisionGateError("only_test_spreadsheet_verify_allowed")
            result = verify_written_result(
                open_sheets_client(),
                actor=actor,
                meeting_id=selected_id,
                task_id=change["task_id"],
                proposed_value=change["proposed_value"],
                observability=recorder,
            )
            if result["matched"]:
                messages.success(request, "Проверка результата: значение совпало.")
            else:
                messages.error(request, "Проверка результата: значение не совпало. Повторная запись не выполнялась.")
    except DecisionGateError as exc:
        messages.error(request, str(exc))
    finally:
        recorder.close()
    return redirect(f"{request.path}?meeting={selected_id}")
