"""HTTP API for the Neo's Lab interface, plus the built interface itself."""

from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import analytics
from .database import get_db_path, get_sessions
from .demo import DEMO_DB_PATH
from .domain import WEEKLY_GOAL_MINUTES, Mode, Session, Style, practice_day

STATIC_DIR = Path(__file__).with_name("static")
HEATMAP_WEEKS = 16


class BlockOut(BaseModel):
    style: Style
    mode: Mode
    minutes: int


class SessionOut(BaseModel):
    id: int
    day: date
    minutes: int
    effort: int
    load: int
    note: str | None
    blocks: list[BlockOut]


class DayOut(BaseModel):
    day: date
    minutes: int
    by_style: dict[Style, int]


class QuietStyle(BaseModel):
    style: Style
    days_since: int | None


class Lifetime(BaseModel):
    hours: float
    sessions: int
    average_minutes: float


class Info(BaseModel):
    demo: bool


class Today(BaseModel):
    day: date
    streak: int
    week_minutes: int
    week_goal: int
    week: list[DayOut]
    quiet: list[QuietStyle]
    last_session: SessionOut | None
    lifetime: Lifetime


class StyleOut(BaseModel):
    style: Style
    minutes: int
    by_mode: dict[Mode, int]


class WeekLoad(BaseModel):
    week: date
    total: int
    by_style: dict[Style, int]


class Review(BaseModel):
    day: date
    styles: list[StyleOut]
    load: list[WeekLoad]
    recent_average_load: float | None
    days: list[DayOut]
    sessions: list[SessionOut]


def _session_out(session: Session) -> SessionOut:
    return SessionOut(
        id=session.id,
        day=session.day,
        minutes=session.minutes,
        effort=session.effort,
        load=analytics.get_session_load(session),
        note=session.note,
        blocks=[
            BlockOut(style=b.style, mode=b.mode, minutes=b.minutes)
            for b in session.blocks
        ],
    )


def _days(sessions: list[Session], start: date, count: int) -> list[DayOut]:
    by_day: dict[date, list[Session]] = {}
    for session in sessions:
        by_day.setdefault(session.day, []).append(session)

    days = []
    for day in (start + timedelta(days=offset) for offset in range(count)):
        practiced = by_day.get(day, [])
        days.append(
            DayOut(
                day=day,
                minutes=sum(s.minutes for s in practiced),
                by_style=analytics.get_practice_time_by_style(practiced),
            )
        )
    return days


# The most neglected styles come first; never practiced counts as longest ago.
def _quiet_styles(sessions: list[Session], today: date) -> list[QuietStyle]:
    since = analytics.get_days_since_style(sessions, today)
    return sorted(
        (QuietStyle(style=style, days_since=days) for style, days in since.items()),
        key=lambda q: float("inf") if q.days_since is None else q.days_since,
        reverse=True,
    )


app = FastAPI(title="Neo's Lab")
# The server only listens locally; this also stops other websites from reaching
# it by pointing their own domain name at this machine.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])


@app.get("/api/info")
def read_info() -> Info:
    return Info(demo=get_db_path() == DEMO_DB_PATH)


@app.get("/api/today")
def read_today() -> Today:
    sessions = get_sessions()
    today = practice_day(datetime.now())
    monday = today - timedelta(days=today.weekday())
    return Today(
        day=today,
        streak=analytics.get_current_streak(sessions, today),
        week_minutes=analytics.get_weekly_practice_time(sessions, today),
        week_goal=WEEKLY_GOAL_MINUTES,
        week=_days(sessions, monday, 7),
        quiet=_quiet_styles(sessions, today),
        last_session=_session_out(sessions[0]) if sessions else None,
        lifetime=Lifetime(
            hours=analytics.get_lifetime_practice_time(sessions),
            sessions=len(sessions),
            average_minutes=analytics.get_average_session_duration(sessions),
        ),
    )


@app.get("/api/review")
def read_review() -> Review:
    sessions = get_sessions()
    today = practice_day(datetime.now())
    monday = today - timedelta(days=today.weekday())
    start = monday - timedelta(weeks=HEATMAP_WEEKS - 1)
    return Review(
        day=today,
        styles=[
            StyleOut(style=style, minutes=sum(modes.values()), by_mode=modes)
            for style, modes in analytics.get_practice_time_by_style_and_mode(
                sessions
            ).items()
        ],
        load=[
            WeekLoad(week=week, total=sum(styles.values()), by_style=styles)
            for week, styles in analytics.get_weekly_load_by_style(
                sessions, today
            ).items()
        ],
        recent_average_load=analytics.get_recent_average_load(sessions, today),
        days=_days(sessions, start, (today - start).days + 1),
        sessions=[_session_out(session) for session in sessions],
    )


# Mounted last so it can't shadow the API.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True, check_dir=False))
