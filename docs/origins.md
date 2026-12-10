# The Forge: how it began

Before The Forge was a game of its own, it was designed and built inside
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), in that app's `docs/tavern-games.md`. These
are its sections from there, moved here unchanged on 2026-12-10 as the game's history.
Names and paths in them are the app's at the time. What the game is now is
[design.md](design.md).

## Brick Breaker (built)

A tall field (28 by 36 units) with a wall of 14 by 8 bricks near the top, a gap above
it, and the paddle near the bottom. The ball waits on the paddle until it's served
(Enter, up or a click), at the start and after each ball is lost. A ball that gets past
the paddle is lost; losing the third ends the game. Clear the wall and a second is built;
clearing that wins.

- **Rows score by height:** two rows each of yellow (1), green (3), orange (5) and red (7),
  so two walls are worth 896.
- **The paddle steers:** straight up off its middle, up to 60 degrees off at its ends,
  at the same speed. A ball never travels flatter than 20 degrees, so it can't bounce
  side to side for ever.
- **Speeding up:** from 15 units a second, one step faster (to 29 at most) after 4 brick
  hits, after 12, and on the first orange brick and the first red one.
- **The paddle shrinks to half** the first time the ball reaches the back wall.
- **The paddle moves** with the arrow keys or A and D, or follows the mouse (quickly,
  but not instantly). The mouse's moves are recorded inputs (`aim`), so replays hold.
- Only the bricks near the ball are tested each step, so a whole game costs little.

## Brick Breaker's next version: the forge (being designed)

Brick Breaker becomes a **forge**: breaking blocks is tempering steel. Each wall is a
blade on the anvil, and the blocks are what goes into it, good and bad. The paddle
already aims the ball (straight up off its middle, up to 60 degrees off its ends), so
"aim for the good, keep off the bad" uses a skill the game has. **The forge is Brick
Breaker's game** (decided 2026-12-05): first, and picked until another is. The classic
game stays beside it as a separate mode, **Classic**, with its own best; Brick
Breaker's games from before count as Classic's.

Decided (2026-12-05):

- **Each wall is a blade with a quality**, from 0 to 100, starting at 50. Every block
  broken moves it up, down or not at all. Clearing the wall finishes the blade with a
  **grade**, shown in the rarity colours:

  | Quality | Grade | Rarity colour |
  |---|---|---|
  | 0 to 19 | Scrap | Common |
  | 20 to 39 | Plain | Uncommon |
  | 40 to 59 | Fine | Rare |
  | 60 to 79 | Superior | Epic |
  | 80 to 100 | Masterwork | Legendary |

- **The cast**, seven kinds, drawn as placeholders (a coloured block with a letter or a
  mark, pips for health) until the art comes. Starting numbers, to tune by playing:

  | Kind | Health | Quality | What it does |
  |---|---|---|---|
  | Plain iron | 1 | 0 | The filler: points, no change to the blade |
  | Pure ore | 1 | +3 | The everyday good block |
  | Carbon | 3 | +8 | Hard, and worth the work |
  | Slag | 1 | -5 | Often in front of the good blocks: break it or go round |
  | Crack | 1 | -3 | Breaking it runs a crack into a block beside it (that block becomes a crack). Left alone, it does nothing |
  | Rust | 1 | -4 | Left alone, it spreads: every so often a plain iron or ore block beside it rusts. Sometimes it's best broken early |
  | Anvil stone | none | 0 | Unbreakable: it shapes the angles |

  A wall is cleared when every breakable block that isn't bad is gone: the bad ones
  may be left standing, so going round them is a real choice.

- **Heat**, the main trade-off. The ball warms up the longer it goes without touching
  the paddle: four levels (cold, warm, hot, white), a level about every 2 seconds, and
  a touch on the paddle cools it to cold. Heat multiplies whatever a block does to the
  blade (x1, x1.5, x2, x3), good and bad alike, so a long rally is a gamble. The ball's
  colour shows its heat.
- **Quench**, the way to soften the bad: a key (down or S; a Quench button on the phone)
  cools the ball to cold at once, for a safe hit on slag that can't be avoided. Three
  quenches a wall.
- **Might's stats**, from Might's level only, as Snake's come from Hearth's: each level
  above 1 raises the next stat in turn, up to each one's most, never picked or bought.

  | Stat | What it does |
  |---|---|
  | Arm | More damage a hit: carbon takes fewer |
  | Grip | A wider paddle |
  | Temper | Heat builds more slowly, so it's easier to hold where it's wanted |
  | Eye | Rust shows where it will spread next, and cracks where they would run |
  | Stamina | A fourth ball (then a fifth) |

  At Might level 1 every wall can still be cleared. Some optional rewards (carbon behind
  anvil stone) can need a least Arm, as Snake's treasure crates need Bite.
- **The score** is the classic's points for each block broken, and for each blade
  finished a bonus for its grade, so quality matters as well as speed.
- **Commissions: handmade, then generated.** Each wall is an order ("a farmer's sickle",
  "the captain's sword") with its own layout, drawn as a text map. A short handmade
  series (about five) brings in the cast one kind at a time; after it, walls are
  generated with the game's seeded randomness, harder as the run goes on, without end.
  A run ends when the last ball is lost.
- **Prizes**: a box for each blade finished at Fine or better, with the same boxes,
  odds and shards as Snake's. Brick Breaker's slots: ball (the spark), paddle (the
  hammer), blocks (the metal's finish), background (the forge), trail and shatter.
- **Later, if wanted**: flux (cleans the slag beside it), brittle iron (falling shards to
  catch), star metal (rare, deep in the wall), tongs (catch and re-aim the ball), the
  whetstone, and reworking a blade.

To build, in steps (all done; since phase 5a of the Town Square the forge is its own game,
[the-forge](https://github.com/MrJimmmySmitts/the-forge), and the modules named below are
its: `theforge.forge`, `theforge.court`, `theforge.drawing`, with the stats raised by
`arcadekit.growth`. The app's side is `numbergoup/shelf/bricks`):

1. **The rules** (done): `numbergoup/games/forge/`, toolkit-free and tested, on a court
   shared with the classic (`games/brick_court`: the field, the paddle, the ball and its
   bounces; the classic's rules are now just its bricks, rows and shrinking paddle).
   The stats from a Might level (`stats`, raised in turn like Snake's, through the shared
   `arcade/growth`): Arm +1 damage, Grip +0.8 paddle, Temper +0.5 s a heat level, Eye
   (1: rust's next spread, 2: cracks' too), Stamina +1 ball, each up to 2. The cast
   (`blocks`), quality, grades and heat (`blade`), five handmade commissions drawn as
   text maps (`commissions`: a farmer's sickle, a kitchen knife, a carpenter's chisel, a
   guard's spear, the captain's sword), generated walls after them (`generate`: deeper,
   cracks from the second, rust from the third, anvil stone in short runs that can't shut
   a block in) and the game (`game`). Where a crack or rust spreads next is chosen ahead,
   so Eye can show it; rust spreads every 6 s with the ball in play. Quench is the down
   key.
2. **On screen** (done): Forge and Classic are Brick Breaker's two variants on the
   computer and the phone (`forge.modes`), each with its own best; Brick Breaker's games
   noted before it had variants count as Classic's (`arcade.variants.CLASSIC`, now shared
   with Snake). `drawing/forge` draws two lines above the wall (the commission and the
   last blade's grade, the spare balls; then the quality as a bar in the grade's rarity
   colour, the grade, the heat and the quenches left), the blocks as placeholders (plain
   iron grey, ore green, carbon blue with dots for its health, slag, cracks and rust in
   reds, anvil stone dark; a letter on each but iron), Eye's warnings outlined amber, the
   ball in its heat's colour (white hot ringed red) and Might's line under the paddle.
   Quench is ↓ or S on the computer and a Quench button on the phone (shown for Classic
   too, where it does nothing). The frame benchmark has a `forge` case.
3. **Might's level** (done with step 2): the game is made with the player's Might level,
   which gives the smith its stats.
4. **Prizes** (done): a box for each blade finished at Fine or better (`forge.modes`;
   Classic earns none). 21 placeholder cosmetics for Brick Breaker in its own six slots:
   ball, hammer (the paddle), metal finish (the blocks), forge (the background), trail
   and shatter (the catalogue's `SLOTS` says each game's, and the Prizes window lists
   them in that order). `drawing/brick_look` draws both variants in what's worn: the
   ball's colour is its cold one (heat still shows), a finish tints the blocks but keeps
   each kind's colour, the forge's colour is softened into the theme, a trail follows the
   moving ball, and a shatter rings each block for 0.3 s after it breaks (the court keeps
   what broke lately, for drawing only).

Still open:

- **Where a run starts**: at the first commission, or further on (as for Snake).
