"""Read-only IMAP mailbox adapter.

Uses EXAMINE/readonly SELECT and BODY.PEEK so messages are not marked read.
Never issues STORE, COPY, DELETE, EXPUNGE, or APPEND.
"""

from __future__ import annotations

import imaplib
import ssl
from datetime import date
from typing import Callable

from agents.meeting_agent.contracts import MailboxConfig, RawMailboxMessage
from agents.meeting_agent.secrets import public_error

ImapFactory = Callable[[str, int], imaplib.IMAP4]
_IMAP_MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)


class ReadOnlyImapMailbox:
    def __init__(
        self,
        config: MailboxConfig,
        password: str,
        *,
        imap_factory: ImapFactory | None = None,
    ) -> None:
        self._config = config
        self._password = password
        self._imap_factory = imap_factory or _default_imap_factory

    def fetch_messages(self, *, since: date | None = None) -> list[RawMailboxMessage]:
        conn: imaplib.IMAP4 | None = None
        try:
            conn = self._imap_factory(self._config.host, self._config.port)
            conn.login(self._config.username, self._password)
            typ, _ = conn.select(self._config.folder, readonly=True)
            if typ != "OK":
                raise RuntimeError("imap_select_readonly_failed")
            criterion = "ALL"
            if since is not None:
                criterion = f"(SINCE {format_imap_date(since)})"
            typ, data = conn.uid("SEARCH", None, criterion)
            if typ != "OK":
                raise RuntimeError("imap_uid_search_failed")
            uids = _parse_uids(data)
            messages: list[RawMailboxMessage] = []
            for uid in uids:
                typ, fetched = conn.uid("FETCH", uid, "(UID BODY.PEEK[])")
                if typ != "OK":
                    raise RuntimeError(f"imap_uid_fetch_failed:{uid}")
                raw = _extract_rfc822(fetched)
                messages.append(RawMailboxMessage(uid=str(uid), raw_bytes=raw))
            return messages
        except Exception as exc:
            raise RuntimeError(public_error(exc, self._password)) from None
        finally:
            self._password = ""
            if conn is not None:
                try:
                    conn.logout()
                except Exception:
                    pass


class InMemoryMailbox:
    """Test double. Never talks to a real mail server."""

    def __init__(self, messages: list[RawMailboxMessage]) -> None:
        self._messages = list(messages)

    def fetch_messages(self, *, since: date | None = None) -> list[RawMailboxMessage]:
        del since
        return list(self._messages)


def format_imap_date(value: date) -> str:
    """IMAP dates must use English month abbreviations regardless of OS locale."""
    return f"{value.day:02d}-{_IMAP_MONTHS[value.month - 1]}-{value.year}"


def create_imap_ssl_context() -> ssl.SSLContext:
    """Match the successful direct probe: verified TLS via create_default_context()."""
    return ssl.create_default_context()


def _default_imap_factory(host: str, port: int) -> imaplib.IMAP4:
    """Open IMAP SSL the same way as the successful manual Yandex probe."""
    context = create_imap_ssl_context()
    last_error: Exception | None = None
    for _attempt in range(2):
        try:
            return imaplib.IMAP4_SSL(host, port, ssl_context=context)
        except (imaplib.IMAP4.abort, OSError, ssl.SSLError) as exc:
            last_error = exc
    assert last_error is not None
    raise last_error


def _parse_uids(data: list[object] | tuple[object, ...] | None) -> list[str]:
    if not data or data[0] is None:
        return []
    raw = data[0]
    if isinstance(raw, bytes):
        text = raw.decode("ascii", errors="ignore")
    else:
        text = str(raw)
    return [part for part in text.split() if part]


def _extract_rfc822(fetched: list[object] | tuple[object, ...] | None) -> bytes:
    if not fetched:
        raise RuntimeError("imap_empty_fetch")
    for item in fetched:
        if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[1], (bytes, bytearray)):
            return bytes(item[1])
    raise RuntimeError("imap_rfc822_payload_missing")
