"""The forge: Brick Breaker's next version, the rules (no toolkit).

The paddle and the ball play as in the classic (:mod:`theforge.court`).
What's new:

* **Each wall is a blade.** Its quality starts at 50; each block broken moves it
  (:mod:`theforge.forge.blade`). A wall is cleared when every block that
  must be broken is gone (bad blocks may stand), and the blade is finished with
  a grade and its bonus. Then the next commission waits on the paddle.
* **Blocks take damage**: the smith's Arm a hit, so carbon takes a few. Anvil
  stone never breaks.
* **Heat.** The ball warms a level every couple of seconds off the paddle (more
  with Temper) and cools on touching it; heat multiplies every block's quality,
  good and bad. **Quench** (down, or S) cools it at once, three times a wall.
* **Cracks and rust spread.** Breaking a crack runs one into a block beside it;
  rust left standing spreads into a block beside it every few seconds. Where
  each will go is chosen ahead, so Eye can show it (:mod:`theforge.forge.spreading`).
* A run goes on, commission after commission, until the last ball is lost.

The score: each block's points when broken, and each blade's grade bonus.
"""

from __future__ import annotations

from collections.abc import Sequence

from arcadekit.core import Control

from theforge.court import Brick, BrickCourt
from theforge.forge.blade import HOTTEST, START, Grade, grade_of, tempered
from theforge.forge.blocks import Block
from theforge.forge.commissions import HANDMADE, Commission, read
from theforge.forge.generate import generate
from theforge.forge.spreading import Spreading
from theforge.forge.stats import SmithStats

QUENCHES = 3  # a wall


class Forge(BrickCourt):
    """One run at the forge: commission after commission, until the balls run out."""

    def __init__(
        self,
        seed: int,
        stats: SmithStats | None = None,
        commissions: Sequence[Commission] = HANDMADE,
    ) -> None:
        """Start a run with ``stats`` (the plain smith if none), at the first commission."""
        stats = stats or SmithStats()
        super().__init__(seed, stats.paddle_width, stats.balls)
        self.stats = stats
        self.commissions = tuple(commissions)
        self.commission = self.commissions[0] if self.commissions else generate(0, self.random)
        self.blocks: dict[Brick, Block] = {}
        self.quality = START
        self.away = 0  # steps since the ball last left the paddle
        self.quenches = QUENCHES
        self.blades: list[Grade] = []  # the blades finished, in order
        self._build()
        self.rest()

    # ----- what the UI reads -----

    @property
    def heat(self) -> int:
        """Return the ball's heat: 0 (cold) to :data:`~theforge.forge.blade.HOTTEST`."""
        if self.serving:
            return 0
        return min(self.away // self.stats.heat_steps, HOTTEST)

    @property
    def grade(self) -> Grade:
        """Return the grade the blade on the anvil would get now."""
        return grade_of(self.quality)

    def warnings(self) -> list[Brick]:
        """Return the blocks that Eye shows a crack or rust will spread into."""
        return self.spreading.seen(self.stats)

    # ----- input -----

    def pressed(self, control: Control) -> None:
        """Quench on down; otherwise as the court."""
        if control is Control.DOWN:
            self.quench()
            return
        super().pressed(control)

    def quench(self) -> bool:
        """Cool a warm ball at once (three times a wall); return whether it did."""
        if self.serving or self.over or not self.heat or not self.quenches:
            return False
        self.quenches -= 1
        self.away = 0
        return True

    # ----- the rules -----

    def serve(self) -> None:
        """Serve a cold ball."""
        if self.serving:
            self.away = 0
        super().serve()

    def has_block(self, brick: Brick) -> bool:
        """Return whether a block (anvil stone too) is at ``brick``."""
        return brick in self.blocks

    def strike(self, brick: Brick) -> bool:
        """Do the smith's Arm to the block; break it if its health runs out."""
        block = self.blocks[brick]
        if not block.kind.breakable:
            return False
        if block.harm(self.stats.damage):
            self._break(brick, block)
        return True

    def on_paddle(self) -> None:
        """Cool the ball on the paddle."""
        self.away = 0

    def in_play(self) -> None:
        """Warm the ball, and let what spreads hear of the step."""
        self.away += 1
        self.spreading.passed()

    def wall_done(self) -> bool:
        """Return whether every block that must be broken is gone."""
        return not any(block.kind.needed for block in self.blocks.values())

    def finish_wall(self) -> None:
        """Finish the blade (its grade and bonus), and set up the next commission."""
        grade = self.grade
        self.blades.append(grade)
        self.score += grade.bonus
        self.wall += 1
        self.commission = self.commission_for(self.wall)
        self._build()

    def commission_for(self, wall: int) -> Commission:
        """Return the ``wall``-th commission (1 first): handmade, then generated."""
        if wall <= len(self.commissions):
            return self.commissions[wall - 1]
        return generate(wall - len(self.commissions) - 1, self.random)

    def _break(self, brick: Brick, block: Block) -> None:
        del self.blocks[brick]
        self.broken.append(brick)
        self.score += block.kind.points
        self.quality = tempered(self.quality, block.kind.quality, self.heat)
        self.spreading.broken(brick, block.kind)

    def _build(self) -> None:
        self.blocks = read(self.commission)
        self.quality = START
        self.away = 0
        self.quenches = QUENCHES
        self.spreading = Spreading(self.blocks, self.random)
