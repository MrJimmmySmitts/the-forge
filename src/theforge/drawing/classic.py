"""How Brick Breaker looks: bricks in four colours, and which wall it is (no toolkit)."""

from __future__ import annotations

from typing import Any

from ballkit.blocks import Kind
from ballkit.look import BrickLook, Game
from hudkit.place import Box, Place
from hudkit.showing import Dots, Words
from sketchkit.palette import Palette, mix
from sketchkit.sketch import Sketch

from theforge.classic import COLOURS, GREEN, ORANGE, RED, WALLS, YELLOW

SUNNY = "#EAB308"


class ClassicLook(BrickLook):
    """The engine's look, in the original's colours."""

    def mark(self, kind: Kind) -> str:
        """Write nothing on a brick: its row says what it's worth."""
        del kind
        return ""

    def colour(self, kind: Kind, colours: Palette) -> str:
        """Return a brick's own colour, in the theme's."""
        return {
            RED: colours.red,
            ORANGE: mix(colours.red, colours.amber, 0.6),
            GREEN: colours.green,
            YELLOW: mix(colours.amber, SUNNY, 0.8),
        }[kind]

    def draw(self, sketch: Sketch, game: Game) -> None:
        """Draw it all, and say so when it's won."""
        super().draw(sketch, game)
        if game.won:
            across, down = game.width / 2, game.height / 2
            sketch.text(across, down, "Both walls cleared!", points=16, bold=True)


def _muted(_game: Any, colours: Palette) -> str:
    return colours.muted


LOOK = ClassicLook(COLOURS, (
    Dots("spare", Place.fixed(Box(0.75, 1.35, 5, 0.5)), lambda game: game.spare),
    Words("wall", Place.fixed(Box(22, 1.15, 6, 0.9)),
          lambda game: f"Wall {game.number} of {WALLS}", _muted),
))  # fmt: skip
