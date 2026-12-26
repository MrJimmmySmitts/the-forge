"""Play the forge from a later wall, to try what it brings: ``python tools/from_wall.py 6``.

The save is a throwaway one, in ``.preview/``; every new game starts at that wall.
"""

from __future__ import annotations

import os
import sys
from dataclasses import replace
from pathlib import Path

from arcadeshell.qt.app import main

from theforge.app import APP
from theforge.classic import Bricks
from theforge.forge.game import Forge
from theforge.modes import FORGE, make
from theforge.smith import Smith

WALL = int(sys.argv[1]) if len(sys.argv) > 1 else 6


def later(seed: int, mode: str = FORGE, smith: Smith | None = None) -> Bricks | Forge:
    """Make a game as the forge does, with the walls before it already behind you."""
    game = make(seed, mode, smith or Smith())
    while isinstance(game, Forge) and game.number < WALL:
        game.next_wall()
    return game


if __name__ == "__main__":
    os.environ["THEFORGE_HOME"] = str(Path(__file__).resolve().parent.parent / ".preview")
    sys.exit(main(replace(APP, spec=replace(APP.spec, make=later)), sys.argv[2:]))
