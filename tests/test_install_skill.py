from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from codex_fuckout_history.skill_installer import install_skill


class InstallSkillTests(TestCase):
    def test_install_skill_copies_skill_tree(self) -> None:
        source = (
            Path(__file__).resolve().parents[1]
            / "src"
            / "codex_fuckout_history"
            / "skill_bundle"
            / "codex-fuckout-history"
        )
        with TemporaryDirectory() as tmp:
            target_root = Path(tmp)
            installed = install_skill(source, target_root)
            self.assertTrue((installed / "SKILL.md").exists())
            self.assertTrue((installed / "agents" / "openai.yaml").exists())
