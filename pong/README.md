# Pong

The classic bat and ball game, for the **Casio fx-CG100** graphing calculator, with a PC version too. Play against the CPU (easy, medium or hard) or with two players.

## How to play

Each player has a paddle: yours is on the left, and the CPU's or player 2's is on the right. The ball bounces off the top and bottom walls. Hit it back with your paddle. If it gets past a paddle, the other side scores a point. The first to **7 points** wins.

While you play, the whole screen is the court. A thin bar along the top shows the left score, the game you are playing and the right score.

After each point the ball waits by the net for a moment, then goes towards the side that just lost the point.

Where the ball hits your paddle sets the angle it flies off at: the middle sends it straight back, and the ends send it off at a steep angle. The ball keeps getting faster the longer a rally lasts, and a little faster again with every hit. Each point starts at the slow speed again.

### Against the CPU

Pick **PLAY**, then a CPU level:

| Level | How the CPU plays |
|---|---|
| EASY | Moves slowly and only reacts once the ball is in its half. |
| MEDIUM | Follows the ball as soon as it heads its way. |
| HARD | Moves fast and works out where the ball will arrive, bounces and all. It still misjudges now and then. |

The main menu shows your wins and losses against the CPU this session.

### 2 players

Pick **PLAY**, then **2 PLAYERS**. Player 1 has the left paddle and player 2 the right.

The calculator reads only one key at a time, so the two players can't move at the same instant, so only the player whose half of the court the ball is in can move their paddle. While the ball waits by the net, the player it is about to go to can move.

## Menus

Pick **THEME** to switch the colour theme: NIGHT, PAPER or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

The **pause menu** shows the score:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `pong.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Under 300 lines for the calculator. |
| `pong_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `^` `v` or `8` `2` | Move your paddle (hold; it speeds up) |
| `SHIFT` / `0` | 2 players: move player 1's paddle (left) up / down while the ball is in your half (`^` `v` and `8` `2` work too) |
| `TOOLS` / `EXE` | 2 players: move player 2's paddle (right) up / down while the ball is in your half |
| `OK` or `EXE` | Choose in menus |
| `DEL` | Pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| `W` `S` or `Up` `Down` | Move your paddle (2 players: player 1's, on the left) |
| `I` / `K` | 2 players: move player 2's paddle (right) up / down while the ball is in your half (player 1 taps `W` / `S`) |
| `Space` or `Enter` | Choose in menus |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
