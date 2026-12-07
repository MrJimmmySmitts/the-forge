"""The forge's window: arcadeshell's game page, the smith's level, the blades made, the theme.

The page (the score bar, the game, pausing, the two modes and the best score)
is arcadeshell's :class:`~arcadeshell.qt.page.GamePage`; the save is kept by a
:class:`~theforge.keeper.Keeper`. Beside the title: the smith's level and
experience, **Blades** (what's been made), and the theme. What the game says
shows in the status bar.
"""

from __future__ import annotations

from pathlib import Path

from arcadeshell.qt.page import GamePage
from arcadeshell.qt.style import set_kind
from PySide6.QtGui import QCloseEvent, QShowEvent
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget

from theforge.desktop.style import stylesheet
from theforge.keeper import Keeper
from theforge.palette import DARK, LIGHT
from theforge.spec import SPEC
from theforge.words import rack_lines, smith_text

SAID_MS = 8000  # how long the status bar shows what's said
TITLE = "The Forge"


class ForgeWindow(QMainWindow):
    """The forge, in a window of its own; the save is kept at ``path``."""

    def __init__(self, path: Path, *, light: bool = False, seed: int | None = None) -> None:
        """Open the save at ``path`` and put a game on the page (from ``seed``, or random)."""
        super().__init__()
        self.setWindowTitle(TITLE)
        self.resize(900, 1000)
        self.statusBar()  # (the keeper may have something to say at once)
        self.keeper = Keeper(path, LIGHT if light else DARK, self.say, self.show_smith)
        inside = QWidget()
        inside.setObjectName("forge")
        layout = QVBoxLayout(inside)
        layout.setContentsMargins(20, 16, 20, 8)
        self.page = GamePage(self.keeper, self.quit, "Quit")
        self.page.back.setToolTip("Close the forge (Esc)")
        layout.addWidget(self.page)
        self.setCentralWidget(inside)

        self.smith = QLabel("")
        self.smith.setObjectName("smith")
        self.blades = QPushButton("Blades")
        set_kind(self.blades, kind="secondary", size="small")
        self.blades.setToolTip("The blades you've made, and your best scores")
        self.blades.clicked.connect(lambda _checked=False: self.show_blades())
        self.theme = QPushButton("")
        set_kind(self.theme, kind="secondary", size="small")
        self.theme.clicked.connect(lambda _checked=False: self.toggle_theme())
        for widget in (self.smith, self.blades, self.theme):
            self.page.extras.addWidget(widget)
        self._restyle()
        self.page.play(SPEC, seed)
        self.show_smith()

    def quit(self) -> None:
        """Close the window (Quit, or Esc)."""
        self.close()

    def say(self, message: str) -> None:
        """Show ``message`` in the status bar for a while."""
        self.statusBar().showMessage(message, SAID_MS)

    def show_smith(self) -> None:
        """Show the smith's level and experience."""
        self.smith.setText(smith_text(self.keeper.progress))

    def show_blades(self) -> QMessageBox:
        """Show the blades made and the best scores, until OK; return the box."""
        box = QMessageBox(self)
        box.setWindowTitle("Blades")
        box.setText("\n".join(rack_lines(self.keeper.save)))
        box.exec()
        return box

    def toggle_theme(self) -> None:
        """Swap between the dark theme and the light one."""
        self.keeper.colours = DARK if self.keeper.colours is LIGHT else LIGHT
        self._restyle()

    def _restyle(self) -> None:
        colours = self.keeper.colours
        self.setStyleSheet(stylesheet(colours))
        self.theme.setText("Dark" if colours is LIGHT else "Light")
        self.theme.setToolTip(f"Use the {self.theme.text().lower()} theme")
        self.page.view.update()

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802 - Qt's name
        """Hand the keyboard to the game once the window shows."""
        super().showEvent(event)
        self.page.opened()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt's name
        """Stop the game's clock as the window closes."""
        self.page.closing()
        super().closeEvent(event)
