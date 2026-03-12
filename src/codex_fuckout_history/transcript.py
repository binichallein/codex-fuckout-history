from __future__ import annotations

import json
from pathlib import Path

from codex_fuckout_history.models import SessionTranscript, TranscriptMessage


def load_transcript(path: Path) -> SessionTranscript:
    session_id = ""
    updated_at = ""
    cwd = ""
    messages: list[TranscriptMessage] = []
    with path.open("r", encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue
            entry_type = data.get("type")
            payload = data.get("payload") or {}
            if entry_type == "session_meta":
                session_id = str(payload.get("id") or session_id)
                updated_at = str(payload.get("timestamp") or data.get("timestamp") or updated_at)
                cwd = str(payload.get("cwd") or cwd)
                continue
            maybe_message = _extract_message(data)
            if maybe_message is not None:
                if not messages or not _is_duplicate(messages[-1], maybe_message):
                    messages.append(maybe_message)
    return SessionTranscript(
        session_id=session_id,
        path=path,
        updated_at=updated_at,
        cwd=cwd,
        messages=messages,
    )


def _extract_message(data: dict) -> TranscriptMessage | None:
    entry_type = data.get("type")
    payload = data.get("payload") or {}
    timestamp = str(data.get("timestamp") or "")
    if entry_type == "response_item" and payload.get("type") == "message":
        role = str(payload.get("role") or "")
        if role not in {"user", "assistant"}:
            return None
        text = _collect_content_text(payload.get("content") or [])
        if not text:
            return None
        return TranscriptMessage(
            role=role,
            text=text,
            timestamp=timestamp,
            phase=str(payload.get("phase") or ""),
        )
    if entry_type == "event_msg" and payload.get("type") == "agent_message":
        text = str(payload.get("message") or "").strip()
        if not text:
            return None
        return TranscriptMessage(
            role="assistant",
            text=text,
            timestamp=timestamp,
            phase=str(payload.get("phase") or ""),
        )
    return None


def _collect_content_text(items: list[dict]) -> str:
    parts: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        if item.get("type") in {"input_text", "output_text", "text"}:
            text = str(item.get("text") or "").strip()
            if text:
                parts.append(text)
    return "\n\n".join(parts)


def _is_duplicate(previous: TranscriptMessage, current: TranscriptMessage) -> bool:
    return previous.role == current.role and previous.text == current.text
