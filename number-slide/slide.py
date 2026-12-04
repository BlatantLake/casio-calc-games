# NUMBER SLIDE (fx-CG100) arrows or 4/6/8/2: slide  OK/EXE: pick  DEL: pause (in menu: quit)
from casioplot import *
from random import randint, random
def sleep(s):  # the calculator has no time module, so count instead
    for i in range(int(s * 15000)): pass
def _ink(x, y): return sum(get_pixel(x, y)) < 600
FM, AW = {}, {}  # font -> (digit width, ink top, ink height, 0) and each character's width, measured once
for z in ("small", "medium", "large"):
    clear_screen(); draw_string(0, 0, "8", (0, 0, 0), z); x = 40
    while x and not [y for y in range(32) if _ink(x, y)]: x -= 1  # the 8's last inked column
    t = [y for y in range(32) if [i for i in range(x + 1) if _ink(i, y)]]; r, A = [y for y in t if _ink(x, y)][0], {}
    for c in [chr(i) for i in range(32, 127)]:  # c's width: how far it pushes an 8 drawn after it (row r has ink at its end)
        draw_string(0, 0, c + "8", (0, 0, 0), z); i = 3 * x + 6
        while i > x and not _ink(i, r): i -= 1
        A[c] = i - x; draw_string(0, 0, c + "8", (255, 255, 255), z)  # (drawn again in white to wipe it)
    AW[z], FM[z] = A, (A["8"], t[0], t[-1] - t[0] + 1, 0)
def tw(s, z): A = AW[z]; return sum([A.get(c, A["M"]) for c in s])
KEYS = (("< > ^ v", "slide tiles"), ("4 6 8 2", "slide tiles"), ("OK EXE", "choose"),
        ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Equal tiles join: 2+2 is 4", "Each join adds its value", "to your score. Make 2048!")
# ===================== game (same as PC) =====================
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
drawn = [-1] * 20  # value on each tile shown, then the labels and numbers in the 2 stat boxes
rows = [[r * 4 + c for c in range(4)] for r in range(4)]
cols = [[r * 4 + c for r in range(4)] for c in range(4)]
LINES = (rows, [[x[3 - i] for i in range(4)] for x in rows], cols, [[x[3 - i] for i in range(4)] for x in cols])
DIRS = {23: 0, 71: 0, 25: 1, 73: 1, 14: 2, 62: 2, 34: 3, 82: 3}
BACK = (64, 22)  # DEL and back keys
OK = (95, 24)    # EXE and OK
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
def ctext(cx, y, s, c, z):
    draw_string(cx - tw(s, z) // 2, y, s, c, z)
def tile(i, v):
    x, y, n, t = BX + GAP + (i % 4) * (TS + GAP), BY + GAP + (i // 4) * (TS + GAP), 0, v
    while t > 2: t >>= 1; n += 1
    n = min(n, len(PAL) - 1)
    c, hi, lo = PAL[n] if v else EPAL
    sp, r = set_pixel, range(x, x + TS)  # the frame-coloured round corners are drawn by scene()
    for j in range(y + 2, y + TS - 3):
        for i in r: sp(i, j, c)
    for j, k, e in ((0, 2, hi), (1, 1, hi), (TS - 3, 0, lo), (TS - 2, 1, lo), (TS - 1, 2, lo)):
        for i in range(x + k, x + TS - k): sp(i, y + j, e)  # light top, dark bottom
    if v:
        s = str(v); z = fit(s, TS - 5)
        tx, ty = x + (TS - tw(s, z)) // 2, y + (TS - FM[z][2]) // 2 - FM[z][1] - 1
        draw_string(tx + 1, ty + 1, s, lo, z)
        draw_string(tx, ty, s, INK if n in DARKTXT else LITE, z)
def show_grid(g):
    for i in range(16):
        if drawn[i] != g[i]:
            tile(i, g[i])
            drawn[i] = g[i]
def scene():  # background, board frame and tile corners; each pixel drawn once, tiles and boxes go on top
    s, q, sp = 4 * TS + 5 * GAP, TS + GAP, set_pixel
    rect(0, 0, PX - 4, BY + 2, BG); rect(0, BY + s - 2, PX - 4, H - BY - s + 2, BG)
    rect(0, BY, BX, s, BG); rect(BX + s, BY, PX - 4 - BX - s, s, BG)
    for j in range(s):
        y = BY + j
        if j % q < GAP:  # a gap between rows of tiles: frame all the way across
            k = corner(j, s)
            for i in range(BX + k, BX + s - k): sp(i, y, FRAME)
        else:  # gaps between tiles, widened by the tiles' round corners
            k = corner(j % q - GAP, TS)
            for c in range(5):
                for i in range(max(BX, BX + c * q - k), min(BX + s, BX + c * q + GAP + k)): sp(i, y, FRAME)
    back(0, H)
    for i in range(20): drawn[i] = -1
def back(y0, y1):  # panel background, except inside the stat boxes and the 4 rows of boxes
    sp, w = set_pixel, (PW - 6) // 2
    for y in range(y0, y1):
        e = (PX - 4, W)
        if 34 <= y < ROW - 4:
            k = corner(y - 34, ROW - 38)
            e = (PX - 4, PX + k, PX + w - k, PX + w + 6 + k, PX + PW - k, W)
        elif ROW <= y < BOT and (y - ROW) % 26 < 22:
            k = corner((y - ROW) % 26, 22)
            e = (PX - 4, PX + k, PX + PW - k, W)
        for a in range(0, len(e), 2):
            for i in range(e[a], e[a + 1]): sp(i, y, BG)
def clear_panel(y): rect(PX, y, PW, BOT - y, BG)  # boxes from y down; around them is background already
def stat(k, label, val):  # box with a label and a number; only what changed is redrawn
    w, s, o = (PW - 6) // 2, str(val), drawn[18 + k]
    x = PX + k * (w + 6)
    if drawn[16 + k] != label:
        rbox(x, 34, w, ROW - 38, PANEL)  # ends 4 pixels above row 0, like the gaps between rows
        ctext(x + w // 2, 37, label, DIM, "small")
        drawn[16 + k] = label
    elif o == s: return
    else:  # paint out the old number only: its ink is inside its width and the font's ink rows
        z = "medium" if tw(o, "medium") < w - 6 else "small"
        a = x + w // 2 - tw(o, z) // 2
        rect(max(x, a - 3), 53, min(x + w, a + tw(o, z) + 3) - max(x, a - 3), min(ROW - 6, 55 + FM[z][1] + FM[z][2]) - 53, PANEL)
    ctext(x + w // 2, 53, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
    drawn[18 + k] = s
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
def label(y, h):  # hollow box the shape of a button: shows info, can't be picked
    sp, c = set_pixel, mix(DIM, BG, 0.5)
    for j in range(h):
        k = corner(j, h)
        if j in (0, h - 1):
            for i in range(PX + k, PX + PW - k): sp(i, y + j, c)
        else:  # outline pixel each side, background between
            sp(PX + k, y + j, c); sp(PX + PW - k - 1, y + j, c)
            for i in range(PX + k + 1, PX + PW - k - 1): sp(i, y + j, BG)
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
def press(ok, k=0, n=0):
    while n < 4: n = 0 if getkey() else n + 1; sleep(0.02)  # up 4 reads in a row: keys bounce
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
        v, out, j = [g[i] for i in line if g[i]], [], 0
        while j < len(v):
            if j + 1 < len(v) and v[j] == v[j + 1]: out.append(v[j] * 2); gain += v[j] * 2; j += 2
            else: out.append(v[j]); j += 1
        out += [0] * (4 - len(out))
        for k in range(4):
            if g[line[k]] != out[k]: g[line[k]] = out[k]; moved = True
    return gain if moved else -1
def spawn(g, fours):
    e = [i for i in range(16) if not g[i]]
    g[e[randint(0, len(e) - 1)]] = 4 if fours and random() < 0.1 else 2
def stuck(g):
    for i in range(16):
        if not g[i] or i % 4 < 3 and g[i] == g[i + 1] or i < 12 and g[i] == g[i + 4]: return False
    return True
WIN = ("You made 2048!", "Keep going for more")
def hud(a, b, la="SCORE", lb="BEST"):
    ctext(PX + PW // 2, 6, "NUMBER SLIDE", TEXT, fit("NUMBER SLIDE", PW))
    stat(0, la, a); stat(1, lb, b)
def pause(g, score, best):
    status("PAUSED", ACCENT)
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
    spawn(g, fours); spawn(g, fours)
    info = "New tiles: " + ("2 and 4" if fours else "2 only")
    hud(0, best)
    status(info, DIM); clear_panel(ROW + 26)  # rows 1 to 3 empty
    show_grid(g)
    show_screen()
    while True:
        k = press(tuple(DIRS) + BACK)
        if k in BACK:
            if won: clear_panel(ROW + 26)  # the pause menu goes over the win message
            if pause(g, score, best): return score, None
            status(info, DIM)
            if won: msg(WIN[0], WIN[1], ACCENT)
            else: clear_panel(ROW + 26)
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
            if won: clear_panel(ROW + 26)
            status("No moves left!", ACCENT, 1)
            return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
        show_screen()
DEMO = [2, 4, 8, 16, 256, 128, 64, 32, 512, 1024, 2048, 4096, 0, 0, 2, 0]
def controls():  # each key as keycaps with what it does beside it, then tips
    f, z = FM["small"], "small"  # the panel box's round corners are background already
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
    show_screen(); press(OK + BACK); back(34, BOT); drawn[16] = drawn[17] = -1  # text may reach the margins
def main():
    scene()
    best, last, sel, fours = 0, 0, 0, 0
    while True:
        show_grid(DEMO)
        hud(best, last, "BEST", "LAST")
        sel = menu(("PLAY", "THEME: " + THEMES[th][0], "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            status("New tiles to use?", ACCENT)
            f = menu(("2 ONLY", "2 AND 4", "BACK"), fours)
            again = 0 <= f < 2
            if again: fours = f
            while again:
                last, again = play(fours, best)
                best = max(best, last)
    rect(BX, BY, 4 * TS + 5 * GAP, 4 * TS + 5 * GAP, BG)  # the board and the boxes: the rest is background
    rect(PX, 0, PW, BOT, BG)
    ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium")
    show_screen()
    sleep(1.5)
main()
