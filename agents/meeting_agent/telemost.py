"""Detect Yandex Telemost summary emails and extract meeting identity."""

from __future__ import annotations

import re
from datetime import date, datetime
from email.message import Message

from agents.meeting_agent.contracts import ParsedMeetingMail
from agents.meeting_agent.mime_parser import (
    collect_text_bodies,
    extract_txt_attachments,
    message_from_addr,
    message_id,
    message_sent_at,
    message_subject,
    parse_rfc822,
)

TELEMOST_FROM_MARKERS = (
    "telemost.yandex.ru",
    "telemost.yandex.com",
    "telemost.360.yandex.ru",
)
SUBJECT_MARKERS = (
    "конспект встречи",
    "конспект звонка",
    "конспект совещания",
    "расшифровка встречи",
    "расшифровка звонка",
)

_TELEMOST_URL_RE = re.compile(
    r"telemost(?:\.360)?\.yandex\.ru/(?:j|live)/(\d{6,14})",
    re.IGNORECASE,
)
_NUMBERED_ID_RE = re.compile(
    r"(?:встреч[аиеуы]|meeting|звонк[аеу]|конспект)[^\d№#]{0,24}(?:№|#|no\.?|nо\.?)?\s*(\d{8,14})",
    re.IGNORECASE,
)
_HASH_ID_RE = re.compile(r"(?:№|#)\s*(\d{8,14})")
_EXPLICIT_ID_RE = re.compile(
    r"(?:id\s*встречи|номер\s*встречи|meeting[_\s-]?id)\s*[:=]?\s*(\d{8,14})",
    re.IGNORECASE,
)
_FILENAME_ID_RE = re.compile(r"(\d{8,14})")

_ISO_DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
_DOT_DATE_RE = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](\d{2,4})\b")
_RU_MONTHS = {
    "января": 1,
    "февраля": 2,
    "марта": 3,
    "апреля": 4,
    "мая": 5,
    "июня": 6,
    "июля": 7,
    "августа": 8,
    "сентября": 9,
    "октября": 10,
    "ноября": 11,
    "декабря": 12,
}
_RU_DATE_RE = re.compile(
    r"\b(\d{1,2})\s+(" + "|".join(_RU_MONTHS) + r")\s+(20\d{2})\b",
    re.IGNORECASE,
)


def parse_meeting_mail(uid: str, raw_bytes: bytes) -> ParsedMeetingMail:
    msg = parse_rfc822(raw_bytes)
    return parse_meeting_message(uid, msg)


def parse_meeting_message(uid: str, msg: Message) -> ParsedMeetingMail:
    from_addr = message_from_addr(msg)
    subject = message_subject(msg)
    body = collect_text_bodies(msg)
    attachments = extract_txt_attachments(msg)
    identity_text = "\n".join(
        [
            subject,
            body,
            " ".join(item.filename for item in attachments),
        ]
    )
    meeting_id = extract_meeting_id(identity_text, attachments_filenames=[a.filename for a in attachments])
    meeting_date = extract_meeting_date(subject) or extract_meeting_date(body)
    is_summary = is_telemost_summary(
        from_addr=from_addr,
        subject=subject,
        body=body,
        meeting_id=meeting_id,
    )
    skip_reason = None
    if not is_summary:
        skip_reason = "not_telemost_summary"
    elif not attachments:
        skip_reason = "no_txt_attachment"
    elif not meeting_id:
        skip_reason = "meeting_id_not_found"
    return ParsedMeetingMail(
        uid=uid,
        message_id=message_id(msg) or f"uid:{uid}",
        from_addr=from_addr,
        subject=subject,
        sent_at=message_sent_at(msg),
        meeting_id=meeting_id,
        meeting_date=meeting_date,
        is_telemost_summary=is_summary,
        txt_attachments=attachments,
        skip_reason=skip_reason,
    )


def is_telemost_summary(
    *,
    from_addr: str,
    subject: str,
    body: str,
    meeting_id: str | None,
) -> bool:
    sender = (from_addr or "").lower()
    if any(marker in sender for marker in TELEMOST_FROM_MARKERS):
        return True
    subject_l = (subject or "").lower()
    subject_hit = any(marker in subject_l for marker in SUBJECT_MARKERS)
    body_l = (body or "").lower()
    has_telemost_url = "telemost.yandex.ru" in body_l or "telemost.360.yandex.ru" in body_l
    return bool(subject_hit and (meeting_id or has_telemost_url))


def extract_meeting_id(
    text: str,
    *,
    attachments_filenames: list[str] | None = None,
) -> str | None:
    haystack = text or ""
    for pattern in (_TELEMOST_URL_RE, _EXPLICIT_ID_RE, _NUMBERED_ID_RE, _HASH_ID_RE):
        match = pattern.search(haystack)
        if match:
            return match.group(1)
    for filename in attachments_filenames or []:
        match = _FILENAME_ID_RE.search(filename)
        if match:
            return match.group(1)
    return None


def extract_meeting_date(text: str) -> date | None:
    haystack = text or ""
    iso = _ISO_DATE_RE.search(haystack)
    if iso:
        return _safe_date(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
    ru = _RU_DATE_RE.search(haystack)
    if ru:
        month = _RU_MONTHS[ru.group(2).lower()]
        return _safe_date(int(ru.group(3)), month, int(ru.group(1)))
    dotted = _DOT_DATE_RE.search(haystack)
    if dotted:
        year = int(dotted.group(3))
        if year < 100:
            year += 2000
        return _safe_date(year, int(dotted.group(2)), int(dotted.group(1)))
    return None


def mail_matches_filters(
    parsed: ParsedMeetingMail,
    *,
    meeting_id: str | None = None,
    meeting_date: date | None = None,
) -> bool:
    if meeting_id and parsed.meeting_id != meeting_id:
        return False
    if meeting_date is None:
        return True
    if parsed.meeting_date is not None:
        return parsed.meeting_date == meeting_date
    sent = parsed.sent_at
    if sent is None:
        return False
    sent_day = sent.date() if isinstance(sent, datetime) else sent
    # Transcript mail may arrive on the meeting day or the next day.
    delta = (sent_day - meeting_date).days
    return delta in {0, 1}


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None
