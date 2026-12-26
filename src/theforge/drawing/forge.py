"""How the forge looks: the blade's quality, the ball's heat, and the cast (no toolkit).

Above the wall: the commission, the last blade's grade and the spare balls; then the blade's
quality as a bar in its grade's loot colour, the grade, the heat and the quenches left. Under the
paddle: what the level gives the smith. Good blocks are in cool colours and bad ones in warm,
each with its letter but plain iron, and the ball's colour is its heat.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ballkit.blocks import Kind
from ballkit.look import BrickLook, Game
from hudkit.place import Box, Place
from hudkit.showing import Bar, Dots, Words
from sketchkit.palette import Palette, mix

from theforge.court import WIDTH
from theforge.forge.blade import BEST, HOTTEST
from theforge.forge.blocks import ANVIL, CARBON, CAST, CRACK, FLUX, IRON, ORE, RUST, SLAG
from theforge.forge.game import Forge
from theforge.palette import grade_colour

HEAT_WORDS = ("Cold", "Warm", "Hot", "White hot")
Shade = Callable[[Any, Palette], str]


def heat_colour(game: Forge, colours: Palette) -> str:
    """Return the ball's colour at its heat; cold, it's what's worn or the theme's."""
    white = mix(colours.amber, "#FFFFFF", 0.75)
    return (game.worn.ball or colours.text, colours.amber, colours.red, white)[game.heat]


class ForgeLook(BrickLook):
    """The engine's look, with the cast's colours and a ball that shows its heat."""

    def mark(self, kind: Kind) -> str:
        """Return the kind's letter: none for plain iron, which is most of a wall."""
        return "" if kind == IRON else kind.mark

    def colour(self, kind: Kind, colours: Palette) -> str:
        """Return a block's colour in the theme: good ones cool, bad ones warm."""
        shades: dict[Kind, str] = {
            IRON: mix(colours.muted, colours.surface, 0.45),
            ORE: colours.green,
            CARBON: colours.primary,
            FLUX: colours.purple,
            SLAG: mix(colours.red, colours.muted, 0.55),
            CRACK: mix(colours.red, colours.surface, 0.35),
            RUST: mix(colours.red, colours.amber, 0.5),
            ANVIL: mix(colours.text, colours.surface, 0.25),
        }
        return shades[kind]

    def ball_colours(self, game: Game, colours: Palette) -> tuple[str, str | None]:
        """Return its heat's colour, ringed in red when it's white hot."""
        if not isinstance(game, Forge):
            return super().ball_colours(game, colours)
        return heat_colour(game, colours), colours.red if game.heat == HOTTEST else None


def _last_blade(game: Forge) -> str:
    return f"Last blade: {game.blades[-1].label}" if game.blades else ""


def _grade(game: Forge, colours: Palette) -> str:
    return grade_colour(game.grade, colours)


def _muted(_game: Forge, colours: Palette) -> str:
    return colours.muted


def _line(
    key: str, at: tuple[float, float], says: Callable[[Forge], str], colour: Shade | None = None,
    *, tall: float = 0.8, bold: bool = False,
) -> Words[Forge]:  # fmt: skip
    """Return a line of words with its middle ``at`` a place on the field."""
    x, y = at
    return Words(key, Place.fixed(Box(x - 3, y - tall / 2, 6, tall)), says, colour, bold=bold)


LOOK = ForgeLook(CAST, (
    _line("order", (7, 1.2), lambda game: f"{game.number}. {game.commission.name}", bold=True),
    _line("last", (17, 1.2), _last_blade, _muted),
    Dots[Forge]("spare", Place.fixed(Box(20, 0.95, 7.25, 0.5)), lambda game: game.spare,
                from_right=True),
    Bar[Forge]("quality", Place.fixed(Box(0.8, 2.55, 9.0, 0.7)),
               lambda game: game.quality / BEST, _grade),
    _line("grade", (13.5, 2.9), lambda game: f"{game.grade.label} · {round(game.quality)}",
          _grade, bold=True),
    _line("heat", (19, 2.9), lambda game: HEAT_WORDS[game.heat], heat_colour),
    _line("quench", (24.5, 2.9), lambda game: f"Quench ×{game.warming.vents}", _muted),
    _line("smith", (WIDTH / 2, 34.8), lambda game: game.stats.summary, _muted, tall=0.7),
))  # fmt: skip
