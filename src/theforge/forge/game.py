"""The forge: each wall is a blade on the anvil (no toolkit).

* **A blade's quality** starts at 50, and each block broken moves it. A wall is cleared when all
  that isn't bad is gone, and the blade is finished with a grade and its bonus
  (:mod:`theforge.forge.blade`). The next commission waits on the paddle.
* **Heat.** The ball warms a level every couple of seconds off the paddle and cools on touching
  it; heat multiplies every block's quality, good and bad. **Quench** (down, or S) cools it at
  once, three times a wall.
* **Cracks and rust spread.** Breaking a crack runs one into a block beside it; rust left standing
  spreads every few seconds. Where each will go is chosen ahead, so Eye can show it.
* **Flux cleans.** Breaking it turns the slag, cracks and rust beside it into plain iron.
* A run goes on, commission after commission, until the last ball is lost.
"""

from __future__ import annotations

from collections.abc import Sequence

from arcadekit.buildup import Buildup
from arcadekit.core import Control
from arcadekit.paths import Cell
from ballkit.bricks import BrickGame
from ballkit.changing import Changes
from ballkit.maps import WallMap, read
from ballkit.spreading import Creeps, RunsOn
from ballkit.wall import Wall

from theforge.court import COURT, GRID
from theforge.forge.blade import HOTTEST, START, Grade, grade_of, tempered
from theforge.forge.blocks import CAST, CLEANS, CRACK, FLUX, RUST, Metal
from theforge.forge.commissions import HANDMADE, ordered
from theforge.forge.stats import SmithStats

QUENCHES = 3  # a wall
RUST_SECONDS = 6.0


class Forge(BrickGame[Metal]):
    """One run at the forge, with a smith's stats, from the first of its ``commissions``."""

    def __init__(
        self, seed: int, stats: SmithStats | None = None, commissions: Sequence[WallMap] = HANDMADE
    ) -> None:
        """Start a run: the smith's balls and paddle, the first commission on the anvil."""
        self.stats = stats or SmithStats()
        super().__init__(seed, COURT, balls=self.stats.balls, paddle_width=self.stats.paddle_width)
        self.damage = self.stats.damage
        self.commissions = tuple(commissions)
        self.blades: list[Grade] = []  # finished, in order
        self.next_wall()

    def build(self, number: int) -> Wall[Metal]:
        """Return the ``number``-th commission's wall, a new blade begun."""
        beyond = number - len(self.commissions) - 1
        self.commission = (
            self.commissions[number - 1] if beyond < 0 else ordered(beyond, self.random)
        )
        self.quality = START
        self.warming = Buildup(self.stats.heat_seconds, HOTTEST, vents=QUENCHES)
        rules = (RunsOn(CRACK), Creeps(RUST, RUST_SECONDS), Changes(FLUX, CLEANS))
        return Wall(GRID, read(self.commission, CAST, GRID), self.random, rules)

    # ----- the blade -----

    @property
    def grade(self) -> Grade:
        """Return the grade the blade would get now."""
        return grade_of(self.quality)

    def broke(self, cell: Cell, kind: Metal) -> None:
        """Score the block, and temper the blade by it and the heat."""
        super().broke(cell, kind)
        self.quality = tempered(self.quality, kind.quality, self.heat)

    def cleared(self) -> None:
        """Finish the blade: its grade, and its bonus."""
        self.blades.append(self.grade)
        self.score += self.grade.bonus

    def foreseen(self) -> list[Cell]:
        """Return where the smith's Eye sees a crack or rust going next."""
        seen = [RUST] * self.stats.sees_rust + [CRACK] * self.stats.sees_cracks
        return self.wall.next_for(seen)

    # ----- the heat -----

    @property
    def heat(self) -> int:
        """Return the ball's heat, 0 (cold) to 3 (white); a waiting ball is cold."""
        return 0 if self.serving else self.warming.level

    def pressed(self, control: Control) -> None:
        """Quench on down; the rest is the paddle's and the serve's."""
        if control is not Control.DOWN:
            super().pressed(control)
        elif not self.serving:
            self.warming.vent()

    def in_play(self) -> None:
        """Warm the ball, and let what spreads spread."""
        self.warming.step()
        super().in_play()

    def launched(self) -> None:
        """Serve it cold."""
        self.warming.clear()

    def paddle_hit(self) -> None:
        """Cool it on the paddle."""
        self.warming.clear()
