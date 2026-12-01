# BOOM VALLEY - artillery duel (PC version, needs only Python + tkinter)
# Run:  python3 boom_pc.py
# A/D: aim   W/S: power   (hold SHIFT for steps of 5)
# Q/E: drive left/right (20 fuel per turn)
# 1: heavy shell on/off   SPACE: fire
# ESC or BACKSPACE: back to menu, again in the menu: quit
# Menus: W/S or arrows to move, SPACE or ENTER to pick
#
# The section below imitates the calculator's casioplot module
# (set_pixel, draw_string, getkey, ...) in a tkinter window, so the
# game code underneath is the same as the calculator version.
import os
import time
import tkinter as tk
import tkinter.font as tkfont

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
_FONTS = {n: tkfont.Font(family="Helvetica", size=-px * _S, weight="bold")
          for n, px in (("small", 11), ("medium", 14), ("large", 22))}
_down = {}          # physical keycode -> [game code, release timer]
# PC key -> calculator key code used by the game
_KEYMAP = {"a": 23, "d": 25, "w": 14, "s": 34,          # aim / power
           "A": 71, "D": 73, "W": 62, "S": 82,          # SHIFT: x5
           "q": 13, "e": 15, "Q": 13, "E": 15,          # drive
           "1": 81, "exclam": 81, "KP_1": 81,           # heavy shell
           "space": 95, "Return": 95, "KP_Enter": 95,   # fire / pick
           "Escape": 64, "BackSpace": 64,               # menu / quit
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


def _hex(c):
    return "#%02x%02x%02x" % c


def set_pixel(x, y, c=(0, 0, 0)):
    if 0 <= x < _W and 0 <= y < _H:
        _img.put(_hex(c), to=(x * _S, y * _S, x * _S + _S, y * _S + _S))


def clear_screen():
    _img.put("#ffffff", to=(0, 0, _W * _S, _H * _S))
    _cv.delete("txt")


def draw_string(x, y, s, c=(0, 0, 0), size="medium"):
    f = _FONTS.get(size, _FONTS["medium"])
    x, y = x * _S, y * _S
    # new text replaces old text on the same line that it overlaps
    for i in _cv.find_overlapping(x, y, x + f.measure(s), y + 1):
        if "txt" in _cv.gettags(i) and _cv.coords(i)[1] == y:
            _cv.delete(i)
    _cv.create_text(x, y, text=s, fill=_hex(c), anchor="nw", tags="txt",
                    font=f)


def text_w(s, size="small"):
    """Width of text in calculator pixels."""
    return _FONTS[size].measure(s) // _S


def show_screen():
    _root.update()


def getkey():
    """Code of the key held down right now (0 if none), like the calc."""
    _root.update()
    for d in reversed(list(_down.values())):
        return d[0]
    time.sleep(0.005)
    return 0


def sleep(s):
    end = time.time() + s
    while time.time() < end:
        _root.update()
        time.sleep(0.01)


# ===================== game (same as calculator) =====================
from math import sin, cos, sqrt, pi
from random import randint, random
W, H, TOP = 384, 192, 28
G, K, WK, DT = 0.15, 0.085, 0.003, 0.25
SKY, BLACK = (255, 255, 255), (0, 0, 0)
GRASS, DIRT, DIRT2 = (40, 170, 60), (140, 90, 40), (90, 55, 25)
BLUE, RED = (50, 130, 255), (235, 50, 50)
GREY, TRACK = (120, 120, 120), (75, 75, 82)
ORANGE, YELLOW = (255, 140, 0), (255, 220, 0)
PANEL, LIGHT = (40, 40, 45), (235, 235, 235)
COL = (BLUE, RED)
ground = [0] * W
tx, ty, hp, aim = [0, 0], [0, 0], [100, 100], [45, 135]
pw, heavy, wind = [60, 60], [3, 3], [0]
def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        for i in range(max(0, x), min(W, x + w)): set_pixel(i, j, c)
def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        y = cy + dy
        if TOP <= y < H:
            w = int(sqrt(r * r - dy * dy))
            for x in range(max(0, cx - w), min(W, cx + w + 1)): set_pixel(x, y, c)
def gcol(x, y):
    d = y - ground[x]
    if d < 0 or d >= 9: return DIRT2 if d >= 9 and (x + y) % 3 == 0 else SKY
    return GRASS if d < 3 else DIRT
def make_terrain():
    p1, p2, p3 = random() * 6.28, random() * 6.28, random() * 6.28
    f1, f2 = 0.008 + random() * 0.01, 0.02 + random() * 0.02
    base, hill = 125 + randint(-8, 8), 28 if p3 > 3 else 0
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        y -= hill * max(0, 1 - abs(x - 192) / 70.0)
        ground[x] = int(min(H - 12, max(TOP + 45, y)))
def settle():
    falls = [0, 0]
    for t in range(2):
        top = min(ground[max(0, tx[t] - 5):tx[t] + 6])
        if ty[t] and top > ty[t]: falls[t] = top - ty[t]
        ty[t] = top
    return falls
def draw_ground():
    for r, c in ((9, ORANGE), (7, YELLOW)): disc(352, 46, r, c)
    for x in range(W):
        g = ground[x]
        for y in range(g, min(H, g + 9)): set_pixel(x, y, GRASS if y < g + 3 else DIRT)
        y = g + 9 + (3 - (x + g + 9) % 3) % 3
        while y < H:
            set_pixel(x, y, DIRT2)
            y += 3
def draw_tanks():
    for t in range(2):
        c = COL[t] if hp[t] > 0 else GREY
        x, y = tx[t], ty[t]
        rect(x - 6, y - 2, 13, 2, BLACK)
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        rect(x - 7, y - 5, 15, 3, c)
        rect(x - 3, y - 8, 7, 3, c)
        for p in aim_pts(t, 0, 10, 1): set_pixel(p[0], p[1], BLACK)
def move(t, d):
    nx = tx[t] + d
    top = min(ground[max(0, nx - 5):nx + 6])
    if nx < 8 or nx > W - 9 or abs(nx - tx[1 - t]) < 18 or top < ty[t] - 3: return False
    for x in range(max(0, tx[t] - 10), min(W, tx[t] + 11)):
        for y in range(max(TOP, ty[t] - 17), ty[t] + 1): set_pixel(x, y, gcol(x, y))
    tx[t], ty[t] = nx, top
    return True
def aim_pts(t, i, L, step):
    a, pts = aim[t] * pi / 180, []
    while i < L:
        x, y = int(tx[t] + cos(a) * i), int(ty[t] - 6 - sin(a) * i)
        if 0 <= x < W and TOP <= y < H: pts.append((x, y))
        i += step
    return pts
def show_aim(t, on):
    if on:
        for p in aim_pts(t, 12, 14 + pw[t] * 0.45, 3): set_pixel(p[0], p[1], COL[t])
    else:
        for p in aim_pts(t, 0, 10, 1) + aim_pts(t, 12, 14 + pw[t] * 0.45, 3):
            set_pixel(p[0], p[1], gcol(p[0], p[1]))
def draw_hud():
    rect(0, 0, W, TOP - 2, PANEL)
    rect(0, TOP - 2, W, 2, ORANGE)
    for t in range(2):
        x = 4 if t == 0 else W - 118
        draw_string(x, 0, ("YOU ", "CPU ")[t] + str(max(0, hp[t])), LIGHT, "small")
        rect(x + 62, 4, 50, 6, TRACK)
        rect(x + 62, 4, max(0, hp[t]) // 2, 6, COL[t])
    w = wind[0]
    s = "WIND " + ("<" * ((3 - w) // 4) if w < 0 else ">" * ((w + 3) // 4)) + " " + str(abs(w))
    draw_string((W - text_w(s)) // 2, 0, s, LIGHT, "small")
def status(s, c=LIGHT):
    rect(0, 13, W, TOP - 15, PANEL)
    draw_string((W - text_w(s.strip())) // 2, 13, s.strip(), c, "small")
def draw_all():
    clear_screen()
    draw_ground()
    draw_tanks()
    draw_hud()
def shoot(t, ang, p, draw):
    a = ang * pi / 180
    x, y = tx[t] + cos(a) * 10, ty[t] - 6 - sin(a) * 10
    vx, vy = cos(a) * p * K, -sin(a) * p * K
    acc, n = wind[0] * WK, 0
    while n < 4000:
        n += 1
        vx, vy = vx + acc * DT, vy + G * DT
        x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return (x, y, 'o')
        if n > 12:
            for o in range(2):
                if abs(x - tx[o]) <= 7 and ty[o] - 9 <= y <= ty[o]: return (x, y, 't')
        if y >= ground[int(x)]: return (x, y, 'g')
        if draw and y >= TOP:
            set_pixel(int(x), int(y), COL[t])
            if n % 8 == 0: show_screen()
    return (x, y, 'o')
def explode(x, y, big):
    r, cx, cy = (24 if big else 15), int(x), int(y)
    for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, RED), (r, YELLOW)):
        disc(cx, cy, rr, c)
        show_screen()
    for i in range(max(0, cx - r), min(W, cx + r + 1)):
        d = sqrt(r * r - (i - cx) ** 2)
        gone = cy + d - max(ground[i], cy - d)
        if gone > 0: ground[i] = int(min(H - 1, ground[i] + gone))
    reach, dealt = r + 10, [0, 0]
    for t in range(2):
        d = sqrt((tx[t] - x) ** 2 + (ty[t] - 4 - y) ** 2)
        if d < reach: dealt[t] = int((55 if big else 45) * (1 - d / reach)) + 5
    falls = settle()
    for t in range(2):
        if falls[t] > 8: dealt[t] += (falls[t] - 8) // 2
        hp[t] -= dealt[t]
    return dealt
BACK = (64, 22)  # DEL and back keys: menu / quit
STEP = {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1),
        71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}
def press(ok):
    while getkey(): sleep(0.02)
    k = 0
    while k not in ok: k = getkey()
    return k
def player_turn():
    big, held, last, fuel = False, 0, getkey(), 20
    while True:
        s = "ANG %d  POW %d  MOVE %d  " % (aim[0], pw[0], fuel)
        status(s + ("HEAVY!" if big else "heavy x%d" % heavy[0]), BLUE)
        show_aim(0, 1)
        show_screen()
        while True:
            sleep(0.03)
            k = getkey()
            held = held + 1 if k == last else 0
            last = k
            if k and (held == 0 or (held > 10 and (k in STEP or k in (13, 15)))): break
        if k == 95 or k == 24: return big
        if k in BACK: return -1
        show_aim(0, 0)
        if k in STEP:
            aim[0] = max(0, min(180, aim[0] + STEP[k][0]))
            pw[0] = max(1, min(100, pw[0] + STEP[k][1]))
        elif k == 81 and heavy[0] > 0: big = not big
        elif k in (13, 15) and fuel > 0 and move(0, k - 14): fuel -= 1
        draw_tanks()
def cpu_turn(skill, shots):
    ang = 180 - randint(40, 68)
    lo, hi, best = 5, 100, 60
    for i in range(9):
        best = (lo + hi) / 2
        res = shoot(1, ang, best, False)
        if res[2] == 't' and abs(res[0] - tx[0]) < 8: break
        lo, hi = (lo, best) if res[0] < tx[0] else (best, hi)
    err = skill * (0.7 ** shots)
    p = best + (random() * 2 - 1) * err + (random() - 0.5) * 2
    return ang, max(1, min(100, p)), heavy[1] > 0 and random() < 0.3
def report(t, res, dealt):
    s = "".join(("You -", "CPU -")[o] + str(dealt[o]) + "  " for o in range(2) if dealt[o])
    if dealt[1 - t]: return s
    if t or res[2] == 'o': return s + ("CPU missed!" if t else "Off screen!")
    d = int(res[0] - tx[1])
    return s + ("Short by " if d < 0 else "Long by ") + str(abs(d))
def play(skill):
    make_terrain()
    tx[0], tx[1], ty[0], ty[1] = randint(25, 110), randint(W - 110, W - 25), 0, 0
    settle()
    hp[0], hp[1], heavy[0], heavy[1], aim[0], aim[1] = 100, 100, 3, 3, 45, 135
    wind[0] = randint(-10, 10)
    shots, turn = 0, 0
    draw_all()
    while hp[0] > 0 and hp[1] > 0:
        if turn == 0:
            px = tx[0]
            big = player_turn()
            if big == -1: return None
            shots = max(0, shots - (tx[0] != px))
        else:
            if random() < 0.5:
                status("CPU moving...", RED)
                d = 1 if random() < 0.5 else -1
                for i in range(randint(6, 20)):
                    if not move(1, d): break
                    draw_tanks()
                    show_screen()
                    sleep(0.02)
                shots = max(0, shots - 1)
            status("CPU aiming...", RED)
            show_screen()
            aim[1], pw[1], big = cpu_turn(skill, shots)
            shots += 1
            draw_all()
            status("CPU fires!", RED)
            show_aim(1, 1)
            show_screen()
            sleep(0.7)
        if big: heavy[turn] -= 1
        draw_all()
        res = shoot(turn, aim[turn], pw[turn], True)
        dealt = explode(res[0], res[1], big) if res[2] != 'o' else [0, 0]
        sleep(0.4)
        wind[0] = randint(-10, 10) if randint(0, 2) == 0 else wind[0]
        draw_all()
        status(report(turn, res, dealt), COL[turn])
        show_screen()
        sleep(1.5)
        shots += 1 if dealt[0] and turn == 1 else 0
        turn = 1 - turn
    r = (hp[1] <= 0) - (hp[0] <= 0)
    return ("DRAW!", "YOU WIN!", "YOU LOSE")[r], r
HELP = ("A/D  aim", "W/S  power", "SHIFT+WASD  big steps",
        "Q/E  drive", "1  heavy shell", "SPACE  fire", "ESC/BKSP  menu / quit")
def item(items, i, on):
    y = 50 + i * 24
    rect(8, y, 150, 20, ORANGE if on else PANEL)
    draw_string(18, y + 3, items[i], BLACK if on else LIGHT, "medium")
def menu(items, sel):
    for i in range(len(items)): item(items, i, i == sel)
    while True:
        show_screen()
        k = press((14, 34, 95, 24) + BACK)
        if k == 95 or k == 24: return sel
        if k in BACK: return len(items) - 1
        item(items, sel, 0)
        sel = (sel + (1 if k == 34 else -1)) % len(items)
        item(items, sel, 1)
def backdrop(title, sub):
    clear_screen()
    draw_ground()
    draw_tanks()
    draw_string(13, 3, title, ORANGE, "large")
    draw_string(12, 2, title, BLACK, "large")
    draw_string(W - 8 - text_w(sub), 8, sub, GREY, "small")
def main():
    score, sel, again = [0, 0], 0, 1
    while again != 2:
        make_terrain()
        tx[0], tx[1], ty[0], ty[1] = 220, 330, 0, 0
        settle()
        backdrop("BOOM VALLEY", "Won %d  Lost %d" % (score[0], score[1]))
        sel = menu(("PLAY  EASY", "PLAY  NORMAL", "PLAY  HARD", "CONTROLS", "QUIT"), sel)
        if sel == 4: break
        if sel == 3:
            rect(174, 36, 202, 134, PANEL)
            rect(174, 36, 202, 3, ORANGE)
            for i in range(len(HELP)):
                draw_string(186, 50 + i * 16, HELP[i], LIGHT, "small")
            show_screen()
            press((95, 24))
            continue
        again = 0
        while again == 0:
            res = play((40, 20, 8)[sel])
            if res is None: break
            score[res[1] < 0] += res[1] != 0
            backdrop(res[0], "Won %d  Lost %d" % (score[0], score[1]))
            again = menu(("PLAY AGAIN", "MAIN MENU", "QUIT"), 0)
    clear_screen()
    s = "Thanks for playing!"
    draw_string((W - text_w(s, "medium")) // 2, 88, s, BLACK, "medium")
    show_screen()
    sleep(1.5)
main()
