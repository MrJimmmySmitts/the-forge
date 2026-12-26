"""The court both modes are played on, described: :data:`COURT` (no toolkit).

The engine moves the paddle and the ball on it (:class:`ballkit.bricks.BrickGame`). Where the
ball meets the paddle sets its angle, up to 60 degrees off at the ends; it speeds up after 4 hits
and after 12, and a mode may add more; and it never runs flatter than 20 degrees, so it can't
bounce side to side for ever.
"""

from __future__ import annotations

from ballkit.bricks import Court
from ballkit.grid import WallGrid

WIDTH, HEIGHT = 28.0, 36.0
COLUMNS = 14
MOST_ROWS = 10  # a wall's deepest, leaving room to play under it
WALL_TOP = 4.0  # the gap above the wall, for the ball to get behind it
PADDLE_TOP = 33.0
PADDLE_WIDTH = 4.0
SPEEDS = (15.0, 18.5, 22.0, 25.5, 29.0)  # the ball's, one more each time it speeds up
SPEED_UP_HITS = (4, 12)
BALLS = 3

GRID = WallGrid(COLUMNS, MOST_ROWS, width=WIDTH / COLUMNS, height=1.0, top=WALL_TOP)
COURT = Court(WIDTH, HEIGHT, GRID, PADDLE_TOP, PADDLE_WIDTH, SPEEDS, SPEED_UP_HITS)
