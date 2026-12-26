from datetime import date, datetime

import pytest

from practice_tracker.domain import practice_day


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (datetime(2026, 12, 21, 21, 0), date(2026, 12, 21)),
        (datetime(2026, 12, 22, 0, 10), date(2026, 12, 21)),
        (datetime(2026, 12, 22, 3, 59, 59), date(2026, 12, 21)),
        (datetime(2026, 12, 22, 4, 0), date(2026, 12, 22)),
        (datetime(2027, 1, 1, 1, 0), date(2026, 12, 31)),
    ],
)
def test_practice_day_rolls_over_at_4am(moment, expected):
    assert practice_day(moment) == expected
