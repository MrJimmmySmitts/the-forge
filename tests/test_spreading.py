"""Tests for what spreads through a wall: cracks, rust, and room for a new kind."""

from __future__ import annotations

import random
import unittest
from unittest import mock

from theforge.court import Brick
from theforge.forge import spreading
from theforge.forge.blocks import Block, Kind
from theforge.forge.spreading import RUST_STEPS, SPREADERS, Spreader, Spreading
from theforge.forge.stats import SmithStats


def wall(*rows: str) -> dict[Brick, Block]:
    """Return the blocks in a map of ``rows``."""
    found = {}
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            kind = Kind.from_char(char)
            if kind is not None:
                found[x, y] = Block(kind)
    return found


def spread_of(blocks: dict[Brick, Block]) -> str:
    """Return the top row's kinds, as a map."""
    return "".join(block.kind.char for (_, y), block in sorted(blocks.items()) if y == 0)


class SpreadingTests(unittest.TestCase):
    def test_a_break_runs_a_crack_but_leaves_rust_where_it_is(self) -> None:
        for char, after in (("x", "x"), ("r", "i"), ("i", "i")):
            blocks = wall(char + "i")
            spread = Spreading(blocks, random.Random(1))
            kind = blocks.pop((0, 0)).kind
            spread.broken((0, 0), kind)
            self.assertEqual(spread_of(blocks), after, char)

    def test_time_spreads_rust_but_not_cracks_one_block_at_a_time(self) -> None:
        for char, after in (("r", ["rii", "rri", "rrr"]), ("x", ["xii"] * 3)):
            blocks = wall(char + "ii")
            spread = Spreading(blocks, random.Random(1))
            seen = [spread_of(blocks)]
            for _ in range(2):
                for _ in range(RUST_STEPS - 1):
                    spread.passed()
                self.assertEqual(spread_of(blocks), seen[-1], "not yet")
                spread.passed()
                seen.append(spread_of(blocks))
            self.assertEqual(seen, after)

    def test_each_wall_waits_afresh(self) -> None:
        first = Spreading(wall("ri"), random.Random(1))
        for _ in range(RUST_STEPS - 1):
            first.passed()
        blocks = wall("ri")
        Spreading(blocks, random.Random(1)).passed()
        self.assertEqual(spread_of(blocks), "ri")

    def test_a_choice_stands_until_its_block_is_gone(self) -> None:
        blocks = wall("iri", "iii")
        spread = Spreading(blocks, random.Random(3))
        target = spread.going[1, 0]
        other = next(at for at in ((0, 0), (2, 0), (1, 1)) if at != target)
        del blocks[other]
        spread.broken(other, Kind.IRON)
        self.assertEqual(spread.going[1, 0], target)
        del blocks[target]
        spread.broken(target, Kind.IRON)
        self.assertNotIn(spread.going[1, 0], (target, other))

    def test_a_new_kind_is_a_class_and_a_place_in_the_list(self) -> None:
        class Creep(Spreader):
            kind = Kind.SLAG

            def seen(self, stats: SmithStats) -> bool:
                return True

            def broken(self, wall: Spreading, kind: Kind, target: Brick | None) -> None:
                wall.spread(self.kind)  # at any break

        with mock.patch.object(spreading, "SPREADERS", (*SPREADERS, Creep)):
            blocks = wall("sio")
            spread = Spreading(blocks, random.Random(1))
            self.assertEqual(spread.seen(SmithStats()), [(1, 0)])
            del blocks[2, 0]
            spread.broken((2, 0), Kind.ORE)
        self.assertEqual(spread_of(blocks), "ss")


if __name__ == "__main__":
    unittest.main()
