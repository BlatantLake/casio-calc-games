# MINESWEEPER - mine finding puzzle (PC version, needs only Python + tkinter)
# Run:  python3 mines_pc.py
# ARROWS or WASD: move the cursor
# SPACE or ENTER: open a cell, choose in menus
# F, Q, E or TAB: flag a cell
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
_root.title("Minesweeper")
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
           "q": 13, "e": 15, "Q": 13, "E": 15, "Tab": 15, "f": 13, "F": 13,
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
        if i in _tbox and _cv.coords(i)[1] == y * _S:
            _tdel(i)
    i = _cv.create_text(x * _S, y * _S, text=s, fill=_hex(c), anchor="nw",
                        tags="txt", font=f)
    # the box covers only the ink (digit height, like the calculator's font),
    # so pixels drawn just above or below the text, in a cell next to it,
    # don't wipe it out
    px = _PX.get(size, 14)
    t = y + int(f.metrics("ascent") / _S - 0.72 * px)
    b = (x, t, x + w // _S - 1, t + int(0.72 * px) - 1)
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


# font -> (digit width, ink top, ink height, 8's first + last ink column + 1),
# like the calculator measures it. Digits are about 0.7 of the font size
# tall, and their ink fills their width.
FM = {}
for _z, _f in _FONTS.items():
    _a = _f.metrics("ascent") / _S
    FM[_z] = (_f.measure("8888888888") / 10.0 / _S,
              round(_a - 0.7 * _PX[_z]), round(0.7 * _PX[_z]), round(_f.measure("8") / _S))


def tw(s, z):
    """Width of text in calculator pixels."""
    return _FONTS[z].measure(s) // _S


KEYS = (("ARROWS", "move cursor"), ("W A S D", "move cursor"), ("SPACE", "open cell"),
        ("F Q E", "flag mine"), ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("A number counts the mines", "in the 8 cells around it.")
# ===================== game (same as calculator) =====================
W, H = 384, 192
PX, PW, BOT = 188, 188, 182  # panel left and width, bottom of the panel's rows
LV = (("EASY", 9, 10, 19), ("MEDIUM", 12, 22, 14), ("HARD", 16, 40, 11))  # name, cells per side, mines, cell size
THEMES = (  # name, BG, FRAME, COVER, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, then the colours of the numbers 1-8
    "NIGHT 161a2c 2e365a 4a5690 20263e 262c4a ecf0fc 8c96c3 ffaa3c eb3c46 64b4ff 6edc78 ff6e6e c88cff ffb43c 50dcdc f0f0f0 a0a0b4",
    "PAPER f0eade c8bcac d8ccba faf6ee ded4c6 463a30 78695a c85a1e c82828 2850c8 2a8c3c c82828 1e2878 8c2814 1e8282 302820 787068",
    "FOREST 122018 284230 3c6448 1a2c20 203628 e6f5e8 8caf96 f0c850 eb4646 78c8ff 8ce678 ff7864 d2a0ff ffc850 64e6d2 f5f5dc a0b4a0",
    "CANDY fce4ec ecbacc f0b4cc fff4f8 f0c8d8 782850 a05078 c8326e b41e3c 3c64d2 28965a d23246 6432a0 a0461e 1e8c96 501e3c 8c6478")
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, COVER, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, NUM, HI, LO, SEL
    th, t = n, THEMES[n].split()
    c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, FRAME, COVER, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD), NUM = t[0], c[:9], c[9:]
    HI, LO = mix(COVER, (255, 255, 255), 0.3), mix(COVER, (0, 0, 0), 0.3)  # a covered cell's light and dark edges
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # text on a picked item
set_theme(0)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
FLAG = (13, 15, 72)  # |<, >| and 5
BACK, OK = (64, 22), (95, 24)  # DEL and back keys, EXE and OK
def nbrs(i, n):  # the cells around cell i on an n x n board
    r, c = divmod(i, n)
    return [a * n + b for a in (r - 1, r, r + 1) for b in (c - 1, c, c + 1) if 0 <= a < n and 0 <= b < n and (a, b) != (r, c)]
def rect(x, y, w, h, c):
    sp, r = set_pixel, range(max(0, x), min(W, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(H, y + h)):
        for i in r: sp(i, j, c)
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
def rbox(x, y, w, h, c, j0=0):  # j0: first row to draw
    sp = set_pixel
    for j in range(j0, h):
        k = corner(j, h)
        for i in range(x + k, x + w - k): sp(i, y + j, c)
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def geo(n):  # set up the board for level n and draw it
    global N, CS, BX, BY, NB, FONT, drawn
    N, CS = LV[n][1], LV[n][3]; s = N * CS + 1
    BX, BY, NB = (PX - 4 - s) // 2, (H - s) // 2, [nbrs(i, N) for i in range(N * N)]
    FONT = "medium" if FM["medium"][2] <= CS - 8 else "small"
    drawn = [-1] * (N * N); scene()
def flag(x, y, e, c):  # a flag on a pole, in the cell at x, y with side e
    t, b, p, u = y + e // 5, y + e * 7 // 10, x + e * 3 // 5, max(1, e // 10)
    h = (b - t) * 2 // 3
    for j in range(h): w = 1 + (e * 2 // 5) * (h // 2 - abs(j - h // 2)) // max(1, h // 2); rect(p - w, t + j, w, 1, c)
    rect(p, t, u, b - t, TEXT); rect(p - e // 5, b, e * 2 // 5 + u, u, TEXT)
def bomb(x, y, e):  # a round mine with spikes
    cx, cy, r = x + e // 2, y + e // 2, e * 3 // 10
    for j in range(-r, r + 1): w = int((r * r - j * j) ** 0.5); rect(cx - w, cy + j, 2 * w + 1, 1, TEXT)
    rect(cx - r - 1, cy, 2 * r + 3, 1, TEXT); rect(cx, cy - r - 1, 1, 2 * r + 3, TEXT)
# cell looks: 0-8 open with that many mines around, 9 covered, 10 flag, 11 mine, 12 hit mine, 13 wrong flag; +20 cursor
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    k, b = s % 20, 1 if e < 12 else 2  # b: width of the edges
    if k in (9, 10, 13):  # covered: light top and left edges, dark bottom and right
        sp, l, m, r = set_pixel, range(x, x + b), range(x + b, x + e - b), range(x + e - b, x + e)
        c = mix(COVER, BAD, 0.5) if k == 13 else COVER
        for j in range(y, y + e - b):
            f = HI if j < y + b else c
            for u in l: sp(u, j, HI)
            for u in m: sp(u, j, f)
            for u in r: sp(u, j, LO)
        rect(x, y + e - b, e, b, LO)
        if k > 9: flag(x, y, e, BAD if k == 10 else TEXT)
    else:
        rect(x, y, e, e, BAD if k == 12 else EMPTY)
        if 0 < k < 9: d = str(k); draw_string(x + (e - FM[FONT][3]) // 2, y + (e - FM[FONT][2]) // 2 - FM[FONT][1], d, NUM[k - 1], FONT)
        elif k > 10: bomb(x, y, e)
    if s >= 20: rect(x, y, e, b, ACCENT); rect(x, y + e - b, e, b, ACCENT); rect(x, y, b, e, ACCENT); rect(x + e - b, y, b, e, ACCENT)
def show_board(v):
    for i in range(N * N):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
def scene():  # background and board lines; each pixel drawn once, the cells and panel go on top
    s = N * CS + 1; rect(0, 0, PX - 4, BY, BG); rect(0, BY + s, PX - 4, H - BY - s, BG)
    rect(0, BY, BX, s, BG); rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    sp, a, b = set_pixel, range(BX, BX + s), range(BX, BX + s, CS)
    for j in range(BY, BY + s):
        for i in (b if (j - BY) % CS else a): sp(i, j, FRAME)
    for i in range(N * N): drawn[i] = -1
SHOWN = {}  # what each stat (3-4) and status row (5-8) shows; forgotten when the panel is cleared
def clear_panel(y0, boxes=()):  # BG from row y0 down, around boxes (x, y, w, h; by x) that get drawn next
    for j in range(y0, H):
        x = PX - 4
        for bx, by, w, h in boxes:
            if by <= j < by + h: k = corner(j - by, h); rect(x, j, bx + k - x, 1, BG); x = bx + w - k
        rect(x, j, W - x, 1, BG)
    SHOWN.clear()
def stat(k, label, val):
    w, s, o = (PW - 6) // 2, str(val), SHOWN.get(3 + k)
    if o == (label, s): return
    x, j, SHOWN[3 + k] = PX + k * (w + 6), 0 if o is None or o[0] != label else 21 + min(FM["small"][1], FM["medium"][1]), (label, s)
    rbox(x, 34, w, ROW - 38, PANEL, j)  # ends 4 pixels above row 0; same label: from just above the value down
    if not j: ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
ROWS = [(PX, ROW + 26 * r, PW, 22) for r in range(4)]  # boxes for clear_panel
def status(s, c, r=3):  # one line of info in a hollow box on row r: the shape of a button, can't be picked
    y, o = ROW + r * 26, (s, c)
    if SHOWN.get(5 + r) == o: return  # already shows it
    if 5 + r not in SHOWN:  # a new box, the panel cleared around it: its outline and the inside's top and bottom
        e = mix(DIM, BG, 0.5)
        for j in range(22):
            k = corner(j, 22)
            for i in (range(PX + k, PX + PW - k) if j in (0, 21) else (PX + k, PX + PW - k - 1)): set_pixel(i, y + j, e)
        rect(PX + 2, y + 1, PW - 4, 1, BG); rect(PX + 2, y + 20, PW - 4, 1, BG)
    rect(PX + 1, y + 2, PW - 2, 18, BG); SHOWN[5 + r] = o  # the inside, taking any old text away
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
held = [0, 0]  # last key pressed, how many times it has repeated
def press(ok, rep=()):  # wait for a new key press; a key in rep repeats while it's held
    t = (6 if held[1] == 0 else 1) if held[0] in rep else 0  # first repeat waits longer
    while t and getkey() == held[0]: t -= 1; sleep(0.05)
    if held[0] in rep and not t: held[1] += 1; return held[0]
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
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items)
        item(y0 + sel * 26, items[sel], 1)
def hud(a, b, la="MINES", lb="SAFE LEFT"):  # title and stats, the 4 rows cleared below them
    clear_panel(0, [(PX + k * 97, 34, 91, ROW - 38) for k in (0, 1)] + ROWS)
    ctext(PX + PW // 2, 6, "MINESWEEPER", TEXT, fit("MINESWEEPER", PW))
    stat(0, la, a); stat(1, lb, b)
def view(cur, over):  # the look of each cell (cur: cursor cell or -1; over: the game has ended, show the mines)
    v = []
    for i in range(N * N):
        s, m = ST[i], MN[i]
        v.append((12 if m else CNT[i]) if s == 1 else ((13 if over and not m else 10) if s == 2 else (11 if over and m else 9)))
    if cur >= 0: v[cur] += 20
    return v
def reveal(i):  # open cell i and, if no mines are around it, the cells around it too; True if it's a mine
    if MN[i]: ST[i] = 1; return True
    s = [i]
    while s:
        j = s.pop()
        if ST[j]: continue
        ST[j] = 1
        if not CNT[j]: s += [k for k in NB[j] if not ST[k]]
    return False
def lay(n, safe):  # n mines, none on or next to the first cell opened
    global MN, CNT
    no = [safe] + NB[safe]; free = [i for i in range(N * N) if i not in no]
    for k in range(n): j = randint(k, len(free) - 1); free[k], free[j] = free[j], free[k]
    MN = [0] * (N * N)
    for i in free[:n]: MN[i] = 1
    CNT = [sum([MN[j] for j in NB[i]]) for i in range(N * N)]
def info(n, rec, msg):  # the 4 rows under the stats during a game
    nm, s, m = LV[n][:3]
    status("%s  %dx%d  %d mines" % (nm, s, s, m), DIM, 0)
    status("Wins: %d of %d" % tuple(rec[n][:2]), DIM, 1)
    status("Win streak: %d   Best: %d" % tuple(rec[n][2:]), DIM, 2); status(msg, ACCENT, 3)
def pause(v, a, b):
    clear_panel(ROW, ROWS)
    status("PAUSED", ACCENT, 0); sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); scene()
        hud(a, b); status("PAUSED", ACCENT, 0); show_board(v)
def play(n, rec):  # one game of level n; True to play again
    global ST, MN, CNT
    geo(n); T, M = N * N, LV[n][2]
    ST, MN, CNT, cur, first = [0] * T, [0] * T, [0] * T, N // 2 * N + N // 2, True
    hud(M, T - M); msg = "Open any cell to start"
    while True:
        flags, opened = ST.count(2), ST.count(1)
        stat(0, "MINES", M - flags); stat(1, "SAFE LEFT", T - M - opened); info(n, rec, msg)
        show_board(view(cur, 0)); show_screen()
        k, boom = press(tuple(MOVES) + FLAG + OK + BACK, MOVES), False
        if k in BACK:
            if pause(view(cur, 0), M - flags, T - M - opened): return False
            clear_panel(ROW, ROWS)
        elif k in MOVES:
            r, c = divmod(cur, N); cur = (r + MOVES[k][0]) % N * N + (c + MOVES[k][1]) % N  # off one edge: on at the other
        elif k in FLAG:
            if ST[cur] != 1: ST[cur] = 2 - ST[cur]
        elif ST[cur] == 0:
            if first: lay(M, cur); first = False
            boom = reveal(cur)
        elif ST[cur] == 1 and CNT[cur] and len([j for j in NB[cur] if ST[j] == 2]) == CNT[cur]:
            for j in NB[cur]:  # a number with all its mines flagged: open the rest around it
                if ST[j] == 0: boom = reveal(j) or boom
        opened = ST.count(1)
        if not first: msg = "Cleared: %d%%" % (100 * opened // (T - M))
        if boom or opened == T - M:
            rec[n][1] += 1; rec[n][2] = 0 if boom else rec[n][2] + 1; rec[n][3] = max(rec[n][2:])
            if not boom:
                rec[n][0] += 1
                for i in range(T): ST[i] = 2 if MN[i] else 1  # flag every mine
            stat(0, "MINES", 0 if not boom else M - ST.count(2)); stat(1, "SAFE LEFT", T - M - opened)
            show_board(view(-1, 1)); clear_panel(ROW, ROWS)
            status("BOOM! You hit a mine" if boom else "CLEARED! Well done", BAD if boom else ACCENT, 0)
            status("Wins: %d of %d" % tuple(rec[n][:2]), TEXT, 1)
            return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def controls():  # each key as keycaps with what it does beside it, then tips
    clear_panel(34, [(PX, 34, PW, BOT - 34)]); f, z = FM["small"], "small"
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
DM = (3, 11, 13, 30, 31, 42, 56, 61, 66, 79)  # the main menu's board: mines, flagged; bottom right still covered
DEMO = [(9 if i // 9 > 5 and i % 9 > 4 else (10 if i in DM else sum([1 for j in nbrs(i, 9) if j in DM]))) for i in range(81)]
DEMO[40] += 20
def main():
    rec, lv, sel = [[0, 0, 0, 0] for i in range(3)], 0, 0  # each level: wins, games played, win streak, best streak
    geo(0)
    while True:
        show_board(DEMO)
        hud(sum([r[0] for r in rec]), sum([r[1] for r in rec]), "WINS", "PLAYED")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            clear_panel(ROW, ROWS); status("PICK A LEVEL", ACCENT, 0)
            k = menu([LV[i][0] for i in range(3)], lv)
            if k < 0: continue
            lv = k
            while play(lv, rec): pass
            geo(0)
    rect(0, 0, W, H, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen(); sleep(1.5)
main()
