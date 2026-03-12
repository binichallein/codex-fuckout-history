from io import StringIO
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.cli import main


class ListCommandTests(TestCase):
    @patch("sys.stdout", new_callable=StringIO)
    def test_list_filters_by_query(self, stdout) -> None:
        fixtures = Path(__file__).parent / "fixtures"
        exit_code = main(
            [
                "--codex-home",
                str(fixtures),
                "list",
                "--query",
                "export local codex sessions",
            ]
        )
        self.assertEqual(exit_code, 0)
        self.assertIn("session-123", stdout.getvalue())
