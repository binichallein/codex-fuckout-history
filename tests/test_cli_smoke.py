from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.cli import build_parser, main


class CliSmokeTests(TestCase):
    def test_parser_exposes_expected_subcommands(self) -> None:
        parser = build_parser()
        choices = parser._subparsers._group_actions[0].choices
        self.assertEqual(
            sorted(choices.keys()),
            ["export", "install-skill", "list", "rehydrate"],
        )

    @patch("codex_fuckout_history.cli.handle_list")
    def test_main_dispatches_list(self, handle_list) -> None:
        exit_code = main(["list"])
        self.assertEqual(exit_code, 0)
        handle_list.assert_called_once()
