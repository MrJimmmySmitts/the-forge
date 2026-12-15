"""Tests for the desktop window (Qt, offscreen): playing, the smith, Blades and the theme."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no windows pop up

try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QMessageBox
except ImportError:  # the desktop is optional
    QApplication = None  # type: ignore[assignment,misc]

from records_help import bests, book

from theforge.forge.blade import Grade
from theforge.forge.game import Forge
from theforge.modes import CLASSIC, FORGE
from theforge.palette import DARK, LIGHT
from theforge.save import NAME, Save, read, store


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class WindowTests(unittest.TestCase):
    def setUp(self) -> None:
        from theforge.desktop.window import ForgeWindow

        self.app = QApplication.instance() or QApplication([])
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        store(self.path, Save(xp=15, records=book({FORGE: 77})))
        self.window = ForgeWindow(self.path, seed=1)
        self.addCleanup(self.window.close)
        self.window.show()
        self.app.processEvents()
        self.page = self.window.page

    def test_it_opens_at_the_forge_with_the_smith_and_the_best(self) -> None:
        self.assertIsInstance(self.page.view.game, Forge)
        self.assertIn("The Forge", self.page.title.text())
        self.assertEqual(self.window.smith.text(), "Smith 2 · 5/20 XP")
        self.assertEqual(self.page.bar.best.text(), "77")
        self.assertIs(self.window.keeper.colours, DARK)

    def test_a_finished_game_is_kept_and_said(self) -> None:
        game = self.page.view.game
        assert isinstance(game, Forge)
        QTest.keyPress(self.page.view, Qt.Key.Key_Return)  # serves
        game.score = 500
        game.blades += [Grade.MASTERWORK, Grade.MASTERWORK]
        game.end()
        self.page.view.tick(0.1)
        self.assertIn("New best: 500!", self.window.statusBar().currentMessage())
        self.assertEqual(bests(read(self.path))[FORGE], 500)
        self.assertEqual(self.window.smith.text(), "Smith 2 · 17/20 XP")

    def test_a_mode_is_remembered(self) -> None:
        self.page.pick(CLASSIC)
        self.assertEqual(read(self.path).mode, CLASSIC)
        self.assertEqual(self.page.bar.best.text(), "0")

    def test_blades_and_the_theme(self) -> None:
        with mock.patch.object(QMessageBox, "exec", return_value=0):
            box = self.window.show_blades()
        self.assertIn("Best at the forge: 77", box.text())
        self.assertEqual(self.window.theme.text(), "Light")
        self.window.theme.click()
        self.assertIs(self.window.keeper.colours, LIGHT)
        self.assertEqual(self.window.theme.text(), "Dark")
        self.assertFalse(self.page.view.grab().isNull(), "it draws in the light theme")

    def test_quit_and_esc_close_it(self) -> None:
        QTest.keyPress(self.page, Qt.Key.Key_Escape)
        self.assertFalse(self.window.isVisible())


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class MainTests(unittest.TestCase):
    def test_it_starts_with_its_options_and_keeps_the_save_where_told(self) -> None:
        from theforge.desktop import main as starting

        QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            environ = {"THEFORGE_HOME": folder}
            with (
                mock.patch.dict(os.environ, environ),
                mock.patch.object(QApplication, "exec", return_value=0),
            ):
                self.assertEqual(starting.main(["--light", "--seed", "3"]), 0)
        chosen = starting.options(["--seed", "5"])
        self.assertEqual((chosen.light, chosen.seed), (False, 5))


if __name__ == "__main__":
    unittest.main()
