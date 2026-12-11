"""Wire the existing Run Control and PSAA launcher. No second professional pipeline."""

from __future__ import annotations

import sqlite3
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from django.conf import settings

from agents.observability.durable_recorder import StoreObservabilityRecorder
from agents.observability.sqlite_store import SqliteObservabilityStore
from agents.production_shift_auditor.fixtures import build_insulation_pipeline_fixture
from agents.production_shift_auditor.history_contracts import (
    CODE_HISTORY_BLOCKER,
    ShiftAuditHistoryError,
)
from agents.production_shift_auditor.managed_launcher import (
    PsaaManagedRuntimeLauncher,
    fixed_audit_input_resolver,
)
from agents.production_shift_auditor.professional_history_store import (
    ProfessionalAuditHistoryStore,
    SqliteProfessionalAuditHistoryStore,
    open_sqlite_professional_history_store,
)
from agents.run_control.registry import InMemoryRunControlRegistry
from agents.run_control.service import RunControlService


_LOCK = threading.Lock()
_WORKSPACE: Optional["PsaaWorkspace"] = None


@dataclass
class PsaaWorkspace:
    history_path: Path
    observability_path: Path
    store: ProfessionalAuditHistoryStore
    observability: SqliteObservabilityStore
    service: RunControlService
    launcher: PsaaManagedRuntimeLauncher
    sync_execution: bool

    def close(self) -> None:
        self.launcher.wait(timeout=5)
        close = getattr(self.store, "close", None)
        if callable(close):
            close()
        self.observability.close()


def history_backend() -> str:
    return str(getattr(settings, "PSAA_HISTORY_BACKEND", "sqlite") or "sqlite")


def open_configured_history_store() -> ProfessionalAuditHistoryStore:
    """SQLite is the proven local store. PostgreSQL stays unwired on purpose."""

    backend = history_backend()
    if backend == "postgresql":
        raise ShiftAuditHistoryError(
            CODE_HISTORY_BLOCKER,
            "postgresql adapter is implemented but this local workspace does not open a connection",
        )
    if backend != "sqlite":
        raise ShiftAuditHistoryError(CODE_HISTORY_BLOCKER, "unknown professional history backend")
    path = Path(settings.PSAA_HISTORY_DB_PATH)
    django_db = Path(settings.DATABASES["default"]["NAME"]).resolve()
    if path.resolve() == django_db:
        raise ShiftAuditHistoryError(
            CODE_HISTORY_BLOCKER,
            "professional history must not use the Django sqlite database",
        )
    primed = open_sqlite_professional_history_store(path)
    primed.close()
    connection = sqlite3.connect(path, check_same_thread=False)
    connection.execute("PRAGMA foreign_keys = ON")
    return SqliteProfessionalAuditHistoryStore(db_path=path, connection=connection)


def build_workspace() -> PsaaWorkspace:
    store = open_configured_history_store()
    observability_path = Path(settings.PSAA_OBSERVABILITY_DB_PATH)
    observability_path.parent.mkdir(parents=True, exist_ok=True)
    observability = SqliteObservabilityStore(observability_path)
    sync_execution = bool(getattr(settings, "PSAA_SYNC_EXECUTION", False))
    launcher = PsaaManagedRuntimeLauncher(
        audit_input_resolver=fixed_audit_input_resolver(build_insulation_pipeline_fixture()),
        observability_db_path=observability_path,
        professional_history_store=store,
        sync_execution=sync_execution,
    )
    service = RunControlService(
        registry=InMemoryRunControlRegistry(),
        recorder=StoreObservabilityRecorder(observability),
        durable_store=observability,
    )
    return PsaaWorkspace(
        history_path=Path(settings.PSAA_HISTORY_DB_PATH),
        observability_path=observability_path,
        store=store,
        observability=observability,
        service=service,
        launcher=launcher,
        sync_execution=sync_execution,
    )


def get_workspace() -> PsaaWorkspace:
    global _WORKSPACE
    with _LOCK:
        if _WORKSPACE is None:
            _WORKSPACE = build_workspace()
        return _WORKSPACE


def close_workspace() -> None:
    global _WORKSPACE
    with _LOCK:
        if _WORKSPACE is not None:
            _WORKSPACE.close()
            _WORKSPACE = None
