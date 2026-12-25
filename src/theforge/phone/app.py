"""The forge on the phone: arcadeshell's screen, from :data:`~theforge.app.APP` (Flet).

Run it with ``flet run`` on ``mobile/src`` (or the APK).
"""

from __future__ import annotations

import flet as ft
from arcadeshell.flet.app import Phone, build

from theforge.app import APP


def main(page: ft.Page) -> Phone:
    """Flet's entry point: the forge, full screen."""
    return build(page, APP)
