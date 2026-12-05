# Lunar Lander

Land a lunar module on the moon, for the **Casio fx-CG100** graphing calculator, with a PC version too.

## How to play

Your lander starts high above a random, jagged moonscape and gravity pulls it down. It has one engine, under its base: hold the engine key to fire it and let go to stop. Turn the lander to point the engine where you need it. Tilt the lander to drift sideways (lean right to move right), then turn upright again to stop drifting.

From high up you see the whole moonscape, with your lander as a tiny dot. When you get close to the ground, the view zooms in around you so you can line up your landing, and it follows you as you fly sideways. Climb high again and it zooms back out. Fly off either edge of the map and the game cuts to a new stretch of moon, with you coming in from the other side at the same speed.

While you fly, the whole screen is the moon, with two speed readouts at the top:

- **Top left (X):** how fast you are moving sideways, with `<` or `>` for the direction.
- **Top right (Y):** how fast you are moving up or down, with `^` or `v` for the direction.

To land, you need to be going sideways at 2.0 or less and down at 3.0 or less.

To land safely, the lander must be upright, both feet must be on the same pad, and both speeds must be slow enough. Touch the ground anywhere else, catch the edge of a pad, land leaning over or come in too fast, and you crash.

### Pads and points

There is a pad in each quarter of the moonscape, marked under it with its multiplier. Narrow pads are worth more:

| Pad | Width | Points |
|---|---|---|
| x1 | widest | ×1 |
| x2 | wide | ×2 |
| x3 | narrow | ×3 |
| x5 | narrowest | ×5 |

A landing scores the pad's multiplier × (50 + a bonus for the fuel you have left + a bonus for a soft touchdown).

### Fuel and levels

You start with a full tank, and the engine burns fuel while it fires. When fuel runs low, the lander turns **red**; when it runs out, the engine stops. Press `DEL` (calculator) or `Esc` (PC) to see how much fuel is left on the pause screen.

After each landing you get some fuel back and fly to a new moonscape, where gravity is a little stronger. The game ends at your first crash. Your score for the game is the total of all your landings.

## Menus

The main menu shows your best score and your last score this session. Pick **THEME** to switch the colour theme: NIGHT, PAPER or MONO. The theme stays the same until you quit. **CONTROLS** shows the keys.

PAPER has a white sky, so it draws the screen at the start of each landing faster than the dark themes.

The **pause menu** shows your score and fuel:

- **RESUME**: carry on flying.
- **THEME**: switch to the next colour theme.
- **MAIN MENU**: stop this game and go back to the menu.

After a crash, the screen tells you why. Pick **PLAY AGAIN** or **MAIN MENU**.

## Files

| File | For | Notes |
|---|---|---|
| `lander.py` | fx-CG100 calculator | Uses only the built-in `casioplot`, `math`, `random`. Under 300 lines for the calculator. |
| `lander_pc.py` | PC (Windows / Mac / Linux) | Needs only Python 3 with `tkinter`. |

## Calculator controls

| Key | Action |
|---|---|
| `^` or `8` | Fire the engine (hold) |
| `<` `>` or `4` `6` | Turn the lander left / right (hold) |
| `7` / `9` | Fire the engine and turn left / right together (hold) |
| `OK` or `EXE` | Choose in menus, next landing |
| `DEL` | Pause menu (in the main menu: quit) |

The calculator reads one key at a time, so use `7` and `9` when you need the engine and a turn at once.

## PC controls

| Key | Action |
|---|---|
| `W` or `Up` | Fire the engine (hold) |
| `A` `D` or `Left` `Right` | Turn the lander left / right (hold) |
| `W` + `A` / `W` + `D` | Fire the engine while turning |
| `Space` or `Enter` | Choose in menus, next landing |
| `Esc` or `Backspace` | Pause menu (in the main menu: quit) |

Menus: `W`/`S` or the arrow keys to move, `Space` or `Enter` to pick.

See the [main README](../README.md) for how to copy a game to the calculator, run it on PC and change the code.
