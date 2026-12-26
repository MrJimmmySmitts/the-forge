"""Brick Breaker's own rules: the wall, its points, the speed-ups and the paddle that shrinks."""

from __future__ import annotations

import unittest
from collections import Counter

from arcadekit.core import STEP, STEPS_A_SECOND, Control, Phase, replay
from arcadekit.vector import Vec

from theforge.classic import GREEN, ORANGE, RED, SHRUNK_WIDTH, YELLOW, Bricks
from theforge.court import BALLS, COLUMNS, GRID, HEIGHT, PADDLE_TOP, PADDLE_WIDTH, SPEEDS, WIDTH


def served(seed: int = 1) -> Bricks:
    game = Bricks(seed)
    game.press(Control.ACTION)
    game.release(Control.ACTION)
    return game


def shoot(game: Bricks, cell: tuple[int, int]) -> None:
    """Send the ball straight up into the brick at ``cell``, from just under it."""
    game.start()
    game.launch()
    box = GRID.box(cell)
    game.ball.position = Vec(box.centre.x, box.bottom + 0.6)
    game.ball.velocity = Vec(0, -game.pace.speed * STEP)
    run(game, 0.05)


def run(game: Bricks, seconds: float) -> None:
    for _ in range(round(seconds * STEPS_A_SECOND)):
        game.step()


class WallTests(unittest.TestCase):
    def test_a_full_wall_of_four_colours(self) -> None:
        game = Bricks(1)
        rows = [game.wall.blocks[0, row].kind for row in range(8)]
        self.assertEqual(rows, [RED] * 2 + [ORANGE] * 2 + [GREEN] * 2 + [YELLOW] * 2)
        kinds = Counter(block.kind for block in game.wall.blocks.values())
        self.assertEqual(kinds, dict.fromkeys((RED, ORANGE, GREEN, YELLOW), 28))
        self.assertEqual(sum(kind.points * count for kind, count in kinds.items()) * 2, 896)
        self.assertEqual((COLUMNS, GRID.top), (14, 4.0), "with a gap above it")

    def test_it_waits_with_three_balls_the_first_on_the_paddle(self) -> None:
        game = Bricks(1)
        self.assertEqual((game.balls, game.number, game.score), (3, 1, 0))
        self.assertIs(game.phase, Phase.READY)
        self.assertEqual(game.ball.position, Vec(14.0, 32.65))
        self.assertEqual((game.paddle.width, WIDTH, HEIGHT, PADDLE_TOP), (4.0, 28.0, 36.0, 33.0))

    def test_each_colour_is_worth_its_points(self) -> None:
        for row, points in ((7, 1), (5, 3), (3, 5), (1, 7)):
            game = Bricks(1)
            for below in range(row + 1, 8):
                del game.wall.blocks[5, below]
            shoot(game, (5, row))
            self.assertEqual(game.score, points)
            self.assertNotIn((5, row), game.wall.blocks)


class GameTests(unittest.TestCase):
    def test_the_first_orange_and_the_first_red_speed_it_up(self) -> None:
        self.assertEqual(SPEEDS, (15.0, 18.5, 22.0, 25.5, 29.0))
        game = Bricks(1)
        for cell in [(c, r) for c in range(4) for r in range(4, 8)]:
            del game.wall.blocks[cell]
        for cell, speed in (((0, 3), 18.5), ((1, 3), 18.5), ((0, 2), 18.5), ((0, 1), 25.5)):
            shoot(game, cell)  # (the fourth hit is a speed-up too)
            self.assertEqual(game.pace.speed, speed, cell)
        game.pace.hits = 11
        shoot(game, (1, 2))
        self.assertEqual(game.pace.speed, 29.0, "and the twelfth")

    def test_a_green_or_a_yellow_doesnt(self) -> None:
        game = Bricks(1)
        shoot(game, (0, 7))
        shoot(game, (0, 6))
        shoot(game, (0, 5))
        self.assertEqual((game.score, game.pace.speed), (1 + 1 + 3, 15.0))

    def test_reaching_the_back_wall_shrinks_the_paddle_once(self) -> None:
        game = served()
        self.assertEqual(game.paddle.width, PADDLE_WIDTH)
        for _ in range(2):
            game.ball.position, game.ball.velocity = Vec(10, 2), Vec(0, -15 * STEP)
            run(game, 0.2)
            self.assertEqual((game.shrunk, game.paddle.width), (True, SHRUNK_WIDTH))
        self.assertEqual(SHRUNK_WIDTH, 2.0)

    def test_a_side_wall_doesnt_shrink_it(self) -> None:
        game = served()
        game.ball.position, game.ball.velocity = Vec(1, 20), Vec(-0.1, -0.08)
        run(game, 0.2)
        self.assertGreater(game.ball.velocity.x, 0, "it met the side")
        self.assertFalse(game.shrunk)

    def test_clearing_two_walls_wins(self) -> None:
        game = Bricks(1)
        for number in (1, 2):
            self.assertEqual((game.number, len(game.wall.blocks)), (number, 112))
            for cell in list(game.wall.blocks)[:-1]:
                del game.wall.blocks[cell]
            shoot(game, next(iter(game.wall.blocks)))
        self.assertTrue(game.over and game.won)

    def test_the_last_ball_lost_ends_it(self) -> None:
        game = served()
        for left in range(BALLS - 1, -1, -1):
            game.launch()
            game.ball.position, game.ball.velocity = Vec(1, HEIGHT - 1), Vec(0, 0.2)
            run(game, 0.5)
            self.assertEqual(game.balls, left)
        self.assertTrue(game.over)
        self.assertFalse(game.won)

    def test_a_game_replays_exactly(self) -> None:
        live = Bricks(42)
        live.point(9.0, 30.0)
        for tick in range(10 * STEPS_A_SECOND):
            if tick % 30 == 0:
                live.aim(live.ball.position.x, 30.0)
            live.step()
        again = replay(Bricks, 42, live.inputs, live.ticks)
        self.assertGreater(live.score, 0)
        self.assertEqual((again.score, again.wall.blocks), (live.score, live.wall.blocks))
        self.assertEqual(again.ball.position, live.ball.position)


if __name__ == "__main__":
    unittest.main()
