import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from codex_fuckout_history.exporters import render_json, render_markdown
from codex_fuckout_history.listing import format_session_row
from codex_fuckout_history.rehydrate import build_rehydrate_prompt, launch_codex
from codex_fuckout_history.session_store import SessionStore
from codex_fuckout_history.skill_installer import bundled_skill_source, install_skill
from codex_fuckout_history.transcript import load_transcript


def handle_list(args: argparse.Namespace) -> int:
    store = SessionStore(codex_home=args.codex_home)
    items = store.filter_sessions(
        session_id=args.session_id,
        query=args.query,
        since_days=args.since_days,
    )
    for item in items:
        print(format_session_row(item))
    return 0


def handle_export(args: argparse.Namespace) -> int:
    store = SessionStore(codex_home=args.codex_home)
    try:
        session = store.resolve_session(
            session_id=args.session_id,
            query=args.query,
            since_days=args.since_days,
        )
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    transcript = load_transcript(session.path)
    export_format = "md" if args.format == "markdown" else args.format
    rendered = (
        render_json(transcript)
        if export_format == "json"
        else render_markdown(transcript)
    )
    output_path = args.output or Path.cwd() / f"session-{session.session_id}.{export_format}"
    Path(output_path).write_text(rendered, encoding="utf-8")
    print(output_path)
    return 0


def handle_rehydrate(args: argparse.Namespace) -> int:
    store = SessionStore(codex_home=args.codex_home)
    try:
        session = store.resolve_session(
            session_id=args.session_id,
            query=args.query,
            since_days=args.since_days,
        )
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    transcript = load_transcript(session.path)
    prompt = build_rehydrate_prompt(transcript)
    if args.dry_run:
        print(prompt)
        return 0
    launch_codex(prompt, codex_cmd=args.codex_cmd)
    return 0


def handle_install_skill(args: argparse.Namespace) -> int:
    target_root = args.target_root or Path.home() / ".codex" / "skills" / "user"
    installed = install_skill(bundled_skill_source(), target_root)
    print(installed)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="codex-fuckout-history")
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path.home() / ".codex",
        help="Override the Codex home directory.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("--session-id")
    list_parser.add_argument("--query")
    list_parser.add_argument("--since-days", type=int)
    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--session-id")
    export_parser.add_argument("--query")
    export_parser.add_argument("--since-days", type=int)
    export_parser.add_argument(
        "--format",
        choices=["json", "md", "markdown"],
        default="md",
    )
    export_parser.add_argument("--output", type=Path)
    rehydrate_parser = subparsers.add_parser("rehydrate")
    rehydrate_parser.add_argument("--session-id")
    rehydrate_parser.add_argument("--query")
    rehydrate_parser.add_argument("--since-days", type=int)
    rehydrate_parser.add_argument("--codex-cmd", default="codex")
    rehydrate_parser.add_argument("--dry-run", action="store_true")
    install_parser = subparsers.add_parser("install-skill")
    install_parser.add_argument("--target-root", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "list":
        result = handle_list(args)
        return result if isinstance(result, int) else 0
    if args.command == "export":
        result = handle_export(args)
        return result if isinstance(result, int) else 0
    if args.command == "rehydrate":
        result = handle_rehydrate(args)
        return result if isinstance(result, int) else 0
    if args.command == "install-skill":
        result = handle_install_skill(args)
        return result if isinstance(result, int) else 0
    parser.error(f"unknown command: {args.command}")
    return 2


def run() -> None:
    raise SystemExit(main())
