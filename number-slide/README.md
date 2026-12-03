# Number Slide

A sliding number puzzle for the **Casio fx-CG100** graphing calculator, with a PC version too.

The board is a 4×4 grid of numbered tiles. Each move slides every tile as far as it can go in one direction. When two tiles with the same number meet, they join into one tile worth their sum (2+2 makes 4, 4+4 makes 8, and so on), and the new tile's value is added to your score. After every move, a new tile appears in an empty space. Try to build a 2048 tile. The game ends when the board is full and no tiles can join.

Before each game you pick which new tiles appear:

- **2 tiles only**: every new tile is a 2.
- **2 and 4 tiles**: most new tiles are 2s, and 1 in 10 is a 4.

The menu shows your best score for the session and the current colour theme.

Press `DEL` (calculator) or `Esc` (PC) during a game to open the **pause menu**:

- **RESUME**: carry on playing.
- **THEME**: press `OK`/`EXE` (or `Space`/`Enter`) to switch to the next colour theme: NIGHT, PAPER, FOREST, CANDY or MONO. The theme stays the same until you quit.
- **MAIN MENU**: stop this game and go back to the menu.

## Files

| File | For | Notes |
|---|---|---|
| `slide.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. |
| `slide_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Playing on the calculator

1. Connect the fx-CG100 to your computer with USB and pick the USB flash mode on the calculator.
2. Copy `slide.py` onto it.
3. Open the **Python** app, pick `slide.py` and run it.

When the game starts, it spends about a second measuring the calculator's fonts so the numbers sit in the middle of the tiles.

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Slide the tiles |
| `4` `6` `8` `2` | Slide the tiles (left, right, up, down) |
| `OK` or `EXE` | Choose in menus |
| `DEL` | Pause menu (in the main menu: quit) |

## Playing on PC

```
python3 slide_pc.py
```

On Linux, if you get an error about `tkinter` or `libtk`, install Tk (for example `sudo pacman -S tk` on Arch, `sudo apt install python3-tk` on Debian/Ubuntu).

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Slide the tiles |
| `Space` or `Enter` | Choose in menus |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

## Making changes

`slide_pc.py` is the calculator game with a section at the top that copies the calculator's drawing and key functions into a `tkinter` window. Everything below the comment line containing `game (same as` matches `slide.py`. Only the help text above that line is different, because the PC uses different key names. Apply game changes to **both** files.
