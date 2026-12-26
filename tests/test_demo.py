import sys
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from practice_tracker import analytics, api, cli, demo
from practice_tracker.database import get_sessions
from practice_tracker.domain import Style, practice_day


@pytest.mark.parametrize("day", range(21, 28))  # every weekday
@pytest.mark.parametrize("hour", [1, 9, 23])
def test_sample_data_shows_every_feature(day, hour):
    now = datetime(2026, 12, day, hour)
    demo.add_sample_sessions(now)
    sessions = get_sessions()
    today = practice_day(now)

    assert max(s.logged_at for s in sessions) <= now
    assert analytics.get_current_streak(sessions, today) == demo.RECENT_STREAK
    assert analytics.get_recent_average_load(sessions, today) > 0
    since = analytics.get_days_since_style(sessions, today)
    assert None not in since.values()
    assert since[Style.TUTTING] > 14


def test_demo_flag_uses_its_own_log(database, tmp_path, monkeypatch, capsys):
    path = tmp_path / "demo.db"
    monkeypatch.setattr(cli, "DEMO_DB_PATH", path)
    monkeypatch.setattr(api, "DEMO_DB_PATH", path)
    client = TestClient(api.app, base_url="http://localhost")
    assert client.get("/api/info").json() == {"demo": False}

    monkeypatch.setattr(sys, "argv", ["practice-tracker", "--demo", "history"])
    cli.main()
    count = len(get_sessions())
    assert count > 40
    assert client.get("/api/info").json() == {"demo": True}

    cli.main()  # running again doesn't add more
    assert len(get_sessions()) == count

    monkeypatch.setenv("PRACTICE_TRACKER_DB", str(database))
    assert get_sessions() == []
