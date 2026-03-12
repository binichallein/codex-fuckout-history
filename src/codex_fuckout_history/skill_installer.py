from __future__ import annotations

import shutil
from pathlib import Path


def bundled_skill_source() -> Path:
    return Path(__file__).resolve().parent / "skill_bundle" / "codex-fuckout-history"


def install_skill(source: Path, target_root: Path) -> Path:
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(f"Skill source does not exist: {source}")
    installed = Path(target_root) / "codex-fuckout-history"
    if installed.exists():
        shutil.rmtree(installed)
    installed.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, installed)
    return installed
