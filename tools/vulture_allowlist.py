"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's ``update``, ``pointed`` and ``aimed``; arcadeshell's screens call the
keeper's host methods; Number Go Up imports
``fine_blades`` (its prize boxes). Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.update  # unused method (src\theforge\court.py)
_.pointed  # unused method (src\theforge\court.py:156)
_.aimed  # unused method (src\theforge\court.py:163)
_.player  # unused method (src\theforge\keeper.py:53)
_.remember_variant  # unused method (src\theforge\keeper.py:63)
_.records  # unused method (src\theforge\keeper.py:69)
_.finished  # unused method (src\theforge\keeper.py:74)
_.prize_earned  # unused method (src\theforge\keeper.py:82)
fine_blades  # unused function (src\theforge\modes.py:33)
_.say  # unused method (src\theforge\keeper.py)
