import argparse
import os
import sys
from dataclasses import replace
from datetime import date, datetime

from .database import (
    DatabaseError,
    create_session,
    delete_session,
    get_session,
    get_sessions,
    initialize_database,
    update_session,
)
from .demo import DEMO_DB_PATH, prepare_demo
from .domain import (
    MAX_BLOCK_MINUTES,
    MAX_EFFORT,
    MIN_EFFORT,
    Block,
    Mode,
    Session,
    Style,
    practice_day,
)

BLOCK_HELP = (
    "style:mode:minutes, e.g. waving:technique:30 (repeat for each part of the session). "
    f"Styles: {', '.join(Style)}. Modes: {', '.join(Mode)}."
)


def _parse_block(text: str) -> Block:
    parts = text.split(":")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(
            f"'{text}' should look like style:mode:minutes, e.g. waving:technique:30"
        )
    style, mode, minutes = (part.strip().title() for part in parts)

    if style not in list(Style):
        raise argparse.ArgumentTypeError(
            f"unknown style '{parts[0]}' (choose from {', '.join(Style)})"
        )
    if mode not in list(Mode):
        raise argparse.ArgumentTypeError(
            f"unknown mode '{parts[1]}' (choose from {', '.join(Mode)})"
        )
    try:
        count = int(minutes)
    except ValueError:
        count = 0
    if not 1 <= count <= MAX_BLOCK_MINUTES:
        raise argparse.ArgumentTypeError(
            f"minutes must be a whole number from 1 to {MAX_BLOCK_MINUTES}, not '{parts[2]}'"
        )
    return Block(Style(style), Mode(mode), count)


def _parse_day(text: str) -> date:
    try:
        day = date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' should look like YYYY-MM-DD")
    if day > practice_day(datetime.now()):
        raise argparse.ArgumentTypeError("the practice day can't be in the future")
    return day


def _add_session_arguments(parser: argparse.ArgumentParser, required: bool) -> None:
    parser.add_argument(
        "--block", "-b",
        dest="blocks",
        metavar="STYLE:MODE:MINUTES",
        help=BLOCK_HELP,
        type=_parse_block,
        action="append",
        required=required,
    )
    parser.add_argument(
        "--effort", "-e",
        help=f"how hard the whole session felt, {MIN_EFFORT} (easy) to {MAX_EFFORT} (all out)",
        type=int,
        choices=range(MIN_EFFORT, MAX_EFFORT + 1),
        metavar=f"{MIN_EFFORT}-{MAX_EFFORT}",
        required=required,
    )
    parser.add_argument("--note", "-n", help="anything worth remembering")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track your practice.")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="use a separate log filled with sample sessions, not your own",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    log_parser = subparsers.add_parser("log", help="log a new practice session")
    _add_session_arguments(log_parser, required=True)

    history_parser = subparsers.add_parser("history", help="list logged sessions")
    history_parser.add_argument(
        "--limit", "-l", type=int, default=10, help="sessions to show (default: 10)"
    )

    edit_parser = subparsers.add_parser("edit", help="correct a logged session")
    edit_parser.add_argument("id", type=int, help="session number, from 'history'")
    _add_session_arguments(edit_parser, required=False)
    edit_parser.add_argument(
        "--day", type=_parse_day, help="move the session to this day (YYYY-MM-DD)"
    )

    delete_parser = subparsers.add_parser("delete", help="delete a logged session")
    delete_parser.add_argument("id", type=int, help="session number, from 'history'")

    start_parser = subparsers.add_parser("start", help="open Neo's Lab in your browser")
    start_parser.add_argument("--port", type=int, default=8420, help="default: 8420")
    start_parser.add_argument(
        "--no-browser", action="store_true", help="don't open a browser window"
    )
    return parser


def _describe(session: Session) -> str:
    blocks = ", ".join(f"{b.style} {b.mode} {b.minutes}m" for b in session.blocks)
    note = f'  "{session.note}"' if session.note else ""
    return (
        f"#{session.id}  {session.day:%a %b %d, %Y}  {session.minutes} min  "
        f"effort {session.effort}/{MAX_EFFORT}  {blocks}{note}"
    )


def _find_session(session_id: int) -> Session:
    session = get_session(session_id)
    if session is None:
        sys.exit(f"There is no session #{session_id}. Run 'practice-tracker history'.")
    return session


def _edit(args: argparse.Namespace) -> None:
    session = _find_session(args.id)
    changes = {}
    if args.blocks is not None:
        changes["blocks"] = tuple(args.blocks)
    if args.effort is not None:
        changes["effort"] = args.effort
    if args.note is not None:
        changes["note"] = args.note or None
    if args.day is not None:
        # Shift whole days so the time of day is kept.
        changes["logged_at"] = session.logged_at + (args.day - session.day)
    if not changes:
        sys.exit("Nothing to change. Pass --block, --effort, --note or --day.")

    updated = replace(session, **changes)
    update_session(updated)
    print(f"Updated {_describe(updated)}")


def _delete(session_id: int) -> None:
    print(_describe(_find_session(session_id)))
    try:
        answer = input("Delete this session? [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() in ("y", "yes"):
        delete_session(session_id)
        print("Deleted.")
    else:
        print("Kept.")


def main() -> None:
    args = _build_parser().parse_args()
    if args.demo:
        os.environ["PRACTICE_TRACKER_DB"] = str(DEMO_DB_PATH)

    try:
        initialize_database()
        if args.demo:
            prepare_demo()
    except DatabaseError as error:
        sys.exit(str(error))

    if args.command == "log":
        print(f"Logged {_describe(create_session(args.blocks, args.effort, args.note))}")

    elif args.command == "history":
        sessions = get_sessions()
        if not sessions:
            print("No practice sessions have been logged yet.")
        for session in sessions[: max(args.limit, 0)]:
            print(_describe(session))

    elif args.command == "edit":
        _edit(args)

    elif args.command == "delete":
        _delete(args.id)

    elif args.command == "start":
        # Imported here so the other commands stay fast.
        from .server import ServerError, serve

        try:
            serve(args.port, open_browser=not args.no_browser)
        except ServerError as error:
            sys.exit(str(error))


if __name__ == "__main__":
    main()
