"""The forge's cast: the blocks a blade is made of (no toolkit).

Good blocks raise the blade's quality when broken, bad ones lower it, plain iron leaves it alone,
and anvil stone never breaks. The bad ones may be left standing when a wall is cleared, so going
round them is a real choice. Flux cleans the bad ones beside it into plain iron
(:data:`CLEANS`), which then has to go like any other.
"""

from __future__ import annotations

from dataclasses import dataclass

from ballkit.blocks import Kind, Kinds


@dataclass(frozen=True)
class Metal(Kind):
    """A kind of block, and what breaking one does to the blade (before heat)."""

    quality: int = 0


IRON = Metal("i", "Plain iron", points=1)
ORE = Metal("o", "Pure ore", points=2, quality=3)
CARBON = Metal("C", "Carbon", health=3, points=5, quality=8)
FLUX = Metal("f", "Flux", points=2, quality=2)
SLAG = Metal("s", "Slag", points=1, optional=True, quality=-5)
CRACK = Metal("x", "Crack", points=1, optional=True, quality=-3)
RUST = Metal("r", "Rust", points=1, optional=True, quality=-4)
ANVIL = Metal("#", "Anvil stone", health=None)
CAST = Kinds((IRON, ORE, CARBON, FLUX, SLAG, CRACK, RUST, ANVIL))
"""Every kind there is, by its letter on a map."""
CLEANS = {SLAG: IRON, CRACK: IRON, RUST: IRON}
"""What flux turns each bad block beside it into."""
