# Casio Calculator Games

Games written in Python for the **Casio fx-CG100** graphing calculator. Most also have a PC version.

## Games

| Game | Description |
|---|---|
| [Block Pack](block-pack/) | A block placing puzzle: fit pieces on a 9×9 board and fill rows and columns to clear them. |
| [Boom Valley](boom-valley/) | A turn-based artillery duel, against the CPU or with two players.|
| [Breakout](breakout/) | Bounce a ball off your paddle to smash every brick, level after level, alone or two players taking turns. |
| [Chess](chess/) | Chess with all the rules, against the CPU (3 levels) or with two players. |
| [Lunar Lander](lunar-lander/) | Land on the moon: turn the lander and fire its engine to touch down gently on a landing pad. |
| [Minesweeper](minesweeper/) | Find the mines: open every safe cell on a 9×9, 12×12 or 16×16 board. |
| [Number Slide](number-slide/) | A sliding number puzzle: join matching tiles on a 4×4 grid to reach 2048. |
| [Pong](pong/) | The classic bat and ball game, first to 7, against the CPU (3 levels) or with two players. |

Each game's folder has its own README that covers its files, controls and how to play.

## Playing on the calculator

1. Connect the fx-CG100 to your computer with USB and pick the USB flash mode on the calculator.
2. Copy the game's calculator file (for example `pack.py`) onto it.
3. Open the **Python** app, pick the file and run it.

Each game spends about a second measuring the calculator's fonts when it starts, so the text sits in the middle of its boxes.

## Playing on PC

The PC versions need only Python 3 with `tkinter`. Run the game's file ending in `_pc.py`, for example:

```
python3 block-pack/pack_pc.py
```

On Linux, if you get an error about `tkinter` or `libtk`, install Tk (for example `sudo pacman -S tk` on Arch, `sudo apt install python3-tk` on Debian/Ubuntu).

## Making changes

Each `_pc.py` file is the calculator game with a section at the top that copies the calculator's drawing and key functions (`casioplot`) into a `tkinter` window. Everything below the comment line containing `game (same as` matches the calculator file. Only the help text and key names above that line are different, because the PC uses different keys. Apply game changes to **both** files.

The calculator files use only built-in modules and are kept under 300 lines.
