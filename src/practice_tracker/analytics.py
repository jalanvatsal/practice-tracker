import pandas as pd
from collections import defaultdict
from .database import get_sessions


def get_lifetime_practice_time() -> float:
    """Return total lifetime practice hours."""

    sessions = get_sessions()
    total_minutes = sum(session[2] for session in sessions)

    return round(total_minutes / 60, 1)


def get_total_sessions() -> int:
    """Return total number of practice sessions recorded."""

    sessions = get_sessions()
    return len(sessions)


def get_practice_time_by_focus() -> dict[str, int]:
    """Calculate total practice minutes for each focus."""
    sessions = get_sessions()

    practice_time = defaultdict(int)

    for session in sessions:
        _, _, minutes, focus = session
        practice_time[focus] += minutes

    return dict(practice_time)


def get_weekly_practice_time() -> int:
    """Return total practiced minutes this calendar week."""
    sessions = get_sessions()

    today = pd.Timestamp.now()
    start_of_week = today.normalize() - pd.Timedelta(days=today.weekday())

    total_minutes = sum(
        session[2]
        for session in sessions
        if start_of_week <= pd.Timestamp(session[1]) <= today
    )
    return total_minutes


def get_average_session_duration() -> float:
    """Return the average duration of a practice session in minutes."""
    sessions = get_sessions()

    total_minutes = sum(session[2] for session in sessions)

    return round(total_minutes / len(sessions), 1)


def get_current_streak() -> int:
    """Return the current consecutive practice-day streak."""
    sessions = get_sessions()

    today = pd.Timestamp.now().normalize()

    practice_dates = {
        pd.Timestamp(session[1]).normalize()
        for session in sessions
    }

    most_recent = max(practice_dates)

    # Allow yesterday's practice to count as an active streak.
    if most_recent < today - pd.Timedelta(days=1):
        return 0

    streak = 0
    current_date = most_recent

    while current_date in practice_dates:
        streak += 1
        current_date -= pd.Timedelta(days=1)

    return streak
