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
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task preview:wall -- 6` (from a later wall), `task phone` (the phone's screen in a window) |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 132 scenes, and which play or look different (`tools/scenes.py`) |
| After changing the controls, or what the game is made of | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand, in the same nine sections) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `theforge` package

Everything but `desktop/` and `phone/` is toolkit-free (`tests/test_layout.py` checks).

| Module | What's in it |
| --- | --- |
| `court` | The field both modes are played on, described as a ballkit `Court`: its size, the ball's speeds, the paddle |
| `classic` | Brick Breaker: a ballkit `BrickGame` of two walls in four colours |
| `forge/` | The forge: `game` (a `BrickGame` where each wall is a blade), `blocks` (the cast), `blade` (quality, grades, heat), `commissions` (the handmade walls, and the recipe for the endless ones), `stats` (the smith's, from a level) |
| `modes`, `smith` | The two modes, `make()` one, `fine_blades()`; and who's at it (a level and what they wear) |
| `drawing/` | How each mode differs from ballkit's `BrickLook`: its colours, marks and the lines above the wall |
| `palette` | The light and dark themes, and each grade's colour |
| `progress` | What's kept between games: experience from blades, levels, records and blades made, in alloengine's save |
| `spec`, `app`, `embed` | The forge as arcadeshell shows it, standing alone, and all another app (Number Go Up) takes |
| `desktop/`, `phone/` | Opening it in arcadeshell's window (Qt) and phone screen (Flet) |

The game is made of AlloEngine's parts, from
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits): `ballkit` plays it and shows
it (the ball, the paddle, the walls and what spreads through them), `hudkit` has the lines and
bars above the wall, and `alloengine` keeps the save and stands the app alone. They're pinned by
tag in `requirements/libs.txt`, by range in `pyproject.toml`.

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
