"""What spreads through a wall: cracks and rust, each a rule of its own (no toolkit).

Each is a :class:`Spreader`, one of AlloEngine's rules: told of every moment that might set it off
(a block broken, a step with the ball in play), and acting on its own. A new kind of block that
spreads is a class of its own and a place in :data:`SPREADERS`.

A wall's :class:`Spreading` chooses ahead where each block of theirs will go, into a good block
beside it, so Eye can show it.
"""

from __future__ import annotations

from abc import abstractmethod
from random import Random
from typing import ClassVar

from arcadekit.core import STEPS_A_SECOND
from arcadekit.rules import Rule, Rules

from theforge.court import Brick
from theforge.forge.blocks import Block, Kind
from theforge.forge.stats import SmithStats

RUST_STEPS = STEPS_A_SECOND * 6  # how often rust spreads, with the ball in play
NEIGHBOURS = ((0, -1), (1, 0), (0, 1), (-1, 0))


class Spreader(Rule):
    """A kind of block that spreads into the good ones beside it."""

    kind: ClassVar[Kind]

    @abstractmethod
    def seen(self, stats: SmithStats) -> bool:
        """Return whether a smith with ``stats`` sees where it goes next."""

    # ----- a wall's moments: nothing, unless a spreader says -----

    def broken(self, wall: Spreading, kind: Kind, target: Brick | None) -> None:
        """Hear of a ``kind`` block broken, which was to spread into ``target`` (if any)."""

    def passed(self, wall: Spreading) -> None:
        """Hear of a step with the ball in play."""


class Crack(Spreader):
    """Runs into the block beside it when it's broken."""

    kind = Kind.CRACK

    def seen(self, stats: SmithStats) -> bool:
        """Return whether the smith's Eye sees cracks."""
        return stats.sees_cracks

    def broken(self, wall: Spreading, kind: Kind, target: Brick | None) -> None:
        """Run on, if it was a crack."""
        if kind is self.kind:
            wall.spoil(target, self.kind)


class Rust(Spreader):
    """Left standing, all of it spreads every six seconds the ball is in play."""

    kind = Kind.RUST

    def __init__(self) -> None:
        """Start the wait for the first spread."""
        self.wait = RUST_STEPS

    def seen(self, stats: SmithStats) -> bool:
        """Return whether the smith's Eye sees rust."""
        return stats.sees_rust

    def passed(self, wall: Spreading) -> None:
        """Spread when it's time."""
        self.wait -= 1
        if self.wait <= 0:
            self.wait = RUST_STEPS
            wall.spread(self.kind)


SPREADERS: tuple[type[Spreader], ...] = (Crack, Rust)
"""Every kind that spreads."""


class Spreading:
    """What's spreading through one wall, and where each block of it goes next."""

    def __init__(self, blocks: dict[Brick, Block], random: Random) -> None:
        """Watch over the wall of ``blocks`` (changed as they spread), choosing by ``random``."""
        self.blocks = blocks
        self.random = random
        self.spreaders = Rules(spreader() for spreader in SPREADERS)
        self.going: dict[Brick, Brick] = {}  # where each crack or rust goes next
        self._plan()

    def seen(self, stats: SmithStats) -> list[Brick]:
        """Return the blocks a smith with ``stats`` sees will be spread into."""
        kinds = {spreader.kind for spreader in self.spreaders if spreader.seen(stats)}
        return sorted(
            target for source, target in self.going.items() if self.blocks[source].kind in kinds
        )

    def passed(self) -> None:
        """Note a step with the ball in play."""
        self.spreaders.tell(Spreader.passed, self)

    def broken(self, brick: Brick, kind: Kind) -> None:
        """Note the ``kind`` block at ``brick`` broken (and gone)."""
        self.spreaders.tell(Spreader.broken, self, kind, self.going.pop(brick, None))
        self._plan()

    def spread(self, kind: Kind) -> None:
        """Spread each ``kind`` block into where it was going."""
        for source in sorted(self.blocks):
            if self.blocks[source].kind is kind:
                self.spoil(self.going.get(source), kind)
        self._plan()

    def spoil(self, cell: Brick | None, kind: Kind) -> None:
        """Turn the good block at ``cell`` (if there's still one) into ``kind``."""
        if cell is not None and self._good(cell):
            self.blocks[cell] = Block(kind)

    def _plan(self) -> None:
        """Choose where each spreading block goes next, keeping choices still good."""
        kinds = {spreader.kind for spreader in self.spreaders}
        before, self.going = self.going, {}
        for source in sorted(self.blocks):
            if self.blocks[source].kind not in kinds:
                continue
            if source in before and self._good(before[source]):
                self.going[source] = before[source]
                continue
            x, y = source
            near = [(x + dx, y + dy) for dx, dy in NEIGHBOURS]
            choices = [cell for cell in near if self._good(cell)]
            if choices:
                self.going[source] = choices[self.random.randrange(len(choices))]

    def _good(self, cell: Brick) -> bool:
        return cell in self.blocks and self.blocks[cell].kind.needed
