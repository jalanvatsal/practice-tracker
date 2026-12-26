"""Shared vocabulary: what a practice session is made of."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum

# Entries logged before this hour belong to the previous day's practice.
DAY_CUTOFF_HOUR = 4

MIN_EFFORT, MAX_EFFORT = 1, 10
MAX_BLOCK_MINUTES = 24 * 60

WEEKLY_GOAL_MINUTES = 420


class Style(StrEnum):
    WAVING = "Waving"
    POPPING = "Popping"
    ANIMATION = "Animation"
    BOOGALOO = "Boogaloo"
    TUTTING = "Tutting"
    MIXED = "Mixed"


class Mode(StrEnum):
    TECHNIQUE = "Technique"
    MUSICALITY = "Musicality"
    FREESTYLE = "Freestyle"


@dataclass(frozen=True)
class Block:
    """A stretch of practice spent on one style in one mode."""

    style: Style
    mode: Mode
    minutes: int


@dataclass(frozen=True)
class Session:
    id: int
    logged_at: datetime
    effort: int
    note: str | None
    blocks: tuple[Block, ...]

    @property
    def minutes(self) -> int:
        return sum(block.minutes for block in self.blocks)

    @property
    def day(self) -> date:
        return practice_day(self.logged_at)


def practice_day(moment: datetime) -> date:
    """Return the day a session logged at `moment` counts towards."""
    return (moment - timedelta(hours=DAY_CUTOFF_HOUR)).date()
