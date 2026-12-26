"""The Forge inside another app (Number Go Up): everything it takes, in one place (no toolkit).

The game itself, without what it keeps when it stands alone (:mod:`theforge.progress`) and
without the apps (:mod:`theforge.desktop`, :mod:`theforge.phone`): the host app keeps its own
player, save and menus.

- :data:`SPEC`: the game, for arcadeshell's screens.
- :class:`Smith` (who plays: their level and what they wear), :class:`Worn` (what the forge is
  drawn in, part by part) and :data:`PLAIN` (nothing worn).
- :func:`make` (a game of either mode), :data:`MODES`, :data:`FORGE` and
  :data:`CLASSIC` (the modes) and :func:`fine_blades` (a finished game's fine
  blades, for the host's prizes).
- :class:`Forge` (the forge) and :class:`Bricks` (the classic).
- :class:`Grade` (a blade's grade) and :func:`for_level` (a smith's stats at a level).

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from ballkit.worn import PLAIN, Worn

from theforge.classic import Bricks
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import for_level
from theforge.modes import CLASSIC, FORGE, MODES, fine_blades, make
from theforge.smith import Smith
from theforge.spec import SPEC

__all__ = [
    "CLASSIC", "FORGE", "MODES", "PLAIN", "SPEC", "Bricks", "Forge", "Grade", "Smith", "Worn",
    "fine_blades", "for_level", "make",
]  # fmt: skip
