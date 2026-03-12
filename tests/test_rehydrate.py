from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.rehydrate import build_rehydrate_prompt, launch_codex
from codex_fuckout_history.transcript import load_transcript


class RehydrateTests(TestCase):
    def test_prompt_contains_required_sections(self) -> None:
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

        prompt = build_rehydrate_prompt(transcript)

        self.assertIn("Goal", prompt)
        self.assertIn("Decisions", prompt)
        self.assertIn("State", prompt)
        self.assertIn("Open Items", prompt)

    @patch("subprocess.run")
    def test_launch_codex_uses_stdin_for_prompt(self, run_mock) -> None:
        launch_codex("memory prompt", codex_cmd="codex")
        run_mock.assert_called_once()
        kwargs = run_mock.call_args.kwargs
        self.assertEqual(kwargs["input"], "memory prompt")
