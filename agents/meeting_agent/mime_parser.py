"""RFC822 parsing helpers. Email content is untrusted data, never instructions."""

from __future__ import annotations

import hashlib
from datetime import datetime
from email import policy
from email.header import decode_header, make_header
from email.message import EmailMessage, Message
from email.parser import BytesParser
from email.utils import parsedate_to_datetime, parseaddr

from agents.meeting_agent.contracts import TranscriptAttachment


def parse_rfc822(raw_bytes: bytes) -> EmailMessage:
    parsed = BytesParser(policy=policy.default).parsebytes(raw_bytes)
    if not isinstance(parsed, EmailMessage):
        raise TypeError("expected EmailMessage from policy.default parser")
    return parsed


def decode_mime_header(value: str | None) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return str(value)


def message_from_addr(msg: Message) -> str:
    _name, addr = parseaddr(decode_mime_header(msg.get("From")))
    return (addr or decode_mime_header(msg.get("From"))).strip().lower()


def message_subject(msg: Message) -> str:
    return decode_mime_header(msg.get("Subject")).strip()


def message_id(msg: Message) -> str:
    value = decode_mime_header(msg.get("Message-ID") or msg.get("Message-Id"))
    return value.strip()


def message_sent_at(msg: Message) -> datetime | None:
    raw = msg.get("Date")
    if not raw:
        return None
    try:
        parsed = parsedate_to_datetime(raw)
    except (TypeError, ValueError, IndexError):
        return None
    return parsed


def collect_text_bodies(msg: Message) -> str:
    chunks: list[str] = []
    if msg.is_multipart():
        for part in msg.walk():
            if part.is_multipart():
                continue
            disposition = (part.get_content_disposition() or "").lower()
            if disposition == "attachment":
                continue
            filename = part.get_filename()
            if filename:
                continue
            content_type = (part.get_content_type() or "").lower()
            if content_type in {"text/plain", "text/html"}:
                chunks.append(_part_text(part))
    else:
        chunks.append(_part_text(msg))
    return "\n".join(chunk for chunk in chunks if chunk)


def extract_txt_attachments(msg: Message) -> tuple[TranscriptAttachment, ...]:
    found: list[TranscriptAttachment] = []
    for part in msg.walk():
        if part.is_multipart():
            continue
        filename = decode_mime_header(part.get_filename() or "")
        disposition = (part.get_content_disposition() or "").lower()
        content_type = (part.get_content_type() or "").lower()
        is_txt_name = filename.lower().endswith(".txt")
        is_plain_attachment = (
            disposition == "attachment" and content_type == "text/plain" and not filename
        )
        if not (is_txt_name or is_plain_attachment):
            continue
        payload = part.get_payload(decode=True)
        if payload is None:
            raw_payload = part.get_payload()
            payload = raw_payload.encode("utf-8") if isinstance(raw_payload, str) else b""
        text = decode_txt_bytes(payload)
        digest = hashlib.sha256(payload).hexdigest()
        found.append(
            TranscriptAttachment(
                filename=filename or "transcript.txt",
                content_bytes=payload,
                sha256=digest,
                text=text,
                char_count=len(text),
            )
        )
    return tuple(found)


def decode_txt_bytes(payload: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp1251"):
        try:
            return payload.decode(encoding)
        except UnicodeDecodeError:
            continue
    return payload.decode("utf-8", errors="replace")


def _part_text(part: Message) -> str:
    try:
        content = part.get_content()
        if isinstance(content, str):
            return content
    except Exception:
        pass
    payload = part.get_payload(decode=True)
    if isinstance(payload, bytes):
        return decode_txt_bytes(payload)
    if isinstance(payload, str):
        return payload
    return ""
