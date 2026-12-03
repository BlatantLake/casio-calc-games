# Boom Valley

A turn-based artillery duel for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Two tanks face each other across random hills. Aim, set your power, read the wind, and fire. Explosions dig craters, so tanks can fall in and take extra damage. You can drive your tank to dodge, and the CPU drives too.

Each tank starts with 100 health, and the game ends when one of them reaches 0. The wind (shown at the top) pushes your shells and sometimes changes between shots. Each turn you can drive up to 20 steps, and each tank has 3 heavy shells per game.

## Menus

The main menu shows how many games you have won and lost against the CPU this session, or after a two-player game, how many games each player has won. Pick **THEME** to switch the colour theme: NIGHT, PAPER, CANDY or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick **1 PLAYER** or **2 PLAYERS**. For 1 player, then pick how good the CPU is: **EASY**, **NORMAL** or **HARD**. The harder the level, the closer the CPU's shots land.

Press `DEL` (calculator) or `Esc` (PC) during your turn to open the **pause menu**, which shows each tank's health:

- **RESUME**: carry on playing.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When a game ends, pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `boom.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Under 300 lines for the calculator. |
| `boom_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` | Aim left / right |
| `^` `v` | Power up / down |
| `4` `6` / `8` `2` | Aim / power in steps of 5 |
| `\|<` `>\|` | Drive left / right (20 fuel per turn) |
| `1` | Heavy shell on/off (3 per game) |
| `OK` or `EXE` | Fire |
| `DEL` | Pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| `A` `D` | Aim left / right |
| `W` `S` | Power up / down |
| `Shift` + `WASD` | Steps of 5 |
| `Q` `E` | Drive left / right |
| `1` | Heavy shell on/off |
| `Space` | Fire |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

## Two players

In a **2 PLAYERS** game, a second person takes the CPU's place. The two players share one calculator or keyboard and take turns: **P1** is the blue tank on the left and **P2** is the red tank on the right. The controls are the same as above, and the screen says whose turn it is before each shot. The players take turns going first.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
