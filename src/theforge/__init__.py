"""The Forge: temper blades in a brick-breaking forge, on the desktop and Android.

The rules and drawing have no toolkit: :mod:`theforge.court` (the field, paddle
and ball), :mod:`theforge.classic` (Brick Breaker), :mod:`theforge.forge` (the
forge), :mod:`theforge.modes` (making either), :mod:`theforge.drawing`. The
smith (:mod:`theforge.smith`, :mod:`theforge.trim`) and their progress
(:mod:`theforge.progress`) are kept in a save (:mod:`theforge.save`,
:mod:`theforge.ledger`); :mod:`theforge.keeper` is the host arcadeshell's
screens are given, and :mod:`theforge.spec` the game as they show it;
:mod:`theforge.embed` is all another app takes. :mod:`theforge.app`
is the forge standing alone, opened by :mod:`theforge.desktop` (Qt) and
:mod:`theforge.phone` (Flet) in arcadeshell's window and screen.
"""
