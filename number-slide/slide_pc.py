# NUMBER SLIDE - sliding number puzzle (PC version, needs only Python + tkinter)
# Run:  python3 slide_pc.py
# ARROWS or WASD: slide the tiles
# SPACE or ENTER: choose in menus
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont
from random import randint, random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Number Slide")
_root.resizable(False, False)
_root.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))
_cv = tk.Canvas(_root, width=_W * _S, height=_H * _S, bg="white",
                highlightthickness=0)
_cv.pack()
_img = tk.PhotoImage(width=_W * _S, height=_H * _S)
_cv.create_image(0, 0, image=_img, anchor="nw")
_PX = {"small": 11, "medium": 14, "large": 22}
_FONTS = {n: tkfont.Font(family="Helvetica", size=-px * _S, weight="bold")
          for n, px in _PX.items()}
_down = {}          # physical keycode -> [game code, release timer]
# PC key -> calculator key code used by the game
_KEYMAP = {"Left": 23, "Right": 25, "Up": 14, "Down": 34,
           "a": 23, "d": 25, "w": 14, "s": 34,
           "A": 23, "D": 25, "W": 14, "S": 34,
           "space": 95, "Return": 95, "KP_Enter": 95,
           "Escape": 64, "BackSpace": 64}


# Held keys are tracked by physical key (keycode), because auto-repeat
# sends release+press pairs: a short timer hides those.
def _press(e):
    k = _KEYMAP.get(e.keysym)
    old = _down.pop(e.keycode, None)
    if old and old[1]:
        _root.after_cancel(old[1])  # key auto-repeat, still held
    if k:
        _down[e.keycode] = [k, None]


def _release(e):
    d = _down.get(e.keycode)
    if d:
        c = e.keycode
        d[1] = _root.after(80, lambda: _down.pop(c, None))


_root.bind("<KeyPress>", _press)
_root.bind("<KeyRelease>", _release)
_root.bind("<FocusOut>", lambda e: _down.clear())  # no stuck keys

# Text is drawn as canvas items on top of the pixel image. On the
# calculator, drawing pixels over text paints it out, so here a pixel
# drawn inside a text item's box deletes that item. _tcell indexes the
# items by 8x8 block so set_pixel stays fast.
_tcell = {}   # (x >> 3, y >> 3) -> set of item ids
_tbox = {}    # item id -> (x0, y0, x1, y1) in calculator pixels


def _tdel(i):
    b = _tbox.pop(i, None)
    if b:
        for bx in range(b[0] >> 3, (b[2] >> 3) + 1):
            for by in range(b[1] >> 3, (b[3] >> 3) + 1):
                _tcell.get((bx, by), set()).discard(i)
    _cv.delete(i)


_hexes = {}


def _hex(c):
    h = _hexes.get(c)
    if not h:
        h = _hexes[c] = "#%02x%02x%02x" % c
    return h


# Pixels are kept in _pix and sent to the window a whole row at a time
# when the screen is shown, which is much faster than one at a time.
_pix = [["#ffffff"] * _W for _ in range(_H)]
_dirty = set()   # rows changed since the last _flush


def _flush():
    for y in _dirty:
        row = "{" + " ".join(v for v in _pix[y] for _ in range(_S)) + "}"
        _img.put(" ".join([row] * _S), to=(0, y * _S))
    _dirty.clear()


def set_pixel(x, y, c=(0, 0, 0)):
    if 0 <= x < _W and 0 <= y < _H:
        s = _tcell.get((x >> 3, y >> 3))
        if s:
            for i in list(s):
                b = _tbox[i]
                if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
                    _tdel(i)
        _pix[y][x] = _hex(c)
        _dirty.add(y)


def clear_screen():
    for y in range(_H):
        _pix[y] = ["#ffffff"] * _W
        _dirty.add(y)
    _cv.delete("txt")
    _tcell.clear()
    _tbox.clear()


def draw_string(x, y, s, c=(0, 0, 0), size="medium"):
    f = _FONTS.get(size, _FONTS["medium"])
    w = f.measure(s)
    # new text replaces old text on the same line that it overlaps
    for i in _cv.find_overlapping(x * _S, y * _S, x * _S + w, y * _S + 1):
        if i in _tbox and _tbox[i][1] == y:
            _tdel(i)
    i = _cv.create_text(x * _S, y * _S, text=s, fill=_hex(c), anchor="nw",
                        tags="txt", font=f)
    b = (x, y, x + w // _S, y + f.metrics("linespace") // _S)
    _tbox[i] = b
    for bx in range(b[0] >> 3, (b[2] >> 3) + 1):
        for by in range(b[1] >> 3, (b[3] >> 3) + 1):
            _tcell.setdefault((bx, by), set()).add(i)


def show_screen():
    _flush()
    _root.update()


def getkey():
    """Code of the key held down right now (0 if none), like the calc."""
    _flush()
    _root.update()
    for d in reversed(list(_down.values())):
        return d[0]
    time.sleep(0.005)
    return 0


def sleep(s):
    end = time.time() + s
    while time.time() < end:
        _flush()
        _root.update()
        time.sleep(0.01)


# font -> (digit width, ink top, ink height, letter width), like the
# calculator measures it. Digits are about 0.72 of the font size tall.
FM = {}
for _z, _f in _FONTS.items():
    _a = _f.metrics("ascent") / _S
    FM[_z] = (_f.measure("8888888888") / 10.0 / _S,
              int(_a - 0.72 * _PX[_z]), int(0.72 * _PX[_z]), 0)


def tw(s, z):
    """Width of text in calculator pixels."""
    return _FONTS[z].measure(s) // _S


KEYS = (("ARROWS", "slide tiles"), ("W A S D", "slide tiles"), ("SPACE", "choose"),
        ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Equal tiles join: 2+2 is 4", "Each join adds its value", "to your score. Make 2048!")
# ===================== game (same as calculator) =====================
W, H = 384, 192
TS, GAP, BX, BY = 36, 4, 10, 14
PX, PW, BOT = 188, 188, BY + 4 * TS + 5 * GAP  # panel left and width, bottom of the board
# theme: name, BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, INK, LITE (numbers on dark
# tiles), 12 tile colours (2, 4, 8, ... 4096+), tiles light enough to need INK numbers
THEMES = (
    ("NIGHT", (22, 26, 44), (46, 54, 90), (60, 70, 110), (38, 44, 74), (236, 240, 252),
     (140, 150, 195), (255, 170, 60), (24, 28, 48), (236, 240, 252),
     ((70, 200, 200), (80, 160, 240), (95, 115, 245), (135, 95, 235), (180, 85, 220),
      (225, 75, 175), (245, 85, 120), (250, 120, 80), (250, 165, 55), (245, 210, 60),
      (160, 230, 75), (240, 242, 252)), (0, 9, 10, 11)),
    ("PAPER", (240, 234, 222), (190, 176, 160), (210, 198, 184), (222, 212, 198),
     (70, 58, 48), (110, 95, 80), (180, 70, 30), (50, 40, 32), (255, 255, 255),
     ((236, 222, 196), (232, 206, 160), (240, 180, 110), (242, 150, 90), (240, 120, 80),
      (232, 90, 80), (214, 70, 100), (180, 60, 120), (140, 60, 140), (100, 70, 160),
      (60, 90, 170), (40, 40, 60)), (0, 1, 2, 3, 4)),
    ("FOREST", (18, 32, 24), (40, 66, 48), (54, 86, 62), (32, 54, 40), (230, 245, 232),
     (140, 175, 150), (240, 200, 80), (20, 34, 24), (230, 245, 232),
     ((120, 200, 120), (50, 150, 100), (40, 130, 120), (50, 110, 150), (80, 150, 60),
      (160, 200, 60), (200, 210, 70), (230, 190, 60), (240, 150, 50), (200, 90, 40),
      (210, 70, 60), (245, 245, 220)), (0, 5, 6, 7, 8, 11)),
    ("CANDY", (252, 228, 236), (236, 180, 200), (246, 206, 220), (240, 200, 216),
     (120, 40, 80), (160, 80, 120), (200, 50, 110), (70, 20, 50), (255, 255, 255),
     ((255, 190, 210), (250, 160, 190), (240, 130, 180), (200, 90, 170), (160, 90, 200),
      (120, 100, 220), (80, 120, 220), (90, 190, 230), (90, 210, 190), (120, 220, 140),
      (250, 200, 80), (120, 40, 80)), (0, 1, 2, 7, 8, 9, 10)),
    ("MONO", (16, 16, 16), (48, 48, 48), (64, 64, 64), (36, 36, 36), (240, 240, 240),
     (150, 150, 150), (240, 240, 240), (16, 16, 16), (240, 240, 240),
     tuple((v, v, v) for v in range(90, 256, 15)), (5, 6, 7, 8, 9, 10, 11)))
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, BG, FRAME, PANEL, TEXT, DIM, ACCENT, INK, LITE, PAL, EPAL, DARKTXT, SEL
    th, t = n, THEMES[n]
    BG, FRAME, e, PANEL, TEXT, DIM, ACCENT, INK, LITE = t[1:10]
    PAL = [(c, mix(c, (255, 255, 255), 0.35), mix(c, (0, 0, 0), 0.3)) for c in t[10]]
    EPAL = (e, mix(e, (0, 0, 0), 0.3), e)  # dark top edge: looks sunken
    DARKTXT = t[11]
    SEL = INK if sum(ACCENT) > 450 else LITE  # text on a picked menu item
set_theme(0)
drawn = [-1] * 16
rows = [[r * 4 + c for c in range(4)] for r in range(4)]
cols = [[r * 4 + c for r in range(4)] for c in range(4)]
LINES = (rows, [list(reversed(x)) for x in rows], cols, [list(reversed(x)) for x in cols])
DIRS = {23: 0, 71: 0, 25: 1, 73: 1, 14: 2, 62: 2, 34: 3, 82: 3}
BACK = (64, 22)  # DEL and back keys
OK = (95, 24)    # EXE and OK
def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        for i in range(max(0, x), min(W, x + w)): set_pixel(i, j, c)
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c):
    for j in range(h):
        k = corner(j, h)
        for i in range(x + k, x + w - k): set_pixel(i, y + j, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z):
    draw_string(cx - tw(s, z) // 2, y, s, c, z)
def tile(i, v):
    x, y = BX + GAP + (i % 4) * (TS + GAP), BY + GAP + (i // 4) * (TS + GAP)
    n = 0
    if v:
        t = v
        while t > 2:
            t >>= 1
            n += 1
        n = min(n, len(PAL) - 1)
        c, hi, lo = PAL[n]
    else:
        c, hi, lo = EPAL
    for j in range(TS):
        k = corner(j, TS)
        col = hi if j < 2 else (lo if j >= TS - 3 else c)
        for xx in range(TS):  # round corners: frame colour outside them
            set_pixel(x + xx, y + j, col if k <= xx < TS - k else FRAME)
    if v:
        s = str(v)
        z = fit(s, TS - 5)
        tx = x + (TS - tw(s, z)) // 2
        ty = y + (TS - FM[z][2]) // 2 - FM[z][1] - 1
        draw_string(tx + 1, ty + 1, s, lo, z)
        draw_string(tx, ty, s, INK if n in DARKTXT else LITE, z)
def show_grid(g):
    for i in range(16):
        if drawn[i] != g[i]:
            tile(i, g[i])
            drawn[i] = g[i]
def scene():  # background and board frame; each pixel drawn once, the tiles and panel go on top
    s = 4 * TS + 5 * GAP
    rect(0, 0, PX - 4, BY + 2, BG)
    rect(0, BY + s - 2, PX - 4, H - BY - s + 2, BG)
    rect(0, BY, BX, s, BG)
    rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    for j in range(s):
        k, y = corner(j, s), BY + j
        if j % (TS + GAP) < GAP:  # a gap between rows of tiles: frame all the way across
            for i in range(BX + k, BX + s - k): set_pixel(i, y, FRAME)
        else:
            for c in range(5):
                for i in range(BX + c * (TS + GAP), BX + c * (TS + GAP) + GAP): set_pixel(i, y, FRAME)
    for i in range(16): drawn[i] = -1
def clear_panel(y): rect(PX - 4, y, W - PX + 4, H - y, BG)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val)
    x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 37, label, DIM, "small")
    ctext(x + w // 2, 53, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
def label(y, h):  # hollow box the shape of a button: shows info, can't be picked
    rect(PX - 4, y, W - PX + 4, h, BG)
    c = mix(DIM, BG, 0.5)
    for j in range(h):
        k = corner(j, h)
        r = range(PX + k, PX + PW - k) if j in (0, h - 1) else (PX + k, PX + PW - k - 1)
        for i in r: set_pixel(i, y + j, c)
def status(s, c, r=0):  # one line of info in a box on row r
    y = ROW + r * 26
    label(y, 22)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def msg(a, b, c):  # two lines of info filling rows 1 to 3, down to the board's bottom
    y = ROW + 26
    label(y, 74)
    y += (74 - FM["small"][2]) // 2 - FM["small"][1]
    ctext(PX + PW // 2, y - 9, a, c, "small")
    ctext(PX + PW // 2, y + 9, b, DIM, "small")
def press(ok):
    while getkey(): sleep(0.02)
    k = 0
    while k not in ok: k = getkey()
    return k
def item(y, s, on):
    rbox(PX, y, PW, 22, ACCENT if on else PANEL)
    ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the board
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen()
        k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK: return sel
        if k in BACK: return -1
        item(y0 + sel * 26, items[sel], 0)
        sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def slide(g, d):
    gain, moved = 0, False
    for line in LINES[d]:
        v = [g[i] for i in line if g[i]]
        out, j = [], 0
        while j < len(v):
            if j + 1 < len(v) and v[j] == v[j + 1]:
                out.append(v[j] * 2)
                gain += v[j] * 2
                j += 2
            else:
                out.append(v[j])
                j += 1
        out += [0] * (4 - len(out))
        for k in range(4):
            if g[line[k]] != out[k]:
                g[line[k]] = out[k]
                moved = True
    return gain if moved else -1
def spawn(g, fours):
    e = [i for i in range(16) if not g[i]]
    g[e[randint(0, len(e) - 1)]] = 4 if fours and random() < 0.1 else 2
def stuck(g):
    for i in range(16):
        if not g[i]: return False
        if i % 4 < 3 and g[i] == g[i + 1]: return False
        if i < 12 and g[i] == g[i + 4]: return False
    return True
WIN = ("You made 2048!", "Keep going for more")
def hud(a, b, la="SCORE", lb="BEST"):
    clear_panel(0)
    ctext(PX + PW // 2, 6, "NUMBER SLIDE", TEXT, fit("NUMBER SLIDE", PW))
    stat(0, la, a)
    stat(1, lb, b)
def pause(g, score, best):
    status("PAUSED", ACCENT)
    clear_panel(ROW + 26)
    sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + THEMES[th][0], "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
        scene()
        hud(score, best)
        status("PAUSED", ACCENT)
        show_grid(g)
def play(fours, best):
    g, score, won = [0] * 16, 0, False
    spawn(g, fours)
    spawn(g, fours)
    info = "New tiles: " + ("2 and 4" if fours else "2 only")
    hud(0, best)
    status(info, DIM)
    show_grid(g)
    show_screen()
    while True:
        k = press(tuple(DIRS) + BACK)
        if k in BACK:
            if pause(g, score, best): return score, None
            status(info, DIM)
            clear_panel(ROW + 26)
            if won: msg(WIN[0], WIN[1], ACCENT)
            show_screen()
            continue
        gain = slide(g, DIRS[k])
        if gain < 0: continue
        spawn(g, fours)
        show_grid(g)
        if gain:
            score += gain
            stat(0, "SCORE", score)
            if score > best:
                best = score
                stat(1, "BEST", best)
        if not won and max(g) >= 2048:
            won = True
            msg(WIN[0], WIN[1], ACCENT)
        if stuck(g):
            clear_panel(ROW + 26)
            status("No moves left!", ACCENT, 1)
            return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
        show_screen()
DEMO = [2, 4, 8, 16, 256, 128, 64, 32, 512, 1024, 2048, 4096, 0, 0, 2, 0]
def controls():  # each key as keycaps with what it does beside it, then tips
    clear_panel(34)
    rbox(PX, 34, PW, BOT - 34, PANEL)
    c, m = mix(PANEL, TEXT, 0.15), (14 - FM["small"][2]) // 2 - FM["small"][1]
    kw = max(sum(tw(k, "small") + 11 for k in s.split()) for s, a in KEYS)
    y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for s, a in KEYS:
        x = PX + 8
        for k in s.split():
            w = tw(k, "small") + 8
            rbox(x, y, w, 16, mix(c, (0, 0, 0), 0.4))  # darker bottom edge
            rbox(x, y, w, 14, c)
            draw_string(x + 4, y + m, k, ACCENT, "small")
            x += w + 3
        draw_string(PX + 14 + kw, y + m, a, TEXT, "small")
        y += 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(TIPS)): ctext(PX + PW // 2, y + 5 + 14 * i, TIPS[i], DIM, "small")
    show_screen()
    press(OK + BACK)
def main():
    scene()
    best, last, sel, fours = 0, 0, 0, 0
    while True:
        show_grid(DEMO)
        hud(best, last, "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + THEMES[th][0], "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1:
            set_theme((th + 1) % len(THEMES))
            scene()
        elif sel == 2: controls()
        else:
            status("New tiles to use?", ACCENT)
            f = menu(("2 ONLY", "2 AND 4", "BACK"), fours)
            again = 0 <= f < 2
            if again: fours = f
            while again:
                last, again = play(fours, best)
                best = max(best, last)
    rect(0, 0, W, H, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen()
    sleep(1.5)
main()
