"""The forge's save: the smith's experience, the best scores, the blades made (no toolkit).

It's a small JSON file on the device, written whole each time (through a
temporary file, so a crash can't leave half of one). What's read is checked
before it's used: a file too big, not JSON, of another shape or with a number
out of range is refused, put aside as ``save.json.damaged`` (so nothing is
lost), and the smith starts afresh. Where it's kept: :func:`save_dir`.
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from theforge.forge.blade import Grade
from theforge.modes import FORGE, MODES

VERSION = 1
NAME = "save.json"
MOST_BYTES = 64 * 1024  # a save is a few hundred bytes
MOST_NUMBER = 10**12  # far beyond any score, count or experience
MODE_KEYS = tuple(key for key, _name in MODES)


class DamagedSaveError(ValueError):
    """A save that can't be read: what's wrong with it."""


@dataclass
class Save:
    """Everything the forge keeps between games."""

    xp: int = 0
    mode: str = FORGE  # the mode last picked
    best: dict[str, int] = field(default_factory=dict)  # by mode
    played: dict[str, int] = field(default_factory=dict)  # by mode
    blades: dict[Grade, int] = field(default_factory=dict)  # finished, by grade

    def to_dict(self) -> dict[str, Any]:
        """Return the save as JSON can hold it."""
        return {
            "version": VERSION,
            "xp": self.xp,
            "mode": self.mode,
            "best": dict(self.best),
            "played": dict(self.played),
            "blades": {grade.key: count for grade, count in self.blades.items()},
        }

    @classmethod
    def from_dict(cls, data: object) -> Save:
        """Return the save ``data`` holds, checked.

        Raises:
            DamagedSaveError: if it isn't a save of this version, with numbers in range.
        """
        if not isinstance(data, dict):
            raise DamagedSaveError("not a save")
        if data.get("version") != VERSION:
            raise DamagedSaveError(f"version {data.get('version')!r}, not {VERSION}")
        mode = data.get("mode", FORGE)
        if mode not in MODE_KEYS:
            raise DamagedSaveError(f"no mode called {mode!r}")
        blades = {}
        for key, count in _counts(data, "blades").items():
            grade = Grade.from_key(key)
            if grade is None:
                raise DamagedSaveError(f"no grade called {key!r}")
            blades[grade] = count
        return cls(
            xp=_number(data.get("xp", 0), "xp"),
            mode=mode,
            best=_by_mode(_counts(data, "best")),
            played=_by_mode(_counts(data, "played")),
            blades=blades,
        )


def _number(value: object, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= MOST_NUMBER:
        raise DamagedSaveError(f"{what} isn't a whole number from 0 to {MOST_NUMBER}")
    return value


def _counts(data: dict[str, Any], name: str) -> dict[str, int]:
    found = data.get(name, {})
    if not isinstance(found, dict) or len(found) > 16:
        raise DamagedSaveError(f"{name} isn't a short table")
    return {str(key): _number(value, f"{name}[{key!r}]") for key, value in found.items()}


def _by_mode(counts: dict[str, int]) -> dict[str, int]:
    unknown = sorted(set(counts) - set(MODE_KEYS))
    if unknown:
        raise DamagedSaveError(f"no mode called {unknown[0]!r}")
    return counts


def read(path: Path) -> Save:
    """Return the save at ``path`` (a new one if there's none).

    Raises:
        DamagedSaveError: if it's there but can't be read as a save.
    """
    try:
        size = path.stat().st_size
    except FileNotFoundError:
        return Save()
    if size > MOST_BYTES:
        raise DamagedSaveError(f"{size:,} bytes, more than a save's {MOST_BYTES:,}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DamagedSaveError(f"not JSON: {error}") from error
    return Save.from_dict(data)


def load(path: Path) -> tuple[Save, str]:
    """Return the save at ``path``, and ``""``; or, if it's damaged, a new one and why.

    A damaged save is moved aside (``save.json.damaged``), never deleted.
    """
    try:
        return read(path), ""
    except DamagedSaveError as error:
        path.replace(path.with_name(path.name + ".damaged"))
        return Save(), f"The save was damaged ({error}), so the smith starts afresh."


def store(path: Path, save: Save) -> None:
    """Write ``save`` to ``path`` whole (making its folder if needed)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".partial")
    partial.write_text(json.dumps(save.to_dict(), indent=1), encoding="utf-8")
    os.replace(partial, path)


def save_dir(environ: dict[str, str] | None = None, platform: str = sys.platform) -> Path:
    """Return the folder the save is kept in on this device.

    ``THEFORGE_HOME`` wins (for trying the game out with a throwaway save); then
    the phone's app storage (Flet's ``FLET_APP_STORAGE_DATA``); then
    ``%APPDATA%/TheForge`` on Windows, or ``$XDG_DATA_HOME/theforge`` (by default
    ``~/.local/share/theforge``) elsewhere.
    """
    environ = dict(os.environ) if environ is None else environ
    for name in ("THEFORGE_HOME", "FLET_APP_STORAGE_DATA"):
        if environ.get(name):
            return Path(environ[name])
    if platform == "win32" and environ.get("APPDATA"):
        return Path(environ["APPDATA"]) / "TheForge"
    data = environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(data) / "theforge"
