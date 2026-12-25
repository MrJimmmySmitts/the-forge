"""The Forge as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window and the phone's screen are arcadeshell's: this says what's particular to the forge
in them, over the save its :class:`~theforge.keeper.Keeper` keeps.
"""

from __future__ import annotations

from arcadeshell.app import App

from theforge.keeper import Keeper
from theforge.palette import DARK, LIGHT
from theforge.save import NAME, save_dir
from theforge.spec import SPEC
from theforge.words import rack_lines, smith_text

APP: App[Keeper] = App(
    title="The Forge",
    name="theforge",
    spec=SPEC,
    light=LIGHT,
    dark=DARK,
    make_host=Keeper,
    save_path=lambda: save_dir() / NAME,
    level_text=lambda keeper: smith_text(keeper.progress),
    record_lines=lambda keeper: rack_lines(keeper.save),
    records_label="Blades",
    records_tip="The blades you've made, and your best scores",
    size=(900, 1000),
    back_tip="Close the forge (Esc)",
)
"""The Forge, standing alone on the desktop and the phone."""
