"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("theforge.app", "theforge.keeper", "theforge.save", "theforge.ledger",
              "theforge.progress", "theforge.words", "theforge.desktop", "theforge.phone",
              "theforge.__main__",
              "PySide6", "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_game_brings_in_no_toolkit_and_none_of_the_standalone_app(
        self,
    ) -> None:
        script = "import sys; import theforge.embed; print(' '.join(sorted(sys.modules)))"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        pulled = sorted(name for name in loaded if name.startswith(STANDALONE))
        self.assertEqual(pulled, [])
        self.assertIn("theforge.forge.game", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from theforge import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual(embed.SPEC.name, "The Forge")
        self.assertGreater(len(embed.MODES), 1)


if __name__ == "__main__":
    unittest.main()
