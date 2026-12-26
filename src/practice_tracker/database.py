import os
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .domain import (
    MAX_BLOCK_MINUTES,
    MAX_EFFORT,
    MIN_EFFORT,
    Block,
    Mode,
    Session,
    Style,
)

SCHEMA_VERSION = 1
DEFAULT_DB_PATH = Path.home() / ".practice-tracker" / "practice.db"


def _sql_list(values: type[Style] | type[Mode]) -> str:
    return ", ".join(f"'{value}'" for value in values)


SCHEMA = f"""
BEGIN;
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    logged_at TEXT NOT NULL,
    effort INTEGER NOT NULL CHECK (effort BETWEEN {MIN_EFFORT} AND {MAX_EFFORT}),
    note TEXT
) STRICT;
CREATE TABLE blocks (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    style TEXT NOT NULL CHECK (style IN ({_sql_list(Style)})),
    mode TEXT NOT NULL CHECK (mode IN ({_sql_list(Mode)})),
    minutes INTEGER NOT NULL CHECK (minutes BETWEEN 1 AND {MAX_BLOCK_MINUTES})
) STRICT;
CREATE INDEX blocks_by_session ON blocks(session_id);
PRAGMA user_version = {SCHEMA_VERSION};
COMMIT;
"""


class DatabaseError(Exception):
    """The database file can't be used by this version of the app."""


def get_db_path() -> Path:
    override = os.environ.get("PRACTICE_TRACKER_DB")
    return Path(override).expanduser() if override else DEFAULT_DB_PATH


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    """Open a connection that commits on success and rolls back on error."""
    con = sqlite3.connect(get_db_path())
    try:
        con.execute("PRAGMA foreign_keys = ON")
        with con:
            yield con
    finally:
        con.close()


def initialize_database() -> None:
    """Create the database if needed, and check that its schema is supported."""
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    with _connect() as con:
        version = con.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            return
        has_tables = con.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
        if version != 0 or has_tables:
            raise DatabaseError(
                f"{path} was not created by this version of practice-tracker."
            )
        con.executescript(SCHEMA)


def _insert_blocks(
    con: sqlite3.Connection, session_id: int, blocks: Sequence[Block]
) -> None:
    if not blocks:
        raise ValueError("A session needs at least one block.")
    con.executemany(
        "INSERT INTO blocks(session_id, style, mode, minutes) VALUES (?, ?, ?, ?)",
        [(session_id, str(b.style), str(b.mode), b.minutes) for b in blocks],
    )


def _format_time(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S")


def create_session(
    blocks: Sequence[Block],
    effort: int,
    note: str | None = None,
    logged_at: datetime | None = None,
) -> Session:
    """Save a practice session, timestamped now unless told otherwise."""
    with _connect() as con:
        session_id = con.execute(
            "INSERT INTO sessions(logged_at, effort, note) VALUES (?, ?, ?)",
            (_format_time(logged_at or datetime.now()), effort, note or None),
        ).lastrowid
        _insert_blocks(con, session_id, blocks)
    return get_session(session_id)


def update_session(session: Session) -> None:
    """Overwrite a stored session, including its blocks."""
    with _connect() as con:
        con.execute(
            "UPDATE sessions SET logged_at = ?, effort = ?, note = ? WHERE id = ?",
            (
                _format_time(session.logged_at),
                session.effort,
                session.note or None,
                session.id,
            ),
        )
        con.execute("DELETE FROM blocks WHERE session_id = ?", (session.id,))
        _insert_blocks(con, session.id, session.blocks)


def delete_session(session_id: int) -> None:
    """Delete a session; its blocks go with it."""
    with _connect() as con:
        con.execute("DELETE FROM sessions WHERE id = ?", (session_id,))


def get_sessions() -> list[Session]:
    """Return every session, newest first."""
    with _connect() as con:
        blocks: dict[int, list[Block]] = {}
        for session_id, style, mode, minutes in con.execute(
            "SELECT session_id, style, mode, minutes FROM blocks ORDER BY id"
        ):
            blocks.setdefault(session_id, []).append(
                Block(Style(style), Mode(mode), minutes)
            )
        rows = con.execute(
            "SELECT id, logged_at, effort, note FROM sessions"
            " ORDER BY logged_at DESC, id DESC"
        ).fetchall()

    return [
        Session(id_, datetime.fromisoformat(logged_at), effort, note, tuple(blocks[id_]))
        for id_, logged_at, effort, note in rows
    ]


def get_session(session_id: int) -> Session | None:
    """Return one session, or None if it doesn't exist."""
    return next((s for s in get_sessions() if s.id == session_id), None)
