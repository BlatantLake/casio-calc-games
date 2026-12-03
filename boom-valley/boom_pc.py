# BOOM VALLEY - artillery duel (PC version, needs only Python + tkinter)
# Run:  python3 boom_pc.py
# 1 player against the CPU, or 2 players taking turns at the same keyboard
# A/D: aim   W/S: power   (hold SHIFT for steps of 5)
# Q/E: drive left/right (20 fuel per turn)
# 1: heavy shell on/off   SPACE: fire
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
from math import sin, cos, sqrt, pi
from random import randint, random

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Boom Valley")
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
_KEYMAP = {"a": 23, "d": 25, "w": 14, "s": 34,          # aim / power
           "A": 71, "D": 73, "W": 62, "S": 82,          # SHIFT: x5
           "q": 13, "e": 15, "Q": 13, "E": 15,          # drive
           "1": 81, "exclam": 81, "KP_1": 81,           # heavy shell
           "space": 95, "Return": 95, "KP_Enter": 95,   # fire / pick
           "Escape": 64, "BackSpace": 64,               # pause / quit
           "Left": 23, "Right": 25, "Up": 14, "Down": 34}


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


KEYS = (("W A S D", "aim, power"), ("SHIFT", "steps of 5"), ("Q E", "drive"),
        ("1", "heavy shell"), ("SPACE", "fire"), ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("The wind pushes shells!",)
# ===================== game (same as calculator) =====================
W, H, TOP, G, K, WK, DT = 384, 192, 28, 0.15, 0.085, 0.003, 0.25  # screen, top bar, physics
PX, PW, BOT, ROW = 188, 188, 182, 82  # menus: panel x and width, window bottom, top button row
OK, BACK, BLACK, GREY = (95, 24), (64, 22), (0, 0, 0), (120, 120, 120)
SKY, YELLOW, ORANGE, RED = (255, 255, 255), (255, 220, 0), (255, 140, 0), (235, 50, 50)
COL = ((50, 130, 255), RED)  # tank colours
# theme: name, BG, PANEL, TEXT, DIM, ACCENT, grass, dirt, dark dirt
THEMES = (
    ("NIGHT", (22, 26, 44), (38, 44, 74), (236, 240, 252), (140, 150, 195), (255, 170, 60),
     (40, 170, 60), (140, 90, 40), (90, 55, 25)),
    ("PAPER", (240, 234, 222), (222, 212, 198), (70, 58, 48), (120, 105, 90), (180, 70, 30),
     (120, 165, 80), (175, 130, 85), (120, 85, 55)),
    ("CANDY", (252, 228, 236), (240, 200, 216), (120, 40, 80), (160, 80, 120), (200, 50, 110),
     (120, 210, 150), (235, 150, 185), (190, 100, 145)),
    ("MONO", (16, 16, 16), (36, 36, 36), (240, 240, 240), (150, 150, 150), (240, 240, 240),
     (80, 80, 80), (150, 150, 150), (100, 100, 100)))
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, BG, PANEL, TEXT, DIM, ACCENT, SOIL, DIRT2, SEL
    th, (BG, PANEL, TEXT, DIM, ACCENT, grass, dirt, DIRT2) = n, THEMES[n][1:]
    SOIL = (grass,) * 3 + (dirt,) * 6  # ground colour by depth; SEL: text on a picked item
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)
set_theme(0)
ground, tx, ty, sun, score = [0] * W, [0, 0], [0, 0], [352], [0] * 4  # score: won, lost, P1, P2
hp, aim, pw, heavy, wind, two = [100, 100], [45, 135], [60, 60], [3, 3], [0], [0]
STEP = {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1), 13: (0, 0), 15: (0, 0),
        71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}  # aim/power keys, all auto-repeat
def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        for i in range(max(0, x), min(W, x + w)): set_pixel(i, j, c)
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c):
    for j in range(h):
        k = corner(j, h)
        for i in range(x + k, x + w - k): set_pixel(i, y + j, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def disc(cx, cy, r, c):
    for y in range(max(TOP, cy - r), min(H, cy + r + 1)):
        w = int(sqrt(r * r - (y - cy) ** 2))
        for x in range(max(0, cx - w), min(W, cx + w + 1)): set_pixel(x, y, c)
def gcol(x, y):
    d = y - ground[x]
    return SKY if d < 0 else SOIL[d] if d < 9 else SKY if (x + y) % 3 else DIRT2
def foot(x): return min(ground[max(0, x - 5):x + 6])
def make_terrain(game):  # game 0: for the menus, tanks and sun in the window
    p1, p2, p3, f1 = random() * 6.28, random() * 6.28, random() * 6.28, 0.008 + random() * 0.01
    f2, base, hill = 0.02 + random() * 0.02, 125 + randint(-8, 8), 28 * (p3 > 3)
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        ground[x] = int(min(H - 12, max(TOP + 45, y - hill * max(0, 1 - abs(x - 192) / 70.0))))
    tx[0], tx[1], sun[0] = (randint(25, 110), randint(W - 110, W - 25), 352) if game else (40, 132, 160)
    for t in (0, 1): ty[t], hp[t], aim[t] = foot(tx[t]), 100, 45 + 90 * t
def draw(level):  # 0: just the tanks, 1: also sky and ground, 2: also the top bar
    if level:
        clear_screen()
        for r, c in ((9, ORANGE), (7, YELLOW)): disc(sun[0], 46, r, c)
        for x, g in enumerate(ground):
            for y in range(g, min(H, g + 9)): set_pixel(x, y, SOIL[y - g])
            for y in range(g + 9 + (-x - g) % 3, H, 3): set_pixel(x, y, DIRT2)
    for t in (0, 1):
        c, x, y = COL[t] if hp[t] > 0 else GREY, tx[t], ty[t]
        for a, b, k in (6, 3, BLACK), (7, 5, c), (3, 8, c): rect(x - a, y - b, 2 * a + 1, 3, k)
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        aim_line(t, 0, BLACK)
    if level < 2: return
    for y, h, c in ((0, TOP - 2, BG), (TOP - 2, 2, ACCENT)): rect(0, y, W, h, c)
    for t in (0, 1):
        s = ("YOU %d", "CPU %d", "P1 %d", "P2 %d")[t + 2 * two[0]] % max(0, hp[t])
        draw_string(4 + 262 * t, 0, s, TEXT, "small")
        for w, c in ((50, PANEL), (max(0, hp[t]) // 2, COL[t])): rect(66 + 262 * t, 4, w, 6, c)
    s = "WIND %s %d" % ("<>"[wind[0] > 0] * ((abs(wind[0]) + 3) // 4), abs(wind[0]))
    ctext(W // 2, 0, s, TEXT, "small")
def aim_line(t, line, c):  # barrel (line 0) or dotted aim guide (1), c None: erase
    a = aim[t] * pi / 180
    for i in range(12, int(15 + pw[t] * 0.45), 3) if line else range(10):
        x, y = int(tx[t] + cos(a) * i), int(ty[t] - 6 - sin(a) * i)
        if 0 <= x < W and TOP <= y < H: set_pixel(x, y, c or gcol(x, y))
def move(t, d):
    nx = tx[t] + d
    if nx < 8 or nx > W - 9 or abs(nx - tx[1 - t]) < 18 or foot(nx) < ty[t] - 3: return False
    for x in range(max(0, tx[t] - 10), min(W, tx[t] + 11)):
        for y in range(max(TOP, ty[t] - 17), ty[t] + 1): set_pixel(x, y, gcol(x, y))
    tx[t], ty[t] = nx, foot(nx)
    return True
def bar(s, c, wait=0):  # message line in the top bar
    rect(0, 13, W, TOP - 15, BG)
    ctext(W // 2, 13, s.strip(), c, "small")
    show_screen(); sleep(wait)
def shoot(t, ang, p, show):  # fly a shell: where it stops, and what it hit (g, t, o: off screen)
    ca, sa, acc = cos(ang * pi / 180), sin(ang * pi / 180), wind[0] * WK
    x, y, vx, vy = tx[t] + ca * 10, ty[t] - 6 - sa * 10, ca * p * K, -sa * p * K
    for n in range(1, 4001):  # (gravity takes it below the screen long before 4000 steps)
        vx, vy = vx + acc * DT, vy + G * DT
        x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return x, y, 'o'
        for o in ((0, 1) if n > 12 else ()):
            if abs(x - tx[o]) <= 7 and ty[o] - 9 <= y <= ty[o]: return x, y, 't'
        if y >= ground[int(x)]: return x, y, 'g'
        if show and y >= TOP: set_pixel(int(x), int(y), COL[t])
        if show and y >= TOP and n % 8 == 0: show_screen()
    return x, y, 'o'
def clear_panel(y): rect(PX - 4, y, W - PX + 4, H - y, BG)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val)
    x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # valley window, title and two numbers in boxes
    draw(1)
    for x, y, w, h in ((0, 0, PX - 4, 10), (0, BOT, PX - 4, H - BOT), (0, 10, 8, BOT - 10),
                       (180, 10, 4, BOT - 10), (8, 10, 2, 1), (8, 11, 1, 1), (178, 10, 2, 1),
                       (179, 11, 1, 1), (8, BOT - 1, 2, 1), (8, BOT - 2, 1, 1), (178, BOT - 1, 2, 1),
                       (179, BOT - 2, 1, 1)): rect(x, y, w, h, BG)  # round the window's corners too
    clear_panel(0); ctext(PX + PW // 2, 6, "BOOM VALLEY", TEXT, fit("BOOM VALLEY", PW))
    stat(0, la, a); stat(1, lb, b)
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    y, d = ROW + r * 26, mix(DIM, BG, 0.5)
    rect(PX - 4, y, W - PX + 4, 22, BG)
    for j in range(22):
        k = corner(j, 22)
        for i in range(PX + k, PX + PW - k) if j in (0, 21) else (PX + k, PX + PW - k - 1):
            set_pixel(i, y + j, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def press(ok, k=0):  # wait for a new press of one of the ok keys
    while getkey(): sleep(0.02)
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
    show_screen(); press(OK + BACK)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(max(0, hp[0]), max(0, hp[1]), ("YOU", "P1")[two[0]], ("CPU", "P2")[two[0]])
        status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + THEMES[th][0], "MAIN MENU"), sel)
        if sel != 1: break
        set_theme((th + 1) % len(THEMES))
    if sel != 2: draw(2)
    return sel == 2
def wins():  # menu screen with the win counts of the last mode played
    m = 2 * two[0]
    hud(score[m], score[m + 1], ("WON", "P1 WINS")[two[0]], ("LOST", "P2 WINS")[two[0]])
def play(skill, turn):  # skill: CPU spread; turn: who goes first; returns True to play again
    make_terrain(1)
    for t in (0, 1): heavy[t], pw[t] = 3, 60
    wind[0], shots = randint(-10, 10), 0
    draw(2)
    while hp[0] > 0 and hp[1] > 0:
        if two[0]: bar("PLAYER %d - YOUR TURN" % (turn + 1), COL[turn], 1)
        if two[0] or turn == 0:
            t, px, big, held, last, fuel, k = turn, tx[0], False, 0, getkey(), 20, 0
            while k not in OK:  # k = 0 at first: nothing to change, just draw
                if k in BACK:
                    if pause(): return False
                    last = getkey()  # the key that picked RESUME: wait for a new press
                for i in (0, 1): aim_line(t, i, None)
                a, p = STEP.get(k, (0, 0))
                aim[t], pw[t] = max(0, min(180, aim[t] + a)), max(1, min(100, pw[t] + p))
                if k == 81 and heavy[t] > 0: big = not big
                if k in (13, 15) and fuel > 0 and move(t, k - 14): fuel -= 1
                draw(0)
                aim_line(t, 1, COL[t])
                s, k = "P%d  " % (t + 1) * two[0] + "ANG %d  POW %d  MOVE %d  " % (aim[t], pw[t], fuel), 0
                bar(s + ("HEAVY!" if big else "heavy x%d" % heavy[t]), COL[t])
                while not (k and (held == 0 or held > 10 and k in STEP)):  # new press, or held
                    sleep(0.03)
                    k = getkey()
                    held, last = held + 1 if k == last else 0, k
            shots = max(0, shots - (tx[0] != px))
        else:
            if random() < 0.5:
                bar("CPU moving...", RED)
                for d in [1 if random() < 0.5 else -1] * randint(6, 20):
                    if not move(1, d): break
                    draw(0); show_screen(); sleep(0.02)
                shots = max(0, shots - 1)
            bar("CPU aiming...", RED)
            ang, lo, hi = 180 - randint(40, 68), 5, 100
            for i in range(9):  # try shots without drawing them until one lands on you
                best = (lo + hi) / 2
                x, y, h = shoot(1, ang, best, False)
                if h == 't' and abs(x - tx[0]) < 8: break
                lo, hi = (lo, best) if x < tx[0] else (best, hi)
            p = best + (random() * 2 - 1) * (skill * 0.7 ** shots) + (random() - 0.5) * 2
            aim[1], pw[1], big = ang, max(1, min(100, p)), heavy[1] > 0 and random() < 0.3
            draw(2); aim_line(1, 1, RED)
            bar("CPU fires!", RED, 0.7)
        draw(2)
        x, y, h = shoot(turn, aim[turn], pw[turn], True)
        dealt, heavy[turn] = [0, 0], heavy[turn] - big
        d = int(x - tx[1 - turn]) * (1 - 2 * turn)  # how far past (+) or short of (-) the other tank
        if h != 'o':
            (r, R, k), cx, cy = ((24, 34, 55) if big else (15, 25, 45)), int(x), int(y)
            for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, RED), (r, YELLOW)):
                disc(cx, cy, rr, c); show_screen()
            for i in range(max(0, cx - r), min(W, cx + r + 1)):
                e, g = sqrt(r * r - (i - cx) ** 2), ground[i]
                ground[i] = int(min(H - 1, g + max(0, cy + e - max(g, cy - e))))
            for t, o in enumerate(ty):  # blast damage, and fall damage as the tank settles
                e = sqrt((tx[t] - x) ** 2 + (o - 4 - y) ** 2)
                ty[t] = foot(tx[t])
                dealt[t] = max(0, ty[t] - o - 8) // 2 + (e < R and int(k * (1 - e / R)) + 5)
                hp[t] -= dealt[t]
        sleep(0.4)
        if randint(0, 2) == 0: wind[0] = randint(-10, 10)
        draw(2)
        bar("".join(("You -%d  ", "CPU -%d  ", "P1 -%d  ", "P2 -%d  ")[o + 2 * two[0]] % dealt[o]
                    for o in (0, 1) if dealt[o]) + ("" if dealt[1 - turn] else "CPU missed!"
            if turn > two[0] else "Off screen!" if h == 'o'
            else ("Short by %d" if d < 0 else "Long by %d") % abs(d)), COL[turn], 1.5)
        shots, turn = shots + turn * (1 + (dealt[0] > 0)), 1 - turn
    w = (hp[0] > 0) + 2 * (hp[1] > 0)  # 1: left tank won, 2: right tank won, 0: draw
    if w: score[2 * two[0] + w - 1] += 1
    wins()
    status((("DRAW!", "YOU WIN!", "YOU LOSE"), ("DRAW!", "P1 WINS!", "P2 WINS!"))[two[0]][w], ACCENT, 0)
    status("Health: %s %d, %s %d" % (("you", "P1")[two[0]], max(0, hp[0]), ("CPU", "P2")[two[0]],
                                     max(0, hp[1])), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel, lvl, first = 0, 1, 0
    make_terrain(0)
    while True:
        wins()
        sel = menu(("PLAY", "THEME: " + THEMES[th][0], "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            clear_panel(ROW)
            status("How many players?", ACCENT, 1)
            n = menu(("1 PLAYER", "2 PLAYERS"), two[0])
            if n == 0:
                status("How good is the CPU?", ACCENT, 0)
                k = menu(("EASY", "NORMAL", "HARD"), lvl)
                n, lvl = (0, k) if k >= 0 else (-1, lvl)
            if n >= 0: two[0] = n
            while n >= 0:  # in 2 player games, the players take turns going first
                n, first = 0 if play((40, 20, 8)[lvl], first * two[0]) else -1, first ^ two[0]
            make_terrain(0)
    rect(0, 0, W, H, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
