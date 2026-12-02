# BOOM VALLEY (fx-CG100) arrows: aim/power  4/6 8/2: x5
# |< >|: drive  1: heavy shell  OK/EXE: fire  DEL: menu (in menu: quit)
from casioplot import *
from math import sin, cos, sqrt, pi
from random import randint, random
try:
    from time import sleep
except ImportError:
    def sleep(s):
        for i in range(int(s * 15000)): pass
CW = {}  # average character width of each font, measured once at startup
for z, x in (("small", 383), ("medium", 383)):
    clear_screen()
    draw_string(0, 0, "Short by 44  CPU missed!", (0, 0, 0), z)
    while x and min(sum(get_pixel(x, y)) for y in range(24)) > 600: x -= 1
    CW[z] = (x + 1) / 24.0
def text_w(s, size="small"): return int(len(s) * CW[size])
W, H, TOP, G, K, WK, DT, BLACK, wind = 384, 192, 28, 0.15, 0.085, 0.003, 0.25, (0, 0, 0), [0]
SKY, GREY, TRACK, LIGHT = (255, 255, 255), (120, 120, 120), (75, 75, 82), (235, 235, 235)
GRASS, DIRT, DIRT2, PANEL = (40, 170, 60), (140, 90, 40), (90, 55, 25), (40, 40, 45)
BLUE, RED, YELLOW, ORANGE = (50, 130, 255), (235, 50, 50), (255, 220, 0), (255, 140, 0)
COL, SOIL, ground, tx, ty = (BLUE, RED), (GRASS,) * 3 + (DIRT,) * 6, [0] * W, [0, 0], [0, 0]
hp, aim, pw, heavy, score, sel, post = [100, 100], [45, 135], [60, 60], [3, 3], [0, 0], 0, 0
def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        for i in range(max(0, x), min(W, x + w)): set_pixel(i, j, c)
def disc(cx, cy, r, c):
    for y in range(max(TOP, cy - r), min(H, cy + r + 1)):
        w = int(sqrt(r * r - (y - cy) ** 2))
        for x in range(max(0, cx - w), min(W, cx + w + 1)): set_pixel(x, y, c)
def gcol(x, y):
    d = y - ground[x]
    return SKY if d < 0 else SOIL[d] if d < 9 else SKY if (x + y) % 3 else DIRT2
def center(s, y, c=LIGHT, size="small"): draw_string((W - text_w(s, size)) // 2, y, s, c, size)
def make_terrain(game):
    p1, p2, p3, f1 = random() * 6.28, random() * 6.28, random() * 6.28, 0.008 + random() * 0.01
    f2, base, hill = 0.02 + random() * 0.02, 125 + randint(-8, 8), 28 if p3 > 3 else 0
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        ground[x] = int(min(H - 12, max(TOP + 45, y - hill * max(0, 1 - abs(x - 192) / 70.0))))
    tx[0], tx[1] = (randint(25, 110), randint(W - 110, W - 25)) if game else (220, 330)
    ty[0], ty[1] = [min(ground[max(0, x - 5):x + 6]) for x in tx]
def draw_all(title=0):
    clear_screen()
    for r, c in ((9, ORANGE), (7, YELLOW)): disc(352, 46, r, c)
    for x, g in enumerate(ground):
        for y in range(g, min(H, g + 9)): set_pixel(x, y, SOIL[y - g])
        for y in range(g + 9 + -(x + g) % 3, H, 3): set_pixel(x, y, DIRT2)
    draw_tanks()
    if title:
        for d, c in ((1, ORANGE), (0, BLACK)): draw_string(12 + d, 2 + d, title, c, "large")
        s = "Won %d  Lost %d" % tuple(score)
        return draw_string(W - 8 - text_w(s), 8, s, GREY, "small")
    for y, h, c in ((0, TOP - 2, PANEL), (TOP - 2, 2, ORANGE)): rect(0, y, W, h, c)
    for t, x in ((0, 4), (1, W - 118)):
        draw_string(x, 0, ("YOU ", "CPU ")[t] + str(max(0, hp[t])), LIGHT, "small")
        for w, c in ((50, TRACK), (max(0, hp[t]) // 2, COL[t])): rect(x + 62, 4, w, 6, c)
    center("WIND %s %d" % ("<>"[wind[0] > 0] * ((abs(wind[0]) + 3) // 4), abs(wind[0])), 0)
def draw_tanks():
    for t, x, y in zip((0, 1), tx, ty):
        for i, j, w, h, k in ((-6, -2, 13, 2, BLACK), (-7, -5, 15, 3, 0), (-3, -8, 7, 3, 0)):
            rect(x + i, y + j, w, h, k or (GREY, COL[t])[hp[t] > 0])
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        aim_line(t, BLACK, 1)
def aim_line(t, c, barrel):
    a = aim[t] * pi / 180
    for i in range(10) if barrel else range(12, int(14 + pw[t] * 0.45) + 1, 3):
        x, y = int(tx[t] + cos(a) * i), int(ty[t] - 6 - sin(a) * i)
        if 0 <= x < W and TOP <= y < H: set_pixel(x, y, c or gcol(x, y))
def move(t, d):
    nx, top = tx[t] + d, min(ground[max(0, tx[t] + d - 5):tx[t] + d + 6])
    if nx < 8 or nx > W - 9 or abs(nx - tx[1 - t]) < 18 or top < ty[t] - 3: return False
    for x in range(max(0, tx[t] - 10), min(W, tx[t] + 11)):
        for y in range(max(TOP, ty[t] - 17), ty[t] + 1): set_pixel(x, y, gcol(x, y))
    tx[t], ty[t] = nx, top
    return True
def status(s, c, wait=0):
    rect(0, 13, W, TOP - 15, PANEL)
    center(s.strip(), 13, c)
    if wait >= 0: show_screen()
    sleep(max(0, wait))
def shoot(t, ang, p, draw):
    ca, sa, acc = cos(ang * pi / 180), sin(ang * pi / 180), wind[0] * WK
    x, y, vx, vy = tx[t] + ca * 10, ty[t] - 6 - sa * 10, ca * p * K, -sa * p * K
    for n in range(1, 4001):
        vx, vy = vx + acc * DT, vy + G * DT
        x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return x, y, 'o'
        for o in ((0, 1) if n > 12 else ()):
            if abs(x - tx[o]) <= 7 and ty[o] - 9 <= y <= ty[o]: return x, y, 't'
        if y >= ground[int(x)]: return x, y, 'g'
        if draw and y >= TOP: set_pixel(int(x), int(y), COL[t])
        if draw and y >= TOP and n % 8 == 0: show_screen()
    return x, y, 'o'
BACK, STEP = (64, 22), {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1), 13: (0, 0),
                        15: (0, 0), 71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}
def play(skill):
    make_terrain(1)
    hp[0], hp[1], heavy[0], heavy[1], aim[0], aim[1] = 100, 100, 3, 3, 45, 135
    wind[0], shots, turn = randint(-10, 10), 0, 0
    draw_all()
    while hp[0] > 0 and hp[1] > 0:
        if turn == 0:
            px, big, held, last, fuel, k = tx[0], False, 0, getkey(), 20, 0
            while k not in (95, 24):
                aim_line(0, BLUE, 0)
                status("ANG %d  POW %d  MOVE %d  " % (aim[0], pw[0], fuel) +
                       ("HEAVY!" if big else "heavy x%d" % heavy[0]), BLUE)
                while True:
                    sleep(0.03)
                    k = getkey()
                    held, last = (held + 1 if k == last else 0), k
                    if k and (held == 0 or held > 10 and k in STEP): break
                if k in BACK: return 1
                for b in (0, 1): aim_line(0, 0, b)
                a, p = STEP.get(k, (0, 0))
                aim[0], pw[0] = max(0, min(180, aim[0] + a)), max(1, min(100, pw[0] + p))
                if k == 81 and heavy[0] > 0: big = not big
                if k in (13, 15) and fuel > 0 and move(0, k - 14): fuel -= 1
                draw_tanks()
            shots = max(0, shots - (tx[0] != px))
        else:
            if random() < 0.5:
                status("CPU moving...", RED, -1)
                for d in [1 if random() < 0.5 else -1] * randint(6, 20):
                    if not move(1, d): break
                    draw_tanks()
                    show_screen()
                    sleep(0.02)
                shots = max(0, shots - 1)
            status("CPU aiming...", RED)
            ang, lo, hi = 180 - randint(40, 68), 5, 100
            for i in range(9):
                best = (lo + hi) / 2
                x, y, h = shoot(1, ang, best, False)
                if h == 't' and abs(x - tx[0]) < 8: break
                lo, hi = (lo, best) if x < tx[0] else (best, hi)
            p = best + (random() * 2 - 1) * (skill * 0.7 ** shots) + (random() - 0.5) * 2
            aim[1], pw[1], big = ang, max(1, min(100, p)), heavy[1] > 0 and random() < 0.3
            draw_all()
            aim_line(1, RED, 0)
            status("CPU fires!", RED, 0.7)
        draw_all()
        x, y, h = shoot(turn, aim[turn], pw[turn], True)
        dealt, d, heavy[turn] = [0, 0], int(x - tx[1]), heavy[turn] - big
        if h != 'o':
            (r, R, k), cx, cy = ((24, 34, 55) if big else (15, 25, 45)), int(x), int(y)
            for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, RED), (r, YELLOW)):
                disc(cx, cy, rr, c)
                show_screen()
            for i in range(max(0, cx - r), min(W, cx + r + 1)):
                e, g = sqrt(r * r - (i - cx) ** 2), ground[i]
                ground[i] = int(min(H - 1, g + max(0, cy + e - max(g, cy - e))))
            for t, o in enumerate(ty):
                e = sqrt((tx[t] - x) ** 2 + (o - 4 - y) ** 2)
                ty[t] = min(ground[max(0, tx[t] - 5):tx[t] + 6])
                dealt[t] = max(0, ty[t] - o - 8) // 2 + (e < R and int(k * (1 - e / R)) + 5)
                hp[t] -= dealt[t]
        sleep(0.4)
        if randint(0, 2) == 0: wind[0] = randint(-10, 10)
        draw_all()
        status("".join(("You -%d  ", "CPU -%d  ")[o] % dealt[o] for o in (0, 1) if dealt[o]) +
               ("" if dealt[1 - turn] else "CPU missed!" if turn else "Off screen!" if h == 'o'
                else ("Short by %d" if d < 0 else "Long by %d") % abs(d)), COL[turn], 1.5)
        shots, turn = shots + turn * (1 + (dealt[0] > 0)), 1 - turn
    r = (hp[1] <= 0) - (hp[0] <= 0)
    score[r < 0] += r != 0
    draw_all(("DRAW!", "YOU WIN!", "YOU LOSE")[r])
    return menu(("PLAY AGAIN", "MAIN MENU", "QUIT"), 0)
HELP = ("LEFT/RIGHT  aim", "UP/DOWN  power", "4/6  8/2  big steps",
        "|<  >|  drive", "1  heavy shell", "OK  fire", "DEL  menu / quit")
def menu(items, sel, old=-1, k=0):
    while True:
        for i in ((sel, old) if old >= 0 else range(len(items))):
            rect(8, 50 + i * 24, 150, 20, ORANGE if i == sel else PANEL)
            draw_string(18, 53 + i * 24, items[i], BLACK if i == sel else LIGHT, "medium")
        show_screen()
        while getkey(): sleep(0.02)
        while k not in (14, 34, 95, 24) + BACK: k = getkey()
        if k not in (14, 34): return sel if k in (95, 24) else len(items) - 1
        sel, old, k = (sel + (1 if k == 34 else -1)) % len(items), sel, 0
while post != 2 and sel != 4:
    make_terrain(0)
    draw_all("BOOM VALLEY")
    sel, post = menu(("PLAY  EASY", "PLAY  NORMAL", "PLAY  HARD", "CONTROLS", "QUIT"), sel), 0
    if sel == 3:
        for h, c in ((134, PANEL), (3, ORANGE)): rect(174, 36, 202, h, c)
        for i, s in enumerate(HELP): draw_string(186, 50 + i * 16, s, LIGHT, "small")
        show_screen()
        while getkey(): sleep(0.02)
        while getkey() not in (95, 24): pass
    while post == 0 and sel < 3: post = play((40, 20, 8)[sel])
clear_screen()
center("Thanks for playing!", 88, BLACK, "medium")
show_screen()
sleep(1.5)
