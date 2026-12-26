import sqlite3
from dataclasses import replace
from datetime import datetime

import pytest

from practice_tracker import database as db
from practice_tracker.domain import Block, Mode, Style

WAVE = Block(Style.WAVING, Mode.TECHNIQUE, 30)
FREE = Block(Style.MIXED, Mode.FREESTYLE, 20)


def count_blocks(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
    finally:
        con.close()


def test_multi_block_session_round_trips():
    logged_at = datetime(2026, 12, 21, 21, 15, 19)
    saved = db.create_session([WAVE, FREE], 7, "knee sore", logged_at)

    assert db.get_sessions() == [saved]
    assert saved.blocks == (WAVE, FREE)
    assert saved.minutes == 50
    assert (saved.effort, saved.note, saved.logged_at) == (7, "knee sore", logged_at)


@pytest.mark.parametrize(
    ("block", "effort"),
    [
        (Block(Style.WAVING, Mode.TECHNIQUE, 0), 5),
        (Block(Style.WAVING, Mode.TECHNIQUE, -10), 5),
        (Block("Ballet", Mode.TECHNIQUE, 10), 5),
        (Block(Style.WAVING, "Napping", 10), 5),
        (WAVE, 0),
        (WAVE, 11),
    ],
)
def test_invalid_values_are_rejected_and_nothing_is_saved(block, effort):
    with pytest.raises(sqlite3.IntegrityError):
        db.create_session([WAVE, block], effort)
    assert db.get_sessions() == []


def test_session_without_blocks_is_rejected():
    with pytest.raises(ValueError):
        db.create_session([], 5)
    assert db.get_sessions() == []


def test_update_replaces_blocks(database):
    saved = db.create_session([WAVE, FREE], 7)
    changed = replace(saved, blocks=(FREE,), effort=3)
    db.update_session(changed)

    assert db.get_session(saved.id) == changed
    assert count_blocks(database) == 1


def test_delete_removes_only_that_session_and_its_blocks(database):
    doomed = db.create_session([WAVE, FREE], 7)
    kept = db.create_session([WAVE], 4)
    db.delete_session(doomed.id)

    assert db.get_sessions() == [kept]
    assert count_blocks(database) == 1


def test_initializing_again_keeps_data():
    saved = db.create_session([WAVE], 5)
    db.initialize_database()
    assert db.get_sessions() == [saved]


def test_old_database_is_refused_untouched(tmp_path, monkeypatch):
    path = tmp_path / "old.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE sessions (id INTEGER PRIMARY KEY, focus TEXT)")
    con.commit()
    con.close()
    before = path.read_bytes()

    monkeypatch.setenv("PRACTICE_TRACKER_DB", str(path))
    with pytest.raises(db.DatabaseError):
        db.initialize_database()
    assert path.read_bytes() == before
