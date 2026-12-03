# BLOCK PACK - block placing puzzle (PC version, needs only Python + tkinter)
# Run:  python3 pack_pc.py
# ARROWS or WASD: move the piece
# Q / E or TAB: pick another piece
# SPACE or ENTER: place the piece, choose in menus
# ESC or BACKSPACE: pause menu (themes, quit game), in the main menu: quit
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont
from random import randint

_W, _H, _S = 384, 192, 3          # calculator screen size, zoom
_root = tk.Tk()
_root.title("Block Pack")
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
           "q": 13, "e": 15, "Q": 13, "E": 15, "Tab": 15,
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
        d[1] = _root.after(30, lambda: _down.pop(c, None))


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


KEYS = (("ARROWS", "move piece"), ("W A S D", "move piece"), ("Q E TAB", "other piece"),
        ("SPACE", "place it"), ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Fill a row or column", "to clear it for points!")
# ===================== game (same as calculator) =====================
W, H = 384, 192
CS, N, BX, BY = 19, 9, 8, 10  # cell size, cells per side, board corner
PX, PW, BOT = 188, 188, BY + N * CS + 1  # panel left and width, bottom of the board
# theme: name, BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, 7 block colours
THEMES = (
    ("NIGHT", (22, 26, 44), (46, 54, 90), (32, 38, 64), (38, 44, 74), (236, 240, 252), (140, 150, 195),
     (255, 170, 60), (235, 60, 70), ((240, 90, 90), (250, 160, 60), (245, 210, 60), (110, 210, 100),
      (70, 200, 210), (90, 130, 245), (180, 100, 230))),
    ("PAPER", (240, 234, 222), (200, 188, 172), (226, 218, 204), (222, 212, 198), (70, 58, 48),
     (120, 105, 90), (180, 70, 30), (200, 40, 40), ((214, 90, 80), (230, 150, 70), (220, 190, 70),
      (110, 170, 90), (70, 150, 170), (90, 110, 180), (150, 90, 160))),
    ("CANDY", (252, 228, 236), (236, 186, 206), (246, 214, 226), (240, 200, 216), (120, 40, 80),
     (160, 80, 120), (200, 50, 110), (150, 20, 50), ((255, 130, 160), (255, 170, 110), (245, 205, 90),
      (120, 210, 150), (100, 190, 235), (150, 140, 245), (215, 130, 235))),
    ("MONO", (16, 16, 16), (48, 48, 48), (30, 30, 30), (36, 36, 36), (240, 240, 240), (150, 150, 150),
     (240, 240, 240), (100, 100, 100), tuple((v, v, v) for v in range(120, 250, 20))))
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, BLK, PAL, SEL
    th, t = n, THEMES[n]
    BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, BLK = t[1:10]
    PAL = [(c, mix(c, (255, 255, 255), 0.4), mix(c, (0, 0, 0), 0.35)) for c in BLK]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # text on a picked item
set_theme(0)
drawn = [-1] * (N * N)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1),
         14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
SWAP = {13: -1, 15: 1}  # |< and >|
BACK = (64, 22)  # DEL and back keys
OK = (95, 24)    # EXE and OK
# piece shapes: each base shape with all its turns and mirror images
BASE = (((0, 0),), ((0, 0), (0, 1)), ((0, 0), (0, 1), (0, 2)), ((0, 0), (0, 1), (0, 2), (0, 3)),
        ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4)), ((0, 0), (0, 1), (1, 0), (1, 1)),
        tuple((r, c) for r in range(3) for c in range(3)),
        tuple((r, c) for r in range(2) for c in range(3)), ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (2, 0), (2, 1)), ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2)),
        ((0, 0), (0, 1), (0, 2), (1, 1)), ((0, 0), (0, 1), (1, 1), (1, 2)), ((0, 0), (1, 1)))
def norm(p):
    r0, c0 = min(a for a, b in p), min(b for a, b in p)
    return tuple(sorted((a - r0, b - c0) for a, b in p))
SHAPES = []
for p in BASE:
    turns = []
    for f in (p, [(a, -b) for a, b in p]):
        for k in range(4):
            f = norm([(b, -a) for a, b in f])
            if f not in turns: turns.append(f)
    SHAPES.append(turns)
def size(p): return max(a for a, b in p) + 1, max(b for a, b in p) + 1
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
# board cell looks: 0 empty, 1-7 block, 20+b ghost, 40 won't fit, 60+b lit (to be cleared), 80 flash
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    if s and s < 20: c, hi, lo = PAL[s - 1]
    elif 60 <= s < 80: c, hi, lo = PAL[s - 60][1], PAL[s - 60][1], PAL[s - 60][2]
    else:
        rect(x, y, e, e, EMPTY if s == 0 else (mix(BLK[s - 20], EMPTY, 0.5) if s < 40 else
                                                (mix(BAD, EMPTY, 0.3) if s < 60 else TEXT)))
        return
    for j in range(e):
        for xx in range(e):
            set_pixel(x + xx, y + j, lo if xx >= e - 2 or j >= e - 2 else (hi if xx < 2 or j < 2 else c))
def show_board(v):
    for i in range(N * N):
        if drawn[i] != v[i]:
            cell(i, v[i])
            drawn[i] = v[i]
def scene():  # background and board lines; each pixel drawn once, the cells and panel go on top
    s = N * CS + 1
    rect(0, 0, PX - 4, BY, BG)
    rect(0, BY + s, PX - 4, H - BY - s, BG)
    rect(0, BY, BX, s, BG)
    rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    for j in range(s):
        for i in range(0, s, 1 if j % CS == 0 else CS): set_pixel(BX + i, BY + j, FRAME)
    for i in range(N * N): drawn[i] = -1
def clear_panel(y): rect(PX - 4, y, W - PX + 4, H - y, BG)
def stat(k, label, val):
    w, s = (PW - 6) // 2, str(val)
    x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
SY, SW, SH = ROW, 58, 48  # the 3 piece slots fill rows 0 and 1
def label(y, h):  # hollow box the shape of a button: shows info, can't be picked
    rect(PX - 4, y, W - PX + 4, h, BG)
    c = mix(DIM, BG, 0.5)
    for j in range(h):
        k = corner(j, h)
        r = range(PX + k, PX + PW - k) if j in (0, h - 1) else (PX + k, PX + PW - k - 1)
        for i in r: set_pixel(i, y + j, c)
def status(s, c, r=3):  # one line of info in a box on row r
    y = ROW + r * 26
    label(y, 22)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
held = [0, 0]  # last key pressed, how many times it has repeated
def press(ok, rep=()):  # wait for a new key press; a key in rep repeats while it's held
    t = (6 if held[1] == 0 else 1) if held[0] in rep else 0  # first repeat waits longer
    while t and getkey() == held[0]:
        t -= 1
        sleep(0.05)
    if held[0] in rep and not t:
        held[1] += 1
        return held[0]
    while getkey(): sleep(0.02)
    held[0], held[1] = 0, 0
    while held[0] not in ok: held[0] = getkey()
    return held[0]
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
def fits(g, p, r, c): return all(r + a < N and c + b < N and not g[(r + a) * N + c + b] for a, b in p)
def room(g, p): return any(fits(g, p, r, c) for r in range(N) for c in range(N))
def full(g):  # cells in full rows and columns, and how many lines
    rs = [r for r in range(N) if all(g[r * N:r * N + N])]
    cs = [c for c in range(N) if all(g[c::N])]
    cells = [r * N + i for r in rs for i in range(N)] + [i * N + c for c in cs for i in range(N)]
    return set(cells), len(rs) + len(cs)
def deal(): return [[SHAPES[k][randint(0, len(SHAPES[k]) - 1)], randint(0, 6)]
                    for k in [randint(0, len(SHAPES) - 1) for j in range(3)]]
def slot(k, hand, sel, g):
    x, p = PX + k * (SW + 7), hand[k]
    rbox(x, SY, SW, SH, ACCENT if k == sel else PANEL)
    if k == sel: rbox(x + 2, SY + 2, SW - 4, SH - 4, PANEL)
    if p:
        h, w = size(p[0])
        c = BLK[p[1]] if room(g, p[0]) else mix(BLK[p[1]], PANEL, 0.7)
        m = min(10, (SH - 8) // max(h, w))
        ox, oy = x + (SW - w * m) // 2, SY + (SH - h * m) // 2
        for a, b in p[0]: rect(ox + b * m, oy + a * m, m - 1, m - 1, c)
def slots(hand, sel, g): [slot(k, hand, sel, g) for k in range(3)]
def info(combo, lines, lit=False):  # combo on row 2, lines cleared on row 3 (lit: just cleared)
    status("Combo x%d" % combo if combo else "No combo", ACCENT if combo else DIM, 2)
    status("Lines cleared: %d" % lines, ACCENT if lit else DIM)
def view(g, p, r, c):  # board with the piece on it at row r, column c
    sh, b = p
    ok, at = fits(g, sh, r, c), [(r + a) * N + c + d for a, d in sh]
    v, t = g[:], [1 if i in at else g[i] for i in range(N * N)]
    for i in at: v[i] = 20 + b if ok else 40
    for i in (full(t)[0] if ok else ()): v[i] = 60 + b  # lines this would clear
    return v
def hud(a, b, la="SCORE", lb="BEST"):
    clear_panel(0)
    ctext(PX + PW // 2, 6, "BLOCK PACK", TEXT, fit("BLOCK PACK", PW))
    stat(0, la, a)
    stat(1, lb, b)
def pause(g, score, best):
    clear_panel(ROW)
    status("PAUSED", ACCENT, 0)
    sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + THEMES[th][0], "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
        scene()
        hud(score, best)
        status("PAUSED", ACCENT, 0)
        show_board(g)
def play(best):
    g, hand, sel, r, c, score, combo, miss, lines = [0] * (N * N), deal(), 0, 4, 4, 0, 0, 0, 0
    hud(0, best)
    slots(hand, sel, g)
    info(0, 0)
    while True:
        sh, b = hand[sel]
        h, w = size(sh)
        r, c = min(r, N - h), min(c, N - w)
        show_board(view(g, hand[sel], r, c))
        show_screen()
        k = press(tuple(MOVES) + tuple(SWAP) + OK + BACK, MOVES)
        if k in BACK:
            if pause(g, score, best): return score, None
            clear_panel(ROW)
            slots(hand, sel, g)
            info(combo, lines)
        elif k in SWAP:
            old, sel = sel, (sel + SWAP[k]) % 3
            while not hand[sel]: sel = (sel + SWAP[k]) % 3
            for j in (old, sel): slot(j, hand, sel, g)
        elif k in MOVES:
            r, c = max(0, min(N - h, r + MOVES[k][0])), max(0, min(N - w, c + MOVES[k][1]))
        elif fits(g, sh, r, c):
            for a, d in sh: g[(r + a) * N + c + d] = b + 1
            (gone, n), gain = full(g), len(sh)
            if n:
                combo, miss, lines = combo + 1, 0, lines + n
                gain += 10 * n * (n + 1) // 2 * combo
                show_board([80 if i in gone else g[i] for i in range(N * N)])
                show_screen()
                sleep(0.15)
                for i in gone: g[i] = 0
                if not any(g): gain += 300
            else:
                miss += 1
                if miss >= 3: combo = 0
            score += gain
            stat(0, "SCORE", score)
            best = max(best, score)
            stat(1, "BEST", best)
            info(combo, lines, n > 0)
            hand[sel] = None
            if not any(hand): hand = deal()
            while not hand[sel]: sel = (sel + 1) % 3
            slots(hand, sel, g)
            if not any(room(g, p[0]) for p in hand if p):
                show_board(g)
                clear_panel(ROW)
                status("No room left!", ACCENT, 0)
                status("%d line%s cleared" % (lines, "" if lines == 1 else "s"), TEXT, 1)
                return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
DEMO = [int(x) for x in "110000022100033022004033000044450000000555066700000066770110000722220030000000333"]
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
    best, last, sel = 0, 0, 0
    while True:
        show_board(DEMO)
        hud(best, last, "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + THEMES[th][0], "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1:
            set_theme((th + 1) % len(THEMES))
            scene()
        elif sel == 2: controls()
        else:
            again = True
            while again:
                last, again = play(best)
                best = max(best, last)
    rect(0, 0, W, H, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen()
    sleep(1.5)
main()
