from __future__ import annotations

import json

from codex_fuckout_history.models import SessionTranscript


def render_json(transcript: SessionTranscript) -> str:
    payload = {
        "session_id": transcript.session_id,
        "updated_at": transcript.updated_at,
        "cwd": transcript.cwd,
        "messages": [
            {
                "role": message.role,
                "timestamp": message.timestamp,
                "phase": message.phase,
                "text": message.text,
            }
            for message in transcript.messages
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def render_markdown(transcript: SessionTranscript) -> str:
    lines = [
        f"# Session {transcript.session_id}",
        "",
        "## Metadata",
        f"- Updated At: {transcript.updated_at or '-'}",
        f"- Working Directory: {transcript.cwd or '-'}",
        f"- Message Count: {len(transcript.messages)}",
        "",
        "## Transcript",
        "",
    ]
    for message in transcript.messages:
        heading = f"### {message.role}"
        if message.phase:
            heading += f" ({message.phase})"
        lines.extend(
            [
                heading,
                f"- Timestamp: {message.timestamp or '-'}",
                "",
                message.text,
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"
