# codex-fuckout-history

`codex-fuckout-history` is a Linux-friendly command-line tool for local Codex CLI session history.

It focuses on four jobs:

- list local Codex sessions
- export a session as JSON or Markdown
- rehydrate an old session into a fresh Codex chat
- install a companion Codex skill that teaches the agent to use this CLI

The tool only reads your local Codex files. It does not edit session internals or try to fake a resume state.

## Install

```bash
pipx install git+https://github.com/binichallein/codex-fuckout-history.git
```

## Commands

### List sessions

```bash
codex-fuckout-history list
codex-fuckout-history list --query "export local codex sessions"
codex-fuckout-history list --since-days 7
```

### Export a session

```bash
codex-fuckout-history export --session-id session-123 --format md
codex-fuckout-history export --session-id session-123 --format json
codex-fuckout-history export --query "fresh codex chat" --format md
```

If `--output` is omitted, the tool writes a deterministic filename into the current directory.

### Rehydrate a fresh Codex session

```bash
codex-fuckout-history rehydrate --session-id session-123
```

This generates a structured carry-over prompt and starts a fresh `codex` process using stdin injection.

To inspect the generated prompt without launching Codex:

```bash
codex-fuckout-history rehydrate --session-id session-123 --dry-run
```

### Install the companion skill

```bash
codex-fuckout-history install-skill
```

By default the skill is copied to:

```text
~/.codex/skills/user/codex-fuckout-history
```

## Data sources

By default the CLI reads:

- `~/.codex/history.jsonl`
- `~/.codex/sessions/**/*.jsonl`

You can point it at another Codex home directory for testing or offline inspection:

```bash
codex-fuckout-history --codex-home /path/to/custom/.codex list
```

## Development

Run the test suite:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```
