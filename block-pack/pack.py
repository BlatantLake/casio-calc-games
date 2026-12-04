# BLOCK PACK (fx-CG100) arrows: move  |< >|: other piece  OK/EXE: place  DEL: pause (in menu: quit)
from casioplot import *
from random import randint
try: all  # the calculator's Python leaves out some builtins; fill them in if missing
except NameError: all = lambda it: not [x for x in it if not x]
try: sorted
except NameError:
    def sorted(it, key=None): l = list(it); l.sort(key=key); return l
try: set
except NameError: set = lambda it: {x: 1 for x in it}  # a dict works for the in, len and loop uses here
def sleep(s):  # the calculator has no time module, so count instead
    for i in range(int(s * 15000)): pass
def _ink(x, y): return sum(get_pixel(x, y)) < 600
FM = {}  # font -> (digit width, ink top, ink height, letter width), measured once
for z in ("small", "medium", "large"):
    m, top, bot = [], 0, 31
    for s in ("8888888888", "Block PACK 24"):
        clear_screen()
        draw_string(0, 0, s, (0, 0, 0), z)
        x = 260
        while x and not any(_ink(x, y) for y in range(32)): x -= 1
        m.append((x + 1) / len(s))
        if len(m) == 1:
            while top < 31 and not any(_ink(i, top) for i in range(x + 1)): top += 1
            while bot > top and not any(_ink(i, bot) for i in range(x + 1)): bot -= 1
    FM[z] = (m[0], top, bot - top + 1, m[1])
def tw(s, z): return int(len(s) * FM[z][0 if s.isdigit() else 3])
KEYS = (("< > ^ v", "move piece"), ("4 6 8 2", "move piece"), ("|< >|", "other piece"),
        ("OK EXE", "place it"), ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Fill a row or column", "to clear it for points!")
# ===================== game (same as PC) =====================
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
BACK, OK = (64, 22), (95, 24)  # DEL and back keys, EXE and OK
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
    t = (10 if held[1] == 0 else 2) if held[0] in rep else 0  # first repeat waits longer
    while t and getkey() == held[0]:
        t -= 1
        sleep(0.05)
    if held[0] in rep and not t:
        held[1] += 1
        return held[0]
    held[0], held[1], n = 0, 0, 0
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02)  # up 4 reads in a row: keys bounce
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
    stat(0, la, a); stat(1, lb, b)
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
                show_screen(); sleep(0.15)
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
    clear_panel(34); f, z = FM["small"], "small"
    def sw(s):  # ink (left, width) of s: drawn where the panel will cover it, then measured
        rect(PX, 34, PW, 20, (255, 255, 255)); draw_string(PX + 2, 34, s, (0, 0, 0), z)
        c = [x for x in range(PX, min(W, PX + tw(s, z) + 30)) if any(_ink(x, 34 + y) for y in range(f[1], f[1] + f[2]))]
        return (c[0] - PX - 2, c[-1] - c[0] + 1) if c else (0, 0)
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]; clear_panel(34)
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
    show_screen(); sleep(1.5)
main()
