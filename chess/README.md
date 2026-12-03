# Chess

Chess for the **Casio fx-CG100** graphing calculator, with a PC version too. Play against the CPU or with a friend on the same calculator.

## How to play

You play white against the CPU, or two players take turns on one calculator. Move the cursor to one of your pieces and press `OK` to pick it up. The squares it can move to show a dot, and pieces it can take get a dark outline. Move the cursor to one of those squares and press `OK` again to move there. Press `DEL` to put the piece back down, or press `OK` on another of your pieces to pick that one instead.

All the rules of chess are in: castling, en passant, and pawn promotion (a menu asks what the pawn becomes). You can't make a move that leaves your king in check, and a king in check shows in red.

The panel on the right shows the move number, whose turn it is, the pieces each side has lost, and the last move played (for example `Ng1-f3`, or `O-O` for castling).

The game ends with:

- **Checkmate**: the side in check has no move to get out of it, and the other side wins.
- **Stalemate**: the side to move is not in check but has no legal move. It's a draw.
- **No mate left**: only the kings are left, or a king and one knight or bishop. It's a draw.
- **50 moves**: 50 moves each without a pawn move or a capture. It's a draw.

### The CPU

The CPU looks a few moves ahead and counts what the pieces are worth.

- **EASY** looks 2 moves ahead (its own and yours) and picks quite randomly, so it makes mistakes.
- **NORMAL** looks 3 moves ahead.
- **HARD** looks 4 moves ahead and always picks what it thinks is best. On the calculator it can take a while to think.

## Menus

The main menu shows how many games you have won and lost against the CPU this session. Pick **THEME** to switch the colour theme: WOOD, NIGHT, PAPER or GREEN. The theme stays the same until you quit. **CONTROLS** shows the keys.

After **PLAY**, pick **CPU: EASY**, **CPU: NORMAL**, **CPU: HARD** or **2 PLAYERS**.

Press `DEL` (calculator) or `Esc` (PC) during your turn, with no piece picked, to open the **pause menu**:

- **RESUME**: carry on playing.
- **UNDO MOVE**: take back the last move. Against the CPU, this takes back the CPU's reply and your move before it.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

When a game ends, pick **PLAY AGAIN**, **UNDO MOVE** (to go back and try something else) or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `chess.py` | fx-CG100 calculator | Uses only the built-in `casioplot` and `random`. Under 300 lines for the calculator. |
| `chess_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `<` `>` `^` `v` | Move the cursor (hold to keep moving) |
| `4` `6` `8` `2` | Move the cursor (left, right, up, down, hold to keep moving) |
| `\|<` `>\|` | Jump to the previous / next piece that can move |
| `OK` or `EXE` | Pick a piece, move it to the cursor, choose in menus |
| `DEL` | Put the picked piece down, pause menu (in the main menu: quit) |

## PC controls

| Key | Action |
|---|---|
| Arrow keys or `W` `A` `S` `D` | Move the cursor (hold to keep moving) |
| `Q` / `E` (or `Tab`) | Jump to the previous / next piece that can move |
| `Space` or `Enter` | Pick a piece, move it to the cursor, choose in menus |
| `Esc` or `Backspace` | Put the picked piece down, pause menu (in the main menu: quit) |

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
