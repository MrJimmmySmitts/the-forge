"""The forge's commissions: each wall is an order, with its own layout (no toolkit).

The handmade ones are maps, each letter one of the cast (:mod:`theforge.forge.blocks`), and bring
it in one kind at a time. After them they're made up from the game's seed, deeper and with more
bad blocks as the run goes on (:func:`ordered`). Anvil stone comes in short runs, at most one a
row, so it can never shut a block in.
"""

from __future__ import annotations

from random import Random

from ballkit.making import Gap, Recipe, Run, made
from ballkit.maps import WallMap

from theforge.court import COLUMNS, MOST_ROWS
from theforge.forge.blocks import ANVIL, CARBON, CRACK, FLUX, IRON, ORE, RUST, SLAG

HANDMADE = (
    WallMap(
        "A farmer's sickle",  # pure ore: aim for it
        (
            "oooooooooooooo",
            "iiiiiiiiiiiiii",
            "iiiiiiiiiiiiii",
            "ii  oooooo  ii",
            "iiiiiiiiiiiiii",
        ),
    ),
    WallMap(
        "A kitchen knife",  # slag in the way of the ore
        (
            "oooooooooooooo",
            "iiiiiiiiiiiiii",
            "ssiissiissiiss",
            "iiiiiiiiiiiiii",
            "iisssiiiisssii",
            "iiiiiiiiiiiiii",
        ),
    ),
    WallMap(
        "A carpenter's chisel",  # carbon behind anvil stone
        (
            "  CC      CC  ",
            "##ii######ii##",
            "iiiiiooooiiiii",
            "iiiiiiiiiiiiii",
            "iissiiiiiissii",
            "iiiiiiiiiiiiii",
        ),
    ),
    WallMap(
        "A guard's spear",  # cracks: leave them be
        (
            "oooooooooooooo",
            "iiiixiiiixiiii",
            "iiiiiiCCiiiiii",
            "ixiiiiiiiiiixi",
            "iiiiiiiiiiiiii",
            "iisiiiiiiiisii",
        ),
    ),
    WallMap(
        "The captain's sword",  # rust: break it before it spreads
        (
            "oooCoooooCoooo",
            "iiiiiiiiiiiiii",
            "iirriiiiiirrii",
            "i##iiisxsiii##",
            "iiiiiiiiiiiiii",
            "siiiiiiiiiiiis",
        ),
    ),
    WallMap(
        "The king's greatsword",  # flux: break it to clean what's round it
        (
            "oooCooCCooCooo",
            "iiiiiiiiiiiiii",
            "issfsiiiisfssi",
            "iisrsiiiisrsii",
            "iiiiiixxiiiiii",
            "iiiiiiiiiiiiii",
        ),
    ),
)
ITEMS = (
    "horseshoe",
    "hinge",
    "hatchet",
    "trowel",
    "dagger",
    "cleaver",
    "lantern hook",
    "ploughshare",
    "halberd",
    "longsword",
)
LONGEST_ANVIL = 4


def recipe(depth: int) -> Recipe:
    """Return what the ``depth``-th wall after the handmade ones is made to (0 first)."""
    return Recipe(
        rows=min(6 + depth // 2, MOST_ROWS),
        common=IRON,
        chances=(
            (ORE, 0.15),
            (CARBON, 0.04 + 0.01 * min(depth, 4)),
            (SLAG, 0.08 + 0.01 * min(depth, 8)),
            (CRACK, 0.03 if depth >= 1 else 0.0),
            (RUST, 0.03 if depth >= 2 else 0.0),
            (FLUX, 0.03),
        ),
        run=Run(ANVIL, min(0.15 + 0.05 * depth, 0.5), 2, LONGEST_ANVIL),
        gap=Gap(0.1, 2),
    )


def ordered(depth: int, random: Random) -> WallMap:
    """Return the ``depth``-th commission after the handmade ones (0 first)."""
    rows = made(recipe(depth), COLUMNS, random)
    return WallMap(f"A {ITEMS[random.randrange(len(ITEMS))]}", rows)
