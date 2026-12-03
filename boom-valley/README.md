# Boom Valley

A turn-based artillery duel for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Two tanks face each other across random hills. Aim, set your power, read the wind, and fire. Explosions dig craters, so tanks can fall in and take extra damage. You can drive your tank to dodge, and the CPU drives too.

Each tank starts with 100 health, and the game ends when one of them reaches 0. The wind (shown at the top) pushes your shells and sometimes changes between shots. Each turn you can drive up to 20 steps, and each tank has 3 heavy shells per game.

## Menus

The main menu lets you play against the CPU on **EASY**, **NORMAL** or **HARD**: the harder the level, the closer the CPU's shots land. It also keeps a count of your wins and losses for the session.

Press `DEL` (calculator) or `Esc` (PC) during a game to go back to the menu. When a game ends, pick **PLAY AGAIN**, **MAIN MENU** or **QUIT**.

## Files

| File | For | Notes |
|---|---|---|
| `boom.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Kept under 300 lines for the calculator. |
| `boom_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |
| `boom2.py` | fx-CG100 calculator | Two-player version (see below). |
| `boom2_pc.py` | PC | Two-player version for PC. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` | Aim left / right |
| `^` `v` | Power up / down |
| `4` `6` / `8` `2` | Aim / power in steps of 5 |
| `\|<` `>\|` | Drive left / right (20 fuel per turn) |
| `1` | Heavy shell on/off (3 per game) |
| `OK` or `EXE` | Fire |
| `DEL` | Back to menu (in a menu: quit) |

## PC controls

| Key | Action |
|---|---|
| `A` `D` | Aim left / right |
| `W` `S` | Power up / down |
| `Shift` + `WASD` | Steps of 5 |
| `Q` `E` | Drive left / right |
| `1` | Heavy shell on/off |
| `Space` | Fire |
| `Esc` or `Backspace` | Back to menu (in a menu: quit) |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

## Two-player version

`boom2.py` (calculator) and `boom2_pc.py` (PC) replace the CPU with a second person. The two players share one calculator or keyboard and take turns: **P1** is the blue tank on the left and **P2** is the red tank on the right. The controls are the same as above, and the screen says whose turn it is before each shot. The players take turns going first, and the menu keeps a score of wins for each.

Copy `boom2.py` to the calculator the same way as `boom.py`, or run `python3 boom2_pc.py` on PC.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
