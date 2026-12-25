"""Parse Telemost TXT transcripts into speaker turns. Transcript text is untrusted data."""

from __future__ import annotations

import re

from agents.meeting_agent.intelligence_contracts import TranscriptUtterance

_SPEAKER_RE = re.compile(r"^(.+):\s*$")
_UTTER_RE = re.compile(r"^\[(\d{2}:\d{2}:\d{2})\]\s*(.*)$")


def parse_transcript(text: str) -> list[TranscriptUtterance]:
    speaker = ""
    items: list[TranscriptUtterance] = []
    for raw_line in (text or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        speaker_match = _SPEAKER_RE.match(line)
        if speaker_match and not line.startswith("["):
            speaker = speaker_match.group(1).strip()
            continue
        utter_match = _UTTER_RE.match(line)
        if utter_match:
            items.append(
                TranscriptUtterance(
                    speaker=speaker,
                    timestamp=utter_match.group(1),
                    text=utter_match.group(2).strip(),
                )
            )
    return items


def transcript_plain_text(utterances: list[TranscriptUtterance]) -> str:
    return "\n".join(item.text for item in utterances)
