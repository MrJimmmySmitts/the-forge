# The Forge

Breaking blocks is tempering steel: every wall is a blade on the anvil, and you choose what goes in.

## What it is

Each wall is a blade, and the blocks are what goes into it, good and bad. The paddle already aims the
ball (straight up off its middle, up to 60 degrees off its ends), so "aim for the good, keep off the
bad" uses a skill the game has.

The Forge began as Brick Breaker's next version in
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), and became a game of its own on
2026-12-08. How it began is in [origins.md](origins.md).

There are two modes, each with its own records: **Forge** (first, and picked until another is),
commission after commission until the last ball is lost; and **Classic**, Brick Breaker as it was.

It's free and offline: no accounts, servers or tracking. It runs on Windows, Linux and Android,
and inside Number Go Up as one of its Side Quests.

## The world

You're a smith at the anvil, taking orders one after another: first a farmer's sickle, and by the
sixth, the king's greatsword. There's no story beyond the orders. Each blade you finish teaches the
smith something, and the better the blade, the more.

## How it plays

Serve the ball, aim it at the good blocks and round the bad ones, and quench it before a hot ball hits
something you'd rather it didn't. Clear the wall and the blade is finished; the next order waits. The
run is over when the last ball is lost.

### The field

28 by 36 units: the wall near the top with a gap above it, the paddle near the bottom.
The ball waits on the paddle until it's served (Enter, ↑ or a click; a tap on the phone).
A ball never travels flatter than 20 degrees, so it can't bounce side to side for ever.
The paddle moves with the arrows or A and D, follows the mouse, or follows a finger
along the strip under the play area on the phone. The mouse's moves are recorded inputs,
so a game replays exactly from its seed.

### The blade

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

### Heat and quench

The ball warms a level about every 2 seconds off the paddle (cold, warm, hot, white),
and a touch on the paddle cools it. Heat multiplies whatever a block does to the blade
(x1, x1.5, x2, x3), good and bad alike, so a long rally is a gamble. **Quench** (↓ or S;
the Quench button on the phone) cools it at once, three times a wall.

### The smith

The smith's stats come from their **level** alone: each level above 1 raises the next
stat in turn, up to each one's most (the engine's `raise_in_turn`). Nothing is bought or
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
blade Fine or better: `fine_blades`), cosmetics (what's `Worn`) and synced scores.

### Records

Each mode keeps its top 10 scores, each with the day it was played. A win always pops
them up (the engine's records), the new game marked and the other mode's a pick away;
any other game does if it places, so the first ten games of a mode always do, then only
the ones that make the top 10.

### The save

A small JSON file on the device (`save.json`): the experience, the mode last picked, each
mode's top 10 scores (each with its day: a recordkit `RecordBook` under `records`; an older
save's best score carries on as its first) and games played, and the blades made by grade. It's written whole
after each game. What's read is checked first; a damaged save is put aside as
`save.json.damaged`, and the smith starts afresh.

<!-- engine: controls -->
### Controls

- Arrow keys, A and D, or the mouse move the paddle
- Enter, ↑ or a click serves
- At the forge, ↓ or S quenches a hot ball

| Control | Keys |
| --- | --- |
| Left | Left, A |
| Right | Right, D |
| Up | Up, W |
| Down | Down, S |
| Action | Enter |
| Alt | X |
| Pause | Space |

Variants: Forge, Classic.
<!-- engine: end -->

## What's in it

### The blocks

| Kind | Health | Quality | What it does |
|---|---|---|---|
| Plain iron | 1 | 0 | The filler: points, no change to the blade |
| Pure ore | 1 | +3 | The everyday good block |
| Carbon | 3 | +8 | Hard, and worth the work |
| Flux | 1 | +2 | Breaking it turns the slag, cracks and rust beside it into plain iron |
| Slag | 1 | -5 | Often in front of the good blocks: break it or go round |
| Crack | 1 | -3 | Breaking it runs a crack into a block beside it |
| Rust | 1 | -4 | Left standing, it spreads into a block beside it every 6 seconds |
| Anvil stone | none | 0 | Unbreakable: it shapes the angles |

A wall is cleared when every block that isn't bad is gone: the bad ones may be left
standing, so going round them is a real choice. Where a crack or rust spreads next is
chosen ahead, so Eye can show it.

Cracks and rust are two of the engine's own ways to spread (ballkit's `RunsOn` and `Creeps`), named
where the forge builds its wall; flux is its `Changes`. A new block that does something to the wall
names one too, or gives the engine another.

Iron cleaned from slag has to be broken like any other, so breaking flux trades a risk for a little
work, and clears the way to what the slag was guarding.

### Commissions

Each wall is an order with its own layout, drawn as a text map: six handmade ones bring
in the cast one kind at a time (a farmer's sickle, a kitchen knife, a carpenter's chisel,
a guard's spear, the captain's sword, the king's greatsword); after them, walls are generated from the game's
seed, harder as the run goes on, without end.

### Classic

Two walls of 14 by 8 bricks, rows worth 1, 3, 5
and 7 by height (two walls are worth 896), three balls, the ball speeding up after 4
and 12 hits and on the first orange and red bricks, the paddle shrinking to half the
first time the ball reaches the back wall. Clearing both walls wins.

## What it's made of

<!-- engine: roles -->
### Entity: what's there

None of its own.

### Behaviour: where they go next

None of its own.

### Action: what's done

None of its own.

### Effect: what's on someone for a while

None of its own.

### Rule: what's in force, told of each moment

The engine's own: `Changes`, `Creeps`, `RunsOn`.

### Piece: what's on the screen

The engine's own: `Bar`, `Dots`, `Words`.
<!-- engine: end -->

## How it looks and sounds

A light theme and a dark one, forge orange on each (`palette`). The drawing uses only the theme's
colours, so an app's own palette draws it as well; the grades keep the loot colours on any of them.

It's in plain shapes, with no art: each block is a box in its colour, with a letter for anything but
plain iron, and dots for the health carbon has left. Above the wall are the order, the spare balls,
the blade's quality as a bar in its grade's colour, the ball's heat in words, and the quenches left.
The ball's own colour is its heat too. Where Eye sees a crack or rust going next is outlined. There's
no sound.

What's worn (ball, paddle, finish, backdrop, trail and break effect: ballkit's `Worn`) comes from Number Go
Up. On its own the smith is plain.

## What was decided

- **Bad blocks may be left standing.** Only the good ones must go, so going round is a real choice.
- **Heat multiplies good and bad alike**, so a long rally is a gamble and not simply a reward.
- **Where cracks and rust go is chosen ahead**, so a smith with the Eye can plan for it.
- **Levels come from play, and nothing is bought or picked**: the same level always plays the same,
  and level 1 can clear every wall.
- **Anvil stone comes in short runs**, so a generated wall never shuts a block in.
- **The classic stays** as it was, teaches nothing, and keeps its own records.
- **Made from the engine alone** (26 December 2026). The ball, the paddle, the walls, what spreads,
  the heat's build-up, the bars and lines, the save and the levels are all AlloEngine's; what's here
  is the numbers, the words, the colours, the walls, and what a blade is. It plays and looks as it
  did, but for two small things: a break effect that's worn fades while the next ball waits, instead
  of freezing, and in the classic the ball passes over the spare balls, not under them.

- **Flux by description** (26 December 2026): a kind, its colour, a wall and a line naming the
  engine's `Changes`, which it gained for this. Cracks and rust are cleaned as slag is.

## Where it stands

Both modes are built, on the computer and the phone, from AlloEngine's parts, and play as they always
have.

A bot that follows the ball but doesn't aim (12 games each at levels 1 and 11) finishes its first
blade in 2 to 5½ minutes, about 3 on average, and the top level is no quicker than the first. Whether
that's too long is for playing to say.

<!-- engine: kits -->
Made with: AlloEngine, arcadekit, sketchkit, hudkit, arcadeshell, ballkit.
<!-- engine: end -->

## What's next

- **Where a run starts**: at the first commission, or further on.
- **Later, if wanted**: brittle iron (falling shards to
  catch), star metal (rare, deep in the wall), tongs (catch and re-aim the ball), the
  whetstone, and reworking a blade.
- **Art, sound**, and a cosmetic to earn on its own.
