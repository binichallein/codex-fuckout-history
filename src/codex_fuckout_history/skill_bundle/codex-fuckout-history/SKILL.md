---
name: codex-fuckout-history
description: Use when inspecting local Codex CLI history, exporting sessions, or carrying previous Codex session context into a fresh chat
---

# codex-fuckout-history

Use the installed `codex-fuckout-history` CLI instead of scraping `~/.codex/sessions` by hand.

## When to Use

- The user wants to browse local Codex CLI session history
- The user wants a session exported as Markdown or JSON
- The user wants to carry old Codex context into a fresh session

## Commands

- Discover sessions: `codex-fuckout-history list`
- Filter sessions: `codex-fuckout-history list --query "keywords"`
- Export Markdown: `codex-fuckout-history export --session-id <id> --format md`
- Export JSON: `codex-fuckout-history export --session-id <id> --format json`
- Rehydrate a fresh Codex session: `codex-fuckout-history rehydrate --session-id <id>`

## Notes

- Prefer `list` before `export` or `rehydrate` if the session id is unknown.
- Use Markdown for human-readable archives.
- Use JSON for machine-readable post-processing.
- Use `rehydrate` when the user wants a new Codex session seeded with prior context.
