"""The forge's colours: a light and a dark theme, and each grade's loot colour.

The :class:`~sketchkit.palette.Palette` they fill in is sketchkit's. A grade's
colour is the classic loot colour (common grey to legendary orange), tuned to
read on the theme: :func:`grade_colour` reads the theme's name, so an app's own
``light`` and ``dark`` palettes get the same colours.
"""

from __future__ import annotations

from sketchkit.palette import Palette

from theforge.forge.blade import Grade

LIGHT = Palette(
    name="light",
    bg="#EEF1F7",
    surface="#FFFFFF",
    raised="#FFFFFF",
    field="#F5F7FB",
    track="#E9EDF4",
    border="#DDE2EB",
    shadow="#DADFEA",
    text="#0D1117",
    muted="#5B6474",
    faint="#9AA2B1",
    hover="#F1F4FE",
    primary="#C2410C",
    primary_hover="#9A3412",
    on_primary="#FFFFFF",
    primary_soft="#FDE7DA",
    green="#047857",
    amber="#B45309",
    purple="#6D28D9",
    red="#DC2626",
)
DARK = Palette(
    name="dark",
    bg="#0D1117",
    surface="#161B22",
    raised="#222A35",
    field="#0F141B",
    track="#0F141B",
    border="#2A313B",
    shadow="#07090C",
    text="#E6EDF3",
    muted="#8B949E",
    faint="#4F5866",
    hover="#1D2533",
    primary="#EA580C",
    primary_hover="#F97316",
    on_primary="#FFFFFF",
    primary_soft="#3B1D0E",
    green="#10B981",
    amber="#F59E0B",
    purple="#8B5CF6",
    red="#EF4444",
)
GRADE_COLOURS = {
    "light": {
        Grade.SCRAP: "#6B7280",
        Grade.PLAIN: "#15A030",
        Grade.FINE: "#0070DD",
        Grade.SUPERIOR: "#9B30E8",
        Grade.MASTERWORK: "#E06A00",
    },
    "dark": {
        Grade.SCRAP: "#C9CED6",
        Grade.PLAIN: "#3FDD5C",
        Grade.FINE: "#3D9BFF",
        Grade.SUPERIOR: "#B866F5",
        Grade.MASTERWORK: "#FF8C1A",
    },
}
"""Each grade's colour, on a light theme and a dark one."""


def grade_colour(grade: Grade, colours: Palette) -> str:
    """Return ``grade``'s colour on ``colours`` (a theme not named ``light`` is dark)."""
    return GRADE_COLOURS["light" if colours.name == "light" else "dark"][grade]
