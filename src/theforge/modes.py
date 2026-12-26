"""The forge's two modes, the forge and the classic, and making a game of either (no toolkit).

The forge is the game: first, and what's picked until another is. The classic
Brick Breaker stays beside it as a separate mode, with its own best score.
"""

from __future__ import annotations

from theforge.classic import Bricks
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import for_level
from theforge.smith import Smith

FORGE = "forge"
CLASSIC = "classic"
MODES = ((FORGE, "Forge"), (CLASSIC, "Classic"))
"""(key, name) for each mode, the forge first."""


def make(seed: int, mode: str, smith: Smith | None = None) -> Bricks | Forge:
    """Return a new game of ``mode`` (the forge for anything but :data:`CLASSIC`).

    ``smith`` brings the level, which gives the smith their stats at the forge
    (the classic has none), and what it's drawn in, in either.
    """
    smith = smith or Smith()
    game: Bricks | Forge = Bricks(seed) if mode == CLASSIC else Forge(seed, for_level(smith.level))
    game.worn = smith.worn
    return game


def fine_blades(game: Bricks | Forge) -> int:
    """Return how many blades ``game`` has finished Fine or better (none in the classic)."""
    if not isinstance(game, Forge):
        return 0
    return sum(1 for grade in game.blades if grade.least >= Grade.FINE.least)
