"""What the forge is drawn in, part by part: a :class:`Trim` (no toolkit).

Each colour takes the place of the theme's for its part (``None``: the
theme's, or, for a trail and a shatter, nothing). The rules never read it. An
app with cosmetics (such as Number Go Up's prize boxes) fills one in from what
the player wears; on its own, the forge is drawn in the theme.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Trim:
    """The colours worn, by part, as ``#RRGGBB`` (``None``: not worn)."""

    ball: str | None = None
    paddle: str | None = None
    finish: str | None = None  # a metal finish, tinting every block
    backdrop: str | None = None  # the forge behind the field, softened into the theme's
    trail: str | None = None  # behind a moving ball
    shatter: str | None = None  # a ring round each block broken


PLAIN = Trim()
"""Nothing worn: the theme's colours."""
