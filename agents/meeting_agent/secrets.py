"""Secret handling for mailbox access. MODEL IS NEVER CREDENTIAL HOLDER."""

from __future__ import annotations


def redact_secret(text: str, secret: str | None) -> str:
    if not text:
        return text
    if secret and secret in text:
        return text.replace(secret, "[REDACTED]")
    return text


def public_error(exc: BaseException, secret: str | None = None) -> str:
    raw = f"{type(exc).__name__}: {exc}"
    return redact_secret(raw, secret)
