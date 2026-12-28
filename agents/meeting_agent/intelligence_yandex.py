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


def public_model_label(model: str) -> str:
    """Model family only. Folder id and URI scheme stay out of logs."""
    text = str(model or "").strip()
    parsed = urlparse(text)
    path = (parsed.path or "").strip("/")
    if parsed.scheme and path:
        return path
    if "/" in text and "://" not in text:
        return text.split("/", 1)[1]
    return "задана" if text else "не задана"


def request_size_facts(*, transcript: str, registry_compact: list[dict[str, str]]) -> dict[str, int]:
    system_text = load_meeting_standard()
    registry_text = json.dumps(registry_compact, ensure_ascii=False)
    user_text = json.dumps(
        {"registry": registry_compact, "transcript": transcript},
        ensure_ascii=False,
    )
    return {
        "system_chars": len(system_text),
        "registry_chars": len(registry_text),
        "transcript_chars": len(transcript or ""),
        "user_chars": len(user_text),
        "request_chars": len(system_text) + len(user_text),
    }


def ensure_yandex_transport() -> None:
    """One TLS preflight. Raises before any meeting text is sent."""
    if yandex_configuration() is None:
        raise RuntimeError("yandex_not_configured")
    transport = probe_yandex_transport()
    if not transport.get("tls_ok"):
        raise YandexTransportError(transport)


def completion_is_complete(*, content: str, finish_reason: str, completion_tokens: int | None) -> bool:
    """max_tokens=1800 is enough only when the JSON object is finished.

    A length stop, a full output budget, or truncated JSON is not a successful part.
    """
    reason = (finish_reason or "").strip().lower()
    if reason in {"length", "max_tokens"}:
        return False
    if completion_tokens is not None and completion_tokens >= MAX_OUTPUT_TOKENS and reason not in {"", "stop"}:
        return False
    text = (content or "").strip()
    if not text.endswith("}"):
        return False
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return False
    return isinstance(parsed, dict)


def complete_with_yandex(
    *,
    transcript: str,
    registry_compact: list[dict[str, str]],
    probe: bool = True,
) -> dict[str, Any]:
    """Call YandexGPT and report whether the structured answer is complete.

    Does not return a partial JSON object as a successful payload.
    """
    settings = yandex_configuration()
    if settings is None:
        raise RuntimeError("yandex_not_configured")
    if probe:
        ensure_yandex_transport()
    payload = {
        "registry": registry_compact,
        "transcript": transcript,
    }
    sizes = request_size_facts(transcript=transcript, registry_compact=registry_compact)
    started = time.perf_counter()
    try:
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
    except Exception as exc:
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        facts = yandex_failure_facts(
            exc,
            elapsed_ms=elapsed_ms,
            model=settings["model"],
            sizes=sizes,
        )
        try:
            setattr(exc, "meeting_agent_facts", facts)
        except Exception:
            pass
        raise
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    content, finish_reason, prompt_tokens, completion_tokens = _completion_fields(response)
    complete = completion_is_complete(
        content=content,
        finish_reason=finish_reason,
        completion_tokens=completion_tokens,
    )
    parsed: dict[str, Any] | None = None
    if complete:
        data = json.loads(content)
        parsed = data if isinstance(data, dict) else None
        complete = parsed is not None
    return {
        "payload": parsed,
        "complete": complete,
        "finish_reason": finish_reason,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "elapsed_ms": elapsed_ms,
        "request_chars": sizes["request_chars"],
    }


def propose_with_yandex(*, transcript: str, registry_compact: list[dict[str, str]]) -> dict[str, Any]:
    result = complete_with_yandex(transcript=transcript, registry_compact=registry_compact, probe=True)
    if not result.get("complete") or not isinstance(result.get("payload"), dict):
        raise RuntimeError("response_truncated")
    return result["payload"]


def _completion_fields(response: object) -> tuple[str, str, int | None, int | None]:
    content = ""
    finish_reason = ""
    choices = getattr(response, "choices", None) or ()
    if choices:
        finish_reason = str(getattr(choices[0], "finish_reason", "") or "")
        message = getattr(choices[0], "message", None)
        raw = getattr(message, "content", None)
        content = raw if isinstance(raw, str) else ""
    usage = getattr(response, "usage", None)
    return (
        content,
        finish_reason,
        _optional_int(getattr(usage, "prompt_tokens", None)),
        _optional_int(getattr(usage, "completion_tokens", None)),
    )


def _optional_int(value: object) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return None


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


def yandex_failure_facts(
    exc: BaseException,
    *,
    elapsed_ms: int,
    model: str = "",
    sizes: dict[str, int] | None = None,
) -> dict[str, object]:
    """Safe provider facts. No key, folder id, URL, or prompt text."""
    body = getattr(exc, "body", None)
    error = body.get("error") if isinstance(body, dict) and isinstance(body.get("error"), dict) else {}
    message = _provider_message(exc, error)
    request_ids = _request_ids(exc, message)
    http_status = getattr(exc, "status_code", None)
    if not isinstance(http_status, int):
        http_status = error.get("httpCode") if isinstance(error.get("httpCode"), int) else None
    error_code = str(getattr(exc, "code", None) or error.get("code") or error.get("grpcCode") or "")
    facts: dict[str, object] = {
        "error_type": type(exc).__name__,
        "category": _failure_category(exc),
        "http_status": http_status,
        "error_code": _safe_message(error_code, limit=80),
        "elapsed_ms": elapsed_ms,
        "provider_message": _safe_message(message, limit=4000),
        "request_id": request_ids.get("request_id", ""),
        "internal_id": request_ids.get("internal_id", ""),
        "client_request_id": request_ids.get("client_request_id", ""),
        "temperature": TEMPERATURE,
        "max_tokens": MAX_OUTPUT_TOKENS,
        "model_label": public_model_label(model),
    }
    for key, value in (sizes or {}).items():
        if isinstance(value, int):
            facts[key] = value
    return facts


def format_yandex_diagnostic(exc: BaseException, elapsed_ms: int) -> list[str]:
    flags = yandex_config_flags()
    transport = getattr(exc, "diagnostic", None)
    if not isinstance(transport, dict):
        transport = {}
    facts = getattr(exc, "meeting_agent_facts", None)
    if not isinstance(facts, dict):
        facts = yandex_failure_facts(exc, elapsed_ms=elapsed_ms)
    category = str(facts.get("category") or _failure_category(exc))
    http_status = facts.get("http_status")
    message = str(facts.get("provider_message") or "")
    lines = [
        "Диагностика YandexGPT:",
        f"  настроено: {'да' if yandex_meeting_available() else 'нет'}",
    ]
    for name, present in flags.items():
        lines.append(f"  {name}: {'задан' if present else 'не задан'}")
    lines.extend(
        [
            f"  тип ошибки: {facts.get('error_type') or type(exc).__name__}",
            f"  категория: {category}",
            f"  http_status: {http_status if http_status is not None else 'нет'}",
            f"  код ошибки: {facts.get('error_code') or 'нет'}",
            f"  длительность_мс: {facts.get('elapsed_ms', elapsed_ms)}",
            f"  модель: {facts.get('model_label') or 'не задана'}",
            f"  temperature: {facts.get('temperature', TEMPERATURE)}",
            f"  max_tokens: {facts.get('max_tokens', MAX_OUTPUT_TOKENS)}",
            f"  request_id: {facts.get('request_id') or 'нет'}",
            f"  internal_id: {facts.get('internal_id') or 'нет'}",
            f"  client_request_id: {facts.get('client_request_id') or 'нет'}",
            f"  символов запроса: {facts.get('request_chars', 'нет')}",
            f"  символов расшифровки: {facts.get('transcript_chars', 'нет')}",
            f"  символов реестра: {facts.get('registry_chars', 'нет')}",
            f"  символов инструкции: {facts.get('system_chars', 'нет')}",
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


def _provider_message(exc: BaseException, error: dict[str, object]) -> str:
    for key in ("message", "error_message"):
        value = error.get(key)
        if isinstance(value, str) and value.strip():
            return value
    message = getattr(exc, "message", None)
    if isinstance(message, str) and message.strip():
        return message
    return _failure_message(exc)


def _request_ids(exc: BaseException, message: str) -> dict[str, str]:
    found = {
        "request_id": str(getattr(exc, "request_id", None) or "").strip(),
        "internal_id": "",
        "client_request_id": "",
    }
    for name in ("request_id", "internal_id", "client_request_id"):
        match = re.search(rf"{name}=([A-Za-z0-9_-]+)", message or "")
        if match and not found[name]:
            found[name] = match.group(1)
    header_id = ""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if headers is not None:
        header_id = str(headers.get("x-request-id") or "").strip()
    if header_id and not found["request_id"]:
        found["request_id"] = header_id
    return {key: _safe_message(value, limit=128) for key, value in found.items()}


def _safe_message(value: object, limit: int = 4000) -> str:
    text = _SECRET_TEXT.sub("[redacted]", str(value or ""))
    for secret in _configured_secret_values():
        if secret and len(secret) >= 6 and secret in text:
            text = text.replace(secret, "[redacted]")
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit] + "…"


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
