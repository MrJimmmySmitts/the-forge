# The Forge

Temper blades in a brick-breaking forge. Each wall is a blade on the anvil: break the
pure ore and carbon to raise its quality, keep off the slag, cracks and rust, and mind
the ball's heat, which makes every block count more. Finish blades to level up your
smith. The classic Brick Breaker is beside it.

Free, offline and private: no accounts, servers or tracking. For Windows, Linux and
Android. It's also a game in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up),
which imports it. The design: [docs/design.md](docs/design.md).

## Play

- **Desktop:** download the zip (Windows) or tar.gz (Linux) from the
  [releases](https://github.com/MrJimmmySmitts/the-forge/releases), unpack it anywhere,
  and run `TheForge`. Or, with Python 3.11+, `python -m pip install -r requirements/app.txt -e .`
  then `python -m theforge` (`--light` for the light theme).
- **Android:** install the APK from the releases (allow installing from your browser
  or files app when asked).

Arrow keys, A and D or the mouse move the paddle; Enter, ↑ or a click serves; ↓ or S
quenches a hot ball; Space pauses; Esc quits. On the phone, slide along the strip under
the field, tap to serve, and tap Quench.

Your progress is kept in `save.json`: `%APPDATA%\TheForge` on Windows,
`~/.local/share/theforge` on Linux, the app's own storage on Android.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the forge editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task phone` (the phone's screen in a window) |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 116 scenes, and which play or look different (`tools/scenes.py`) |
| After changing the controls, or adding a rule | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand, in the same nine sections) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `theforge` package

| Module | What's in it |
| --- | --- |
| `court` | The field, paddle and ball both modes share (no toolkit, like everything but the apps) |
| `classic` | Brick Breaker's rules |
| `forge/` | The forge: `stats` (the smith's, from a level), `blocks` (the cast), `blade` (quality, grades, heat), `commissions` (the handmade walls), `generate` (the endless ones), `spreading` (cracks and rust, each an AlloEngine `Rule`), `game` (the rules) |
| `modes` | The two modes, `make()` one, and `fine_blades()` |
| `trim`, `smith` | What the forge is drawn in, and who's at it (a level and a trim) |
| `palette` | The light and dark themes, and each grade's colour |
| `drawing/` | Drawn through sketchkit's `Sketch`: `look` (the colours), `classic`, `forge` |
| `progress` | Experience from blades, and levels |
| `save`, `ledger` | The save file (checked as it's read), and noting a finished game in it |
| `words` | What's said: a finished game, the smith, the blades made |
| `spec`, `keeper` | The forge as arcadeshell's screens show it, and the host they're given over the save |
| `embed` | All another app (Number Go Up) takes, in one place: the game without the standalone save, keeper or apps (`tests/test_embed.py` checks it loads no toolkit) |
| `app` | The forge standing alone, as arcadeshell's `App`: its title, colours, save, the smith's level and the blades |
| `desktop/`, `phone/` | Opening that in arcadeshell's window (Qt) and phone screen (Flet) |

The libraries are from [alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits),
asked for by version range in `pyproject.toml` (any release in it will do, so an app
takes a kits fix without waiting for this game) and pinned by tag in
`requirements/libs.txt`, the one tested here (v0.63.0): `arcadekit` (the game
core), `sketchkit` (drawing), `arcadeshell` (the game's screens on the desktop and
the phone, and the records popped up after a game that wins or places; it brings
`menukit`, `settingskit` and `hudkit`, pinned beside it), `savekit` (the
save: where it's kept, written whole, checked when read) and `recordkit` (the records: a
top 10 of scores in each mode).

### Releases

Bump the version in `pyproject.toml` and `mobile/pyproject.toml` (a test checks they
agree), commit, then push a tag such as `v0.2.0`: the Release workflow builds the
downloads and makes a draft release to check and publish. The APK is signed with the
upload key in the repository's Actions secrets (`ANDROID_UPLOAD_KEYSTORE_BASE64`,
`ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD`,
`ANDROID_UPLOAD_KEY_PASSWORD`); without them it's debug-signed. A phone installs
that, but each build is signed with a different key, so it can't update one already there.

## Licence

Proprietary: © 2026 AlloWorld, all rights reserved. See [LICENSE](LICENSE) for the end-user licence.
