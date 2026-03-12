from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class SessionSummary:
    session_id: str
    path: Path
    updated_at: str
    cwd: str
    summary: str


@dataclass(slots=True)
class TranscriptMessage:
    role: str
    text: str
    timestamp: str
    phase: str = ""


@dataclass(slots=True)
class SessionTranscript:
    session_id: str
    path: Path
    updated_at: str
    cwd: str
    messages: list[TranscriptMessage]
