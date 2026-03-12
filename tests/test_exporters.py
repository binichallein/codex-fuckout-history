from pathlib import Path
import sys
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.exporters import render_json, render_markdown
from codex_fuckout_history.transcript import load_transcript


class ExporterTests(TestCase):
    def test_markdown_export_contains_title_and_messages(self) -> None:
        session_path = (
            Path(__file__).parent
            / "fixtures"
            / "sessions"
            / "2026"
            / "03"
            / "11"
            / "sample-session.jsonl"
        )
        transcript = load_transcript(session_path)

        text = render_markdown(transcript)

        self.assertIn("# Session session-123", text)
        self.assertIn("## Transcript", text)
        self.assertIn("export local codex sessions", text)

    def test_json_export_contains_session_id_and_messages(self) -> None:
        session_path = (
            Path(__file__).parent
            / "fixtures"
            / "sessions"
            / "2026"
            / "03"
            / "11"
            / "sample-session.jsonl"
        )
        transcript = load_transcript(session_path)

        text = render_json(transcript)

        self.assertIn('"session_id": "session-123"', text)
        self.assertIn('"messages"', text)
