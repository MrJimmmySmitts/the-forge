"""Noting a finished game in the save: its score, its blades, the experience they earn.

:func:`note` changes the :class:`~theforge.save.Save` and returns what happened
(:class:`Finished`), for the words that announce it (:mod:`theforge.words`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from arcadekit.core import ArcadeGame
from recordkit.entry import Entry, utc_now

from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.progress import earned, level_for
from theforge.save import RANKING, Save, best


@dataclass(frozen=True)
class Finished:
    """A game just noted: its score against the best before it, and what the smith learnt."""

    mode: str
    score: int
    best_before: int
    blades: tuple[Grade, ...]
    xp: int  # earned by this game's blades
    level_before: int
    level_after: int

    @property
    def new_best(self) -> bool:
        """Return whether the score beat the best before it (a first score counts)."""
        return self.score > self.best_before

    @property
    def levelled(self) -> bool:
        """Return whether the smith went up a level."""
        return self.level_after > self.level_before


def note(save: Save, mode: str, game: ArcadeGame, at: datetime | None = None) -> Finished:
    """Note ``game`` of ``mode`` in ``save``: its score, its blades and their experience."""
    blades = tuple(game.blades) if isinstance(game, Forge) else ()
    best_before = best(save, mode)
    level_before = level_for(save.xp)
    xp = earned(blades)
    save.xp += xp
    entry = Entry(game.score, game.seconds, won=game.won, at=at or utc_now())
    save.records.note(mode, entry, RANKING)
    save.played[mode] = save.played.get(mode, 0) + 1
    for grade in blades:
        save.blades[grade] = save.blades.get(grade, 0) + 1
    return Finished(mode, game.score, best_before, blades, xp, level_before, level_for(save.xp))
