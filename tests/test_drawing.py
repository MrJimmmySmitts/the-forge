"""The forge on screen: its colours and marks, the lines above and below, and what's worn."""

from __future__ import annotations

import unittest
from dataclasses import replace
from typing import Any, cast

from ballkit.maps import WallMap
from ballkit.worn import PLAIN, Worn
from sketches import Recorder
from sketchkit.palette import Palette
from sketchkit.sketch import Sketch

from theforge.classic import COLOURS, Bricks
from theforge.drawing import classic, draw
from theforge.drawing.forge import HEAT_WORDS, LOOK
from theforge.forge.blade import Grade
from theforge.forge.blocks import CAST, IRON
from theforge.forge.commissions import HANDMADE
from theforge.forge.game import Forge
from theforge.forge.stats import SmithStats, for_level
from theforge.modes import CLASSIC, FORGE, MODES, fine_blades, make
from theforge.palette import DARK, GRADE_COLOURS, LIGHT, grade_colour
from theforge.smith import Smith

WORN = Worn("#111111", "#222222", "#333333", "#444444", "#555555", "#666666")


def drawn(game: Bricks | Forge, colours: Palette = LIGHT) -> Recorder:
    sketch = Recorder(colours)
    draw(cast(Sketch, sketch), game)
    return sketch


def every_kind(stats: SmithStats | None = None) -> Forge:
    """Return a forge whose wall has one of every kind, the ball served."""
    wall = "".join(kind.mark for kind in CAST) + "i"
    game = Forge(1, stats, commissions=[WallMap("All", (wall, "iiiiiiii"))])
    game.start()
    game.launch()
    return game


def used(sketch: Recorder) -> set[Any]:
    """Return every word and colour given to ``sketch``."""
    return {
        value
        for _, args, how in sketch.marks
        for value in (*args, *how.values())
        if isinstance(value, str)
    }


class DrawingTests(unittest.TestCase):
    def test_every_kind_has_its_letter_and_a_colour_of_its_own(self) -> None:
        for colours in (LIGHT, DARK):
            sketch = drawn(every_kind(), colours)
            letters = {kind.mark for kind in CAST if kind != IRON}
            self.assertLessEqual(letters, set(sketch.words()))
            self.assertNotIn("i", sketch.words(), "plain iron is plain")
            shades = {LOOK.colour(kind, colours) for kind in CAST}
            self.assertEqual(len(shades), len(CAST))
            self.assertLessEqual(shades, used(sketch))

    def test_the_lines_say_the_blade_so_far(self) -> None:
        game = Forge(1)
        words = drawn(game).words()
        for said in (f"1. {HANDMADE[0].name}", "Fine · 50", "Cold", "Quench ×3",
                     SmithStats().summary):  # fmt: skip
            self.assertIn(said, words)
        self.assertFalse([word for word in words if word.startswith("Last blade")])
        game.blades += [Grade.SCRAP, Grade.SUPERIOR]
        game.start()
        game.launch()
        game.warming.held = game.warming.every * 2
        game.warming.vents = 1
        game.quality = 81.6
        words = drawn(game).words()
        for said in ("Last blade: Superior", "Masterwork · 82", "Hot", "Quench ×1"):
            self.assertIn(said, words)

    def test_the_quality_is_a_bar_in_its_grades_colour(self) -> None:
        game = Forge(1)
        game.quality = 80.0
        colour = grade_colour(Grade.MASTERWORK, LIGHT)
        sketch = drawn(game)
        bars = [args for kind, args, how in sketch.marks if colour in how.values() and args]
        self.assertTrue(any(abs(args[2] - 0.8 * 9) < 1e-6 for args in bars if len(args) > 3))

    def test_the_ball_shows_its_heat(self) -> None:
        game = every_kind()
        shades = []
        for heat, word in enumerate(HEAT_WORDS):
            game.warming.held = game.warming.every * heat
            sketch = drawn(game)
            ball = sketch.how("circle")[-1]
            shades.append(ball["fill"])
            self.assertIn(word, sketch.words())
        self.assertEqual(shades[:3], [LIGHT.text, LIGHT.amber, LIGHT.red])
        self.assertEqual(len(set(shades)), 4)
        self.assertEqual(ball["line"], LIGHT.red, "white hot is ringed")

    def test_the_classic_says_which_wall_and_when_its_won(self) -> None:
        game = Bricks(1)
        sketch = drawn(game)
        self.assertEqual(sketch.words(), ["Wall 1 of 2"], "nothing on the bricks")
        shades = {classic.LOOK.colour(kind, LIGHT) for kind in COLOURS}
        self.assertEqual(len(shades), 4)
        self.assertLessEqual(shades, used(sketch))
        game.start()
        game.next_wall()
        self.assertIn("Wall 2 of 2", drawn(game).words())
        game.next_wall()
        self.assertIn("Both walls cleared!", drawn(game).words())


class WornTests(unittest.TestCase):
    def test_both_modes_draw_in_what_is_worn(self) -> None:
        for key in (FORGE, CLASSIC):
            with self.subTest(key):
                game = make(1, key, Smith(1, WORN))
                game.start()
                game.launch()
                while not list(game.flashes):
                    game.step()
                seen = used(drawn(game))
                for part in ("ball", "paddle", "trail", "shatter"):
                    self.assertIn(getattr(WORN, part), seen, part)
        self.assertIs(make(1, FORGE).worn, PLAIN)


class GradeColourTests(unittest.TestCase):
    def test_each_grade_has_its_own_colour_on_either_theme(self) -> None:
        for theme in (LIGHT, DARK):
            colours = {grade_colour(grade, theme) for grade in Grade}
            self.assertEqual(len(colours), len(Grade), theme.name)

    def test_a_theme_not_named_light_gets_the_dark_colours(self) -> None:
        other = replace(LIGHT, name="midnight")
        self.assertEqual(grade_colour(Grade.FINE, other), GRADE_COLOURS["dark"][Grade.FINE])


class ModeTests(unittest.TestCase):
    def test_the_fine_blades_or_better(self) -> None:
        game = Forge(1)
        self.assertEqual(fine_blades(game), 0)
        game.blades += [Grade.SCRAP, Grade.PLAIN, Grade.FINE, Grade.MASTERWORK]
        self.assertEqual(fine_blades(game), 2)
        self.assertEqual(fine_blades(Bricks(1)), 0, "the classic makes none")

    def test_classic_and_forge(self) -> None:
        self.assertEqual([key for key, _ in MODES], [FORGE, CLASSIC], "the forge first")
        made = make(1, FORGE, Smith(4))
        assert isinstance(made, Forge)
        self.assertEqual(made.stats, for_level(4), "the level gives the smith their stats")
        for key in ("", "anything else"):
            self.assertIsInstance(make(1, key), Forge)
        self.assertIsInstance(make(1, CLASSIC, Smith(4)), Bricks)


if __name__ == "__main__":
    unittest.main()
