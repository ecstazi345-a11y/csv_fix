"""Contracts for Meeting Agent Increment 01 — transcript ingestion."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Protocol


@dataclass(frozen=True)
class MailboxConfig:
    host: str = "imap.yandex.ru"
    port: int = 993
    username: str = "oleynik.sintark@sintark.360org.ru"
    use_ssl: bool = True
    folder: str = "INBOX"


@dataclass(frozen=True)
class RawMailboxMessage:
    uid: str
    raw_bytes: bytes


@dataclass(frozen=True)
class TranscriptAttachment:
    filename: str
    content_bytes: bytes
    sha256: str
    text: str
    char_count: int


@dataclass(frozen=True)
class ParsedMeetingMail:
    uid: str
    message_id: str
    from_addr: str
    subject: str
    sent_at: datetime | None
    meeting_id: str | None
    meeting_date: date | None
    is_telemost_summary: bool
    txt_attachments: tuple[TranscriptAttachment, ...]
    skip_reason: str | None = None


@dataclass(frozen=True)
class MeetingTranscriptArtifact:
    meeting_id: str
    meeting_date: str | None
    message_id: str
    uid: str
    source_filename: str
    saved_path: str
    sha256: str
    char_count: int
    status: str


@dataclass
class IngestReport:
    scanned: int = 0
    telemost_matched: int = 0
    saved: list[MeetingTranscriptArtifact] = field(default_factory=list)
    skipped: list[dict[str, str]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_public_dict(self) -> dict[str, object]:
        return {
            "scanned": self.scanned,
            "telemost_matched": self.telemost_matched,
            "saved": [
                {
                    "meeting_id": item.meeting_id,
                    "meeting_date": item.meeting_date,
                    "message_id": item.message_id,
                    "uid": item.uid,
                    "source_filename": item.source_filename,
                    "saved_path": item.saved_path,
                    "sha256": item.sha256,
                    "char_count": item.char_count,
                    "status": item.status,
                }
                for item in self.saved
            ],
            "skipped": list(self.skipped),
            "errors": list(self.errors),
        }


class MailboxSource(Protocol):
    def fetch_messages(self, *, since: date | None = None) -> list[RawMailboxMessage]:
        """Return raw RFC822 messages. Must not mutate the mailbox."""
