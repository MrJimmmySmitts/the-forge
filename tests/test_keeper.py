"""Tests for the keeper: a finished game noted, the words, and what the screens are given."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from records_help import bests, book, top

from theforge.classic import Bricks
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.keeper import Keeper
from theforge.ledger import note
from theforge.modes import CLASSIC, FORGE
from theforge.palette import DARK
from theforge.progress import STEP, TOP, Progress, xp_for
from theforge.save import NAME, Save, read
from theforge.spec import SPEC
from theforge.words import finished_text, rack_lines, smith_text


def forge_with(score: int, *blades: Grade) -> Forge:
    game = Forge(1)
    game.score = score
    game.blades += blades
    return game


class LedgerTests(unittest.TestCase):
    def test_a_game_notes_its_score_blades_and_experience(self) -> None:
        save = Save()
        done = note(save, FORGE, forge_with(120, Grade.FINE, Grade.MASTERWORK))
        self.assertTrue(done.new_best)
        self.assertEqual((done.xp, save.xp), (9, 9))
        self.assertEqual(bests(save), {FORGE: 120})
        self.assertEqual(save.played, {FORGE: 1})
        self.assertEqual(save.blades, {Grade.FINE: 1, Grade.MASTERWORK: 1})
        again = note(save, FORGE, forge_with(50, Grade.MASTERWORK))
        self.assertFalse(again.new_best)
        self.assertEqual(again.best_before, 120)
        self.assertTrue(again.levelled, "past 10 XP: level 2")
        self.assertEqual(save.blades[Grade.MASTERWORK], 2)

    def test_the_classic_teaches_nothing(self) -> None:
        save = Save()
        game = Bricks(1)
        game.score = 300
        done = note(save, CLASSIC, game)
        self.assertEqual((done.xp, done.blades, save.xp), (0, (), 0))
        self.assertEqual(bests(save), {CLASSIC: 300})


class WordsTests(unittest.TestCase):
    def test_what_a_finished_game_says(self) -> None:
        save = Save(xp=STEP - 1)
        first = finished_text(note(save, FORGE, forge_with(80, Grade.PLAIN)))
        self.assertEqual(first, "New best: 80! 1 blade, +2 XP. The smith reached level 2!")
        later = finished_text(note(save, FORGE, forge_with(10)))
        self.assertEqual(later, "Game over: 10. Your best is 80.")

    def test_the_smith_and_the_rack(self) -> None:
        self.assertEqual(smith_text(Progress(STEP + 3)), f"Smith 2 · 3/{2 * STEP} XP")
        self.assertIn("the most", smith_text(Progress(xp_for(TOP))))
        lines = rack_lines(Save(records=book({FORGE: 5}), blades={Grade.FINE: 2}))
        self.assertEqual(lines[0], "Masterwork: 0")
        self.assertIn("Fine: 2", lines)
        self.assertIn("Blades in all: 2", lines)
        self.assertIn("Best at the forge: 5", lines)


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        self.told: list[str] = []
        self.changes = 0

        def changed() -> None:
            self.changes += 1

        self.keeper = Keeper(self.path, DARK, self.told.append, changed)

    def test_it_gives_the_screens_the_smith_the_mode_and_the_best(self) -> None:
        self.assertEqual(self.keeper.player(SPEC).level, 1)
        self.assertEqual(self.keeper.variant(SPEC), FORGE)
        self.assertEqual(self.keeper.records(SPEC, FORGE).entries, (), "nothing played yet")
        self.assertIs(self.keeper.colours, DARK)
        self.assertIsNone(self.keeper.prize_earned(SPEC), "no prizes on its own")

    def test_a_mode_picked_is_remembered_and_a_strange_one_is_not(self) -> None:
        self.keeper.remember_variant(SPEC, CLASSIC)
        self.assertEqual(read(self.path).mode, CLASSIC)
        self.keeper.remember_variant(SPEC, "tetris")
        self.assertEqual(read(self.path).mode, CLASSIC)

    def test_a_finished_game_is_written_at_once_and_said(self) -> None:
        said = self.keeper.finished(SPEC, forge_with(200, *[Grade.MASTERWORK] * 2), FORGE)
        self.assertIn("New best: 200!", said)
        self.assertIn("level 2", said)
        self.assertEqual(self.changes, 1)
        self.assertEqual(bests(read(self.path)), {FORGE: 200})
        self.assertEqual(self.keeper.player(SPEC).level, 2, "the smith grew")
        self.assertEqual(top(self.keeper.records(SPEC, FORGE)), 200)
        self.keeper.say("hello")
        self.assertEqual(self.told, ["hello"])

    def test_a_damaged_save_is_said_and_set_aside(self) -> None:
        self.path.write_text("{oops", encoding="utf-8")
        Keeper(self.path, DARK, self.told.append)
        self.assertIn("damaged", self.told[-1])


if __name__ == "__main__":
    unittest.main()
