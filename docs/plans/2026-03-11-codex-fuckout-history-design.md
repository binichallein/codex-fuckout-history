# codex-fuckout-history Design

## Goal

Build a Linux-friendly command-line tool that reuses the CodexSwitcher session-export idea without any GUI. The tool focuses on three jobs:

- inspect local Codex CLI session history
- export sessions for archival in JSON or Markdown
- rehydrate a previous session into a brand-new Codex CLI session by generating a structured memory prompt and launching `codex`

The repository also ships with a companion Codex skill so an AI agent can discover and use the tool reliably.

## Scope

### In scope

- Python package installable with `pipx install git+https://github.com/binichallein/codex-fuckout-history.git`
- command-line interface named with the existing project naming style
- reading `~/.codex/history.jsonl`
- reading `~/.codex/sessions/**/*.jsonl`
- listing sessions
- exporting a selected session as JSON
- exporting a selected session as Markdown
- generating a structured "rehydration" prompt from a selected session
- starting a fresh `codex` process with the generated prompt injected
- shipping and installing a companion Codex skill from the repository
- automated tests for parsing, export formatting, prompt generation, and subprocess launching

### Out of scope

- GUI or TUI
- deleting or cleaning session files
- continuing existing Codex sessions
- editing Codex session internals on disk
- syncing to remote services
- modifying `history.jsonl`

## Packaging

The project is a small Python package with minimal dependencies and a console entry point suitable for `pipx`. The implementation should prefer the standard library so install friction stays low.

The repository should include:

- package source
- tests
- sample fixtures for Codex session files
- companion skill files
- basic user documentation for install and usage

## CLI surface

The tool exposes four subcommands:

- `list`
- `export`
- `rehydrate`
- `install-skill`

### `list`

Lists local Codex sessions using `history.jsonl` plus session metadata from session jsonl files. Default output should include:

- session id
- latest timestamp
- working directory if available
- short history summary or first known user text

It should support lightweight filtering such as exact session id, free-text query, and recent day limits.

### `export`

Exports one session selected by session id or query.

Supported formats:

- `json` for machine-readable archival
- `markdown` for human-readable review and storage

Default output filenames should be deterministic and derived from the session id.

### `rehydrate`

Builds a structured memory prompt from a selected old session, then launches a new `codex` process and injects the generated prompt as the first user input.

The command should:

1. resolve the source session
2. derive a compact reusable summary
3. prefer passing the prompt through stdin when safer than shell arguments
4. spawn a fresh `codex` process without attempting to mutate any internal Codex state

This is intentionally a new conversation seeded with prior context, not a hidden resume mechanism.

### `install-skill`

Copies the companion skill from the package repository into the user's Codex skills directory, creating the destination path if needed.

## Session parsing strategy

The parser should read Codex session files conservatively.

- prefer `session_meta` for stable metadata
- consume textual message-like items needed for export
- ignore noisy internal events unless they add direct archival value
- tolerate malformed lines and partial session files

The implementation should separate:

- file discovery
- session metadata extraction
- transcript extraction
- export rendering
- rehydration prompt synthesis

## Markdown export shape

Markdown output should optimize for readability instead of dumping raw jsonl.

Suggested structure:

1. title with session id
2. metadata block with timestamp and workdir
3. short archival stats
4. ordered conversation transcript

Only high-value textual content should be rendered. Low-signal transport and bookkeeping events should be skipped.

## Rehydration prompt shape

The generated prompt should be stable and explicit, using four sections:

- `Goal`
- `Decisions`
- `State`
- `Open Items`

The prompt should tell Codex that the content is a carried-over memory summary from an earlier local session and should be treated as prior project context, not as a verbatim transcript to repeat.

## Companion skill

The skill should remain short and procedural.

Its purpose is to teach the AI agent to use the installed CLI instead of manually scraping Codex session files.

The skill should trigger when the user asks to:

- inspect Codex CLI history
- export a session
- archive or summarize a session
- carry old Codex context into a new session

The skill should instruct the agent to prefer:

- `list` for discovery
- `export` for archive output
- `rehydrate` for memory carry-over

## Testing strategy

Tests should cover:

- parsing sample `history.jsonl`
- parsing sample session jsonl files
- `list` filtering behavior
- stable JSON export
- stable Markdown export
- structured rehydration prompt generation
- subprocess launch behavior for `rehydrate`
- skill installation path handling

Tests should not depend on real Codex network calls or a live interactive Codex session.

## Project structure

Suggested layout:

```text
src/codex_fuckout_history/
tests/
fixtures/
skills/
docs/plans/
```

The exact module split can evolve during implementation, but the code should keep parsing, rendering, CLI orchestration, and skill installation separate.
