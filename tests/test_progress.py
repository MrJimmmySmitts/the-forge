"""What's kept between games: the smith's level, the blades and records; a hostile save refused."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from alloengine.keeper import Keeper

from theforge.app import APP
from theforge.classic import Bricks
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import MOST, for_level
from theforge.modes import CLASSIC, FORGE
from theforge.palette import DARK
from theforge.progress import LEVELS
from theforge.spec import SPEC


def entry(score: int) -> dict[str, object]:
    return {"score": score, "seconds": 61.5, "won": False, "at": "2026-12-20T10:00:00+00:00"}


OLD = {
    "version": 1,
    "xp": 37,
    "mode": "classic",
    "records": {"forge": {"ranking": "highest", "entries": [entry(1200), entry(77)]}},
    "played": {"forge": 9, "classic": 1},
    "blades": {"scrap": 2, "masterwork": 5},
}
"""A save as version 0.4.0 wrote it."""

OLDER = {"version": 1, "xp": 12, "mode": "forge", "best": {"forge": 340}, "played": {"forge": 2}}
"""One from before the top 10s."""


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []

    def keeper(self) -> Keeper:
        return APP.make_host(self.path, DARK, self.said.append, lambda: None)

    def best(self, mode: str) -> int:
        top = self.keeper().records(SPEC, mode).best
        return top.score if top else 0

    @staticmethod
    def made(score: int, *blades: Grade) -> Forge:
        game = Forge(1)
        game.score = score
        game.blades += blades
        return game

    def test_a_new_smith(self) -> None:
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Smith 1 · 0/10 XP")
        self.assertEqual(keeper.variant(SPEC), FORGE)
        self.assertEqual(keeper.player(SPEC).level, 1)
        self.assertEqual(self.said, [])

    def test_a_game_is_noted_and_its_blades_teach(self) -> None:
        said = self.keeper().finished(SPEC, self.made(1200, *[Grade.MASTERWORK] * 2), FORGE)
        self.assertEqual(said, "New best: 1,200! 2 blades, +12 XP. The smith reached level 2!")
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Smith 2 · 2/20 XP", "written at once")
        self.assertEqual(json.loads(self.path.read_text("utf-8"))["played"], {FORGE: 1})
        said = keeper.finished(SPEC, self.made(10, Grade.PLAIN), FORGE)
        self.assertEqual(said, "Game over: 10. Your best is 1,200. 1 blade, +2 XP.")
        self.assertEqual(keeper.finished(SPEC, self.made(0), FORGE),
                         "Game over: 0. Your best is 1,200.")  # fmt: skip
        self.assertEqual(list(keeper.lines()), [
            "Masterwork: 2", "Superior: 0", "Fine: 0", "Plain: 1", "Scrap: 0",
            "Blades in all: 3", "Best at the forge: 1,200", "Best at the classic: 0",
        ])  # fmt: skip

    def test_the_same_again_is_no_new_best(self) -> None:
        self.keeper().finished(SPEC, self.made(50), FORGE)
        said = self.keeper().finished(SPEC, self.made(50), FORGE)
        self.assertEqual(said, "Game over: 50. Your best is 50.")

    def test_a_better_blade_teaches_more(self) -> None:
        for grade, xp in zip(Grade, (1, 2, 3, 4, 6), strict=True):
            self.path.unlink(missing_ok=True)
            said = self.keeper().finished(SPEC, self.made(1, grade), FORGE)
            self.assertIn(f"+{xp} XP", said)

    def test_the_classic_teaches_nothing(self) -> None:
        game = Bricks(1)
        game.score = 300
        self.assertEqual(self.keeper().finished(SPEC, game, CLASSIC), "New best: 300!")
        self.assertEqual(self.keeper().level_text(), "Smith 1 · 0/10 XP")
        self.assertEqual((self.best(CLASSIC), self.best(FORGE)), (300, 0))

    def test_the_mode_picked_is_remembered_and_a_strange_one_isnt(self) -> None:
        self.keeper().remember_variant(SPEC, CLASSIC)
        self.keeper().remember_variant(SPEC, "tetris")
        self.assertEqual(self.keeper().variant(SPEC), CLASSIC)

    def test_a_save_from_before_still_opens_and_is_kept_as_it_was(self) -> None:
        self.path.write_text(json.dumps(OLD), "utf-8")
        keeper = self.keeper()
        self.assertEqual(self.said, [])
        self.assertEqual(keeper.level_text(), "Smith 3 · 7/30 XP")
        self.assertEqual(keeper.variant(SPEC), CLASSIC)
        self.assertEqual([e.score for e in keeper.records(SPEC, FORGE).entries], [1200, 77])
        self.assertIn("Masterwork: 5", list(keeper.lines()))
        self.assertEqual(keeper.save.to_dict(), OLD)

    def test_a_best_from_before_the_records_is_the_first_of_them(self) -> None:
        self.path.write_text(json.dumps(OLDER), "utf-8")
        self.assertEqual((self.best(FORGE), self.best(CLASSIC)), (340, 0))
        self.assertEqual(self.said, [])

    def test_a_hostile_save_is_put_aside_and_the_smith_starts_afresh(self) -> None:
        hostile: tuple[object, ...] = (
            [], "save", {"version": 2}, {"version": 1, "xp": -1}, {"version": 1, "xp": 10**13},
            {"version": 1, "xp": True}, {"version": 1, "mode": "'; DROP TABLE saves; --"},
            {"version": 1, "played": {"tetris": 3}}, {"version": 1, "blades": {"mythic": 1}},
            {"version": 1, "blades": {"fine": "lots"}}, {"version": 1, "best": {"tetris": 1}},
            {"version": 1, "records": {"tetris": []}}, {"version": 1, "records": "fast"},
            {"version": 1, "pad": "x" * 2_000_000},
        )  # fmt: skip
        for bad in hostile:
            with self.subTest(bad=str(bad)[:50]):
                self.said.clear()
                self.path.write_text(json.dumps(bad), "utf-8")
                self.assertEqual(self.keeper().level_text(), "Smith 1 · 0/10 XP")
                self.assertTrue(self.said, "it says so")
                self.assertIn("damaged", self.said[0])
                self.assertTrue(self.said[0].endswith("so the smith starts afresh."))
                self.assertTrue(self.path.with_name("save.json.damaged").exists())

    def test_the_last_level_has_every_stat_at_its_most(self) -> None:
        self.assertEqual(LEVELS.top, 11)
        top = for_level(LEVELS.top)
        self.assertTrue(all(getattr(top, name) == most for name, most in MOST.items()))
        for xp, says in ((549, "Smith 10 · 99/100 XP"), (550, "Smith 11 · the most a smith grows"),
                         (10**6, "Smith 11 · the most a smith grows")):  # fmt: skip
            self.path.write_text(json.dumps({"version": 1, "xp": xp}), "utf-8")
            self.assertEqual(self.keeper().level_text(), says)

    def test_where_it_is_kept(self) -> None:
        with mock.patch.dict(os.environ, {"THEFORGE_HOME": "elsewhere"}):
            self.assertEqual(APP.save_path(), Path("elsewhere") / "save.json")
        with mock.patch.dict(os.environ, {"THEFORGE_HOME": ""}):
            self.assertIn(APP.save_path().parent.name, ("TheForge", "theforge"), "as it was")


if __name__ == "__main__":
    unittest.main()
