"""The blade on the anvil: its quality, its grade, and the ball's heat (no toolkit).

A blade starts at :data:`START` quality, from 0 to 100. Each block broken moves
it by the block's quality times the heat's factor, so a hot ball makes good
blocks better and bad ones worse. Clearing the wall finishes the blade with a
:class:`Grade`, shown in the loot colours, and a bonus to the score.
"""

from __future__ import annotations

from enum import Enum

START = 50.0
BEST = 100.0
HEAT_FACTORS = (1.0, 1.5, 2.0, 3.0)
"""What each heat level (cold, warm, hot, white) multiplies a block's quality by."""
HOTTEST = len(HEAT_FACTORS) - 1


class Grade(Enum):
    """A finished blade's grade: (key, name, least quality, bonus points), worst first.

    Its colours are the loot colours, common to legendary
    (:func:`~theforge.palette.grade_colour`).
    """

    SCRAP = ("scrap", "Scrap", 0, 0)
    PLAIN = ("plain", "Plain", 20, 10)
    FINE = ("fine", "Fine", 40, 25)
    SUPERIOR = ("superior", "Superior", 60, 50)
    MASTERWORK = ("masterwork", "Masterwork", 80, 100)

    def __init__(self, key: str, label: str, least: int, bonus: int) -> None:
        """Unpack the member's value into named attributes."""
        self.key = key
        self.label = label
        self.least = least
        self.bonus = bonus

    @classmethod
    def from_key(cls, key: object) -> Grade | None:
        """Return the grade saved as ``key``, or ``None``."""
        return next((grade for grade in cls if grade.key == key), None)


def grade_of(quality: float) -> Grade:
    """Return the grade a blade of ``quality`` gets."""
    return [grade for grade in Grade if quality >= grade.least][-1]


def tempered(quality: float, change: int, heat: int) -> float:
    """Return ``quality`` after a block's ``change`` at ``heat``, kept from 0 to 100."""
    return min(max(quality + change * HEAT_FACTORS[heat], 0.0), BEST)
