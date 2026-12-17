import pandas as pd
from collections import defaultdict
from .database import get_sessions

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