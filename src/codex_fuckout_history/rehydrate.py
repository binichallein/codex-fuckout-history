from __future__ import annotations

import subprocess

from codex_fuckout_history.models import SessionTranscript


def build_rehydrate_prompt(transcript: SessionTranscript) -> str:
    user_messages = [message.text for message in transcript.messages if message.role == "user"]
    assistant_messages = [
        message.text for message in transcript.messages if message.role == "assistant"
    ]

    goal = user_messages[0] if user_messages else "Resume the prior Codex work."
    open_items = (
        user_messages[-1]
        if user_messages and user_messages[-1] != goal
        else "Continue from the prior session and verify the next useful step."
    )
    decisions = _to_bullets(assistant_messages[:3]) or ["Reuse the prior session context conservatively."]
    state = _to_bullets(assistant_messages[-2:]) or ["The previous session already explored the local Codex state."]

    sections = [
        "Carry over the following context from an earlier local Codex session.",
        "Treat this as reusable prior context for a fresh session, not as a verbatim transcript to repeat.",
        "",
        "Goal",
        f"- {goal}",
        "",
        "Decisions",
        *[f"- {item}" for item in decisions],
        "",
        "State",
        *[f"- {item}" for item in state],
        "",
        "Open Items",
        f"- {open_items}",
    ]
    return "\n".join(sections)


def launch_codex(prompt: str, *, codex_cmd: str = "codex") -> subprocess.CompletedProcess:
    return subprocess.run(
        [codex_cmd],
        input=prompt,
        text=True,
        check=False,
    )


def _to_bullets(items: list[str]) -> list[str]:
    bullets: list[str] = []
    for item in items:
        for line in item.splitlines():
            cleaned = line.strip().lstrip("-").strip()
            if cleaned and cleaned not in bullets:
                bullets.append(cleaned)
    return bullets
