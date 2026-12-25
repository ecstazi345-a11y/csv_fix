"""YandexGPT adapter reuse for meeting intelligence.

Reuses the existing DYNAMIS Yandex client and configuration.
Does not call OpenAI or other unconfirmed providers.
"""

from __future__ import annotations

import json
import os
import re
import socket
import ssl
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from agents.human_surface.yandex_command_interpreter import (
    yandex_client,
    yandex_configuration,
    yandex_key_present,
)

MAX_OUTPUT_TOKENS = 1800
TEMPERATURE = 0
PREFLIGHT_TIMEOUT_SECONDS = 8.0
STANDARD_PATH = Path(__file__).with_name("MEETING_AGENT_STANDARD_v0.1.md")
_SECRET_TEXT = re.compile(
    r"(AQVN[A-Za-z0-9_\-]{8,})|(sk-[A-Za-z0-9_\-]{8,})|(Bearer\s+\S+)|(api[_-]?key\s*[=:]\s*\S+)",
    re.IGNORECASE,
)


class YandexTransportError(RuntimeError):
    """Safe transport failure. The diagnostic never carries secrets."""

    def __init__(self, diagnostic: dict[str, object]) -> None:
        super().__init__(str(diagnostic.get("error_type") or "yandex_transport_error"))
        self.diagnostic = diagnostic


def load_meeting_standard() -> str:
    """Load the Meeting Agent Standard used as the LLM instruction."""
    text = STANDARD_PATH.read_text(encoding="utf-8").strip()
    if not text:
        raise RuntimeError("meeting_standard_missing")
    return text


def yandex_meeting_available() -> bool:
    return yandex_configuration() is not None and yandex_key_present()


def yandex_config_flags() -> dict[str, bool]:
    """Presence flags only. Values are never returned."""
    yandex_key_present()
    return {
        "YANDEX_API_KEY": yandex_key_present(),
        "YANDEX_FOLDER_ID": bool(str(os.getenv("YANDEX_FOLDER_ID") or "").strip()),
        "YANDEX_BASE_URL": bool(str(os.getenv("YANDEX_BASE_URL") or "").strip()),
        "YANDEX_MODEL_URI": bool(str(os.getenv("YANDEX_MODEL_URI") or "").strip()),
    }


def probe_yandex_transport() -> dict[str, object]:
    """TCP/TLS preflight to the configured host. Host and secrets stay private."""
    settings = yandex_configuration()
    result: dict[str, object] = {
        "configured": settings is not None,
        "https": False,
        "tcp_ok": False,
        "tls_ok": False,
        "stage": "configuration",
        "error_type": "",
        "elapsed_ms": 0,
    }
    if settings is None:
        result["error_type"] = "yandex_not_configured"
        return result
    parsed = urlparse(settings["base_url"])
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    result["https"] = parsed.scheme == "https"
    if not host:
        result["error_type"] = "yandex_base_url_invalid"
        return result
    started = time.perf_counter()
    sock = None
    try:
        sock = socket.create_connection((host, port), timeout=PREFLIGHT_TIMEOUT_SECONDS)
        result["tcp_ok"] = True
        result["stage"] = "tcp"
        context = ssl.create_default_context()
        wrapped = context.wrap_socket(sock, server_hostname=host)
        result["tls_ok"] = True
        result["stage"] = "tls"
        wrapped.close()
        sock = None
    except Exception as exc:
        result["error_type"] = type(exc).__name__
        if result["tcp_ok"]:
            result["stage"] = "tls_handshake"
        else:
            result["stage"] = "tcp"
    finally:
        result["elapsed_ms"] = int((time.perf_counter() - started) * 1000)
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass
    return result


def propose_with_yandex(*, transcript: str, registry_compact: list[dict[str, str]]) -> dict[str, Any]:
    settings = yandex_configuration()
    if settings is None:
        raise RuntimeError("yandex_not_configured")
    transport = probe_yandex_transport()
    if not transport.get("tls_ok"):
        raise YandexTransportError(transport)
    payload = {
        "registry": registry_compact,
        "transcript": transcript,
    }
    response = yandex_client().chat.completions.create(
        model=settings["model"],
        temperature=TEMPERATURE,
        max_tokens=MAX_OUTPUT_TOKENS,
        messages=[
            {"role": "system", "content": load_meeting_standard()},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
        response_format={"type": "json_object"},
    )
    content = ""
    choices = getattr(response, "choices", None) or ()
    if choices:
        message = getattr(choices[0], "message", None)
        raw = getattr(message, "content", None)
        content = raw if isinstance(raw, str) else ""
    data = json.loads(content or "{}")
    if not isinstance(data, dict):
        raise RuntimeError("yandex_invalid_json")
    return data


def format_yandex_unconfigured() -> list[str]:
    flags = yandex_config_flags()
    lines = [
        "Диагностика YandexGPT:",
        "  настроено: нет",
    ]
    for name, present in flags.items():
        lines.append(f"  {name}: {'задан' if present else 'не задан'}")
    lines.append("  причина: нет полного набора переменных окружения.")
    return lines


def format_yandex_diagnostic(exc: BaseException, elapsed_ms: int) -> list[str]:
    flags = yandex_config_flags()
    transport = getattr(exc, "diagnostic", None)
    if not isinstance(transport, dict):
        transport = {}
    category = _failure_category(exc)
    http_status = getattr(exc, "status_code", None)
    if not isinstance(http_status, int):
        http_status = None
    message = _safe_message(_failure_message(exc))
    lines = [
        "Диагностика YandexGPT:",
        f"  настроено: {'да' if yandex_meeting_available() else 'нет'}",
    ]
    for name, present in flags.items():
        lines.append(f"  {name}: {'задан' if present else 'не задан'}")
    lines.extend(
        [
            f"  тип ошибки: {type(exc).__name__}",
            f"  категория: {category}",
            f"  http_status: {http_status if http_status is not None else 'нет'}",
            f"  длительность_мс: {elapsed_ms}",
            f"  сообщение: {message}",
        ]
    )
    if transport:
        lines.extend(
            [
                f"  этап: {transport.get('stage') or 'нет'}",
                f"  https: {'да' if transport.get('https') else 'нет'}",
                f"  tcp: {'да' if transport.get('tcp_ok') else 'нет'}",
                f"  tls: {'да' if transport.get('tls_ok') else 'нет'}",
            ]
        )
        transport_error = str(transport.get("error_type") or "")
        if transport_error:
            lines.append(f"  ошибка транспорта: {transport_error}")
        if transport.get("tcp_ok") and not transport.get("tls_ok"):
            lines.append(
                "  причина: TCP-соединение есть, TLS-рукопожатие с адресом YandexGPT не завершается."
            )
    elif category == "network":
        lines.append("  причина: сетевой сбой при обращении к YandexGPT.")
    return lines


def _failure_category(exc: BaseException) -> str:
    name = type(exc).__name__
    status = getattr(exc, "status_code", None)
    http_status = status if isinstance(status, int) else None
    if isinstance(exc, YandexTransportError) or name in {
        "APITimeoutError",
        "APIConnectionError",
        "TimeoutError",
        "ConnectTimeout",
        "ReadTimeout",
        "ConnectError",
    }:
        return "network"
    if name in {"AuthenticationError", "PermissionDeniedError"} or http_status in {401, 403}:
        return "authentication"
    if name == "RateLimitError" or http_status == 429:
        return "rate_or_billing"
    if name in {"BadRequestError", "UnprocessableEntityError"} or http_status in {400, 422}:
        return "configuration"
    if http_status is not None and http_status >= 500:
        return "provider_server"
    if isinstance(exc, (TypeError, ValueError, json.JSONDecodeError, RuntimeError)):
        return "configuration"
    return "unknown"


def _failure_message(exc: BaseException) -> str:
    if isinstance(exc, YandexTransportError):
        stage = str(exc.diagnostic.get("stage") or "")
        error_type = str(exc.diagnostic.get("error_type") or type(exc).__name__)
        if stage == "tls_handshake":
            return f"TLS handshake failed: {error_type}"
        if stage == "tcp":
            return f"TCP connection failed: {error_type}"
        return error_type
    message = getattr(exc, "message", None)
    if isinstance(message, str) and message.strip():
        return message
    detail = " ".join(str(exc).split())
    return detail or type(exc).__name__


def _safe_message(value: object) -> str:
    text = _SECRET_TEXT.sub("[redacted]", str(value or ""))
    for secret in _configured_secret_values():
        if secret and secret in text:
            text = text.replace(secret, "[redacted]")
    text = " ".join(text.split())
    return text[:180]


def _configured_secret_values() -> tuple[str, ...]:
    yandex_key_present()
    values = []
    for name in ("YANDEX_API_KEY", "YANDEX_FOLDER_ID", "YANDEX_BASE_URL", "YANDEX_MODEL_URI"):
        value = str(os.getenv(name) or "").strip()
        if value:
            values.append(value)
            host = urlparse(value).hostname if "://" in value else ""
            if host:
                values.append(host)
    return tuple(values)
