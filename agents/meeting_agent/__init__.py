"""SINTARK Meeting Agent — Increment 01: Telemost transcript ingestion.

Isolated DYNAMIS module. Does not change PSAA, does not call LLM,
and does not write to Google Sheets.
"""

from agents.meeting_agent.contracts import (
    IngestReport,
    MailboxConfig,
    MeetingTranscriptArtifact,
)
from agents.meeting_agent.ingest import ingest_meeting_transcripts

AGENT_CODE = "SINTARK_MEETING_AGENT"
INCREMENT = "01_TRANSCRIPT_INGESTION"
AGENT_VERSION = "0.1"

__all__ = [
    "AGENT_CODE",
    "AGENT_VERSION",
    "INCREMENT",
    "IngestReport",
    "MailboxConfig",
    "MeetingTranscriptArtifact",
    "ingest_meeting_transcripts",
]
