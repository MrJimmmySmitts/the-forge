"""Tests for the phone's screen (Flet), on a stand-in page: nothing here needs a phone."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

try:
    import flet as ft
except ImportError:  # the phone's screen is optional on the desktop
    ft = None  # type: ignore[assignment]

from records_help import bests, book

from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.modes import FORGE
from theforge.palette import DARK, LIGHT
from theforge.save import NAME, Save, read, store


def stand_in(light: bool = False) -> mock.MagicMock:
    page = mock.MagicMock()
    page.platform_brightness = ft.Brightness.LIGHT if light else ft.Brightness.DARK
    return page


@unittest.skipIf(ft is None, "Flet isn't installed")
class PhoneTests(unittest.TestCase):
    def setUp(self) -> None:
        from theforge.phone.app import build

        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        store(self.path, Save(xp=12, records=book({FORGE: 40})))
        self.page = stand_in()
        self.screen = build(self.page, self.path, seed=1)
        self.screen.play.width, self.screen.play.height = 360.0, 560.0
        self.host: object = self.screen.host

    def test_it_fills_the_page_and_starts_its_clock(self) -> None:
        self.page.add.assert_called_once()
        self.page.run_task.assert_called_once()
        self.assertEqual(self.page.title, "The Forge")
        self.assertEqual(self.page.bgcolor, DARK.bg)
        self.assertIsInstance(self.screen.play.game, Forge)
        self.assertEqual(self.screen.record_text(), "40")

    def test_the_smith_and_blades_beside_the_title(self) -> None:
        from theforge.phone.app import PhoneHost

        host = self.host
        assert isinstance(host, PhoneHost)
        self.assertEqual(host.smith.value, "Smith 2 · 2/20 XP")
        dialog = host.show_blades()
        self.page.show_dialog.assert_called_with(dialog)

    def test_a_finished_game_is_kept_and_said(self) -> None:
        game = self.screen.play.game
        assert isinstance(game, Forge)
        game.start()
        game.score = 90
        game.blades.append(Grade.FINE)
        game.end()
        self.screen.frame(1 / 60)
        self.assertEqual(bests(read(self.path))[FORGE], 90)
        shown = [call.args[0] for call in self.page.show_dialog.call_args_list]
        self.assertTrue(any(isinstance(said, ft.SnackBar) for said in shown), "said")
        self.assertIsInstance(shown[-1], ft.AlertDialog, "then the records pop up: it placed")

    def test_it_pauses_in_the_background_and_carries_on_after(self) -> None:
        lifecycle = self.page.on_app_lifecycle_state_change
        self.screen.play.game.start()
        lifecycle(SimpleNamespace(state=ft.AppLifecycleState.PAUSE))
        self.assertTrue(self.screen.play.paused)
        lifecycle(SimpleNamespace(state=ft.AppLifecycleState.RESUME))
        self.assertEqual(self.page.run_task.call_count, 2, "the clock again")

    def test_a_light_phone_gets_the_light_theme(self) -> None:
        from theforge.phone.app import PhoneHost, main

        page = stand_in(light=True)
        with mock.patch.dict("os.environ", {"THEFORGE_HOME": self._dir.name}):
            main(page)
        self.assertEqual(page.bgcolor, LIGHT.bg)
        self.assertIsInstance(PhoneHost(page, self.path).colours, type(LIGHT))


if __name__ == "__main__":
    unittest.main()
