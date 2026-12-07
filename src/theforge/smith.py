"""Who's at the forge: a :class:`Smith`, their level and what they're drawn in (no toolkit).

The level gives the smith their stats (:func:`~theforge.forge.stats.for_level`).
On its own, the forge raises it from the blades the smith finishes
(:mod:`theforge.progress`); an app may bring its own (such as a character's
level) instead, and its own :class:`~theforge.trim.Trim`.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from theforge.trim import PLAIN, Trim


@dataclass(frozen=True)
class Smith:
    """The smith's level and what they wear."""

    level: int = 1
    trim: Trim = field(default=PLAIN)
