"""The forge's own rules: the smith's stats, the cast, the blade, the commissions and the heat."""

from __future__ import annotations

import random
import unittest

from arcadekit.core import STEP, STEPS_A_SECOND, Control, replay
from arcadekit.vector import Vec
from ballkit.blocks import Block
from ballkit.maps import WallMap, read

from theforge.court import BALLS, COLUMNS, GRID, HEIGHT, PADDLE_WIDTH
from theforge.forge.blade import START, Grade, grade_of, tempered
from theforge.forge.blocks import ANVIL, CARBON, CAST, CRACK, FLUX, IRON, ORE, RUST, SLAG, Metal
from theforge.forge.commissions import HANDMADE, ITEMS, LONGEST_ANVIL, ordered
from theforge.forge.game import QUENCHES, Forge
from theforge.forge.stats import MOST, ORDER, SmithStats, for_level

Cell = tuple[int, int]


def forge(*wall: str, stats: SmithStats | None = None) -> Forge:
    """Return a run with ``wall`` for its first commission, the ball in play well below it."""
    game = Forge(1, stats, commissions=[WallMap("Test", wall)])
    game.start()
    hold(game)
    return game


def hold(game: Forge) -> None:
    """Put the ball in play where it meets nothing for a while."""
    game.launch()
    game.ball.position, game.ball.velocity = Vec(14, 24), Vec(0.0001, -0.0001)


def shoot(game: Forge, cell: Cell, heat: int = 0) -> None:
    """Send the ball straight up into the block at ``cell``, from just under it, at ``heat``."""
    hold(game)
    game.warming.held = heat * game.warming.every
    box = GRID.box(cell)
    game.ball.position = Vec(box.centre.x, box.bottom + 0.45)
    game.ball.velocity = Vec(0, -15 * STEP)
    game.step()
    if not game.serving:
        hold(game)


def wait(game: Forge, seconds: float) -> None:
    """Pass ``seconds`` with the ball in play, touching nothing."""
    for _ in range(round(seconds * STEPS_A_SECOND)):
        hold(game)
        game.step()


def tap(game: Forge, control: Control) -> None:
    game.press(control)
    game.release(control)


def kinds(game: Forge) -> dict[Cell, Metal]:
    return {cell: block.kind for cell, block in game.wall.blocks.items()}


class StatsTests(unittest.TestCase):
    def test_level_one_is_the_plain_smith(self) -> None:
        plain = for_level(1)
        self.assertEqual(plain, SmithStats())
        self.assertEqual(for_level(0), plain)
        self.assertEqual((plain.damage, plain.paddle_width, plain.balls), (1, PADDLE_WIDTH, BALLS))
        self.assertEqual(plain.heat_seconds, 2.0)
        self.assertFalse(plain.sees_rust or plain.sees_cracks)
        self.assertIn("the plain smith", plain.summary)

    def test_each_level_raises_the_next_stat(self) -> None:
        self.assertEqual(for_level(3), SmithStats(arm=1, grip=1, level=3))
        self.assertEqual(for_level(3).summary, "Level 3: Arm +1 · Grip +1")
        top = for_level(99)
        self.assertEqual({name: getattr(top, name) for name in ORDER}, MOST)
        self.assertEqual((top.damage, top.paddle_width, top.heat_seconds), (3, 5.6, 3.0))
        self.assertEqual(top.balls, BALLS + 2)
        self.assertTrue(top.sees_rust and top.sees_cracks)


class CastTests(unittest.TestCase):
    def test_the_cast(self) -> None:
        self.assertEqual(
            [(k.mark, k.name, k.health, k.quality, k.points, k.optional) for k in CAST],
            [("i", "Plain iron", 1, 0, 1, False), ("o", "Pure ore", 1, 3, 2, False),
             ("C", "Carbon", 3, 8, 5, False), ("f", "Flux", 1, 2, 2, False),
             ("s", "Slag", 1, -5, 1, True),
             ("x", "Crack", 1, -3, 1, True), ("r", "Rust", 1, -4, 1, True),
             ("#", "Anvil stone", None, 0, 0, False)],
        )  # fmt: skip
        self.assertEqual([kind for kind in CAST if kind.needed], [IRON, ORE, CARBON, FLUX])


class BladeTests(unittest.TestCase):
    def test_grades_by_quality(self) -> None:
        for quality, grade in (
            (0, Grade.SCRAP), (19.9, Grade.SCRAP), (20, Grade.PLAIN), (START, Grade.FINE),
            (60, Grade.SUPERIOR), (79, Grade.SUPERIOR), (80, Grade.MASTERWORK),
        ):  # fmt: skip
            self.assertIs(grade_of(quality), grade)
        self.assertEqual([grade.bonus for grade in Grade], [0, 10, 25, 50, 100])

    def test_heat_multiplies_good_and_bad_and_quality_stays_in_bounds(self) -> None:
        self.assertEqual([tempered(50, 4, heat) for heat in range(4)], [54, 56, 58, 62])
        self.assertEqual(tempered(50, -4, 3), 38)
        self.assertEqual(tempered(98, 8, 3), 100)
        self.assertEqual(tempered(2, -5, 2), 0)


class CommissionTests(unittest.TestCase):
    def test_the_handmade_walls_bring_in_the_cast_one_kind_at_a_time(self) -> None:
        seen: set[Metal] = {IRON}
        brought = []
        for commission in HANDMADE:
            there = {block.kind for block in read(commission, CAST, GRID).values()}
            brought.append(there - seen)
            seen |= there
        self.assertEqual(brought, [{ORE}, {SLAG}, {CARBON, ANVIL}, {CRACK}, {RUST}, {FLUX}])

    def test_made_up_walls_grow_harder_and_never_shut_a_block_in(self) -> None:
        first = ordered(0, random.Random(1))
        self.assertEqual(first, ordered(0, random.Random(1)), "seeded")
        self.assertIn(first.name.removeprefix("A "), ITEMS)
        there: dict[int, set[Metal]] = {}
        for depth in range(12):
            for seed in range(20):
                wall = ordered(depth, random.Random(seed))
                blocks = read(wall, CAST, GRID)
                there.setdefault(depth, set()).update(b.kind for b in blocks.values())
                for line in wall.rows:
                    self.assertEqual(len(line), COLUMNS)
                    runs = "".join(ch if ch == "#" else " " for ch in line).split()
                    self.assertLessEqual(len(runs), 1, line)
                    self.assertTrue(all(len(run) <= LONGEST_ANVIL for run in runs), line)
        self.assertEqual(set(CAST) - there[0], {CRACK, RUST})
        self.assertEqual(set(CAST) - there[1], {RUST})
        self.assertEqual(set(CAST) - there[2], set())
        deep = [len(ordered(depth, random.Random(1)).rows) for depth in (0, 2, 7, 8, 99)]
        self.assertEqual(deep, [6, 7, 9, 10, 10])


class ForgeTests(unittest.TestCase):
    def test_a_run_starts_at_the_first_commission(self) -> None:
        game = Forge(1)
        self.assertEqual(game.commission, HANDMADE[0])
        self.assertEqual((game.quality, game.grade, game.heat), (START, Grade.FINE, 0))
        self.assertEqual(game.warming.vents, QUENCHES)
        self.assertTrue(game.serving)

    def test_the_level_gives_the_paddle_the_balls_the_arm_and_the_temper(self) -> None:
        game = Forge(1, for_level(99))
        self.assertEqual((game.paddle.width, game.balls, game.damage), (5.6, BALLS + 2, 3))
        game.start()
        wait(game, 2.9)
        self.assertEqual(game.heat, 0)
        wait(game, 0.2)
        self.assertEqual(game.heat, 1)

    def test_breaking_moves_the_quality_by_the_heat(self) -> None:
        game = forge("oos", "iii", "   i")
        for cell in ((0, 1), (1, 1), (2, 1)):
            del game.wall.blocks[cell]
        shoot(game, (0, 0))
        self.assertEqual(game.quality, START + 3)
        shoot(game, (1, 0), heat=3)
        self.assertEqual(game.quality, START + 3 + 9)
        shoot(game, (2, 0), heat=3)
        self.assertEqual(game.quality, START + 3 + 9 - 15)
        self.assertEqual(game.score, 2 + 2 + 1)

    def test_carbon_takes_hits_and_arm_takes_fewer(self) -> None:
        for arm, hits in ((0, 3), (1, 2), (2, 1)):
            game = forge("C i", stats=SmithStats(arm=arm))
            for _ in range(hits):
                self.assertIn((0, 0), game.wall.blocks)
                shoot(game, (0, 0))
            self.assertNotIn((0, 0), game.wall.blocks, f"arm {arm}")

    def test_heat_builds_off_the_paddle_and_cools_on_it(self) -> None:
        game = forge("i")
        for heat in (1, 2, 3, 3):
            wait(game, 2.0)
            self.assertEqual(game.heat, heat)
        game.ball.position, game.ball.velocity = Vec(game.paddle.x, 32.6), Vec(0, 0.2)
        game.step()
        self.assertLess(game.ball.velocity.y, 0, "off the paddle")
        self.assertEqual(game.heat, 0)

    def test_quench_cools_a_warm_ball_three_times_a_wall(self) -> None:
        game = Forge(1)
        tap(game, Control.DOWN)
        self.assertTrue(game.serving, "it doesn't serve")
        self.assertEqual(game.warming.vents, 3, "nor cool a waiting ball")
        hold(game)
        tap(game, Control.DOWN)
        self.assertEqual(game.warming.vents, 3, "a cold ball isn't quenched")
        for left in (2, 1, 0):
            game.warming.held = 2 * game.warming.every
            tap(game, Control.DOWN)
            self.assertEqual((game.heat, game.warming.vents), (0, left))
        game.warming.held = 2 * game.warming.every
        tap(game, Control.DOWN)
        self.assertEqual(game.heat, 2, "none left")

    def test_a_lost_ball_leaves_the_next_cold(self) -> None:
        game = forge("i")
        game.warming.held = 3 * game.warming.every
        game.ball.position, game.ball.velocity = Vec(1, HEIGHT + 5), Vec(0, 1)
        game.step()
        self.assertEqual((game.serving, game.heat, game.balls), (True, 0, BALLS - 1))
        tap(game, Control.DOWN)
        self.assertEqual(game.warming.vents, 3, "nothing to quench while it waits")
        game.launch()
        self.assertEqual(game.heat, 0)

    def test_a_finished_blade_gives_its_bonus_and_the_next_begins(self) -> None:
        game = Forge(1, commissions=[WallMap("One", ("i s#",)), WallMap("Two", ("i",))])
        game.start()
        game.quality = 81.0
        game.warming.vents = 1
        shoot(game, (0, 0))
        self.assertEqual(game.blades, [Grade.MASTERWORK])
        self.assertEqual(game.score, 1 + 100)
        self.assertEqual((game.number, game.commission.name), (2, "Two"))
        self.assertEqual((game.quality, game.warming.vents, game.serving), (START, 3, True))

    def test_after_the_handmade_walls_come_made_up_ones(self) -> None:
        game = Forge(3)
        for _ in range(len(HANDMADE)):
            game.next_wall()
        self.assertEqual(game.number, len(HANDMADE) + 1)
        self.assertNotIn(game.commission, HANDMADE)
        self.assertEqual(len(game.commission.rows), 6, "the first of them")

    def test_a_crack_runs_when_broken_and_only_a_crack(self) -> None:
        for mark, after in (("x", CRACK), ("r", IRON), ("s", IRON)):
            game = forge(mark + "i   i")
            shoot(game, (0, 0))
            self.assertEqual(kinds(game), {(1, 0): after, (5, 0): IRON}, mark)

    def test_rust_left_alone_spreads_every_six_seconds(self) -> None:
        game = forge("riix", "###i")
        wait(game, 5.95)
        self.assertIs(kinds(game)[1, 0], IRON)
        wait(game, 0.1)
        self.assertIs(kinds(game)[1, 0], RUST)
        self.assertIs(kinds(game)[2, 0], IRON)
        wait(game, 6)
        self.assertIs(kinds(game)[2, 0], RUST)
        self.assertIs(kinds(game)[3, 1], IRON, "a crack left alone doesn't run")

    def test_slag_and_anvil_stone_dont_rust(self) -> None:
        game = forge("rs#", "#", "i")
        wait(game, 7)
        self.assertEqual((kinds(game)[1, 0], kinds(game)[0, 1]), (SLAG, ANVIL))

    def test_flux_cleans_what_is_beside_it_into_iron(self) -> None:
        for mark in "sxr":
            game = forge(f" {mark}  i", f"{mark}f{mark}{mark}", stats=SmithStats(eye=2))
            shoot(game, (1, 1))
            self.assertEqual(kinds(game), {(1, 0): IRON, (0, 1): IRON, (2, 1): IRON, (4, 0): IRON,
                                           (3, 1): CAST.marked(mark)}, mark)  # fmt: skip
            self.assertEqual((game.quality, game.score), (START + 2, 2), "only the flux's own")

    def test_flux_leaves_the_good_blocks_and_the_anvil_alone(self) -> None:
        game = forge("oC", "f#")
        shoot(game, (0, 1))
        self.assertEqual(kinds(game), {(0, 0): ORE, (1, 0): CARBON, (1, 1): ANVIL})

    def test_iron_cleaned_from_slag_has_to_go_too(self) -> None:
        game = Forge(1, commissions=[WallMap("One", ("sf",)), WallMap("Two", ("i",))])
        game.start()
        shoot(game, (1, 0))
        self.assertEqual((game.number, game.blades), (1, []))
        shoot(game, (0, 0))
        self.assertEqual((game.number, len(game.blades)), (2, 1))

    def test_eye_shows_where_rust_and_cracks_go(self) -> None:
        for eye, seen in ((0, []), (1, [(1, 0)]), (2, [(1, 0), (1, 2)])):
            game = forge("ri", "##", "xi", stats=SmithStats(eye=eye))
            self.assertEqual(game.foreseen(), seen)

    def test_a_run_ends_with_the_last_ball(self) -> None:
        game = forge("i")
        game.balls = 1
        game.ball.position, game.ball.velocity = Vec(1, HEIGHT + 5), Vec(0, 1)
        game.step()
        self.assertTrue(game.over)
        self.assertFalse(game.won)

    def test_a_run_replays_exactly(self) -> None:
        live = Forge(5, for_level(4))
        for tick in range(6000):
            if tick % 173 == 0:
                tap(live, (Control.UP, Control.LEFT, Control.DOWN, Control.RIGHT)[tick // 173 % 4])
            live.step()
        again = replay(lambda seed: Forge(seed, for_level(4)), 5, live.inputs, live.ticks)
        self.assertGreater(live.score, 0)
        blocks: dict[Cell, Block[Metal]] = live.wall.blocks
        self.assertEqual(again.wall.blocks, blocks)
        self.assertEqual(
            (again.score, again.quality, again.number, again.balls),
            (live.score, live.quality, live.number, live.balls),
        )


if __name__ == "__main__":
    unittest.main()
