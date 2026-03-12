from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.cli import main


class CliEndToEndTests(TestCase):
    @patch("codex_fuckout_history.cli.launch_codex")
    @patch("sys.stdout", new_callable=StringIO)
    def test_rehydrate_dry_run_prints_prompt_without_launching(
        self,
        stdout,
        launch_codex,
    ) -> None:
        fixtures = Path(__file__).parent / "fixtures"
        exit_code = main(
            [
                "--codex-home",
                str(fixtures),
                "rehydrate",
                "--session-id",
                "session-123",
                "--dry-run",
            ]
        )
        self.assertEqual(exit_code, 0)
        launch_codex.assert_not_called()
        self.assertIn("Goal", stdout.getvalue())

    @patch("sys.stdout", new_callable=StringIO)
    def test_export_uses_default_output_name(self, stdout) -> None:
        fixtures = Path(__file__).parent / "fixtures"
        with TemporaryDirectory() as tmp:
            with patch("pathlib.Path.cwd", return_value=Path(tmp)):
                exit_code = main(
                    [
                        "--codex-home",
                        str(fixtures),
                        "export",
                        "--session-id",
                        "session-123",
                        "--format",
                        "md",
                    ]
                )

            output_path = Path(tmp) / "session-session-123.md"
            self.assertEqual(exit_code, 0)
            self.assertTrue(output_path.exists())
            self.assertIn(str(output_path), stdout.getvalue())
