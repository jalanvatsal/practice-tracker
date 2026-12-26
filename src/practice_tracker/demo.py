"""Sample practice data, kept in its own database for trying out the app."""

import random
from datetime import datetime, time, timedelta

from .database import DEFAULT_DB_PATH, create_session, get_sessions
from .domain import Block, Mode, Style, practice_day

DEMO_DB_PATH = DEFAULT_DB_PATH.with_name("demo.db")

# Oldest week first: how many days were practiced, and the main styles.
WEEKS = [
    (3, (Style.WAVING, Style.POPPING)),
    (4, (Style.WAVING, Style.TUTTING)),
    (4, (Style.TUTTING, Style.POPPING)),
    (5, (Style.TUTTING, Style.WAVING)),
    (2, (Style.POPPING, Style.MIXED)),
    (5, (Style.POPPING, Style.BOOGALOO)),
    (5, (Style.BOOGALOO, Style.POPPING)),
    (6, (Style.BOOGALOO, Style.WAVING)),
    (0, ()),  # a week off
    (3, (Style.ANIMATION, Style.TUTTING)),
    (5, (Style.ANIMATION, Style.WAVING)),
    (5, (Style.WAVING, Style.ANIMATION)),
    (6, (Style.WAVING, Style.POPPING)),
]
RECENT_STREAK = 4  # days, ending today

NOTES = {
    Style.WAVING: ["Arm wave finally feels continuous", "Chest to hip still jumps"],
    Style.POPPING: ["Hits cleaner at slower tempo", "Forearms cooked"],
    Style.ANIMATION: ["Strobing works better from the shoulders", "Filmed in the mirror"],
    Style.BOOGALOO: ["Hip rolls loosening up", "Knees sore, kept it light"],
    Style.TUTTING: ["New finger combo, needs reps", "Angles drift when I speed up"],
    Style.MIXED: ["Stopped thinking for a whole song", "Good session, lost track of time"],
}


def _sample_blocks(rng: random.Random, styles: tuple[Style, ...]) -> list[Block]:
    main = rng.choices(styles, weights=range(len(styles), 0, -1))[0]
    mode = rng.choices(list(Mode), weights=(5, 3, 1))[0]
    blocks = [Block(main, mode, rng.choice((20, 25, 30, 40, 45)))]
    if rng.random() < 0.55:
        second = rng.choice((*styles, Style.MIXED))
        mode = Mode.FREESTYLE if second is Style.MIXED else rng.choice(list(Mode))
        blocks.append(Block(second, mode, rng.choice((10, 15, 20, 30))))
    return blocks


def add_sample_sessions(now: datetime) -> None:
    """Fill an empty database with about three months of practice up to `now`."""
    rng = random.Random(7)
    today = practice_day(now)
    streak_start = today - timedelta(days=RECENT_STREAK - 1)
    this_week = today - timedelta(days=today.weekday())

    plan = []
    for index, (count, styles) in enumerate(WEEKS):
        monday = this_week - timedelta(weeks=len(WEEKS) - index)
        for offset in sorted(rng.sample(range(7), count)):
            day = monday + timedelta(days=offset)
            # Leave a gap before the streak so its length is predictable.
            if day < streak_start - timedelta(days=1):
                plan.append((day, styles))
    recent = (Style.WAVING, Style.POPPING, Style.ANIMATION)
    for offset in range(RECENT_STREAK):
        plan.append((streak_start + timedelta(days=offset), recent))

    for day, styles in plan:
        blocks = _sample_blocks(rng, styles)
        # Some practices are logged after midnight, as real ones are.
        hour = rng.choice((18, 19, 20, 21, 22, 24))
        logged_at = datetime.combine(day, time(0)) + timedelta(
            hours=hour, minutes=rng.randrange(60)
        )
        note = rng.choice(NOTES[blocks[0].style]) if rng.random() < 0.35 else None
        effort = min(10, max(2, round(rng.gauss(6, 1.7))))
        # Today's session can't be logged later than now.
        create_session(blocks, effort, note, min(logged_at, now))


def prepare_demo() -> None:
    """Add sample sessions if the demo log is empty."""
    if not get_sessions():
        add_sample_sessions(datetime.now())
