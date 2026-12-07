"""The forge as arcadeshell's screens show it: :data:`SPEC` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the desktop and the phone: its
two modes, the drawing, the keys and the touches, and how to play. An app
that brings the forge into its own (with its own key, prizes or name) makes
a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from arcadekit.core import Control
from arcadeshell.spec import GameSpec, TouchButton

from theforge.drawing.classic import BANNER_AT
from theforge.drawing.forge import draw_bricks, waiting
from theforge.modes import MODES, make

SPEC = GameSpec(
    key="forge",
    name="The Forge",
    make=make,
    draw=draw_bricks,
    icon="⚒",
    ready="Press Enter or ↑, or click, to serve",
    waiting=waiting,
    banner_at=BANNER_AT,
    variants=MODES,
    controls="Arrow keys, A and D, or the mouse move the paddle  ·  Enter, ↑ or a click serves"
    "  ·  At the forge, ↓ or S quenches a hot ball",
    follows_mouse=True,
    touch_help=(
        "Slide a finger along the strip under the play area to move the paddle.",
        "Tap the play area, or the strip, to serve.",
        "Forge: each wall is a blade. Break ore and carbon to raise its quality; slag, cracks"
        " and rust lower it, and can be left standing. The ball heats up away from the"
        " paddle, which makes every block count more: tap Quench to cool it.",
        "Each blade you finish teaches the smith: the better the blade, the more. Levels"
        " make the smith stronger.",
        "Classic: clear both walls of bricks with three balls.",
        "Once it's over, tap the play area to play again.",
    ),
    touch_ready="Tap to serve",
    taps=True,
    slides=True,
    restarts=True,
    new_label="Reset",
    buttons=(TouchButton("Quench", Control.DOWN),),
)
"""The forge, the classic beside it."""
