"""The smith's progress on their own: experience from finished blades, and levels (no toolkit).

Each blade finished at the forge earns experience by its grade (:data:`XP`),
so a better blade teaches more. Levels come from experience alone: level ``n``
takes :func:`xp_for` it, each level a little further than the last, up to the
level at which every stat is at its most (:data:`TOP`). The classic earns none.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from theforge.forge.blade import Grade
from theforge.forge.stats import MOST

XP = {
    Grade.SCRAP: 1,
    Grade.PLAIN: 2,
    Grade.FINE: 3,
    Grade.SUPERIOR: 4,
    Grade.MASTERWORK: 6,
}
"""The experience a blade of each grade earns."""
STEP = 10  # level 2 takes 10, level 3 20 more, level 4 30 more, ...
TOP = 1 + sum(MOST.values())
"""The highest level: every stat at its most (more would change nothing)."""


def xp_for(level: int) -> int:
    """Return the experience it takes to reach ``level`` (none for level 1 or below)."""
    steps = max(min(level, TOP) - 1, 0)
    return STEP * steps * (steps + 1) // 2


def level_for(xp: int) -> int:
    """Return the level ``xp`` experience reaches."""
    level = 1
    while level < TOP and xp >= xp_for(level + 1):
        level += 1
    return level


def earned(blades: Iterable[Grade]) -> int:
    """Return the experience ``blades`` earn."""
    return sum(XP[grade] for grade in blades)


@dataclass(frozen=True)
class Progress:
    """Where the smith is: their experience, level, and how far into the next."""

    xp: int

    @property
    def level(self) -> int:
        """Return the level the experience reaches."""
        return level_for(self.xp)

    @property
    def top(self) -> bool:
        """Return whether the smith is at the highest level."""
        return self.level >= TOP

    @property
    def into(self) -> tuple[int, int]:
        """Return (experience into this level, what the next takes); (0, 0) at the top."""
        if self.top:
            return 0, 0
        start = xp_for(self.level)
        return self.xp - start, xp_for(self.level + 1) - start
