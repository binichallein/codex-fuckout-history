from pathlib import Path
import sys
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.session_store import SessionStore


class SessionStoreTests(TestCase):
    def test_list_sessions_merges_history_and_session_meta(self) -> None:
        fixtures = Path(__file__).parent / "fixtures"
        store = SessionStore(
            codex_home=fixtures,
            sessions_root=fixtures / "sessions",
            history_path=fixtures / "history.jsonl",
        )

        sessions = store.list_sessions()

        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].session_id, "session-123")
        self.assertIn("export local codex sessions", sessions[0].summary.lower())

    def test_filter_sessions_falls_back_to_transcript_search(self) -> None:
        fixtures = Path(__file__).parent / "fixtures"
        store = SessionStore(
            codex_home=fixtures,
            sessions_root=fixtures / "sessions",
            history_path=fixtures / "history.jsonl",
        )

        sessions = store.filter_sessions(query="goal decisions current state")

        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].session_id, "session-123")
