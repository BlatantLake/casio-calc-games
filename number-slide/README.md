# Number Slide

A sliding number puzzle for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

The board is a 4×4 grid of numbered tiles. Each move slides every tile as far as it can go in one direction. When two tiles with the same number meet, they join into one tile worth their sum (2+2 makes 4, 4+4 makes 8, and so on). After every move, a new tile appears in an empty space. Try to build a 2048 tile. The game ends when the board is full and no tiles can join.

### Scoring

- Each join adds the new tile's value to your score.

## Menus

The main menu shows your best score for the session and the score of your last game. Pick **THEME** to switch the colour theme: NIGHT, PAPER, FOREST, CANDY or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick which new tiles appear:

- **2 ONLY**: every new tile is a 2.
- **2 AND 4**: most new tiles are 2s, and 1 in 10 is a 4.
- **BACK**: go back to the main menu.

Press `DEL` (calculator) or `Esc` (PC) during a game to open the **pause menu**:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `slide.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. |
| `slide_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Slide the tiles |
| `4` `6` `8` `2` | Slide the tiles (left, right, up, down) |
| `OK` or `EXE` | Choose in menus |
| `DEL` | Pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Slide the tiles |
| `Space` or `Enter` | Choose in menus |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
