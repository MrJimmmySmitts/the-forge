"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("theforge.app", "theforge.progress", "alloengine.keeper", "theforge.desktop",
              "theforge.phone", "theforge.__main__", "PySide6", "flet")  # fmt: skip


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
        self.assertEqual([key for key, _ in embed.MODES], [embed.FORGE, embed.CLASSIC])
        game = embed.make(1, embed.FORGE, embed.Smith(4, embed.Worn(ball="#112233")))
        assert isinstance(game, embed.Forge)
        self.assertEqual(game.stats, embed.for_level(4))
        self.assertEqual(game.worn.ball, "#112233")


if __name__ == "__main__":
    unittest.main()
