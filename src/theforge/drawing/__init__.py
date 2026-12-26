"""The forge drawn, on the engine's look for a game of bricks (no toolkit).

:mod:`~theforge.drawing.forge` says how the forge differs, :mod:`~theforge.drawing.classic` the
classic, and :func:`draw` draws either.
"""

from __future__ import annotations

from sketchkit.sketch import Sketch

from theforge.classic import Bricks
from theforge.drawing import classic, forge
from theforge.forge.game import Forge


def draw(sketch: Sketch, game: Bricks | Forge) -> None:
    """Draw a game of either mode."""
    look = forge.LOOK if isinstance(game, Forge) else classic.LOOK
    look.draw(sketch, game)
