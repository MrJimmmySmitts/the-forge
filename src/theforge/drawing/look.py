"""The forge's colours, from the theme and the trim worn (no toolkit).

A worn colour is a placeholder until artists draw it: it takes the place of
the theme's for its part. Some slots only tint, so the game still reads: a metal
finish tints the blocks but keeps each kind's colour, the forge's colour is
softened into the theme's surface, and the ball's colour is its cold one (heat
still shows). A trail and a shatter draw only when worn.
"""

from __future__ import annotations

from dataclasses import dataclass

from arcadekit.vector import Vec
from sketchkit.palette import Palette, mix
from sketchkit.sketch import Sketch

from theforge.court import (
    BRICK_HEIGHT,
    BRICK_WIDTH,
    SHOWN_BREAK,
    WALL_TOP,
    BrickCourt,
)
from theforge.trim import Trim

FINISH = 0.3  # how much of a metal finish's colour goes into each block
BACKDROP_SOFTENING = 0.75  # how much of the theme's surface a worn forge keeps
TRAIL_LENGTH = 1.6  # behind the ball, in units
TRAIL_WIDTH = 0.3  # in units
SHATTER_REACH = 0.9  # how far a break's ring spreads, in units


@dataclass(frozen=True)
class BrickLook:
    """The colours Brick Breaker is drawn in (``None``: the theme's, or nothing)."""

    ball: str
    paddle: str
    finish: str | None
    backdrop: str | None
    trail: str | None
    shatter: str | None

    def block(self, fill: str) -> str:
        """Return a block's ``fill`` in the metal finish worn."""
        return mix(fill, self.finish, FINISH) if self.finish else fill


def look_of(trim: Trim, colours: Palette) -> BrickLook:
    """Return the forge's colours: the theme's, with each worn colour in its part's place."""
    backdrop = trim.backdrop
    return BrickLook(
        ball=trim.ball or colours.text,
        paddle=trim.paddle or colours.primary,
        finish=trim.finish,
        backdrop=mix(backdrop, colours.surface, BACKDROP_SOFTENING) if backdrop else None,
        trail=trim.trail,
        shatter=trim.shatter,
    )


def draw_backdrop(sketch: Sketch, look: BrickLook, width: float, height: float) -> None:
    """Fill the field in the forge worn (nothing for the theme's)."""
    if look.backdrop:
        sketch.box(0, 0, width, height, fill=look.backdrop)


def draw_effects(sketch: Sketch, game: BrickCourt, look: BrickLook) -> None:
    """Draw the trail behind a moving ball and the rings of blocks lately broken, if worn."""
    ball = game.ball
    if look.trail and ball.velocity.length and not game.over:
        tail = ball.position - ball.velocity.normalised() * TRAIL_LENGTH
        sketch.line(tail, ball.position, colour=look.trail, width=sketch.pixels(TRAIL_WIDTH))
    if not look.shatter:
        return
    for (column, row), tick in game.breaks:
        age = (game.ticks - tick) / SHOWN_BREAK
        centre = Vec((column + 0.5) * BRICK_WIDTH, WALL_TOP + (row + 0.5) * BRICK_HEIGHT)
        sketch.circle(centre, 0.2 + SHATTER_REACH * age, line=look.shatter)
