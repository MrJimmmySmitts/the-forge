"""What the forge keeps between games when it's an app of its own: :data:`PROGRESSION`.

Each blade finished teaches the smith by its grade (:data:`TAUGHT`), and levels come from that
alone, up to where every stat is at its most. The classic teaches nothing. The engine keeps the
save (:class:`alloengine.keeper.Keeper`): this, the records, the games played and the blades made.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from alloengine.keeper import Keeper
from alloengine.progress import Kinds, Noted, PerVariant, Progression, Total
from arcadekit.growth import Levels

from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import MOST
from theforge.modes import CLASSIC, FORGE
from theforge.smith import Smith

TAUGHT = {
    Grade.SCRAP: 1,
    Grade.PLAIN: 2,
    Grade.FINE: 3,
    Grade.SUPERIOR: 4,
    Grade.MASTERWORK: 6,
}
"""The experience a blade of each grade earns."""


def _made(game: Any) -> list[Grade]:
    return game.blades if isinstance(game, Forge) else []


XP = Total("xp", lambda game: sum(TAUGHT[grade] for grade in _made(game)))
PLAYED = PerVariant("played", lambda _game: 1)
BLADES = Kinds(
    "blades",
    lambda game: Counter(grade.key for grade in _made(game)),
    tuple(grade.key for grade in Grade),
)
LEVELS = Levels(step=10, top=1 + sum(MOST.values()))
"""Level 2 takes 10, level 3 20 more, level 4 30 more, ... until every stat is at its most."""


def _says(noted: Noted) -> str:
    score, before = noted.entry.score, noted.best.score if noted.best else 0
    said = f"New best: {score:,}!" if score > before else (
        f"Game over: {score:,}. Your best is {before:,}."
    )  # fmt: skip
    if count := len(_made(noted.game)):
        said += f" {count} blade{'s' * (count != 1)}, +{noted.xp} XP."
    return said + (f" The smith reached level {noted.level}!" if noted.levelled else "")


def _rack(keeper: Keeper) -> list[str]:
    """Return the blades made, best grade first, and the best scores, a line each."""

    def best(mode: str) -> int:
        top = keeper.records(keeper.spec, mode).best
        return top.score if top else 0

    return [
        *(f"{grade.label}: {BLADES.at(keeper.save, grade.key):,}" for grade in reversed(Grade)),
        f"Blades in all: {BLADES.total(keeper.save):,}",
        f"Best at the forge: {best(FORGE):,}",
        f"Best at the classic: {best(CLASSIC):,}",
    ]


PROGRESSION = Progression(
    tallies=(PLAYED, BLADES), xp=XP, levels=LEVELS,
    player=lambda keeper: Smith(keeper.progress.level),
    who="Smith", top="the most a smith grows", says=_says, lines=_rack,
    afresh="the smith starts afresh", variant_key="mode", older_bests="best",
)  # fmt: skip
