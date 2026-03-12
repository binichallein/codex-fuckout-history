from __future__ import annotations

from codex_fuckout_history.models import SessionSummary


def format_session_row(item: SessionSummary) -> str:
    return f"{item.session_id}\t{item.updated_at}\t{item.cwd}\t{item.summary}"
