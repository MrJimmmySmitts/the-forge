"""The Forge inside another app (Number Go Up): everything it takes, in one place (no toolkit).

The game itself, without the standalone save, its progress or its keeper
(:mod:`theforge.keeper`, :mod:`theforge.save`, :mod:`theforge.ledger`,
:mod:`theforge.progress`) and without the apps (:mod:`theforge.desktop`,
:mod:`theforge.phone`): the host app keeps its own player, save and menus.

- :data:`SPEC`: the game, for arcadeshell's screens.
- :class:`Smith` (who plays: their level and what they're drawn in), :class:`Trim`
  (what the forge is drawn in, part by part) and :data:`PLAIN` (nothing worn).
- :func:`make` (a game of either mode), :data:`MODES`, :data:`FORGE` and
  :data:`CLASSIC` (the modes) and :func:`fine_blades` (a finished game's fine
  blades, for the host's prizes).
- :class:`Forge` (the forge), :class:`Bricks` (the classic) and :class:`BrickCourt`
  (the court they share), with the court's :data:`HEIGHT` and :data:`PADDLE_TOP`.
- :class:`Grade` (a blade's grade), :func:`for_level` (a smith's stats at a level)
  and :func:`look_of` (how a trim looks in a theme).

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from theforge.classic import Bricks
from theforge.court import HEIGHT, PADDLE_TOP, BrickCourt
from theforge.drawing.look import look_of
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import for_level
from theforge.modes import CLASSIC, FORGE, MODES, fine_blades, make
from theforge.smith import Smith
from theforge.spec import SPEC
from theforge.trim import PLAIN, Trim

__all__ = [
    "CLASSIC",
    "FORGE",
    "HEIGHT",
    "MODES",
    "PADDLE_TOP",
    "PLAIN",
    "SPEC",
    "BrickCourt",
    "Bricks",
    "Forge",
    "Grade",
    "Smith",
    "Trim",
    "fine_blades",
    "for_level",
    "look_of",
    "make",
]
