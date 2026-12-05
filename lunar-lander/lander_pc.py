  # LUNAR LANDER - land on the moon (PC version, needs only Python + tkinter)
# Run:  python3 lander_pc.py
# W or Up (hold): engine   A/D or Left/Right: turn the lander
# Hold W with A or D to fire the engine while turning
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
from math import sqrt, sin, cos, pi
from random import randint, random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Lunar Lander")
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
_KEYMAP = {"w": 14, "W": 14, "Up": 14,                  # engine (menus: up)
           "a": 23, "A": 23, "Left": 23,                # turn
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
    The calculator reads one key at a time, so its 7 and 9 keys fire the
    engine and turn together; here holding W with A or D does that."""
    _flush()
    _root.update()
    held = [d[0] for d in _down.values()]
    if 14 in held and 23 in held:
        return 61
    if 14 in held and 25 in held:
        return 63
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


KEYS = (("W ^", "engine (hold)"), ("A D < >", "turn the lander"), ("W+A W+D", "engine + turn"),
        ("SPACE", "pick"), ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("Land upright on a flat pad,", "slow enough: X 2.0, Y 3.0.")
# ===================== game (same as calculator) =====================
W, H, G0, TH, SV, SH, U = 384, 192, 0.0025, 0.008, 0.15, 0.1, 20  # screen; gravity, engine; safe speed down, sideways; speed shown x U
PX, PW, BOT, ROW, CEIL = 188, 188, 182, 82, 22  # menus: panel x and width, window bottom, top button row; lander's highest y
OK, BACK, UP, LEFT, RIGHT = (95, 24), (64, 22), (14, 62, 61, 63), (23, 71, 61), (25, 73, 63)  # 7 (61), 9 (63): engine + turn
DT = (0, 0.75, 0, 1.35)  # how far each frame moves the game on, at zoom 1 and 3
PADS = ((1, 18), (2, 13), (3, 10), (5, 8))  # landing pads: points multiplier, width
WHITE, YELLOW, ORANGE, RED = (255, 255, 255), (255, 220, 0), (255, 140, 0), (235, 50, 50)
THEMES = (  # name, BG, PANEL, TEXT, DIM, ACCENT, sky, surface, rock, dust, star, lander
    "NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c 080a18 c8c8d2 5a5c69 3c3e48 ffffff dcdce6",
    "PAPER f0eade ded4c6 463a30 78695a b4461e ffffff 786e64 ffffff aaa096 c8beb4 5a5046",
    "MONO 101010 242424 f0f0f0 969696 f0f0f0 000000 c8c8c8 3c3c3c 6e6e6e ffffff e6e6e6")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, SKY, SURF, ROCK, DUST, STAR, BODY, SEL
    th, t = n, THEMES[n].split()
    TN, (BG, PANEL, TEXT, DIM, ACCENT, SKY, SURF, ROCK, DUST, STAR, BODY) = t[0], [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
ground, pad, stars, fuel, score = [0] * W, [0] * W, {}, [1000], [0, 0, 0]  # on screen: pad multiplier or 0; score: this game, best, last
wg, wpad, Z, OX, OY = [0.0] * W, [0] * W, 1, 0.0, 0.0  # the world's ground and pads; zoom and the view's top left corner in the world
SHAPE = ("  bbb  ", " bwwwb ", " bbbbb ", " lllll ", " l   l ", "l     l")
def fl(v): return int(v + 100) - 100  # round down, negatives too
def turned(z):  # the lander at size z, turned -90 to 90 degrees in 15 degree steps: (dx, dy, part) for each pixel
    R, n = [], int(5 * z)  # n: how far a turned pixel can reach from the centre
    for a in range(-6, 7):
        c, s = cos(a * pi / 12) / z, sin(a * pi / 12) / z  # each pixel takes the colour of the shape's pixel that turns onto it
        R.append([(i, j, SHAPE[r][q]) for j in range(-n, n + 1) for i in range(-n, n + 1)
                  for q, r in [(fl(i * c + j * s + 3.5), fl(-i * s + j * c + 3))] if 0 <= q < 7 and 0 <= r < 6 and SHAPE[r][q] != " "])
    return R
ROT = (0, turned(1), 0, turned(2))  # full size far away (zoom 1), bigger close up (zoom 3)
FY = [ROT[z] and max([j for i, j, c in ROT[z][6]]) for z in range(4)]  # upright: feet's row, how far they reach either side
FOOT = [ROT[z] and max([abs(i) for i, j, c in ROT[z][6] if j == FY[z]]) for z in range(4)]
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
def disc(cx, cy, r, c, sp=set_pixel):  # (a default argument is a fast local name)
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        w = int(sqrt(r * r - (y - cy) ** 2))
        for x in range(max(0, cx - w), min(W, cx + w + 1)): sp(x, y, c)
def make_terrain(v=1):  # jagged hills, a pad in each quarter of the world (wide x1 to narrow x5), seen whole if v
    p, m, h = [0] * (W // 6 + 2), [0, 1, 2, 3], randint(100, 170)
    for i in range(len(p)):  # wander up and down, bouncing back off the highest and lowest heights
        h += randint(-9, 9) + (randint(-25, 25) if randint(0, 5) == 0 else 0)
        h = p[i] = 120 - h if h < 60 else 368 - h if h > 184 else h
    for x in range(W):
        a = p[x // 6]; wg[x], wpad[x] = a + (p[x // 6 + 1] - a) * (x % 6) / 6.0, 0
    for i in range(4):
        k, w = PADS[m.pop(randint(0, len(m) - 1))]; x0 = 96 * i + randint(6, 90 - w); h = wg[x0 + w // 2]
        for x in range(x0, x0 + w): wg[x], wpad[x] = h, k
    if v: view(1)
def tgt(z, cx, cy): return min(W - W / z, max(0.0, cx - W / 2 / z)), min(H - H / z, max(0.0, cy - 0.7 * H / z))  # view corner
def view(z, cx=0.0, cy=0.0):  # look at the world at zoom z (1: all of it, 3: around cx, cy): sets the screen's ground, pads, stars
    global Z, OX, OY
    Z = z; OX, OY = tgt(z, cx, cy)
    for X in range(W):
        f = OX + (X + 0.5) / z; i = int(f); j = min(W - 1, i + 1)
        ground[X], pad[X] = int((wg[i] + (wg[j] - wg[i]) * (f - i) - OY) * z), wpad[i] if wpad[i] == wpad[j] else 0
    stars.clear()
    for i in range(45):
        x = randint(0, W - 1)
        if ground[x] > CEIL + 8: stars[(x, randint(CEIL, ground[x] - 8))] = 1
def gc(x, y):  # the scene's colour at x, y
    g = ground[x]
    return (STAR if (x, y) in stars else SKY) if y < g else (ACCENT if pad[x] else SURF) if y < g + 2 else DUST if (x + y) % 3 == 0 else ROCK
def scene(a, b, t, e, sp=set_pixel):  # paint columns a to b-1, rows t to e-1, just after clear_screen (white needs no painting)
    for x in range(a, b):
        g = ground[x]; c = ACCENT if pad[x] else SURF
        if SKY != WHITE:
            for y in range(t, min(g, e)): sp(x, y, SKY)
        for y in range(max(t, g), min(e, g + 2)): sp(x, y, c)
        g = max(t, g + 2)
        for r, c in ((0, DUST), (1, ROCK), (2, ROCK)):
            if c != WHITE:
                for y in range(g + (r - x - g) % 3, e, 3): sp(x, y, c)
    for x, y in stars:
        if a <= x < b and t <= y < e: sp(x, y, STAR)
def labels():  # x1 to x5 under each pad; LB: where they are, to wipe them later
    global LB
    x, f, LB = 0, FM["small"], []
    while x < W:
        e = x + 1
        while pad[x] and e < W and pad[e] == pad[x]: e += 1
        if pad[x]:
            s = "x%d" % pad[x]; w = tw(s, "small"); ctext((x + e) // 2, ground[x] + 4, s, TEXT, "small")
            LB.append(((x + e) // 2 - w // 2 - 1, ground[x] + 3 + f[1], w + 2, f[2] + 2))
        x = e
def sprite(x, y, k, on):  # the lander's pixels at x, y turned to ROT[Z][k]; on: the engine is firing
    C, d = {"b": RED if fuel[0] < 150 else BODY, "w": ACCENT, "l": DIM}, {}  # turns red when fuel is low
    for i, j, c in ROT[Z][k]: d[(x + i, y + j)] = C[c]
    a = (k - 6) * pi / 12; c, s = cos(a), sin(a)
    for j in range(Z, Z + (2 + 3 * Z + randint(0, 1)) * on):  # the flame, out of the bottom, stopping at the ground
        i, n = x + fl(-j * s + 0.5), y + fl(j * c + 0.5)
        if i < 0 or i >= W or n >= ground[i]: break
        d[(i, n)] = YELLOW if j < 2 * Z else ORANGE
    return d
def put(d, sp=set_pixel):
    for p in d: sp(p[0], p[1], d[p])
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # moon window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT); g = min(ground[88:101]); put(sprite(94, max(24, g - 40), 7, 1))
    for x, y, w, h in ((0, 0, W, 10), (PX - 4, 10, W - PX + 4, 24), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, 8, BOT - 10),
                       (PX + PW, 34, W - PX - PW, BOT - 34), (279, 34, 6, 44)) + tuple((PX, ROW - 4 + 26 * i, PW, 4) for i in range(4)):
        rect(x, y, w, h, BG)  # BG around the window and the panel's boxes, then in their round corners
    for x, y, w, h in ((8, 10, 172, 172), (PX, 34, 91, 44), (285, 34, 91, 44)) + tuple((PX, ROW + 26 * i, PW, 22) for i in range(4)):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "LUNAR LANDER", TEXT, fit("LUNAR LANDER", PW))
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
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the valley window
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
def widget(i, v, wid):  # top left: speed sideways, top right: speed up/down
    s, c = "%s %.1f %s" % ("XY"[i], min(99.9, abs(v) * U), ("<>", "^v")[i][v > 0] if abs(v) >= 0.005 else "-"), TEXT
    if not wid[i] or wid[i][:2] != (s, c):  # paint the box once, then just over the old text
        if "B" not in FM: FM["B"] = tw("X 88.8 >", "small") + 8  # box just wide enough for the widest reading
        b, f = FM["B"], FM["small"]; x, y = 6 + i * (W - b - 8), 2 + (12 - f[2]) // 2 - f[1]
        if wid[i]: rect(x - 1, y + f[1] - 1, wid[i][2] + 2, f[2] + 2, PANEL)
        else: rbox(x - 4, 2, b, 12, PANEL)
        draw_string(x, y, s, c, "small"); wid[i] = (s, c, tw(s, "small"))
def shift(z, cx, cy, old, sp=set_pixel):  # change the view, repainting only what moves: sky and rock stay put
    og, st = ground[:], list(stars) + list(old); view(z, cx, cy)
    for x in range(W):
        a, g = og[x], ground[x]
        if g > a:  # the ground fell: sky where it was
            for y in range(max(0, a), min(H, g)): sp(x, y, SKY)
        else:  # it rose: rock where the sky was
            for y in range(max(0, g + 2), min(H, a + 2)): sp(x, y, DUST if (x + y) % 3 == 0 else ROCK)
        c = ACCENT if pad[x] else SURF
        for y in range(max(0, g), min(H, g + 2)): sp(x, y, c)
    for x0, y0, w, h in LB:  # the old pad labels
        for x in range(max(0, x0), min(W, x0 + w)):
            for y in range(max(0, y0), min(H, y0 + h)): sp(x, y, gc(x, y))
    for p in st:  # the old stars and lander
        if 0 <= p[0] < W: sp(p[0], p[1], gc(p[0], p[1]))
    for p in stars: sp(p[0], p[1], STAR)
    labels()
def redraw(wid):  # the whole play screen
    clear_screen(); scene(0, W, 0, H); labels(); wid[0] = wid[1] = 0
def fly(lv):  # one landing; returns points (0: crashed, -1: quit to the menu) and what happened
    make_terrain(); wid = [0, 0]; redraw(wid)  # x, y: world position; ang: degrees, + leans right
    x, y, vx, vy, g, old, f, sp, ang = W / 2 + randint(-120, 120), CEIL + 4.0, (random() - 0.5) * 0.5, 0.0, G0 * (1 + 0.1 * lv), {}, 0, set_pixel, 0.0
    while True:
        k = getkey()
        if k in BACK:
            if pause(): return -1, ""
            redraw(wid); old = {}
        d = DT[Z]  # zoomed-in frames take longer to draw, so each one moves the game on further
        ang = max(-90.0, min(90.0, ang + 5 * d * ((k in RIGHT) - (k in LEFT))))
        on = k in UP and fuel[0] > 0; a, fuel[0] = ang * pi / 180, max(0, fuel[0] - 1.5 * on * d)
        vx += sin(a) * TH * on * d; vy += (g - cos(a) * TH * on) * d; x += vx * d; y += vy * d
        cut = x < 7 or x > W - 8  # off the edge: cut to a new stretch of moon, coming in from the other side
        if cut: make_terrain(0); x = W - 9.0 if x < 7 else 8.0; y = min(y, min(wg[int(x) - 6:int(x) + 7]) - 20.0)
        if y < CEIL: y, vy = float(CEIL), max(0.0, vy)
        gy = wg[int(x)]  # zoom in close to the ground, back out high up, and follow the lander while zoomed in
        if Z == 3: ox, oy = tgt(3, x, gy)  # where the view would go (it can't move past the world's ends)
        if cut or Z == 1 and gy - y < 30 or Z == 3 and (gy - y > 40 or abs(ox - OX) > 1 and not 40 < (x - OX) * 3 < W - 40
                                                      or abs(oy - OY) > 1 and not 12 < (y - OY) * 3 < H - 12):
            shift(3 if gy - y < 40 else 1, x, gy, old); old, wid[0], wid[1] = {}, 0, 0; widget(0, vx, wid); widget(1, vy, wid)
        ix, iy, r = int((x - OX) * Z + 0.5), int((y - OY) * Z + 0.5), int(ang / 15 + 6.5)
        new = sprite(ix, iy, r, on); down = [p for p in new if p[1] >= ground[p[0]] and new[p] not in (YELLOW, ORANGE)]
        if down: new = sprite(ix, iy, r, 0)
        for p in old:
            if p not in new: sp(p[0], p[1], gc(p[0], p[1]))
        for p in new:
            if old.get(p) != new[p]: sp(p[0], p[1], new[p])
        old, f = new, f + 1
        if f % 2 or down: widget(f // 2 % 2, (vx, vy)[f // 2 % 2], wid)  # one widget every other frame: drawing is slow
        if down:
            widget(0, vx, wid); widget(1, vy, wid); e = FOOT[Z]; p = pad[ix - e]
            if p and r == 6 and min(pad[ix - e:ix + e + 1]) == p == max(pad[ix - e:ix + e + 1]) and vy <= SV and abs(vx) <= SH:
                for q in old: sp(q[0], q[1], gc(q[0], q[1]))
                put(sprite(ix, ground[ix] - FY[Z] - 1, 6, 0)); show_screen()  # stand it on the pad
                return p * (50 + int(fuel[0]) // 20 + int((SV - vy) * 400)), "x%d" % p
            for r, c in ((3, YELLOW), (6, ORANGE), (10, RED), (10, YELLOW), (6, ORANGE)): disc(ix, iy, r * min(Z, 2) // 2 + 1, c); show_screen(); sleep(0.05)
            return 0, ("Too fast down: %.1f" % (vy * U) if vy > SV else "Too fast sideways: %.1f" % abs(vx * U) if abs(vx) > SH
                       else "Not upright: leaning %d" % abs(int(ang)) if r != 6 else "Not on a pad!" if not max(pad[ix - e:ix + e + 1]) else "Not flat: you hit the edge")
        show_screen(); sleep(0.02)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], "%d%%" % int(fuel[0] // 10), "SCORE", "FUEL"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def play():  # one game: land again and again until you crash; True to play again
    score[0], fuel[0], lv = 0, 1000, 0
    while True:
        pts, why = fly(lv)
        if pts < 0: return False
        if not pts: break
        score[0] += pts; lv += 1; fuel[0] = min(1000, fuel[0] + 300)
        m, f = FM["medium"], FM["small"]; h = 66 - m[2] - 2 * f[2]; g, t = h // 4, (H - 66) // 2; y = t + (h - 2 * g) // 2 - g; rbox(W // 2 - 90, t, 180, 66, PANEL)
        for i in range(3):  # the three lines' ink evenly spaced in the box
            z = (m, f, f)[i]; y += g; ctext(W // 2, y - z[1], ("LANDED ON " + why + "!", "+%d  (score %d)" % (pts, score[0]), "OK: next landing")[i],
                                       (ACCENT, TEXT, DIM)[i], "small" if i else "medium"); y += z[2]
        show_screen(); press(OK + BACK)
    score[1], score[2] = max(score[1], score[0]), score[0]
    hud(score[0], score[1], "SCORE", "BEST"); status("CRASHED!", ACCENT, 0); status(why, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel = 0; make_terrain()
    while True:
        hud(score[1], score[2], "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            while play(): pass
            make_terrain()
    for x, y, w, h in ((8, 10, 172, 172), (PX - 4, 0, W - PX + 4, 34), (PX, 34, PW, BOT - 34)): rect(x, y, w, h, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
