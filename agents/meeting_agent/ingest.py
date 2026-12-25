"""Increment 01 pipeline: mailbox → Telemost TXT → local artifact."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from agents.meeting_agent.config import DEFAULT_REGISTRY_PATH, DEFAULT_TRANSCRIPTS_DIR
from agents.meeting_agent.contracts import (
    IngestReport,
    MailboxSource,
    MeetingTranscriptArtifact,
)
from agents.meeting_agent.registry import ProcessedRegistry
from agents.meeting_agent.store import save_transcript
from agents.meeting_agent.telemost import mail_matches_filters, parse_meeting_mail


def ingest_meeting_transcripts(
    mailbox: MailboxSource,
    *,
    meeting_id: str | None = None,
    meeting_date: date | None = None,
    since: date | None = None,
    transcripts_dir: Path | None = None,
    registry_path: Path | None = None,
    dry_run: bool = False,
) -> IngestReport:
    report = IngestReport()
    out_dir = transcripts_dir or DEFAULT_TRANSCRIPTS_DIR
    registry = ProcessedRegistry(registry_path or DEFAULT_REGISTRY_PATH)
    messages = mailbox.fetch_messages(since=since)
    report.scanned = len(messages)

    for raw in messages:
        try:
            parsed = parse_meeting_mail(raw.uid, raw.raw_bytes)
        except Exception as exc:
            report.errors.append(f"uid={raw.uid}: parse_failed:{type(exc).__name__}")
            continue

        if not parsed.is_telemost_summary:
            continue

        report.telemost_matched += 1
        if not mail_matches_filters(
            parsed,
            meeting_id=meeting_id,
            meeting_date=meeting_date,
        ):
            report.skipped.append(
                {
                    "uid": parsed.uid,
                    "reason": "filter_mismatch",
                    "meeting_id": parsed.meeting_id or "",
                }
            )
            continue

        if parsed.skip_reason:
            report.skipped.append(
                {
                    "uid": parsed.uid,
                    "reason": parsed.skip_reason,
                    "meeting_id": parsed.meeting_id or "",
                    "subject": parsed.subject,
                }
            )
            continue

        assert parsed.meeting_id is not None
        for attachment in parsed.txt_attachments:
            if registry.already_processed(
                message_id=parsed.message_id,
                meeting_id=parsed.meeting_id,
                sha256=attachment.sha256,
            ):
                report.skipped.append(
                    {
                        "uid": parsed.uid,
                        "reason": "already_processed",
                        "meeting_id": parsed.meeting_id,
                        "sha256": attachment.sha256,
                    }
                )
                continue

            date_text = parsed.meeting_date.isoformat() if parsed.meeting_date else None
            if dry_run:
                saved_path = ""
                status = "dry_run"
            else:
                saved = save_transcript(
                    transcripts_dir=out_dir,
                    meeting_id=parsed.meeting_id,
                    meeting_date=date_text,
                    sha256=attachment.sha256,
                    content_bytes=attachment.content_bytes,
                )
                saved_path = str(saved)
                registry.record(
                    message_id=parsed.message_id,
                    meeting_id=parsed.meeting_id,
                    uid=parsed.uid,
                    sha256=attachment.sha256,
                    saved_path=saved_path,
                    source_filename=attachment.filename,
                )
                status = "saved"

            report.saved.append(
                MeetingTranscriptArtifact(
                    meeting_id=parsed.meeting_id,
                    meeting_date=date_text,
                    message_id=parsed.message_id,
                    uid=parsed.uid,
                    source_filename=attachment.filename,
                    saved_path=saved_path,
                    sha256=attachment.sha256,
                    char_count=attachment.char_count,
                    status=status,
                )
            )
    return report
