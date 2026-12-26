"""The forge in arcadeshell's window and phone screen: what's its own in them (opened unseen)."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no windows pop up

try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QMessageBox
except ImportError:  # the desktop is optional
    QApplication = None  # type: ignore[assignment,misc]
try:
    import flet as ft
except ImportError:  # the phone's screen is optional on the desktop
    ft = None  # type: ignore[assignment]

from theforge.app import APP
from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.forge.stats import for_level
from theforge.modes import CLASSIC, FORGE
from theforge.palette import DARK, LIGHT


class AppCase(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.path.write_text(json.dumps({"version": 1, "xp": 15, "best": {FORGE: 77}}))
        home = mock.patch.dict(os.environ, {"THEFORGE_HOME": folder.name})
        home.start()
        self.addCleanup(home.stop)

    def kept(self) -> Any:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def best(self) -> int:
        return int(self.kept()["records"][FORGE]["entries"][0]["score"])

    def finish(self, game: object) -> None:
        """End ``game``, two masterworks and a new best."""
        assert isinstance(game, Forge)
        game.start()
        game.score = 500
        game.blades += [Grade.MASTERWORK, Grade.MASTERWORK]
        game.end()


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class WindowTests(AppCase):
    def setUp(self) -> None:
        super().setUp()
        from arcadeshell.qt.app import GameWindow

        self.app = QApplication.instance() or QApplication([])
        self.window = GameWindow(APP, APP.save_path(), seed=1)
        self.addCleanup(self.window.close)
        self.window.show()
        self.app.processEvents()
        self.page = self.window.page

    def test_it_opens_at_the_forge_with_the_smith_and_the_best(self) -> None:
        game = self.page.view.game
        assert isinstance(game, Forge)
        self.assertEqual(game.stats, for_level(2), "the smith's level")
        self.assertIn("The Forge", self.page.title.text())
        self.assertEqual(self.window.level.text(), "Smith 2 · 5/20 XP")
        self.assertEqual(self.page.bar.best.text(), "77")
        self.assertIs(self.window.host.colours, DARK)

    def test_a_finished_game_is_kept_and_said(self) -> None:
        self.finish(self.page.view.game)
        self.page.view.tick(0.1)
        self.assertIn("New best: 500!", self.window.statusBar().currentMessage())
        self.assertEqual(self.best(), 500)
        self.assertEqual(self.window.level.text(), "Smith 2 · 17/20 XP")

    def test_a_mode_is_remembered(self) -> None:
        self.page.pick(CLASSIC)
        self.assertEqual(self.kept()["mode"], CLASSIC)
        self.assertEqual(self.page.bar.best.text(), "0")

    def test_blades_and_the_theme(self) -> None:
        self.assertEqual(self.window.records.text(), "Blades")
        with mock.patch.object(QMessageBox, "exec", return_value=0):
            box = self.window.show_records()
        self.assertIn("Best at the forge: 77", box.text())
        self.window.theme.click()
        self.assertIs(self.window.host.colours, LIGHT)
        self.assertFalse(self.page.view.grab().isNull(), "it draws in the light theme")

    def test_esc_closes_it(self) -> None:
        QTest.keyPress(self.page, Qt.Key.Key_Escape)
        self.assertFalse(self.window.isVisible())

    def test_main_runs_the_window(self) -> None:
        from theforge.desktop import main as desktop

        with mock.patch.object(desktop, "run", return_value=0) as run:
            self.assertEqual(desktop.main(["--seed", "2"]), 0)
        run.assert_called_once_with(APP, ["--seed", "2"])


@unittest.skipIf(ft is None, "Flet isn't installed")
class PhoneTests(AppCase):
    def open(self, *, light: bool = False) -> mock.MagicMock:
        """Open the forge on a stand-in page, as Flet would; return the page."""
        from theforge.phone.app import main

        page = mock.MagicMock()
        page.platform_brightness = ft.Brightness.LIGHT if light else ft.Brightness.DARK
        self.phone = main(page)
        return page

    def test_it_goes_straight_to_the_forge_with_the_smith_and_the_best(self) -> None:
        page = self.open()
        self.assertEqual((page.title, page.bgcolor), ("The Forge", DARK.bg))
        self.assertIsNone(self.phone.menu)
        screen = self.phone.screen
        assert screen is not None
        self.assertIsInstance(screen.play.game, Forge)
        self.assertEqual(self.phone.host.level.value, "Smith 2 · 5/20 XP")
        self.assertEqual(screen.record_text(), "77")
        page.show_dialog.assert_not_called()
        self.assertIs(self.phone.host.show_records(), page.show_dialog.call_args.args[0])

    def test_a_finished_game_is_kept_and_said(self) -> None:
        page = self.open()
        screen = self.phone.screen
        assert screen is not None
        self.finish(screen.play.game)
        screen.frame(1 / 60)
        self.assertEqual(self.best(), 500)
        self.assertEqual(self.phone.host.level.value, "Smith 2 · 17/20 XP")
        shown = [call.args[0] for call in page.show_dialog.call_args_list]
        self.assertTrue(any(isinstance(said, ft.SnackBar) for said in shown), "said")

    def test_a_light_phone_gets_the_light_theme(self) -> None:
        self.assertEqual(self.open(light=True).bgcolor, LIGHT.bg)


if __name__ == "__main__":
    unittest.main()
