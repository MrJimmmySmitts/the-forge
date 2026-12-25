"""The scenes ``task record`` plays (see ``alloengine.recording``): forges of every sort.

Whole runs at every level that raises something, and whole classics, played by a hand that follows
the ball with the mouse or the keys, well or badly; every kind of block struck at every heat; walls
of cracks and rust, left to spread and broken; every grade of blade; every commission, handmade and
generated; the ball sent every way there is, and met by every part of the paddle; and all that can
be worn.
"""

from __future__ import annotations

import math
import random
import sys
from collections.abc import Iterator, Sequence
from functools import partial
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from alloengine.recording import Look, Scene
from arcadekit.core import STEP, STEPS_A_SECOND, Control
from arcadekit.vector import Vec
from sketchkit.sketch import Sketch
from test_drawing import Recorder

from theforge.classic import Bricks
from theforge.court import BRICK_HEIGHT, BRICK_WIDTH, PADDLE_TOP, WALL_TOP, WIDTH
from theforge.drawing.forge import draw_bricks
from theforge.forge.blade import HOTTEST, Grade
from theforge.forge.blocks import Block, Kind
from theforge.forge.commissions import HANDMADE, Commission
from theforge.forge.game import Forge
from theforge.forge.generate import generate
from theforge.forge.stats import SmithStats, for_level
from theforge.modes import CLASSIC, FORGE, make
from theforge.palette import DARK, LIGHT
from theforge.smith import Smith
from theforge.trim import Trim

Game = Bricks | Forge
LEVELS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 20)  # each raises a stat, up to all of them
WORN = Trim("#AA3355", "#33AA55", "#C0C0FF", "#402010", "#FF8800", "#00CCFF")
SAID_EVERY, SEEN_EVERY = 6, 120  # steps
STARTS = (Control.LEFT, Control.RIGHT, Control.UP, Control.DOWN, Control.ACTION, Control.ALT)


def state(game: Game) -> str:
    """Return all that's going on, as a player would meet it."""
    ball = game.ball
    said: list[object] = [
        game.phase.name, game.won, game.score, game.wall, game.balls, game.serving, game.target,
        game.paddle, ball.position, ball.velocity, game.hits, sorted(game.speed_ups), game.broken,
        game.breaks, game.random.getstate()[1][-1],
    ]  # fmt: skip
    if isinstance(game, Forge):
        said += [
            game.commission.name, game.quality, game.grade.key, game.heat, game.away,
            game.quenches, game.rust_in, [blade.key for blade in game.blades], game.warnings(),
            sorted(game.spread.items()),
            [(at, block.kind.char, block.health) for at, block in game.blocks.items()],
        ]  # fmt: skip
    else:
        said += [game.shrunk, [(at, colour.key) for at, colour in game.bricks.items()]]
    return repr(said)


def seen(game: Game, *, dark: bool = False) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder(DARK if dark else LIGHT)
    draw_bricks(cast(Sketch, sketch), game)
    return Look(repr(sketch.marks))


def watched(game: Game, seconds: float) -> Iterator[str | Look]:
    """Leave ``game`` to itself for ``seconds``, or until it's over."""
    for step in range(round(seconds * STEPS_A_SECOND)):
        game.step()
        if step % SAID_EVERY == 0 or game.broken:
            yield state(game)
        if step % SEEN_EVERY == 0:
            yield seen(game, dark=step % (2 * SEEN_EVERY) == 0)
        if game.over:
            break
    yield state(game)
    yield seen(game)


# ----- whole games -----


class Hand:
    """Someone at the paddle: under the ball mostly, never quite in the same place twice."""

    def __init__(self, game: Game, seed: int, *, keys: bool, slips: float) -> None:
        """Play ``game`` by the ``keys`` or the mouse, missing the ball ``slips`` of the time."""
        self.game = game
        self.random = random.Random(seed)
        self.keys = keys
        self.slips = slips
        self.off = 0.0  # how far off the ball's middle to meet it
        self.falling = False

    def act(self) -> None:
        """Serve a waiting ball, go to meet a falling one, and quench a hot one now and then."""
        game = self.game
        if game.serving:
            if self.random.random() < 0.02:
                if self.keys:
                    _tap(game, self.random.choice((Control.UP, Control.ACTION)))
                else:
                    game.point(self.random.uniform(2, WIDTH - 2), 20.0)
            return
        falling = game.ball.velocity.y > 0
        if falling and not self.falling:  # it's just turned: pick where to meet it
            reach = game.paddle.width / 2
            missed = self.random.random() < self.slips
            self.off = 9.0 if missed else self.random.uniform(-reach, reach) * 0.9
        self.falling = falling
        self._go(game.ball.position.x + self.off)
        if isinstance(game, Forge) and self.random.random() < 0.002:
            _tap(game, Control.DOWN)

    def _go(self, x: float) -> None:
        game = self.game
        if not self.keys:
            game.aim(x, 30.0)
            return
        for control, wanted in (
            (Control.LEFT, x < game.paddle.x - 0.3),
            (Control.RIGHT, x > game.paddle.x + 0.3),
        ):
            if wanted and not game.held(control):
                game.press(control)
            elif not wanted and game.held(control):
                game.release(control)


def _tap(game: Game, control: Control) -> None:
    game.press(control)
    game.release(control)


def played(
    seed: int, mode: str, level: int = 1, *, keys: bool = False, slips: float = 0.0,
    trim: Trim | None = None, seconds: int = 90,
) -> Iterator[str | Look]:  # fmt: skip
    """Play a game for ``seconds``, or until it's over."""
    smith = Smith(level, trim) if trim is not None else Smith(level)
    game = make(seed, mode, smith)
    hand = Hand(game, seed, keys=keys, slips=slips)
    yield state(game)
    yield seen(game)
    for step in range(seconds * STEPS_A_SECOND):
        hand.act()
        game.step()
        if step % SAID_EVERY == 0 or game.broken:
            yield state(game)
        if step % SEEN_EVERY == 0 or (game.breaks and step % 30 == 0 and trim is not None):
            yield seen(game, dark=step % (2 * SEEN_EVERY) == 0)
        if game.over:
            break
    yield state(game)
    yield seen(game)
    yield seen(game, dark=True)


def last_bricks(wall: int, *, left: int = 1) -> Iterator[str | Look]:
    """Break the last of the classic's ``wall``-th wall: a second is built, or the game's won."""
    game = Bricks(4)
    game.start()
    for number in range(1, wall):
        game.bricks = {}
        assert game.wall == number
        _send(game, Vec(14.0, 25.0), 0.0)
        yield from watched(game, 0.1)
    game.bricks = dict(list(game.bricks.items())[-left:])
    _send(game, _under(next(iter(game.bricks))), 0.0)
    yield from watched(game, 2)


# ----- the ball, and the paddle -----


def _send(game: Game, at: Vec, degrees: float) -> None:
    """Have the ball at ``at``, going ``degrees`` clockwise from straight up."""
    angle = math.radians(degrees)
    game.start()
    game.serving = False
    game.ball.position = at
    game.ball.velocity = Vec(math.sin(angle), -math.cos(angle)) * (game.speed * STEP)


def _under(brick: tuple[int, int]) -> Vec:
    """Return a place just under ``brick``."""
    return Vec((brick[0] + 0.5) * BRICK_WIDTH, WALL_TOP + (brick[1] + 1) * BRICK_HEIGHT + 0.6)


def sent(mode: str, level: int = 1) -> Iterator[str | Look]:
    """Send the ball every way there is from the middle of the field, with no one at the paddle."""
    for degrees in range(0, 360, 15):
        game = make(2, mode, Smith(level))
        game.place(4.0 if degrees % 2 else 24.0)
        _send(game, Vec(14.0, 22.0), degrees + 1)
        yield from watched(game, 4)


def met(paddle: float, speed_ups: int, *, level: int = 1) -> Iterator[str | Look]:
    """Drop the ball on each part of the paddle, just past its ends, and into its side."""
    for off in range(-14, 15):
        for degrees in (150, 180, 215):
            game = make(1, FORGE, Smith(level))
            game.speed_ups = {str(n) for n in range(speed_ups)}
            game.place(paddle)
            x = game.paddle.x + off / 5
            _send(game, Vec(x, PADDLE_TOP - 1.0), degrees)
            for _ in range(30):
                game.step()
            yield state(game)
    for y in (PADDLE_TOP + 0.1, PADDLE_TOP + 0.5):
        game = make(1, FORGE, Smith(level))
        game.place(paddle)
        _send(game, Vec(game.paddle.x - game.paddle.width / 2 - 1, y), 95)
        yield from watched(game, 1)


def moved(*, keys: bool) -> Iterator[str | Look]:
    """Run the paddle from side to side, and past the edges, before and after the serve."""
    for mode in (FORGE, CLASSIC):
        game = make(1, mode)
        for x in (3.0, -5.0, 40.0, 14.0):
            game.aim(x, 10.0)
            yield state(game)
        for control in (Control.LEFT, Control.RIGHT, Control.LEFT):
            if keys:
                game.press(control)
            else:
                game.aim(-9.0 if control is Control.LEFT else 50.0, 5.0)
            for step in range(2 * STEPS_A_SECOND):
                game.step()
                if step == 100:
                    game.serve()
                yield state(game)
            game.release(control)
        game.press(Control.LEFT)
        game.press(Control.RIGHT)
        yield from watched(game, 0.5)


def started() -> Iterator[str | Look]:
    """Start a game each way there is, and quench when it can't be done."""
    for mode in (FORGE, CLASSIC):
        for control in STARTS:
            game = make(5, mode)
            _tap(game, control)
            yield state(game)
            yield from watched(game, 0.5)
        game = make(5, mode)
        game.point(6.0, 12.0)
        yield from watched(game, 0.5)


# ----- the forge -----


def _forge(wall: Sequence[str], stats: SmithStats | None = None, seed: int = 1) -> Forge:
    return Forge(seed, stats, [Commission("A test", tuple(wall))])


def struck(kind: Kind, arm: int) -> Iterator[str | Look]:
    """Strike a ``kind`` of block at each heat till it's gone (if it ever is)."""
    for heat in range(HOTTEST + 1):
        game = _forge(("iiiiiii", "iii" + kind.char + "iii"), SmithStats(arm=arm))
        for _ in range(4):
            _send(game, _under((3, 1)), 0.0)
            game.away = heat * game.stats.heat_steps
            yield state(game)
            for _ in range(12):
                game.step()
            yield state(game)
            yield seen(game, dark=heat % 2 == 0)


def spreading(wall: Sequence[str], eye: int, seed: int, *, broken: bool) -> Iterator[str | Look]:
    """Let the cracks and rust in ``wall`` spread for a minute, or break them one by one."""
    game = _forge(wall, SmithStats(eye=eye), seed)
    yield seen(game)
    _send(game, Vec(14.0, 25.0), 45.0)
    for step in range(60 * STEPS_A_SECOND):
        if broken and step % 60 == 0:
            bad = [at for at, block in game.blocks.items() if block.kind.bad]
            if bad:
                _send(game, _under(bad[step // 60 % len(bad)]), 0.0)
        elif game.ball.position.y > 28.0:
            _send(game, Vec(14.0, 25.0), 45.0 if step % 2 else -45.0)
        game.step()
        if step % SAID_EVERY == 0 or game.broken:
            yield state(game)
        if step % SEEN_EVERY == 0:
            yield seen(game)
        if game.wall > 1:
            break
    yield state(game)


def finished(quality: float, *, commissions: int = 1) -> Iterator[str | Look]:
    """Finish a blade of ``quality``: its grade, its bonus, and the next commission."""
    walls = [Commission(f"Blade {n}", ("i", "  ss", "  #")) for n in range(commissions)]
    game = Forge(3, None, walls)
    for _ in range(3):
        blocks = [at for at, block in game.blocks.items() if block.kind.needed]
        game.blocks = {at: b for at, b in game.blocks.items() if at == blocks[0] or b.kind.bad}
        game.blocks[blocks[0]] = Block(Kind.IRON)
        game.quality = quality
        _send(game, _under(blocks[0]), 0.0)
        yield from watched(game, 0.2)
        yield seen(game, dark=True)


def quenched(level: int) -> Iterator[str | Look]:
    """Heat the ball right up and quench it, till there are no quenches left."""
    game = Forge(1, for_level(level), [Commission("A test", ("i",))])
    _tap(game, Control.DOWN)
    yield state(game)
    for _ in range(4):
        for step in range(8 * STEPS_A_SECOND):
            if game.serving or game.ball.position.y > 28.0:
                _send(game, Vec(14.0, 25.0), 45.0)
            game.step()
            if step % 30 == 0:
                yield state(game)
            if step % SEEN_EVERY == 0:
                yield seen(game)
        _tap(game, Control.DOWN)
        yield state(game)
        yield seen(game)


def commissions() -> Iterator[str | Look]:
    """See every commission: the handmade ones, then generated ones, deeper and deeper."""
    for number in range(len(HANDMADE)):
        game = Forge(1, None, HANDMADE[number:])
        yield state(game)
        yield seen(game)
    for seed in range(4):
        for depth in range(24):
            made = generate(depth, random.Random(seed * 100 + depth))
            yield repr(made)
            yield seen(Forge(1, None, [made]))


def smiths() -> Iterator[str]:
    """Say what every level gives the smith."""
    for level in range(-1, 25):
        stats = for_level(level)
        yield repr((
            stats, stats.summary, stats.damage, stats.paddle_width, stats.heat_steps, stats.balls,
            stats.sees_rust, stats.sees_cracks,
        ))  # fmt: skip


MIXED = ("iixiirii", "iiriixii", "iiiiiiii", "CxCrC#ii")
SHUT_IN = ("x#r", "#i#")  # nowhere to spread
WALLS = {"mixed": MIXED, "shut in": SHUT_IN, "all iron but one": ("iiiiii", "iiriii", "iiiiii")}
PARTS = {
    name: Trim(**{name: getattr(WORN, name)})
    for name in ("ball", "paddle", "finish", "backdrop", "trail", "shatter")
}

SCENES: dict[str, Scene] = {
    **{f"forge {seed}, level {level}, {'keys' if seed % 2 else 'mouse'}":
       partial(played, seed, FORGE, level, keys=bool(seed % 2), slips=0.04 * (seed % 3))
       for seed, level in enumerate(LEVELS)},
    "a long run, by a master": partial(played, 30, FORGE, 20, seconds=400),
    "a long run, by the plain smith": partial(played, 31, FORGE, 1, seconds=400),
    **{f"classic {seed}, {'keys' if seed % 2 else 'mouse'}":
       partial(played, seed, CLASSIC, keys=bool(seed % 2), slips=0.04 * (seed % 3), seconds=120)
       for seed in range(6)},
    "classic, both walls": partial(played, 40, CLASSIC, seconds=600),
    **{f"no one at the paddle, {mode}": partial(played, 6, mode, slips=1.0)
       for mode in (FORGE, CLASSIC)},
    **{f"{mode}, all worn": partial(played, 7, mode, 5, trim=WORN, seconds=30)
       for mode in (FORGE, CLASSIC)},
    **{f"{part} worn": partial(played, 8, FORGE, trim=trim, seconds=8)
       for part, trim in PARTS.items()},
    **{f"the last bricks of wall {wall}": partial(last_bricks, wall) for wall in (1, 2)},
    **{f"sent every way, {mode}": partial(sent, mode) for mode in (FORGE, CLASSIC)},
    **{f"met by the paddle at {x}, {ups} speed-ups, level {level}":
       partial(met, x, ups, level=level)
       for x, ups, level in ((14.0, 0, 1), (14.0, 4, 1), (2.0, 2, 1), (26.0, 1, 1), (14.0, 6, 8))},
    **{f"the paddle, {'keys' if keys else 'mouse'}": partial(moved, keys=keys)
       for keys in (False, True)},
    "started every way": started,
    **{f"{kind.label}, struck with arm {arm}": partial(struck, kind, arm)
       for kind in Kind for arm in (0, 1, 2)},
    **{f"{name}, eye {eye}, seed {seed}, {'broken' if broken else 'left'}":
       partial(spreading, wall, eye, seed, broken=broken)
       for name, wall in WALLS.items() for eye in (0, 1, 2) for seed in (1, 2)
       for broken in (False, True)},
    **{f"a blade of {quality}": partial(finished, quality)
       for quality in sorted({0.0, 100.0, *(g.least - 0.5 for g in Grade if g.least),
                              *(float(g.least) for g in Grade)})},
    "three blades, one after another": partial(finished, 55.0, commissions=3),
    **{f"quenched, level {level}": partial(quenched, level) for level in (1, 4, 9)},
    "every commission": commissions,
    "what each level gives": smiths,
}  # fmt: skip
"""Every scene, by its name."""
