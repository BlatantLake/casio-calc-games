  # BREAKOUT - smash the bricks (PC version, needs only Python + tkinter)
# Run:  python3 breakout_pc.py
# A/D or Left/Right: move the paddle   SPACE, ENTER, W or Up: launch the ball
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont
from math import sin, cos
from random import random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Breakout")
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
_KEYMAP = {"w": 14, "W": 14, "Up": 14,                  # launch (menus: up)
           "a": 23, "A": 23, "Left": 23,                # paddle
           "d": 25, "D": 25, "Right": 25,
           "s": 34, "S": 34, "Down": 34,                # menus: down
           "space": 95, "Return": 95, "KP_Enter": 95,   # pick
           "Escape": 64, "BackSpace": 64}               # pause / quit


# Held keys are tracked by physical key (keycode), not by the character
# (keysym), because the character changes with SHIFT: press SHIFT+A, let
# go of SHIFT, then A, and the release says "a" while the press said "A".
def _press(e):
    k = _KEYMAP.get(e.keysym)
    old = _down.pop(e.keycode, None)
    if old and old[1]:
        _root.after_cancel(old[1])  # key auto-repeat, still held
    if k:
        _down[e.keycode] = [k, None]


def _release(e):
    d = _down.get(e.keycode)
    if d:   # wait a moment: auto-repeat sends release+press pairs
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
    """Code of the key held down right now (0 if none), like the calc.
    The calculator reads one key at a time: the latest key pressed wins."""
    _flush()
    _root.update()
    held = [d[0] for d in _down.values()]
    for k in reversed(held):
        return k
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


KEYS = (("A D < >", "move paddle"), ("SPACE W ^", "launch ball"), ("SPACE", "pick"),
        ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("Where the ball hits the paddle", "sets the angle it flies off at.")
# ===================== game (same as calculator) =====================
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
COLS, ROWS, BW, BH, TOP, STRIP, PY = 12, 6, 30, 8, 22, 14, 176  # bricks: per row, rows, width, height, top; top bar height; paddle top
OK, BACK, LEFT, RIGHT, GO, WHITE = (95, 24), (64, 22), (23, 71), (25, 73), (95, 24, 14, 62), (255, 255, 255)  # GO: launch
PTS, TWO = (60, 50, 40, 30, 20, 10), 0  # points for a brick in each row; 2 players (taking turns, with the same keys)
THEMES = (  # name, BG, PANEL, TEXT, DIM, ACCENT, field, paddle, ball, then the six brick rows
    "NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c 0a0c1a dcdce6 ffffff eb4650 ff8c3c ffd23c 6edc78 50b4ff b48cff",
    "PAPER f0eade ded4c6 463a30 78695a b4461e ffffff 5a5046 463a30 c8505a d2783c c8a032 50965a 3c78b4 8264aa",
    "MONO 101010 242424 f0f0f0 969696 f0f0f0 000000 e6e6e6 ffffff f0f0f0 d2d2d2 b4b4b4 969696 787878 5a5a5a")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, FIELD, PAD, BALL, ROWC, HARD, SEL
    th, t = n, THEMES[n].split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, FIELD, PAD, BALL), ROWC = t[0], c[:8], c[8:]
    HARD = [mix(x, TEXT, 0.45) for x in ROWC]  # bricks that take two hits
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, br, SHOWN = [0, 0, 0, 0], [0] * (COLS * ROWS), [0, 0, 0, -1, -1]  # score: P1, best, last, P2; hits left in each brick; top bar
SHB = [(i, j) for j in range(5) for i in range(5) if (i in (0, 4)) + (j in (0, 4)) < 2]  # the ball: 5x5, corners cut
def rect(x, y, w, h, c):
    sp, r = set_pixel, range(max(0, x), min(W, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(H, y + h)):
        for i in r: sp(i, j, c)
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c):
    sp = set_pixel
    for j in range(h):
        k = corner(j, h)
        for i in range(x + k, x + w - k): sp(i, y + j, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def layout(lv):  # the bricks for level lv: a different pattern each level, tougher top rows later on
    k = lv % 4
    for r in range(ROWS):
        for c in range(COLS):
            on = k == 0 or k == 1 and abs(2 * c - 11) <= 2 * r + 1 or k == 2 and (r + c // 2) % 2 == 0 or k == 3 and c % 3 != 1
            br[r * COLS + c] = on and (2 if r < (lv + 1) // 3 else 1)
def scene(a, b, t, e, sp=set_pixel):  # paint the field and bricks in columns a to b-1, rows t to e-1, just after clear_screen
    for y in range(t, e):  # each pixel once, in row spans; white needs no painting
        q = y - TOP; r = q // 10 if 0 <= q < 10 * ROWS and q % 10 < BH else -1
        if r < 0:
            if FIELD != WHITE:
                for x in range(a, b): sp(x, y, FIELD)
            continue
        for c in range(a // 32, (b + 31) // 32):
            k, g = br[r * COLS + c], c * 32
            for x0, x1, col in ((g, g + 1, FIELD), (g + 1, g + 31, (HARD if k > 1 else ROWC)[r] if k else FIELD), (g + 31, g + 32, FIELD)):
                if col != WHITE:
                    for x in range(max(a, x0), min(b, x1)): sp(x, y, col)
def hit(x, y):  # the brick the ball overlaps with its top left at x, y, or -1
    for px, py in ((x, y), (x + 4, y), (x, y + 4), (x + 4, y + 4)):
        q, g = py - TOP, px % 32
        if 0 <= q < 10 * ROWS and q % 10 < BH and 0 < g < 31 and br[q // 10 * COLS + px // 32]: return q // 10 * COLS + px // 32
    return -1
def smash(i, p):  # the ball hits brick i: it loses a hit, then goes, scoring for player p
    br[i] -= 1; r = i // COLS
    rect(i % COLS * 32 + 1, TOP + r * 10, BW, BH, ROWC[r] if br[i] else FIELD)
    if not br[i]: score[3 * p] += PTS[r]
def paddle(a, b, w, y0, sp=set_pixel):  # move the paddle at row y0 from left end a to b (a < 0: just draw it); only changed columns
    for x in (range(b, b + w) if a < 0 else range(min(a, b), max(a, b) + w)):
        if b <= x < b + w:
            if a < 0 or not a <= x < a + w or x in (a, a + w - 1, b, b + w - 1):  # new, or an end (ends are rounded)
                e = x == b or x == b + w - 1
                for y in range(y0, y0 + 5): sp(x, y, FIELD if e and (y == y0 or y == y0 + 4) else PAD)
        else:
            for y in range(y0, y0 + 5): sp(x, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], FIELD)
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar(lv, lives, cur):  # the top bar: score(s), level and balls left; only what changed (2 players: whose turn it is lit up)
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s in ((0, "P1 %d" % score[0]), (1, "LEVEL %d" % (lv + 1)), (2, "P2 %d" % score[3])) if TWO else ((0, "SCORE %d" % score[0]), (1, "LEVEL %d" % (lv + 1))):
        c = ACCENT if TWO and k == 2 * cur else TEXT
        if not SHOWN[k] or SHOWN[k][0] != s or SHOWN[k][3] != c:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w, c)
    for p in range(1 + TWO):  # balls: 1 player at the right; 2 players next to each score
        if SHOWN[3 + p] != lives[p]:
            for i in range(5):
                x = (W - 11 - 8 * i, 62 + 8 * i, W - 66 - 8 * i)[p + TWO]
                for a, b in SHB: set_pixel(x + a, 4 + b, BALL if i < lives[p] else PANEL)
            SHOWN[3 + p] = lives[p]
def redraw(px, w, lv, lives, cur):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0, -1, -1]; bar(lv, lives, cur); paddle(-1, px, w, PY)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # the bricks in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT); paddle(-1, 64, 44, PY); ball(0, (98, 140))
    for x, y, w, h in ((0, 0, W, 10), (PX - 4, 10, W - PX + 4, 24), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, 8, BOT - 10),
                       (PX + PW, 34, W - PX - PW, BOT - 34), (279, 34, 6, 44)) + tuple((PX, ROW - 4 + 26 * i, PW, 4) for i in range(4)):
        rect(x, y, w, h, BG)  # BG around the window and the panel's boxes, then in their round corners
    for x, y, w, h in ((8, 10, 172, 172), (PX, 34, 91, 44), (285, 34, 91, 44)) + tuple((PX, ROW + 26 * i, PW, 22) for i in range(4)):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "BREAKOUT", TEXT, fit("BREAKOUT", PW))
    stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5)
    rect(PX - 4, y, W - PX + 4, 22, BG)
    for j in range(22):
        k = corner(j, 22)
        for i in range(PX + k, PX + PW - k) if j in (0, 21) else (PX + k, PX + PW - k - 1):
            set_pixel(i, y + j, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02)  # up 4 reads in a row: keys bounce
    while k not in ok: k = getkey()
    return k
def item(y, s, on):
    rbox(PX, y, PW, 22, ACCENT if on else PANEL)
    ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the window
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0)
        sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box covers the old menu, all but BG corners
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K)  # a cap is ink + 8 wide, then a gap of 3
    x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2  # centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]
    y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, ACCENT, z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); press(OK + BACK)
def message(lines):  # three lines in a box in the middle of the screen; waits for OK
    m, f = FM["medium"], FM["small"]; h = 66 - m[2] - 2 * f[2]; g, t = h // 4, (H - 66) // 2; y = t + (h - 2 * g) // 2 - g
    rbox(W // 2 - 90, t, 180, 66, PANEL)
    for i in range(3):  # the three lines' ink evenly spaced in the box
        z = (m, f, f)[i]; y += g; ctext(W // 2, y - z[1], lines[i], (ACCENT, TEXT, DIM)[i], "small" if i else "medium"); y += z[2]
    show_screen(); press(OK + BACK)
def level(lv, lives, p):  # player p plays on at level lv (the bricks are already laid); lives: each player's balls (changed here)
    w, s0 = max(28, 48 - 4 * lv), min(3.4, 2.2 + 0.2 * lv)  # paddle width, ball speed: pixels a frame   returns 1: cleared,
    px, held, stuck, ob, spd, fx, fy, vx, vy = (W - w) // 2, 0, 1, 0, s0, 0.0, 0.0, 0.0, 0.0  # 0: missed and the turn or game is over, -1: quit
    redraw(px, w, lv, lives, p)
    while True:
        k = getkey()
        if k in BACK:
            if pause(lv): return -1
            redraw(px, w, lv, lives, p); ob = 0
        held = held + 1 if k in LEFT + RIGHT else 0  # held a while: the paddle speeds up
        n = max(0, min(W - w, px + (5 if held < 6 else 9) * ((k in RIGHT) - (k in LEFT))))
        if n != px: paddle(px, n, w, PY); px = n
        if stuck:  # the ball sits on the paddle until it's launched
            fx, fy = px + w // 2 - 2.0, PY - 5.0
            if k in GO: stuck = 0; a = random() * 0.8 - 0.4; vx, vy = spd * sin(a), -spd * cos(a)
        else:
            nx = fx + vx  # move sideways, then up/down; a brick in the way turns the ball back
            if nx < 0: nx, vx = -nx, -vx
            elif nx > W - 5: nx, vx = 2 * (W - 5) - nx, -vx
            j = hit(int(nx), int(fy))
            if j < 0: fx = nx
            else: vx = -vx; smash(j, p)
            ny = fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            i = hit(int(fx), int(ny)); bx = int(fx)
            if i >= 0: vy = -vy; smash(i, p); spd = min(s0 + 1.2, spd + 0.02)
            elif vy > 0 and fy + 4 < PY <= ny + 4:  # down to the paddle's top
                if bx + 4 >= px and bx < px + w:  # off at an angle set by where it hit: up to 60 degrees from straight up
                    a = max(-1.0, min(1.0, (bx + 2 - px - w / 2) / (w / 2 + 2))) * 1.05
                    fy, vx, vy = PY - 5.0, spd * sin(a), -spd * cos(a)
                else:  # missed: with 2 players, the other one's turn if they have balls left
                    ball(ob, 0); ob, stuck = 0, 1; lives[p] -= 1; bar(lv, lives, p); show_screen(); sleep(0.6)
                    if not lives[p] or TWO and lives[1 - p]: return 0
                    continue
            else: fy = ny
            if i >= 0 or j >= 0:
                bar(lv, lives, p)
                if not max(br):  # cleared: a bonus for each ball left, and one more ball
                    ball(ob, (int(fx), int(fy))); b = 50 * lives[p] * (lv + 1); score[3 * p] += b; lives[p] = min(5, lives[p] + 1)
                    bar(lv, lives, p); message(("LEVEL %d CLEAR!" % (lv + 1), "+%d  (%s %d)" % (b, ("score", "P1", "P2")[p + TWO], score[3 * p]), "OK: next level"))
                    return 1
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(0.01)
def pause(lv):  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[3], "P1", "P2") if TWO else hud(score[0], lv + 1, "SCORE", "LEVEL"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def game(two):  # one game; 2 players take turns, each on their own bricks, until both run out of balls; True to play again
    global TWO
    TWO, p, lvs, lives = two, 0, [0, 0], [3, 3 * two]; score[0] = score[3] = 0; layout(0); walls = [br[:], br[:]]
    while True:
        r = level(lvs[p], lives, p)
        if r < 0: return False
        if r: lvs[p] += 1; layout(lvs[p]); continue
        if not max(lives): break
        walls[p] = br[:]; p = 1 - p; br[:] = walls[p]  # swap walls: the other player carries on where they left off
        message(("PLAYER %d'S TURN" % (p + 1), "P1 %d    P2 %d" % (score[0], score[3]), "OK: play"))
    if two:
        d = score[0] - score[3]; hud(score[0], score[3], "P1", "P2")
        status("P1 WINS!" if d > 0 else "P2 WINS!" if d < 0 else "A DRAW!", ACCENT, 0); status("Levels: P1 %d, P2 %d" % (lvs[0] + 1, lvs[1] + 1), TEXT, 1)
    else:
        score[1], score[2] = max(score[1], score[0]), score[0]
        hud(score[0], score[1], "SCORE", "BEST"); status("GAME OVER", ACCENT, 0); status("Reached level %d" % (lvs[0] + 1), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel = 0
    while True:
        layout(0); hud(score[1], score[2], "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            rect(PX, ROW, PW, 22, BG); n = menu(("1 PLAYER", "2 PLAYERS", "BACK"), 0)  # (row 0 is left empty)
            while 0 <= n < 2 and game(n): pass
    for x, y, w, h in ((8, 10, 172, 172), (PX - 4, 0, W - PX + 4, 34), (PX, 34, PW, BOT - 34)): rect(x, y, w, h, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
