"""Minimal Django development settings for DYNAMIS Human Surface v0.1."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

WEB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = WEB_DIR.parent

load_dotenv(REPO_ROOT / ".env")

# DEV ONLY — replace via DJANGO_SECRET_KEY in real environments.
SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "django-insecure-DEV-ONLY-dynamis-human-surface-v01-do-not-use-in-prod",
)

DEBUG = os.getenv("DJANGO_DEBUG", "1").strip().lower() in {"1", "true", "yes", "on"}

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "dynamis.apps.DynamisConfig",
    "psaa_auditor.apps.PsaaAuditorConfig",
    "meeting_workbench.apps.MeetingWorkbenchConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.static",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# No Django ORM models for labor_norm_decisions — Supabase remains source of truth.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": WEB_DIR / "db.sqlite3",
    }
}

# Avoid DB-backed sessions for this thin Human Surface (no ORM domain models).
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
LOGIN_URL = "/meeting/login/"
LOGIN_REDIRECT_URL = "/meeting/"
LOGOUT_REDIRECT_URL = "/meeting/login/"

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [WEB_DIR / "dynamis" / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# PSAA local test workspace. Professional history is not Django's db.sqlite3.
_PSAA_RUNTIME = REPO_ROOT / ".runtime" / "psaa"
PSAA_LOCAL_TEST_MODE = os.getenv("PSAA_LOCAL_TEST_MODE", "1").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
PSAA_HISTORY_BACKEND = os.getenv("PSAA_HISTORY_BACKEND", "sqlite").strip() or "sqlite"
PSAA_HISTORY_DB_PATH = os.getenv(
    "PSAA_HISTORY_DB_PATH",
    str(_PSAA_RUNTIME / "professional_audit_history.sqlite"),
)
PSAA_OBSERVABILITY_DB_PATH = os.getenv(
    "PSAA_OBSERVABILITY_DB_PATH",
    str(_PSAA_RUNTIME / "managed_observability.sqlite"),
)
MEETING_AGENT_RUNTIME_DIR = Path(
    os.getenv("MEETING_AGENT_RUNTIME_DIR", str(REPO_ROOT / ".runtime" / "meeting_agent"))
)
MEETING_AGENT_OBSERVABILITY_PATH = Path(
    os.getenv(
        "MEETING_AGENT_OBSERVABILITY_PATH",
        str(MEETING_AGENT_RUNTIME_DIR / "observability.sqlite"),
    )
)
# Detached by default. An HTTP response is launch acceptance, not audit completion.
PSAA_SYNC_EXECUTION = os.getenv("PSAA_SYNC_EXECUTION", "0").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}

# Allow importing services.* from repo root and web apps from web/.
import sys  # noqa: E402

for path in (str(WEB_DIR), str(REPO_ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)
