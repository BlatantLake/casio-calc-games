# Boom Valley

A turn-based artillery duel for the **Casio fx-CG100** graphing calculator, with a PC version too.

Two tanks face each other across random hills. Aim, set your power, read the wind, and fire. Explosions dig craters, so tanks can fall in and take extra damage. You can drive your tank to dodge, and the CPU drives too.

## Files

| File | For | Notes |
|---|---|---|
| `boom.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random` (and `time` if present). Kept under 300 lines for the calculator. |
| `boom_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |
| `boom2.py` | fx-CG100 calculator | Two-player version (see below). |
| `boom2_pc.py` | PC | Two-player version for PC. |

## Playing on the calculator

1. Connect the fx-CG100 to your computer with USB and pick the USB flash mode on the calculator.
2. Copy `boom.py` onto it.
3. Open the **Python** app, pick `boom.py` and run it.

| Key | Action |
|---|---|
| `<` `>` | Aim left / right |
| `^` `v` | Power up / down |
| `4` `6` / `8` `2` | Aim / power in steps of 5 |
| `\|<` `>\|` | Drive left / right (20 fuel per turn) |
| `1` | Heavy shell on/off (3 per game) |
| `OK` or `EXE` | Fire |
| `DEL` | Back to menu (in a menu: quit) |

## Playing on PC

```
python3 boom_pc.py
```

On Linux, if you get an error about `tkinter` or `libtk`, install Tk (for example `sudo pacman -S tk` on Arch, `sudo apt install python3-tk` on Debian/Ubuntu).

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

## Making changes

`boom_pc.py` is the calculator game with a small section at the top that copies the calculator's drawing and key functions into a `tkinter` window. Everything below the comment line containing `game (same as calculator)` matches `boom.py`, except that the PC version shows different key names on screen. Apply game changes to **both** files. The same goes for `boom2_pc.py` and `boom2.py`.
