# Minesweeper

A mine finding puzzle for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Mines are hidden under some of the cells on the board. Open every cell that has no mine under it to win. Open a mine and the game is over.

An opened cell shows a number: how many mines are in the 8 cells around it. A blank cell has no mines around it, so the cells around it open by themselves. Use the numbers to work out where the mines are, and put a flag on each cell you know has a mine.

- Your first cell is always safe, and so are the cells around it.
- Opening a number whose mines are all flagged opens the rest of the cells around it. If one of your flags is wrong, this can set off a mine!
- The cursor wraps around: move off one edge and it comes back on at the other.

When you hit a mine, every mine is shown, the one you hit in red. Flags on cells with no mine under them are shown in a different colour.

### Levels

| Level | Board | Mines |
|---|---|---|
| EASY | 9×9 | 10 |
| MEDIUM | 12×12 | 22 |
| HARD | 16×16 | 40 |

## Menus

The main menu shows how many games you have won and played this session. Pick **PLAY** and then a level to start. Pick **THEME** to switch the colour theme: NIGHT, PAPER, FOREST or CANDY. The theme stays the same until you quit. **CONTROLS** shows the keys.

During a game, the panel shows how many mines are left to flag, how many safe cells are still covered, your wins at this level, your win streak (and best streak) at this level and how much of the board you have cleared.

Press `DEL` (calculator) or `Esc` (PC) during a game to open the **pause menu**:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When the game ends, pick **PLAY AGAIN** (same level) or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `mines.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. |
| `mines_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the cursor (hold to keep moving) |
| `4` `6` `8` `2` | Move the cursor (left, right, up, down, hold to keep moving) |
| `OK` or `EXE` | Open the cell, choose in menus |
| `\|<` `>\|` or `5` | Put a flag on the cell, or take it off |
| `DEL` | Pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the cursor (hold to keep moving) |
| `Space` or `Enter` | Open the cell, choose in menus |
| `F`, `Q`, `E` or `Tab` | Put a flag on the cell, or take it off |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
