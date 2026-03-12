from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from codex_fuckout_history.models import SessionSummary
from codex_fuckout_history.transcript import load_transcript


@dataclass(slots=True)
class _HistoryEntry:
    timestamp: int
    text: str


class SessionStore:
    def __init__(
        self,
        codex_home: Path | None = None,
        sessions_root: Path | None = None,
        history_path: Path | None = None,
    ) -> None:
        self.codex_home = Path(codex_home or Path.home() / ".codex")
        self.sessions_root = Path(sessions_root or self.codex_home / "sessions")
        self.history_path = Path(history_path or self.codex_home / "history.jsonl")

    def list_sessions(self) -> list[SessionSummary]:
        history_index = self._load_history_index()
        sessions: list[SessionSummary] = []
        for path in sorted(self.sessions_root.rglob("*.jsonl")):
            meta = self._read_session_meta(path)
            if meta is None:
                continue
            entries = history_index.get(meta["session_id"], [])
            summary = entries[0].text if entries else self._fallback_summary(path)
            sessions.append(
                SessionSummary(
                    session_id=meta["session_id"],
                    path=path,
                    updated_at=meta["updated_at"],
                    cwd=meta["cwd"],
                    summary=summary,
                )
            )
        sessions.sort(key=lambda item: (item.updated_at, item.session_id), reverse=True)
        return sessions

    def filter_sessions(
        self,
        *,
        session_id: str | None = None,
        query: str | None = None,
        since_days: int | None = None,
    ) -> list[SessionSummary]:
        items = self.list_sessions()
        if session_id:
            lowered = session_id.lower()
            items = [item for item in items if item.session_id.lower() == lowered]
        if query:
            terms = [term for term in query.lower().split() if term]
            if terms:
                matched = [
                    item
                    for item in items
                    if all(term in self._search_blob(item) for term in terms)
                ]
                if matched:
                    items = matched
                else:
                    items = [
                        item
                        for item in items
                        if self._transcript_matches(item.path, terms)
                    ]
        if since_days is not None:
            cutoff = datetime.now(timezone.utc) - timedelta(days=since_days)
            items = [
                item
                for item in items
                if self._parse_timestamp(item.updated_at) >= cutoff
            ]
        return items

    def resolve_session(
        self,
        *,
        session_id: str | None = None,
        query: str | None = None,
        since_days: int | None = None,
    ) -> SessionSummary:
        items = self.filter_sessions(
            session_id=session_id,
            query=query,
            since_days=since_days,
        )
        if not items:
            raise LookupError("No matching session found.")
        if len(items) > 1:
            raise LookupError("Multiple matching sessions found. Narrow the filter.")
        return items[0]

    def _read_session_meta(self, path: Path) -> dict[str, str] | None:
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as handle:
                for line in handle:
                    raw = line.strip()
                    if not raw:
                        continue
                    try:
                        data = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    if data.get("type") != "session_meta":
                        continue
                    payload = data.get("payload") or {}
                    session_id = str(payload.get("id") or "").strip()
                    if not session_id:
                        return None
                    updated_at = str(payload.get("timestamp") or data.get("timestamp") or "")
                    cwd = str(payload.get("cwd") or "")
                    return {
                        "session_id": session_id,
                        "updated_at": updated_at,
                        "cwd": cwd,
                    }
        except FileNotFoundError:
            return None
        return None

    def _load_history_index(self) -> dict[str, list[_HistoryEntry]]:
        index: dict[str, list[_HistoryEntry]] = {}
        if not self.history_path.exists():
            return index
        with self.history_path.open("r", encoding="utf-8", errors="ignore") as handle:
            for line in handle:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                session_id = str(data.get("session_id") or "").strip()
                text = str(data.get("text") or "").strip()
                if not session_id or not text:
                    continue
                timestamp = data.get("ts")
                try:
                    ts_value = int(timestamp)
                except (TypeError, ValueError):
                    ts_value = 0
                index.setdefault(session_id, []).append(
                    _HistoryEntry(timestamp=ts_value, text=text)
                )
        for entries in index.values():
            entries.sort(key=lambda item: item.timestamp)
        return index

    @staticmethod
    def _parse_timestamp(value: str) -> datetime:
        if not value:
            return datetime.min.replace(tzinfo=timezone.utc)
        try:
            if value.endswith("Z"):
                return datetime.fromisoformat(value.replace("Z", "+00:00"))
            return datetime.fromisoformat(value)
        except ValueError:
            return datetime.min.replace(tzinfo=timezone.utc)

    @staticmethod
    def _search_blob(item: SessionSummary) -> str:
        return " ".join(
            [
                item.session_id.lower(),
                item.cwd.lower(),
                item.summary.lower(),
            ]
        )

    @staticmethod
    def _fallback_summary(path: Path) -> str:
        transcript = load_transcript(path)
        for message in transcript.messages:
            if message.role == "user" and message.text:
                return message.text
        return ""

    @staticmethod
    def _transcript_matches(path: Path, terms: list[str]) -> bool:
        transcript = load_transcript(path)
        blob = " ".join(message.text.lower() for message in transcript.messages)
        return all(term in blob for term in terms)
