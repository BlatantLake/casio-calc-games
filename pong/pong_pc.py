  # PONG - the classic bat and ball game (PC version, needs only Python + tkinter)
# Run:  python3 pong_pc.py
# W/S or Up/Down: move your paddle
# 2 players: P1 (left) W/S or Up/Down, P2 (right) I/K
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
_root.title("Pong")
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
_KEYMAP = {"w": 14, "W": 14, "Up": 14,                  # paddle up (menus: up)
           "s": 34, "S": 34, "Down": 34,                # paddle down (menus: down)
           "i": 36, "I": 36, "k": 95, "K": 95,          # 2 players: P2 (calculator TOOLS and EXE)
           "space": 24, "Return": 95, "KP_Enter": 95,   # pick (SPACE is OK)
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


KEYS = (("W S ^ v", "move paddle"), ("W S", "2P: left paddle"), ("I K", "2P: right paddle"),
        ("ESC", "pause / quit"))  # keys, what they do
TIPS = ("Where the ball hits the paddle", "sets the angle it flies off at.")
# ===================== game (same as calculator) =====================
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
STRIP, PH, NX, WIN = 14, 32, 191, 7  # top bar height, paddle height, net's left column, points to win
XS, MIDY, OK, BACK, WHITE = (6, 374), 103, (95, 24), (64, 22), (255, 255, 255)  # each paddle's left column, middle of the court
UP, DN = ((31, 14, 62), (36,)), ((91, 34, 82), (95,))  # up, down: P1 SHIFT 0 (or ^ v 8 2), P2 TOOLS EXE; with the CPU, any
LV = (("EASY", 1.5, 16, 0), ("MEDIUM", 2.2, 12, 1), ("HARD", 3.0, 21, 2))  # CPU: name, paddle speed, aim error, how it aims
THEMES = (  # name, BG, PANEL, TEXT, DIM, ACCENT, field, left paddle, right paddle, ball, net
    "NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c 0a0c1a 50b4ff eb4650 ffffff 3a4066",
    "PAPER f0eade ded4c6 463a30 78695a b4461e ffffff 3c78b4 c8505a 463a30 c8beb0",
    "MONO 101010 242424 f0f0f0 969696 f0f0f0 000000 e6e6e6 e6e6e6 ffffff 505050")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, FIELD, PADC, BALL, NET, SEL
    th, t = n, THEMES[n].split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, FIELD), PADC, BALL, NET = t[0], c[:6], c[6:8], c[8], c[9]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, stats, SHOWN = [0, 0], [0, 0], [0, 0, 0]  # score: left, right; stats: wins, losses against the CPU; top bar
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
def scene(a, b, t, e, nx, sp=set_pixel):  # paint the field in columns a to b-1, rows t to e-1, with the dashed net in columns nx, nx+1
    for y in range(t, e):  # each pixel once, in row spans, just after clear_screen; white needs no painting
        for x0, x1, c in ((a, nx, FIELD), (nx, nx + 2, NET if y // 6 % 2 else FIELD), (nx + 2, b, FIELD)):
            if c != WHITE:
                for x in range(x0, x1): sp(x, y, c)
def bg(x, y): return NET if NX <= x < NX + 2 and y // 6 % 2 else FIELD  # what lies under the ball
def paddle(x, a, b, c, sp=set_pixel):  # move the paddle in columns x to x+3 from top a to b (a < 0: just draw it); only changed rows
    for y in (range(b, b + PH) if a < 0 else range(min(a, b), max(a, b) + PH)):
        if b <= y < b + PH:
            if a < 0 or not a <= y < a + PH or y in (a, a + PH - 1, b, b + PH - 1):  # new, or an end (ends are rounded)
                e = FIELD if y == b or y == b + PH - 1 else c
                sp(x, y, e); sp(x + 1, y, c); sp(x + 2, y, c); sp(x + 3, y, e)
        else:
            for i in range(x, x + 4): sp(i, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], bg(p[0], p[1]))
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar():  # the top bar: both scores and the game in the middle; only what changed
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "%s %d" % (NAMES[0], score[0]), PADC[0]), (1, MID, TEXT), (2, "%s %d" % (NAMES[1], score[1]), PADC[1])):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def redraw(P):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H, NX); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0]; bar()
    for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def hud(a, b, la, lb):  # a little court in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT, 93); paddle(16, -1, 50, PADC[0]); paddle(168, -1, 112, PADC[1]); ball(0, (128, 76))
    for x, y, w, h in ((0, 0, W, 10), (PX - 4, 10, W - PX + 4, 24), (0, BOT, W, H - BOT), (0, 10, 8, BOT - 10), (180, 10, 8, BOT - 10),
                       (PX + PW, 34, W - PX - PW, BOT - 34), (279, 34, 6, 44)) + tuple((PX, ROW - 4 + 26 * i, PW, 4) for i in range(4)):
        rect(x, y, w, h, BG)  # BG around the window and the panel's boxes, then in their round corners
    for x, y, w, h in ((8, 10, 172, 172), (PX, 34, 91, 44), (285, 34, 91, 44)) + tuple((PX, ROW + 26 * i, PW, 22) for i in range(4)):
        for j, k in ((0, 2), (1, 1), (h - 2, 1), (h - 1, 2)): rect(x, y + j, k, 1, BG); rect(x + w - k, y + j, k, 1, BG)
    ctext(PX + PW // 2, 6, "PONG", TEXT, fit("PONG", PW))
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
def aim(cpu, fx, fy, vx, vy):  # where the CPU wants its paddle's middle
    L = LV[cpu]
    if vx <= 0 or not L[3] and fx < NX: return MIDY  # the ball is going away (easy: or is still in your half)
    if L[3] < 2: return fy + 2.5  # medium: follow the ball
    y, h = fy + vy * (XS[1] - 5 - fx) / vx - STRIP, H - 5 - STRIP  # hard: work out where it will arrive, bounces and all
    y %= 2 * h
    return STRIP + (2 * h - y if y > h else y) + 2.5
def play(cpu):  # one game, first to WIN points; cpu: CPU level for the right paddle, -1 for 2 players; returns the winner, -1: quit
    P = [[MIDY - PH / 2, 0], [MIDY - PH / 2, 0]]  # each paddle: top, frames its keys have been held
    score[0] = score[1] = 0; srv, ob, err = int(random() * 2), 0, 0.0  # srv: the side the next serve goes to
    fx, fy, vx, vy, t, spd = NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
    redraw(P)
    while True:
        k = getkey(); t += 1
        if k in BACK:
            if pause(): return -1
            redraw(P); ob = 0
        side = srv if not spd else int(fx + 2.5 >= W / 2)  # the half the ball is in (waiting: the half it will go to)
        for p in (0, 1):
            q = P[p]; n = q[0]
            if p and cpu >= 0:  # the CPU heads for the ball at its own speed, a little off target
                d = aim(cpu, fx, fy, vx, vy) + err - n - PH / 2
                if abs(d) > 2: n += max(-LV[cpu][1], min(LV[cpu][1], d))
            else:  # held a while: a paddle speeds up; 2 players: only one key reads at a time, so only the side the ball is on moves
                u, v = (UP[0] + UP[1], DN[0] + DN[1]) if cpu >= 0 else (UP[p], DN[p]) if p == side else ((), ())
                q[1] = q[1] + 1 if k in u + v else 0
                n += (4 if q[1] < 6 else 7) * ((k in v) - (k in u))
            n = max(STRIP, min(H - PH, n))
            if int(n) != int(q[0]): paddle(XS[p], int(q[0]), int(n), PADC[p])
            q[0] = n
        if not spd:  # the ball waits by the net a moment, then goes to srv's side
            if t > 45: spd = 2.6; a = random() - 0.5; vx, vy = spd * cos(a) * (2 * srv - 1), spd * sin(a); err = (random() * 2 - 1) * LV[cpu][2]
        else:
            if spd < 5.5: a = min(5.5, spd + 0.002) / spd; spd, vx, vy = spd * a, vx * a, vy * a  # the ball speeds up as it goes
            nx, ny = fx + vx, fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            elif ny > H - 5: ny, vy = 2 * (H - 5) - ny, -vy
            m = 0 if vx < 0 and nx < XS[0] + 4 <= fx else 1 if vx > 0 and fx + 5 <= XS[1] < nx + 5 else -1  # a paddle's face reached
            if m >= 0 and ny + 5 > P[m][0] and ny < P[m][0] + PH:  # off at an angle set by where it hit: up to 57 degrees
                a = max(-1.0, min(1.0, (ny + 2.5 - P[m][0] - PH / 2) / (PH / 2 + 2))); spd = min(5.5, spd + 0.1)
                vx, vy, nx = spd * cos(a) * (1 - 2 * m), spd * sin(a), (XS[0] + 4.0, XS[1] - 5.0)[m]
                err = (random() * 2 - 1) * LV[cpu][2]
            fx, fy = nx, ny
            if fx < -5 or fx > W:  # out: a point to the other side, who then gets served at
                w = int(fx < 0); ball(ob, 0); ob = 0; score[w] += 1; bar()
                for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])  # (the ball may have run over one)
                show_screen(); sleep(0.5)
                if score[w] >= WIN: return w
                srv, fx, fy, vx, vy, t, spd = 1 - w, NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(0.01)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[1], NAMES[0], NAMES[1]); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def mode(cpu):  # who plays the right paddle: the CPU at level cpu, or (-1) player 2
    global NAMES, MID
    NAMES, MID = (("YOU", "CPU"), "%s - FIRST TO %d" % (LV[cpu][0], WIN)) if cpu >= 0 else (("P1", "P2"), "FIRST TO %d" % WIN)
def game(cpu):  # one game; True to play again
    w = play(cpu)
    if w < 0: return False
    if cpu >= 0: stats[w] += 1
    hud(score[0], score[1], NAMES[0], NAMES[1])
    status(("YOU WIN!", "CPU WINS!")[w] if cpu >= 0 else "P%d WINS!" % (w + 1), ACCENT, 0); status(MID, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    sel, cs = 0, 1
    while True:
        hud(stats[0], stats[1], "WINS", "LOSSES")  # against the CPU, this session
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = menu(("CPU: EASY", "CPU: MEDIUM", "CPU: HARD", "2 PLAYERS"), cs)
            if n >= 0:
                cs, c = n, (n if n < 3 else -1); mode(c)
                while game(c): pass
    for x, y, w, h in ((8, 10, 172, 172), (PX - 4, 0, W - PX + 4, 34), (PX, 34, PW, BOT - 34)): rect(x, y, w, h, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
