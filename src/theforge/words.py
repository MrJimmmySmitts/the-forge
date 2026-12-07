"""What the forge says: a finished game, the smith's level, the blades made (no toolkit)."""

from __future__ import annotations

from theforge.forge.blade import Grade
from theforge.ledger import Finished
from theforge.progress import Progress
from theforge.save import Save


def finished_text(done: Finished) -> str:
    """Return what's said when a game ends."""
    if done.new_best:
        said = f"New best: {done.score:,}!"
    else:
        said = f"Game over: {done.score:,}. Your best is {done.best_before:,}."
    if done.blades:
        count = len(done.blades)
        said += f" {count} blade{'s' * (count != 1)}, +{done.xp} XP."
    if done.levelled:
        said += f" The smith reached level {done.level_after}!"
    return said


def smith_text(progress: Progress) -> str:
    """Return the smith's level and how far into the next, such as ``Smith 3 · 12/30 XP``."""
    if progress.top:
        return f"Smith {progress.level} · the most a smith grows"
    into, needed = progress.into
    return f"Smith {progress.level} · {into}/{needed} XP"


def rack_lines(save: Save) -> tuple[str, ...]:
    """Return the blades made, best grade first, and the best scores, a line each."""
    lines = [f"{grade.label}: {save.blades.get(grade, 0):,}" for grade in reversed(list(Grade))]
    lines.append(f"Blades in all: {sum(save.blades.values()):,}")
    lines.append(f"Best at the forge: {save.best.get('forge', 0):,}")
    lines.append(f"Best at the classic: {save.best.get('classic', 0):,}")
    return tuple(lines)
