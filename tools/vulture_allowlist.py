"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's ``pointed`` and ``aimed``; arcadeshell's screens call the
keeper's host methods; Flet reads the page's settings; Number Go Up imports
``fine_blades`` (its prize boxes). Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.pointed  # unused method (src\theforge\court.py:156)
_.aimed  # unused method (src\theforge\court.py:163)
_.player  # unused method (src\theforge\keeper.py:53)
_.remember_variant  # unused method (src\theforge\keeper.py:63)
_.records  # unused method (src\theforge\keeper.py:69)
_.finished  # unused method (src\theforge\keeper.py:74)
_.prize_earned  # unused method (src\theforge\keeper.py:82)
fine_blades  # unused function (src\theforge\modes.py:33)
_.title  # unused attribute (src\theforge\phone\app.py:63)
_.bgcolor  # unused attribute (src\theforge\phone\app.py:65)
_.on_app_lifecycle_state_change  # unused attribute (src\theforge\phone\app.py:75)
_.value  # unused attribute (src\theforge\phone\app.py:52): Flet shows a Text's value
