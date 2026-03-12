# codex-fuckout-history Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a pipx-installable Linux CLI that lists local Codex sessions, exports them as JSON or Markdown, rehydrates prior session context into a fresh Codex session, and installs a companion Codex skill.

**Architecture:** Use a small Python package with a console entry point, standard-library-first parsing, and clear separation between session discovery, transcript extraction, export rendering, rehydration prompt synthesis, subprocess launching, and skill installation. Keep the skill bundled in the repository and install it by copying files into the user's Codex skills directory.

**Tech Stack:** Python 3.11+, `argparse`, `json`, `pathlib`, `subprocess`, `shutil`, `textwrap`, `unittest`, `unittest.mock`

---

### Task 1: Scaffold the package and CLI entrypoint

**Files:**
- Create: `pyproject.toml`
- Create: `src/codex_fuckout_history/__init__.py`
- Create: `src/codex_fuckout_history/cli.py`
- Create: `README.md`
- Test: `tests/test_cli_smoke.py`

**Step 1: Write the failing test**

```python
from unittest import TestCase
from unittest.mock import patch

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
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_cli_smoke -v`
Expected: FAIL because the package and CLI module do not exist yet

**Step 3: Write minimal implementation**

```python
import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="codex-fuckout-history")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list")
    subparsers.add_parser("export")
    subparsers.add_parser("rehydrate")
    subparsers.add_parser("install-skill")
    return parser
```

Add a `main(argv=None)` function, stub handlers for the four commands, and a `project.scripts` entry in `pyproject.toml`:

```toml
[project.scripts]
codex-fuckout-history = "codex_fuckout_history.cli:run"
```

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_cli_smoke -v`
Expected: PASS

**Step 5: Commit**

```bash
git add pyproject.toml README.md src/codex_fuckout_history/__init__.py src/codex_fuckout_history/cli.py tests/test_cli_smoke.py
git commit -m "feat: scaffold codex-fuckout-history cli"
```

### Task 2: Add fixtures and session discovery/parser tests

**Files:**
- Create: `tests/fixtures/history.jsonl`
- Create: `tests/fixtures/sessions/2026/03/11/sample-session.jsonl`
- Create: `src/codex_fuckout_history/models.py`
- Create: `src/codex_fuckout_history/session_store.py`
- Test: `tests/test_session_store.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from unittest import TestCase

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
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_session_store -v`
Expected: FAIL because `SessionStore` does not exist

**Step 3: Write minimal implementation**

Create a small session model:

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class SessionSummary:
    session_id: str
    path: Path
    updated_at: str
    cwd: str
    summary: str
```

Create a store that:

- scans `sessions/**/*.jsonl`
- reads the first `session_meta` item it can find
- indexes `history.jsonl` by `session_id`
- returns merged `SessionSummary` objects

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_session_store -v`
Expected: PASS

**Step 5: Commit**

```bash
git add tests/fixtures/history.jsonl tests/fixtures/sessions/2026/03/11/sample-session.jsonl src/codex_fuckout_history/models.py src/codex_fuckout_history/session_store.py tests/test_session_store.py
git commit -m "feat: add codex session discovery"
```

### Task 3: Implement filtered `list` output

**Files:**
- Modify: `src/codex_fuckout_history/cli.py`
- Modify: `src/codex_fuckout_history/session_store.py`
- Create: `src/codex_fuckout_history/listing.py`
- Test: `tests/test_list_command.py`

**Step 1: Write the failing test**

```python
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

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
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_list_command -v`
Expected: FAIL because `list` does not yet honor fixtures or filters

**Step 3: Write minimal implementation**

Implement:

- optional `--codex-home` global argument for testing and power users
- `--session-id`
- `--query`
- `--since-days`

Use a tiny formatter in `listing.py`:

```python
def format_session_row(item) -> str:
    return f"{item.session_id}\t{item.updated_at}\t{item.cwd}\t{item.summary}"
```

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_list_command -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/codex_fuckout_history/cli.py src/codex_fuckout_history/session_store.py src/codex_fuckout_history/listing.py tests/test_list_command.py
git commit -m "feat: add filtered list command"
```

### Task 4: Add export tests and renderers

**Files:**
- Create: `src/codex_fuckout_history/transcript.py`
- Create: `src/codex_fuckout_history/exporters.py`
- Modify: `src/codex_fuckout_history/cli.py`
- Test: `tests/test_exporters.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from unittest import TestCase

from codex_fuckout_history.exporters import render_markdown, render_json
from codex_fuckout_history.transcript import load_transcript


class ExporterTests(TestCase):
    def test_markdown_export_contains_title_and_messages(self) -> None:
        session_path = Path(__file__).parent / "fixtures" / "sessions" / "2026" / "03" / "11" / "sample-session.jsonl"
        transcript = load_transcript(session_path)

        text = render_markdown(transcript)

        self.assertIn("# Session session-123", text)
        self.assertIn("## Transcript", text)
        self.assertIn("export local codex sessions", text)
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_exporters -v`
Expected: FAIL because transcript loading and renderers do not exist

**Step 3: Write minimal implementation**

Implement transcript extraction that keeps only meaningful text entries, for example:

```python
def should_keep_text(payload: dict) -> bool:
    return payload.get("type") in {"message", "agent_message"} or (
        payload.get("type") == "response_item"
        and payload.get("payload", {}).get("type") == "message"
    )
```

Implement:

- `render_json(transcript) -> str`
- `render_markdown(transcript) -> str`
- `export` CLI writing to deterministic default filenames when `--output` is omitted

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_exporters -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/codex_fuckout_history/transcript.py src/codex_fuckout_history/exporters.py src/codex_fuckout_history/cli.py tests/test_exporters.py
git commit -m "feat: add session export formats"
```

### Task 5: Add `rehydrate` prompt synthesis and launch behavior

**Files:**
- Create: `src/codex_fuckout_history/rehydrate.py`
- Modify: `src/codex_fuckout_history/cli.py`
- Test: `tests/test_rehydrate.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from codex_fuckout_history.rehydrate import build_rehydrate_prompt, launch_codex
from codex_fuckout_history.transcript import load_transcript


class RehydrateTests(TestCase):
    def test_prompt_contains_required_sections(self) -> None:
        session_path = Path(__file__).parent / "fixtures" / "sessions" / "2026" / "03" / "11" / "sample-session.jsonl"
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
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_rehydrate -v`
Expected: FAIL because rehydration logic does not exist

**Step 3: Write minimal implementation**

Build a deterministic prompt:

```python
def build_rehydrate_prompt(transcript) -> str:
    return "\n".join(
        [
            "Carry over the following context from an earlier local Codex session.",
            "",
            "Goal",
            "...",
            "",
            "Decisions",
            "...",
            "",
            "State",
            "...",
            "",
            "Open Items",
            "...",
        ]
    )
```

Launch Codex through stdin to avoid shell escaping issues:

```python
subprocess.run([codex_cmd], input=prompt, text=True, check=False)
```

Wire the `rehydrate` CLI command to:

- resolve the source session
- load transcript
- build the prompt
- optionally print it with `--dry-run`
- otherwise launch `codex`

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_rehydrate -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/codex_fuckout_history/rehydrate.py src/codex_fuckout_history/cli.py tests/test_rehydrate.py
git commit -m "feat: add codex session rehydration"
```

### Task 6: Bundle and install the companion skill

**Files:**
- Create: `skills/codex-fuckout-history/SKILL.md`
- Create: `skills/codex-fuckout-history/agents/openai.yaml`
- Create: `src/codex_fuckout_history/skill_installer.py`
- Modify: `src/codex_fuckout_history/cli.py`
- Test: `tests/test_install_skill.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from codex_fuckout_history.skill_installer import install_skill


class InstallSkillTests(TestCase):
    def test_install_skill_copies_skill_tree(self) -> None:
        source = Path(__file__).resolve().parents[1] / "skills" / "codex-fuckout-history"
        with TemporaryDirectory() as tmp:
            target_root = Path(tmp)
            installed = install_skill(source, target_root)
            self.assertTrue((installed / "SKILL.md").exists())
            self.assertTrue((installed / "agents" / "openai.yaml").exists())
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_install_skill -v`
Expected: FAIL because the skill tree and installer do not exist

**Step 3: Write minimal implementation**

Create a concise skill that tells Codex to:

- use `codex-fuckout-history list` when searching history
- use `codex-fuckout-history export` for Markdown or JSON archive output
- use `codex-fuckout-history rehydrate` when carrying old context into a new Codex session

Install by copying the skill directory into:

```python
Path.home() / ".codex" / "skills" / "user" / "codex-fuckout-history"
```

**Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_install_skill -v`
Expected: PASS

**Step 5: Commit**

```bash
git add skills/codex-fuckout-history/SKILL.md skills/codex-fuckout-history/agents/openai.yaml src/codex_fuckout_history/skill_installer.py src/codex_fuckout_history/cli.py tests/test_install_skill.py
git commit -m "feat: add bundled codex helper skill"
```

### Task 7: Verify end-to-end usage and document installation

**Files:**
- Modify: `README.md`
- Modify: `src/codex_fuckout_history/cli.py`
- Test: `tests/test_cli_end_to_end.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from codex_fuckout_history.cli import main


class CliEndToEndTests(TestCase):
    @patch("codex_fuckout_history.rehydrate.launch_codex")
    def test_rehydrate_dry_run_prints_prompt_without_launching(self, launch_codex) -> None:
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
```

**Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_cli_end_to_end -v`
Expected: FAIL until the complete command flow is wired up

**Step 3: Write minimal implementation**

Finalize:

- consistent exit codes
- helpful CLI errors for missing sessions
- README install and usage examples:

```bash
pipx install git+https://github.com/binichallein/codex-fuckout-history.git
codex-fuckout-history list
codex-fuckout-history export --session-id session-123 --format md
codex-fuckout-history rehydrate --session-id session-123
codex-fuckout-history install-skill
```

**Step 4: Run test to verify it passes**

Run: `python -m unittest discover -s tests -p 'test_*.py' -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md src/codex_fuckout_history/cli.py tests/test_cli_end_to_end.py
git commit -m "docs: finalize codex-fuckout-history usage"
```
