from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient

from practice_tracker import api
from practice_tracker.database import create_session
from practice_tracker.domain import Block, Mode, Style


class FrozenDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 23, 20, 0)  # a Wednesday


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "datetime", FrozenDatetime)
    return TestClient(api.app, base_url="http://localhost")


def log(day, *blocks, effort=5):
    create_session(blocks, effort, logged_at=datetime(2026, 12, day, 19))


def test_today_with_no_sessions(client):
    body = client.get("/api/today").json()
    assert body["last_session"] is None
    assert body["week_minutes"] == body["streak"] == 0
    assert len(body["week"]) == 7
    assert {q["days_since"] for q in body["quiet"]} == {None}


def test_today_summarises_the_week(client):
    log(20, Block(Style.TUTTING, Mode.TECHNIQUE, 15))
    log(22, Block(Style.WAVING, Mode.TECHNIQUE, 30), Block(Style.MIXED, Mode.FREESTYLE, 20))
    body = client.get("/api/today").json()

    assert body["week_minutes"] == 50
    assert [d["minutes"] for d in body["week"]] == [0, 50, 0, 0, 0, 0, 0]
    assert body["last_session"]["load"] == 250
    assert body["lifetime"]["sessions"] == 2
    assert [q["days_since"] for q in body["quiet"]] == [None, None, None, 3, 1, 1]


def test_review_with_no_sessions(client):
    body = client.get("/api/review").json()
    assert body["recent_average_load"] is None
    assert body["sessions"] == []
    assert [s["style"] for s in body["styles"]] == list(Style)
    assert {week["total"] for week in body["load"]} == {0}


def test_review_ends_today_and_totals_agree(client):
    log(16, Block(Style.WAVING, Mode.TECHNIQUE, 30), effort=4)
    log(23, Block(Style.WAVING, Mode.MUSICALITY, 10), effort=9)
    body = client.get("/api/review").json()

    assert body["days"][-1]["day"] == "2026-12-23"
    assert date.fromisoformat(body["days"][0]["day"]).weekday() == 0
    assert body["days"][-1]["by_style"]["Waving"] == 10
    assert [week["total"] for week in body["load"][-2:]] == [120, 90]
    assert body["recent_average_load"] == 120
    assert body["styles"][0] == {
        "style": "Waving",
        "minutes": 40,
        "by_mode": {"Technique": 30, "Musicality": 10, "Freestyle": 0},
    }


def test_other_hostnames_are_refused(client):
    assert client.get("/api/today", headers={"host": "evil.example"}).status_code == 400
