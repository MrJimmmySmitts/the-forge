# The Forge: the design

Breaking blocks is tempering steel. Each wall is a blade on the anvil, and the blocks
are what goes into it, good and bad. The paddle already aims the ball (straight up off
its middle, up to 60 degrees off its ends), so "aim for the good, keep off the bad" uses
a skill the game has. The forge began as Brick Breaker's next version in
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), and became a game of its
own on 2026-12-08; Number Go Up imports it.

How it began, inside Number Go Up, is in [origins.md](origins.md).

## Two modes

- **Forge** (first, and picked until another is): commission after commission, until
  the last ball is lost.
- **Classic**: Brick Breaker as it was. Two walls of 14 by 8 bricks, rows worth 1, 3, 5
  and 7 by height (two walls are worth 896), three balls, the ball speeding up after 4
  and 12 hits and on the first orange and red bricks, the paddle shrinking to half the
  first time the ball reaches the back wall.

Each keeps its own best score.

## The field

28 by 36 units: the wall near the top with a gap above it, the paddle near the bottom.
The ball waits on the paddle until it's served (Enter, ↑ or a click; a tap on the phone).
A ball never travels flatter than 20 degrees, so it can't bounce side to side for ever.
The paddle moves with the arrows or A and D, follows the mouse, or follows a finger
along the strip under the play area on the phone. The mouse's moves are recorded inputs,
so a game replays exactly from its seed.

## The blade

Each wall is a blade with a **quality** from 0 to 100, starting at 50. Every block broken
moves it, by the block's quality times the ball's heat. Clearing the wall finishes the
blade with a **grade**, in the loot colours, and a bonus to the score:

| Quality | Grade | Colour | Bonus |
|---|---|---|---|
| 0 to 19 | Scrap | grey (common) | 0 |
| 20 to 39 | Plain | green (uncommon) | 10 |
| 40 to 59 | Fine | blue (rare) | 25 |
| 60 to 79 | Superior | purple (epic) | 50 |
| 80 to 100 | Masterwork | orange (legendary) | 100 |

## The cast

| Kind | Health | Quality | What it does |
|---|---|---|---|
| Plain iron | 1 | 0 | The filler: points, no change to the blade |
| Pure ore | 1 | +3 | The everyday good block |
| Carbon | 3 | +8 | Hard, and worth the work |
| Slag | 1 | -5 | Often in front of the good blocks: break it or go round |
| Crack | 1 | -3 | Breaking it runs a crack into a block beside it |
| Rust | 1 | -4 | Left standing, it spreads into a block beside it every 6 seconds |
| Anvil stone | none | 0 | Unbreakable: it shapes the angles |

A wall is cleared when every block that isn't bad is gone: the bad ones may be left
standing, so going round them is a real choice. Where a crack or rust spreads next is
chosen ahead, so Eye can show it.

## Heat and quench

The ball warms a level about every 2 seconds off the paddle (cold, warm, hot, white),
and a touch on the paddle cools it. Heat multiplies whatever a block does to the blade
(x1, x1.5, x2, x3), good and bad alike, so a long rally is a gamble. **Quench** (↓ or S;
the Quench button on the phone) cools it at once, three times a wall.

## Commissions

Each wall is an order with its own layout, drawn as a text map: five handmade ones bring
in the cast one kind at a time (a farmer's sickle, a kitchen knife, a carpenter's chisel,
a guard's spear, the captain's sword); after them, walls are generated from the game's
seed, harder as the run goes on, without end.

## The smith

The smith's stats come from their **level** alone: each level above 1 raises the next
stat in turn, up to each one's most (arcadekit's `raise_in_turn`). Nothing is bought or
picked, so the same level always plays the same, and level 1 can clear every wall.

| Stat | Each point (at most 2) |
|---|---|
| Arm | One more damage a hit: carbon takes fewer |
| Grip | A paddle 0.8 units wider |
| Temper | Heat builds half a second slower a level |
| Eye | 1: rust shows where it spreads next; 2: cracks where they'd run |
| Stamina | Another ball |

**On its own, the forge levels the smith from the blades they finish** (2026-12-08): each
blade teaches by its grade (Scrap 1 XP, Plain 2, Fine 3, Superior 4, Masterwork 6), and
level `n` takes `10 × (n-1) × n / 2` XP (level 2 at 10, 3 at 30, 4 at 60), up to level
11, where every stat is at its most. The classic teaches nothing. **In Number Go Up** the
level is the character's instead, and the app brings its own prize boxes (one for each
blade Fine or better: `fine_blades`), cosmetics (a `Trim`) and synced scores.

## The save

A small JSON file on the device (`save.json`): the experience, the mode last picked, each
mode's top 10 scores (each with its day: a recordkit `RecordBook` under `records`; an older
save's best score carries on as its first) and games played, and the blades made by grade. It's written whole
after each game. What's read is checked first; a damaged save is put aside as
`save.json.damaged`, and the smith starts afresh.

## Still open

- **Where a run starts**: at the first commission, or further on.
- **Later, if wanted**: flux (cleans the slag beside it), brittle iron (falling shards to
  catch), star metal (rare, deep in the wall), tongs (catch and re-aim the ball), the
  whetstone, and reworking a blade.
- Art, sound, and a cosmetic to earn on its own.

## Records

Each mode keeps its top 10 scores, each with the day it was played. A win always pops
them up (arcadeshell's records), the new game marked and the other mode's a pick away;
any other game does if it places, so the first ten games of a mode always do, then only
the ones that make the top 10.
