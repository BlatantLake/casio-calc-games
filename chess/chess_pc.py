# CHESS - chess against the CPU or a friend (PC version, needs only Python + tkinter)
# Run:  python3 chess_pc.py
# ARROWS or WASD: move the cursor
# Q / E or TAB: jump to the previous / next piece that can move
# SPACE or ENTER: pick a piece, then move it there; choose in menus
# ESC or BACKSPACE: drop the picked piece, pause menu (undo, themes, quit game), in the main menu: quit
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
_root.title("Chess")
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


KEYS = (("ARROWS", "move cursor"), ("W A S D", "move cursor"), ("Q E TAB", "next piece"),
        ("SPACE", "pick / move"), ("ESC", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Pause menu: undo a move",)
# ===================== game (same as calculator) =====================
W, H, CS, BX, BY = 384, 192, 21, 8, 11  # screen, board cell size and corner
PX, PW, BOT, ROW = 188, 188, BY + 8 * CS + 1, BY + 8 * CS - 99  # panel left, width; board bottom; top of the 4 rows
THEMES = (  # name, BG, FRAME, LIGHT, DARK, PANEL, TEXT, DIM, ACCENT, BAD
    "WOOD 281e18 5a402c eed8b2 b58863 403026 f5ecdc bea58c ffbe46 eb3c3c", "NIGHT 161a2c 2e365a a0aed6 58689e 262c4a ecf0fc 8c96c3 ffaa3c eb3c46",
    "PAPER f0eade c8bcac faf6ee c4b6a0 ded4c6 463a30 78695a c85a1e c82828", "GREEN 1e2822 3c5042 ebecd0 779556 2c3a30 ecf4ec 96af9b fac850 eb4646")
INK = (((248, 244, 234), (30, 30, 30)), ((60, 60, 66), (0, 0, 0)))  # white, black pieces: fill, edge
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def set_theme(n):
    global th, TN, BG, FRAME, LIGHT, DARK, PANEL, TEXT, DIM, ACCENT, BAD, SEL
    th, t = n, THEMES[n].split()
    TN, (BG, FRAME, LIGHT, DARK, PANEL, TEXT, DIM, ACCENT, BAD) = t[0], [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255); scene()  # SEL: text on a picked item
ART = (  # 16x16 pictures of the pieces (pawn, knight, bishop, rook, queen, king), 15 rows of 4 hex digits
"00000000000003c007e007e003c007e003c003c007e00ff00ff01ff81ff80000014003f007f80ffc1dfc3ffc3efc1cfc01f803f007f00ff81ffc1ffc"
"0000018003c007600ef00df00ff007e003c007e007e00ff01ff83ffc3ffc000000001bd81bd81ff80ff007e007e007e007e007e00ff01ff83ffc3ffc"
"00002184318c33cc3bdc3ffc1ff81ff80ff007e00ff00ff01ff83ffc3ffc018003c001803dbc7ffe7ffe7ffe3ffc1ff80ff007e00ff01ff83ffc3ffc")
ST, DG, KN = ((1, 0), (-1, 0), (0, 1), (0, -1)), ((1, 1), (1, -1), (-1, 1), (-1, -1)), ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
def pic(on, n): return [(x, y, any(not (0 <= x + a < n and 0 <= y + b < n and on(x + a, y + b)) for a, b in ST))  # n x n picture's
                         for y in range(n) for x in range(n) if on(x, y)]  # pixels: (x, y, on the edge)
SPR, MINI = [0], [0]  # each piece's picture and a half size one for the pieces taken
for a in range(0, 360, 60):
    g = [int(ART[a + i * 4:a + i * 4 + 4], 16) for i in range(15)] + [0]
    SPR.append(pic(lambda x, y: g[y] >> (15 - x) & 1, 16))
    MINI.append(pic(lambda x, y: g[2 * y] >> (15 - 2 * x) & 3 or g[2 * y + 1] >> (14 - 2 * x) & 1, 8))
CELL = []  # each look of a square as runs (x from, x to, colour) on its 20 rows; colours: 0 1 piece fill and
for v in range(8):  # edge, 2 square, 3 dot, 4 outline. v: piece 0-6, 7 an empty square with a dot
    g = [[4 if min(x, y, 19 - x, 19 - y) < 2 else 3 if v > 6 and 7 < x < 12 and 7 < y < 12 else 2 for x in range(20)] for y in range(20)]
    for x, y, e in SPR[v] if 0 < v < 7 else (): g[y + 2][x + 2] = int(e)
    CELL.append([[(a, e, r[a]) for a, e in zip(c, c[1:] + [20])] for r, c in [(r, [0] + [a for a in range(1, 20) if r[a] != r[a - 1]]) for r in g]])
VAL, NAME, BACKROW = (0, 100, 320, 330, 500, 900, 0), "  NBRQK", (4, 2, 3, 5, 6, 3, 2, 4)
CEN = [int((3.5 - max(abs(i // 8 - 3.5), abs(i % 8 - 3.5))) * 8) for i in range(64)]  # centre bonus
PS = [[(VAL[abs(p)] + CEN[i] * (abs(p) < 4) + (6 - i // 8 if p > 0 else i // 8 - 1) * 6 * (abs(p) == 1))
       * (1 if p > 0 else -1) for i in range(64)] for p in list(range(7)) + list(range(-6, 0))]  # worth where; PS[-1]: black pawn
drawn, pan, KIL, LK = [None] * 64, [None] * 8, [None] * 9, {1: (0, 0), -1: (0, 0)}  # what each cell and the panel (theme, title, 2 stats,
# 4 rows) show; KIL, LK: moves that cut the search off last time, by depth and at depth 1 by side
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
SWAP, BACK, OK = {13: -1, 15: 1}, (64, 22), (95, 24)  # |< and >|, DEL and back keys, EXE and OK
# position: (board: 64 squares from top left, white 1-6 (pawn..king), black -1..-6; side 1/-1; en passant; castling bits)
def start(): return [-p for p in BACKROW] + [-1] * 8 + [0] * 32 + [1] * 8 + list(BACKROW), 1, -1, 15
RAY = [[[tuple(q + (i * 8 + j) * n for n in range(1, 8 if 2 < p < 6 else 2) if 0 <= q // 8 + i * n < 8 and 0 <= q % 8 + j * n < 8)
         for i, j in ((), (), KN, DG, ST, DG + ST, DG + ST)[p]] for q in range(64)] for p in range(7)]  # squares p on q reaches, by ray
CRM = [{60: 3, 56: 2, 63: 1, 4: 12, 0: 8, 7: 4}.get(q, 0) for q in range(64)]  # castling lost if q moves
def att(b, q, s):  # is square q attacked by side s?
    for p in (2, 3, 4):
        for r in RAY[p][q]:
            for t in r:
                x = b[t] * s
                if x:
                    if x == p or p > 2 and (x == 5 or x == 6 and t == r[0]): return True
                    break
    return 0 <= q + 8 * s < 64 and (q % 8 > 0 and b[q + 8 * s - 1] == s or q % 8 < 7 and b[q + 8 * s + 1] == s)
def gen(b, s, ep, cr, o=0):  # moves, some may leave the king in check; o: lists by the piece taken
    out = []; o = o or [out] * 7
    for f in range(64):
        p = b[f] * s
        if p == 1:
            t = f - 8 * s
            for u in [t] * (not b[t]) + [t + j for j in (-1, 1) if 0 <= f % 8 + j < 8 and (b[t + j] * s < 0 or t + j == ep)]:
                o[-b[u] * s] += [(f, u, 5), (f, u, 4), (f, u, 3), (f, u, 2)] if u < 8 or u > 55 else [(f, u, 7 * (u == ep))]
            if f // 8 == (6 if s > 0 else 1) and not b[t] and not b[t - 8 * s]: o[0].append((f, t - 8 * s, 0))
        elif p > 1:
            for r in RAY[p][f]:
                for t in r:
                    q = b[t] * s
                    if q <= 0: o[-q].append((f, t, 0))
                    if q: break
    o[0] += castles(b, s, cr); return out
def castles(b, s, cr):  # castling moves
    k, cr = 60 if s > 0 else 4, cr >> (0 if s > 0 else 2)
    return [(k, k + 2 * d, 8) for bit, d, n in ((1, 1, 3), (2, -1, 4)) if cr & bit and b[k] == 6 * s and b[k + n * d] == 4 * s
            and not any(b[k + i * d] for i in range(1, n)) and not any(att(b, k + i * d, -s) for i in range(3))]
def make(st, m):  # move: (from, to, flag 2-5: promote, 7: en passant, 8: castle)
    (b, s, ep, cr), (f, t, k) = st, m; b, p = b[:], b[f]; b[t], b[f] = k * s if 1 < k < 6 else p, 0
    if k == 7: b[t + 8 * s] = 0
    if k == 8: b[(f + t) // 2], b[t + 1 if t > f else t - 2] = b[t + 1 if t > f else t - 2], 0
    return b, -s, (f + t) // 2 if abs(p) == 1 and abs(t - f) == 16 else -1, cr & ~(CRM[f] + CRM[t])
def check(b, s): return att(b, b.index(6 * s), -s)
def legal(st): return [m for m in gen(*st) if not check(make(st, m)[0], st[1])]
def score(b): return sum(PS[b[i]][i] for i in range(64))  # for white
QM = max(max(D) - min(D) for D in [[s * (PS[s * p][i] - PS[0][i]) for i in range(64)] for p in range(1, 7) for s in (1, -1)])
def leaf(b, s, ep, cr, sc, al, be):  # depth 1: the best score one move reaches, found without move lists
    k = b.index(-6 * s) + 8 * s  # taking the king ends it: by a pawn here, by the others while looking at their moves
    if 0 <= k < 64 and (k % 8 > 0 and b[k - 1] == s or k % 8 < 7 and b[k + 1] == s): return 99999
    v0, Z = sc * s, PS[0]; q = v0 + QM > al  # q: can a move that takes nothing beat al? if not, look at captures only
    f, t = LK[s]; c = b[f]; r = [r for r in RAY[c * s][f] if t in r] if c * s > 1 and b[t] * s <= 0 else 0  # first try the
    if r and not [1 for x in r[0][:r[0].index(t)] if b[x]] and v0 + s * (Z[f] - PS[c][f] + PS[c][t] - PS[b[t]][t]) >= be: return be  # last cut
    for f in range(64):
        c = b[f]; p = c * s
        if p < 1: continue
        if p == 1:  # a pawn reaching the end does best as a queen
            t = f - 8 * s; e = t < 8 or t > 55; u = [t + j for j in (-1, 1) if 0 <= f % 8 + j < 8 and (b[t + j] * s < 0 or t + j == ep)]
            if (q or e) and not b[t]: u += [t] + [t - 8 * s] * (q and f // 8 == (6 if s > 0 else 1) and not b[t - 8 * s])
        else:
            u = []
            for r in RAY[p][f]:
                for t in r:
                    x = b[t] * s
                    if x > 0: break
                    if x == -6: return 99999
                    if x or q: u.append(t)
                    if x: break
        P, g = PS[5 * s] if p == 1 and e else PS[c], v0 + s * (Z[f] - PS[c][f])  # (empty squares have a value too)
        for t in u:
            v = g + s * (P[t] - PS[b[t]][t] + (Z[t + 8 * s] - PS[-s][t + 8 * s] if p == 1 and t == ep else 0))
            if v >= be: LK[s] = (f, t); return v  # (al < be always holds)
            if v > al: al = v
    return max([al] + [s * score(make((b, s, ep, cr), m)[0]) for m in castles(b, s, cr)])
def search(b, s, ep, cr, sc, d, al, be):  # negamax with alpha-beta; sc: score(b), kept up to date move by move
    if d < 2: return leaf(b, s, ep, cr, sc, al, be)
    o, z = [[], [], [], [], [], [], []], PS[0]; gen(b, s, ep, cr, o)
    if o[6]: return 99999  # taking the king ends it
    if KIL[d] in o[0]: o[0].remove(KIL[d]); o[0].insert(0, KIL[d])  # killer: the quiet move that last cut off at this depth
    for i in (5, 4, 3, 2, 1, 0):  # take big pieces first
        for f, t, k in o[i]:
            if k > 6: n = make((b, s, ep, cr), (f, t, k)); v = -search(*n + (score(n[0]), d - 1, -be, -al))  # en passant, castling: rare, on a copy
            else:  # make the move on b, look further, take it back
                p, x = b[f], b[t]; n = k * s if 1 < k < 6 else p; v = sc + z[f] - PS[p][f] + PS[n][t] - PS[x][t]; b[f], b[t] = 0, n
                v = -search(b, -s, (f + t) // 2 if p == s and (t - f) * s == -16 else -1, cr & ~(CRM[f] + CRM[t]), v, d - 1, -be, -al); b[f], b[t] = p, x
            if v > al: al = v
            if al >= be: KIL[d] = (f, t, k) if i == 0 else KIL[d]; return al
    return al
def cpu(st, lvl):  # level 0-2: how far it looks ahead and how random it is
    best, bm, noise = -10 ** 6, None, (60, 15, 0)[lvl]
    for m in legal(st):
        n = make(st, m); v = -search(*n + (score(n[0]), lvl + 1, -10 ** 6, 10 ** 6 if noise else -best)) + randint(0, noise)
        if v > best: best, bm = v, m
    return bm
def sq(i): return "abcdefgh"[i % 8] + str(8 - i // 8)
def note(b, m):  # move text, like Ng1-f3 or e7xd8=Q
    f, t, k = m; return ("O-O" if t > f else "O-O-O") if k == 8 else NAME[abs(b[f])].strip() + sq(f) + "-x"[int(b[t] != 0 or k == 7)] + sq(t) + ("=" + NAME[k]) * (1 < k < 6)
def rect(x, y, w, h, c):
    sp, r = set_pixel, range(max(0, x), min(W, x + w))  # a local name is faster to call
    for j in range(max(0, y), min(H, y + h)):
        for i in r: sp(i, j, c)
def rbox(x, y, w, h, c, f=None):  # box with rounded corners; f: fill colour inside a 1 pixel outline
    sp = set_pixel
    for j in range(h):
        k = 2 if j in (0, h - 1) else 1 if j in (1, h - 2) else 0
        a = x + w - k if f is None or k > 1 else x + 1 + (2 if k else 1 if j in (2, h - 3) else 0)  # the inside's left
        for i in range(x + k, a): sp(i, y + j, c)
        for i in range(a, 2 * x + w - a): sp(i, y + j, f)
        for i in range(max(a, 2 * x + w - a), x + w - k): sp(i, y + j, c)
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def cell(i, v):  # v: piece, look (1 last move, 2 picked, 3 king in check), cursor, can move here
    (p, look, cur, dot), x, y = v, BX + 1 + i % 8 * CS, BY + 1 + i // 8 * CS
    c = LIGHT if (i // 8 + i % 8) % 2 == 0 else DARK; c = mix(c, BAD if look == 3 else ACCENT, (0.35, 0.6, 0.6)[look - 1]) if look else c
    d, sp, g = mix(c, (0, 0, 0), 0.35), set_pixel, CELL[7 if dot and not p else abs(p)]
    k = INK[p < 0] + (c, d, ACCENT if cur else d if dot and p else c)  # an outline for the cursor or a piece to take
    for j in range(20):
        for a, e, n in g[j]:
            n = k[n]
            for i in range(x + a, x + e): sp(i, y + j, n)
def show_board(b, last=None, pick=-1, chk=-1, cur=-1, dots=()):
    for i in range(64):
        v = (b[i], 3 if i == chk else 2 if i == pick else 1 if last and i in last[:2] else 0, i == cur, i in dots)
        if drawn[i] != v: cell(i, v); drawn[i] = v
def scene():  # background and board lines; the cells and panel go on top
    for x, y, w, h in ((0, 0, PX - 4, BY), (0, BY, BX, BOT - BY), (BX + 8 * CS + 1, BY, PX - 5 - BX - 8 * CS, BOT - BY),
                       (0, BOT, PX - 4, H - BOT)): rect(x, y, w, h, BG)  # around the board: the cells cover it
    for j in range(8 * CS + 1):
        for i in range(0, 8 * CS + 1, 1 if j % CS == 0 else CS): set_pixel(BX + i, BY + j, FRAME)
    for i in range(64): drawn[i] = None
def clear_panel(y): rect(PX - 4, y, W - PX + 4, H - y, BG)
def fresh(i, key): f = pan[i] != key; pan[i] = key; return f  # does panel part i need drawing to show key?
def stat(k, label, val):
    w, s, x = (PW - 6) // 2, str(val), PX + k * (PW // 2 + 3); rbox(x, 34, w, ROW - 38, PANEL); ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
def status(s, c, r=3):  # one line of info on row r, in a hollow box the shape of a button
    if not fresh(4 + r, (s, c)): return
    y = ROW + r * 26; rbox(PX, y, PW, 22, mix(DIM, BG, 0.5), BG); ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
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
    if not fresh(4 + (y - ROW) // 26, (s, on)): return
    rbox(PX, y, PW, 22, ACCENT if on else PANEL); ctext(PX + PW // 2, y + 4, s, SEL if on else TEXT, "medium")
def menu(items, sel):
    y0 = ROW + (4 - len(items)) * 26  # last item ends level with the board
    for i in range(len(items)): item(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = press((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        item(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items); item(y0 + sel * 26, items[sel], 1)
def hud(a, b, la, lb, title="CHESS"):
    if fresh(0, th): clear_panel(0); pan[1:] = [None] * 7  # first time or a new theme
    elif pan[1] != title: rect(PX - 4, 0, W - PX + 4, 34, BG)
    if fresh(1, title): ctext(PX + PW // 2, 6, title, TEXT, "large")
    for k in (0, 1): fresh(2 + k, ((la, lb)[k], (a, b)[k])) and stat(k, *pan[2 + k])
def taken(b, s, y):  # small pictures of the pieces side s has lost
    if not fresh(4 + (y - ROW) // 26, (tuple(b.count(p * s) for p in (5, 4, 3, 2, 1)), s)): return
    rbox(PX, y, PW, 22, mix(DARK, PANEL, 0.4)); x = PX + 6
    for p in (5, 4, 3, 2, 1):
        for n in range(BACKROW.count(p) + 8 * (p == 1) - b.count(p * s)):
            for xx, yy, e in MINI[p]: set_pixel(x + xx, y + 7 + yy, INK[s < 0][e])
            x += 10 if x < PX + PW - 22 else 0
def play(two, lvl):  # returns (result for white: 1 won, 0 draw, -1 lost, None: left), play again?
    st, last, cur, quiet, hist = start(), None, 52, 0, []  # hist: positions before each move, for undo
    def info(t="CHESS"): hud(len(hist) // 2 + 1, ("WHITE", "BLACK")[st[1] < 0], "MOVE", "TURN", t)
    while True:
        b, s, pick, new = st[0], st[1], -1, True
        ms, chk = legal(st), b.index(6 * s) if check(b, s) else -1
        end = ("White", "Black")[s > 0] + " wins!" if not ms and chk >= 0 else "Stalemate: draw" if not ms else \
            "Draw: no mate left" if sorted(abs(p) for p in b if abs(p) % 6) in ([], [2], [3]) else \
            "Draw: 50 moves" if quiet >= 100 else ""
        msg = end or ("CPU is thinking..." if not two and s < 0 else "Check!" if chk >= 0 else "Your move" if not two else ("White", "Black")[s < 0] + " to move")
        while True:
            if new:  # info panel: stats, pieces taken, a message and the last move
                info(); taken(b, -1, ROW); taken(b, 1, ROW + 26)
                status(msg, BAD if chk >= 0 and not end else ACCENT, 2); status("Last: " + last[2] if last else "White moves first", DIM)
            new = False; show_board(b, last, pick, chk, cur if two or s > 0 else -1, [x[1] for x in ms if x[0] == pick]); show_screen()
            if end:
                status(end, ACCENT, 0); k = menu(("PLAY AGAIN", "UNDO MOVE", "MAIN MENU"), 0)
                if k != 1: return (-s if "wins" in end else 0), k == 0
                m = "undo"
            elif not two and s < 0: m = cpu(st, lvl)
            else:  # the player picks a piece, then where it goes
                m, k = None, press(tuple(MOVES) + tuple(SWAP) + OK + BACK, MOVES); to = [x for x in ms if x[:2] == (pick, cur)]
                if k in BACK and pick >= 0: pick = -1
                elif k in BACK:  # pause menu, it stays open after a theme change
                    while k in BACK or k == 2:
                        if k == 2: set_theme((th + 1) % len(THEMES))
                        show_board(b, last, -1, chk, cur); info("PAUSED"); k = menu(("RESUME", "UNDO MOVE", "THEME: " + TN, "MAIN MENU"), 2 * (k == 2))
                    if k == 3: return None, False
                    m, new = "undo" if k == 1 else None, True
                elif k in SWAP:  # jump to the next piece that can move
                    fr = sorted({x[0]: 0 for x in ms})
                    cur = fr[(fr.index(cur) + SWAP[k]) % len(fr)] if cur in fr else fr[0 if SWAP[k] > 0 else -1]
                elif k in MOVES: cur = max(0, min(7, cur // 8 + MOVES[k][0])) * 8 + max(0, min(7, cur % 8 + MOVES[k][1]))
                elif to:  # a pawn that reaches the end picks what it becomes
                    k = menu(("QUEEN", "ROOK", "BISHOP", "KNIGHT"), 0) if len(to) > 1 else 0
                    m, new = to[k] if k >= 0 else None, len(to) > 1
                else: pick = cur if any(x[0] == cur for x in ms) and pick != cur else -1
            if m: break
        while m == "undo" and hist: st, last, quiet = hist.pop(); m = 1 if two or st[1] > 0 else m
        if m in ("undo", 1): continue
        hist.append((st, last, quiet)); quiet = 0 if b[m[1]] or abs(b[m[0]]) == 1 else quiet + 1; last, st = (m[0], m[1], note(b, m)), make(st, m)
def controls():  # each key as keycaps with what it does beside it, then tips
    pan[0] = None; clear_panel(34)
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
    set_theme(0); score, sel, two, lvl = [0, 0, 0], 0, 0, 1  # against the CPU: won, lost, drawn
    while True:
        show_board(start()[0]); hud(score[0], score[1], "WON", "LOST")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            k = menu(("CPU: EASY", "CPU: NORMAL", "CPU: HARD", "2 PLAYERS"), 3 if two else lvl)
            two, lvl, again = k == 3 or two and k < 0, k if 0 <= k < 3 else lvl, k >= 0
            while again:
                r, again = play(two, lvl)
                if r is not None and not two: score[(1, 2, 0)[r + 1]] += 1
    rect(0, 0, W, H, BG); ctext(W // 2, (H - FM["medium"][2]) // 2 - FM["medium"][1], "Thanks for playing!", TEXT, "medium"); show_screen(); sleep(1.5)
main()
