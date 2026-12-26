"""Brick Breaker: the classic (no toolkit).

Break a wall of bricks with three balls, then a second, and the game is won. As in the original:

* **Rows are worth more the higher they are:** two rows each of yellow (1 point), green (3),
  orange (5) and red (7), so two walls are worth 896.
* **The ball speeds up** the first time it breaks an orange brick and a red one, as well as
  after so many hits (:data:`~theforge.court.COURT`).
* **The paddle shrinks to half** the first time the ball breaks through to the back wall.
"""

from __future__ import annotations

from arcadekit.paths import Cell
from ballkit.blocks import Kind, Kinds
from ballkit.bricks import TOP, BrickGame
from ballkit.maps import WallMap, read
from ballkit.wall import Wall

from theforge.court import BALLS, COLUMNS, COURT, GRID, PADDLE_WIDTH

RED = Kind("r", "red", points=7)
ORANGE = Kind("o", "orange", points=5)
GREEN = Kind("g", "green", points=3)
YELLOW = Kind("y", "yellow", points=1)
COLOURS = Kinds((RED, ORANGE, GREEN, YELLOW))
WALL = WallMap("The wall", tuple(mark * COLUMNS for mark in "rrooggyy"))
WALLS = 2
SHRUNK_WIDTH = PADDLE_WIDTH / 2


class Bricks(BrickGame[Kind]):
    """One game of Brick Breaker. The score is the points of the bricks broken."""

    def __init__(self, seed: int) -> None:
        """Start a game: a full wall, three balls, the first waiting on the paddle."""
        super().__init__(seed, COURT, balls=BALLS)
        self.shrunk = False
        self.next_wall()

    def build(self, number: int) -> Wall[Kind] | None:
        """Return a full wall, twice."""
        if number > WALLS:
            return None
        return Wall(GRID, read(WALL, COLOURS, GRID), self.random)

    def broke(self, cell: Cell, kind: Kind) -> None:
        """Score the brick, and speed up for the first orange and the first red."""
        super().broke(cell, kind)
        if kind in {ORANGE, RED}:
            self.pace.quicken(kind.name)

    def side_hit(self, side: str) -> None:
        """Shrink the paddle to half, the first time the ball gets to the back wall."""
        if side == TOP and not self.shrunk:
            self.shrunk = True
            self.paddle.resize(SHRUNK_WIDTH)
