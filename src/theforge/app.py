"""The Forge as an app of its own: :data:`APP`, for the window and the phone's screen."""

from __future__ import annotations

from dataclasses import replace

from alloengine.alone import alone

from theforge.palette import DARK, LIGHT
from theforge.progress import PROGRESSION
from theforge.spec import SPEC

APP = replace(
    alone(SPEC, LIGHT, DARK, size=(900, 1000), progression=PROGRESSION),
    records_label="Blades",
    records_tip="The blades you've made, and your best scores",
    back_tip="Close the forge (Esc)",
)
