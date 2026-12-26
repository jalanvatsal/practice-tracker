"""Practice metrics.

Every function takes the sessions to analyse, plus `today` (a practice day)
where the answer depends on it. Nothing here reads the database or the clock.
"""

from collections.abc import Sequence
from datetime import date, timedelta

from .domain import Mode, Session, Style


def _week_start(day: date) -> date:
    """Return the Monday of the week containing `day`."""
    return day - timedelta(days=day.weekday())


def get_lifetime_practice_time(sessions: Sequence[Session]) -> float:
    """Return total lifetime practice hours."""
    return round(sum(session.minutes for session in sessions) / 60, 1)


def get_average_session_duration(sessions: Sequence[Session]) -> float:
    """Return the average session length in minutes (0 with no sessions)."""
    if not sessions:
        return 0.0
    return round(sum(session.minutes for session in sessions) / len(sessions), 1)


def get_practice_time_by_style(sessions: Sequence[Session]) -> dict[Style, int]:
    """Return minutes per style, in a fixed order and including zeros."""
    totals = dict.fromkeys(Style, 0)
    for session in sessions:
        for block in session.blocks:
            totals[block.style] += block.minutes
    return totals


def get_practice_time_by_style_and_mode(
    sessions: Sequence[Session],
) -> dict[Style, dict[Mode, int]]:
    """Return minutes per style, split by mode, including zeros."""
    totals = {style: dict.fromkeys(Mode, 0) for style in Style}
    for session in sessions:
        for block in session.blocks:
            totals[block.style][block.mode] += block.minutes
    return totals


def get_days_since_style(
    sessions: Sequence[Session], today: date
) -> dict[Style, int | None]:
    """Return days since each style was practiced (None if never)."""
    last_practiced: dict[Style, date] = {}
    for session in sessions:
        for block in session.blocks:
            previous = last_practiced.get(block.style, session.day)
            last_practiced[block.style] = max(previous, session.day)

    return {
        style: (today - last_practiced[style]).days if style in last_practiced else None
        for style in Style
    }


def get_weekly_practice_time(sessions: Sequence[Session], today: date) -> int:
    """Return minutes practiced this calendar week (from Monday)."""
    start = _week_start(today)
    return sum(s.minutes for s in sessions if start <= s.day <= today)


def get_session_load(session: Session) -> int:
    """Return effort x minutes: how demanding a session was overall."""
    return session.effort * session.minutes


def get_weekly_load_by_style(
    sessions: Sequence[Session], today: date, weeks: int = 12
) -> dict[date, dict[Style, int]]:
    """Return load per week and style, oldest first, including zeros.

    Effort is recorded for a whole session, so each block is assumed to have
    been as hard as the session overall.
    """
    this_week = _week_start(today)
    totals = {
        this_week - timedelta(weeks=ago): dict.fromkeys(Style, 0)
        for ago in range(weeks - 1, -1, -1)
    }
    for session in sessions:
        week = _week_start(session.day)
        if week in totals:
            for block in session.blocks:
                totals[week][block.style] += session.effort * block.minutes
    return totals


def get_recent_average_load(
    sessions: Sequence[Session], today: date, weeks: int = 4
) -> float | None:
    """Return average load over recent completed weeks.

    Weeks without practice count as zero, but weeks before the first session
    don't count. None until a full week has passed.
    """
    if not sessions:
        return None
    this_week = _week_start(today)
    first_week = _week_start(min(session.day for session in sessions))
    completed = min((this_week - first_week).days // 7, weeks)
    if completed < 1:
        return None

    start = this_week - timedelta(weeks=completed)
    total = sum(get_session_load(s) for s in sessions if start <= s.day < this_week)
    return round(total / completed, 1)


def get_current_streak(sessions: Sequence[Session], today: date) -> int:
    """Return the current consecutive practice-day streak."""
    practice_days = {session.day for session in sessions}

    # Allow yesterday's practice to count as an active streak.
    current = today if today in practice_days else today - timedelta(days=1)

    streak = 0
    while current in practice_days:
        streak += 1
        current -= timedelta(days=1)
    return streak
