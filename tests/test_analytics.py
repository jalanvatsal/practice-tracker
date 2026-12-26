from datetime import date, datetime

from practice_tracker import analytics as a
from practice_tracker.domain import Block, Mode, Session, Style

TODAY = date(2026, 12, 23)  # a Wednesday


def session(day, minutes=30, effort=5, style=Style.WAVING, hour=20):
    return Session(
        id=1,
        logged_at=datetime(2026, 12, day, hour),
        effort=effort,
        note=None,
        blocks=(Block(style, Mode.TECHNIQUE, minutes),),
    )


def test_empty_data_has_defined_results():
    assert a.get_lifetime_practice_time([]) == 0
    assert a.get_average_session_duration([]) == 0
    assert a.get_current_streak([], TODAY) == 0
    assert a.get_weekly_practice_time([], TODAY) == 0
    assert [sum(w.values()) for w in a.get_weekly_load_by_style([], TODAY).values()] == [0] * 12
    assert set(a.get_days_since_style([], TODAY).values()) == {None}


def test_average_counts_a_multi_block_session_once():
    both = Session(
        1, datetime(2026, 12, 21, 20), 5, None,
        (Block(Style.WAVING, Mode.TECHNIQUE, 30), Block(Style.MIXED, Mode.FREESTYLE, 20)),
    )
    assert a.get_average_session_duration([both]) == 50


def test_style_totals_keep_a_fixed_order_and_show_zeros():
    totals = a.get_practice_time_by_style([session(21, style=Style.TUTTING)])
    assert list(totals) == list(Style)
    assert totals[Style.TUTTING] == 30
    assert totals[Style.POPPING] == 0


def test_days_since_style_uses_the_latest_session_in_any_order():
    sessions = [session(10), session(20), session(15)]
    since = a.get_days_since_style(sessions, TODAY)
    assert since[Style.WAVING] == 3
    assert since[Style.TUTTING] is None


def test_week_starts_on_monday():
    sunday, monday = session(20, minutes=10), session(21, minutes=25)
    assert a.get_weekly_practice_time([sunday, monday], TODAY) == 25


def test_after_midnight_on_monday_counts_towards_last_week():
    late = session(21, minutes=40, hour=1)
    assert a.get_weekly_practice_time([late], TODAY) == 0
    assert a.get_weekly_practice_time([late], date(2026, 12, 20)) == 40


def test_weekly_load_multiplies_effort_and_fills_gaps():
    sessions = [session(21, 60, 7), session(22, 10, 2), session(9, 30, 5)]
    load = a.get_weekly_load_by_style(sessions, TODAY, weeks=3)
    assert list(load) == [date(2026, 12, 7), date(2026, 12, 14), date(2026, 12, 21)]
    assert [sum(styles.values()) for styles in load.values()] == [150, 0, 440]


def test_weekly_load_ignores_older_weeks():
    load = a.get_weekly_load_by_style([session(1)], TODAY, weeks=2)
    assert [sum(styles.values()) for styles in load.values()] == [0, 0]


def test_streak_counts_back_to_the_first_gap():
    assert a.get_current_streak([session(d) for d in (19, 21, 22, 23)], TODAY) == 3


def test_streak_survives_until_a_full_day_is_missed():
    assert a.get_current_streak([session(21), session(22)], TODAY) == 2
    assert a.get_current_streak([session(20), session(21)], TODAY) == 0


def test_late_night_session_does_not_extend_a_streak():
    assert a.get_current_streak([session(22), session(23, hour=0)], TODAY) == 1


def test_style_and_mode_totals_include_zeros():
    totals = a.get_practice_time_by_style_and_mode([session(21, 30)])
    assert list(totals) == list(Style)
    assert totals[Style.WAVING] == {
        Mode.TECHNIQUE: 30, Mode.MUSICALITY: 0, Mode.FREESTYLE: 0,
    }
    assert sum(totals[Style.POPPING].values()) == 0


def test_weekly_load_is_split_by_style():
    sessions = [session(21, 60, 7), session(22, 10, 2, Style.TUTTING)]
    by_style = a.get_weekly_load_by_style(sessions, TODAY, weeks=3)
    assert by_style[date(2026, 12, 21)][Style.TUTTING] == 20
    assert by_style[date(2026, 12, 21)][Style.WAVING] == 420


def test_recent_average_counts_missed_weeks_but_not_this_one():
    # Weeks of Dec 7 (load 300) and Dec 14 (nothing); this week is ignored.
    sessions = [session(9, 60, 5), session(22, 90, 9)]
    assert a.get_recent_average_load(sessions, TODAY) == 150


def test_recent_average_needs_a_completed_week():
    assert a.get_recent_average_load([], TODAY) is None
    assert a.get_recent_average_load([session(21)], TODAY) is None


def test_recent_average_ignores_older_weeks():
    sessions = [session(1, 60, 10), session(16, 10, 10)]
    assert a.get_recent_average_load(sessions, TODAY, weeks=1) == 100
