# Breakout

Smash every brick with a bouncing ball, for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Rows of coloured bricks fill the top of the screen. Move the paddle along the bottom to keep the ball in play: each brick the ball hits breaks. Clear every brick to finish the level.

While you play, the whole screen is the game. A thin bar along the top shows your score on the left, the level in the middle and the balls you have left on the right.

At the start of each level, and after you lose a ball, the ball sits on the paddle. Launch it when you are ready.

Where the ball lands on the paddle sets the angle it flies off at: the middle sends it straight up, and the ends send it off at a steep angle. Use this to aim at the bricks you want.

### Points and levels

| Row | Points |
|---|---|
| Top | 60 |
| 2nd | 50 |
| 3rd | 40 |
| 4th | 30 |
| 5th | 20 |
| Bottom | 10 |

Clearing a level gives a bonus for each ball you still have, and one extra ball (up to 5). Each level has a new brick pattern, a slightly faster ball and a slightly narrower paddle. From level 3 on, the top rows have **pale bricks** that take two hits. The ball also speeds up a little with every brick it breaks.

You start with 3 balls. Miss the ball with the paddle and you lose one. The game ends when you have none left.

### 2 players

Pick **PLAY**, then **2 PLAYERS**. The players take turns, like the arcade original. Each player has their own wall of bricks, their own score, level and 3 balls. Player 1 plays until they miss the ball, then player 2 plays their own wall, picking up where they left off, and so on. A player who runs out of balls sits out while the other plays on. When both are out of balls, the higher score wins.

Both players use the same keys, each on their own turn.

The top bar shows both scores and both players' balls, with whose turn it is lit up and the level of the player playing in the middle.

## Menus

After **PLAY**, pick **1 PLAYER** or **2 PLAYERS**. The main menu shows your best 1-player score and your last score this session. Pick **THEME** to switch the colour theme: NIGHT, PAPER or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

PAPER has a white background, so it draws the screen at the start of each level faster than the dark themes.

The **pause menu** shows your score and level (2 players: both scores):

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `breakout.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Under 300 lines for the calculator. |
| `breakout_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` or `4` `6` | Move the paddle (hold; it speeds up) |
| `OK`, `EXE`, `^` or `8` | Launch the ball |
| `OK` or `EXE` | Choose in menus, next level |
| `DEL` | Pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| `A` `D` or `Left` `Right` | Move the paddle (hold; it speeds up) |
| `Space`, `Enter`, `W` or `Up` | Launch the ball |
| `Space` or `Enter` | Choose in menus, next level |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
