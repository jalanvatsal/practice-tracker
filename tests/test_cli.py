import sys
from datetime import date, datetime

import pytest

from practice_tracker import cli
from practice_tracker.database import create_session, get_session, get_sessions
from practice_tracker.domain import Block, Mode, Style


@pytest.fixture
def run(monkeypatch):
    def _run(*args):
        monkeypatch.setattr(sys, "argv", ["practice-tracker", *args])
        cli.main()

    return _run


@pytest.fixture
def saved():
    blocks = [Block(Style.WAVING, Mode.TECHNIQUE, 30)]
    return create_session(blocks, 5, "first", datetime(2026, 1, 11, 0, 10))


def test_log_saves_every_block(run, capsys):
    run("log", "-b", "waving:technique:30", "-b", "MIXED:freestyle:20", "-e", "7")
    (session,) = get_sessions()
    assert session.blocks == (
        Block(Style.WAVING, Mode.TECHNIQUE, 30),
        Block(Style.MIXED, Mode.FREESTYLE, 20),
    )
    assert f"{session.day:%b %d, %Y}" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [
        ("-b", "waving:30", "-e", "5"),
        ("-b", "ballet:technique:30", "-e", "5"),
        ("-b", "waving:napping:30", "-e", "5"),
        ("-b", "waving:technique:-5", "-e", "5"),
        ("-b", "waving:technique:1.5", "-e", "5"),
        ("-b", "waving:technique:30", "-e", "11"),
        ("-b", "waving:technique:30"),
        ("-e", "5"),
    ],
)
def test_log_rejects_bad_input(run, args):
    with pytest.raises(SystemExit):
        run("log", *args)
    assert get_sessions() == []


def test_edit_changes_only_what_was_passed(run, saved):
    run("edit", str(saved.id), "--effort", "8")
    edited = get_session(saved.id)
    assert edited.effort == 8
    assert (edited.blocks, edited.note, edited.logged_at) == (
        saved.blocks, saved.note, saved.logged_at,
    )


def test_edit_day_moves_the_practice_day_and_keeps_the_time(run, saved):
    assert saved.day == date(2026, 1, 10)
    run("edit", str(saved.id), "--day", "2026-01-08")
    edited = get_session(saved.id)
    assert edited.day == date(2026, 1, 8)
    assert edited.logged_at == datetime(2026, 1, 9, 0, 10)


def test_edit_can_clear_a_note(run, saved):
    run("edit", str(saved.id), "--note", "")
    assert get_session(saved.id).note is None


@pytest.mark.parametrize("args", [("1",), ("99", "-e", "5"), ("1", "--day", "2999-01-01")])
def test_edit_rejects_bad_requests(run, saved, args):
    with pytest.raises(SystemExit):
        run("edit", *args)
    assert get_sessions() == [saved]


@pytest.mark.parametrize(("answer", "remaining"), [("y", 0), ("", 1), ("n", 1)])
def test_delete_asks_first(run, saved, monkeypatch, answer, remaining):
    monkeypatch.setattr("builtins.input", lambda _: answer)
    run("delete", str(saved.id))
    assert len(get_sessions()) == remaining


def test_start_explains_a_missing_build(run, monkeypatch, tmp_path):
    monkeypatch.setattr("practice_tracker.server.STATIC_DIR", tmp_path)
    with pytest.raises(SystemExit, match="npm run build"):
        run("start")
