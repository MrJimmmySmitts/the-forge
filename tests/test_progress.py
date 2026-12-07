"""Tests for the smith's progress: experience from blades, and levels."""

from __future__ import annotations

import unittest

from theforge.forge.blade import Grade
from theforge.forge.stats import MOST, for_level
from theforge.progress import STEP, TOP, XP, Progress, earned, level_for, xp_for


class ProgressTests(unittest.TestCase):
    def test_a_better_blade_teaches_more(self) -> None:
        grades = list(Grade)
        self.assertEqual([XP[grade] for grade in grades], sorted(XP[grade] for grade in grades))
        self.assertEqual(earned([Grade.SCRAP, Grade.FINE, Grade.FINE]), 7)
        self.assertEqual(earned([]), 0)

    def test_each_level_takes_a_step_more_than_the_last(self) -> None:
        self.assertEqual(
            [xp_for(level) for level in (0, 1, 2, 3, 4)], [0, 0, STEP, 3 * STEP, 6 * STEP]
        )
        self.assertEqual(level_for(0), 1)
        self.assertEqual(level_for(STEP - 1), 1)
        self.assertEqual(level_for(STEP), 2)
        self.assertEqual(level_for(3 * STEP), 3)

    def test_the_top_is_every_stat_at_its_most(self) -> None:
        self.assertEqual(TOP, 1 + sum(MOST.values()))
        self.assertEqual(level_for(10**9), TOP)
        self.assertEqual(xp_for(TOP + 5), xp_for(TOP))
        top = for_level(TOP)
        self.assertTrue(all(getattr(top, name) == most for name, most in MOST.items()))

    def test_how_far_into_the_next_level(self) -> None:
        progress = Progress(STEP + 4)
        self.assertEqual(progress.level, 2)
        self.assertEqual(progress.into, (4, 2 * STEP))
        self.assertFalse(progress.top)
        at_top = Progress(xp_for(TOP))
        self.assertTrue(at_top.top)
        self.assertEqual(at_top.into, (0, 0))


if __name__ == "__main__":
    unittest.main()
