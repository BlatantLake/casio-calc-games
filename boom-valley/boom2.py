# BOOM VALLEY 2P (fx-CG100) hot seat, take turns. arrows: aim/power  4/6 8/2: x5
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
for z in ("small", "medium"):
    clear_screen()
    draw_string(0, 0, "Short by 44  CPU missed!", (0, 0, 0), z)
    x = 383
    while x and min(sum(get_pixel(x, y)) for y in range(24)) > 600: x -= 1
    CW[z] = (x + 1) / 24.0
def text_w(s, size="small"): return int(len(s) * CW[size])
W, H, TOP, G, K, WK, DT, OK, BACK = 384, 192, 28, 0.15, 0.085, 0.003, 0.25, (95, 24), (64, 22)
SKY, BLACK, GRASS, DIRT = (255, 255, 255), (0, 0, 0), (40, 170, 60), (140, 90, 40)
DIRT2, GREY, TRACK, ORANGE = (90, 55, 25), (120, 120, 120), (75, 75, 82), (255, 140, 0)
YELLOW, PANEL, LIGHT, score, wind = (255, 220, 0), (40, 40, 45), (235, 235, 235), [0, 0], [0]
COL, ground, sel, again, first = ((50, 130, 255), (235, 50, 50)), [0] * W, 0, 1, 0
tx, ty, pw, heavy, hp, aim = [0, 0], [0, 0], [0, 0], [0, 0], [100, 100], [45, 135]
STEP = {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1), 13: (0, 0), 15: (0, 0),
        71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}  # aim/power keys, all auto-repeat
def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        for i in range(max(0, x), min(W, x + w)): set_pixel(i, j, c)
def disc(cx, cy, r, c):
    for y in range(max(TOP, cy - r), min(H, cy + r + 1)):
        w = int(sqrt(r * r - (y - cy) ** 2))
        for x in range(max(0, cx - w), min(W, cx + w + 1)): set_pixel(x, y, c)
def centre(y, s, c=LIGHT, size="small"): draw_string((W - text_w(s, size)) // 2, y, s, c, size)
def gcol(x, y):
    d = y - ground[x]
    return SKY if d < 0 else GRASS if d < 3 else DIRT if d < 9 else SKY if (x+y) % 3 else DIRT2
def foot(x): return min(ground[max(0, x - 5):x + 6])
def make_terrain(a=0, b=0):
    p1, p2, p3, f1 = random() * 6.28, random() * 6.28, random() * 6.28, 0.008 + random() * 0.01
    f2, base, hill = 0.02 + random() * 0.02, 125 + randint(-8, 8), 28 * (p3 > 3)
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        ground[x] = int(min(H - 12, max(TOP + 45, y - hill * max(0, 1 - abs(x - 192) / 70.0))))
    tx[0], tx[1] = a or randint(25, 110), b or randint(W - 110, W - 25)
    for t in (0, 1): ty[t] = foot(tx[t])
def draw(level):  # 0: just the tanks, 1: also sky and ground, 2: also the top bar
    if level:
        clear_screen()
        for r, c in ((9, ORANGE), (7, YELLOW)): disc(352, 46, r, c)
        for x, g in enumerate(ground):
            for y in range(g, min(H, g + 9)): set_pixel(x, y, GRASS if y < g + 3 else DIRT)
            for y in range(g + 9 + (-x - g) % 3, H, 3): set_pixel(x, y, DIRT2)
    for t in (0, 1):
        c, x, y = COL[t] if hp[t] > 0 else GREY, tx[t], ty[t]
        for a, b, k in (6, 3, BLACK), (7, 5, c), (3, 8, c): rect(x - a, y - b, 2 * a + 1, 3, k)
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        aim_line(t, 0, BLACK)
    if level < 2: return
    for y, h, c in ((0, TOP - 2, PANEL), (TOP - 2, 2, ORANGE)): rect(0, y, W, h, c)
    for t in (0, 1):
        draw_string(4 + 262 * t, 0, "P%d %d" % (t + 1, max(0, hp[t])), LIGHT, "small")
        for w, c in ((50, TRACK), (max(0, hp[t]) // 2, COL[t])): rect(66 + 262 * t, 4, w, 6, c)
    centre(0, "WIND %s %d" % ("<>"[wind[0] >= 0] * ((abs(wind[0]) + 3) // 4), abs(wind[0])))
def aim_line(t, line, c):  # barrel (line 0) or dotted aim guide (1), c None: erase
    a = aim[t] * pi / 180
    for i in range(12, int(15 + pw[t] * 0.45), 3) if line else range(10):
        x, y = int(tx[t] + cos(a) * i), int(ty[t] - 6 - sin(a) * i)
        if 0 <= x < W and TOP <= y < H: set_pixel(x, y, c or gcol(x, y))
def status(s, c, wait=0, y=13, size="small"):  # message bar (or, lower down, whole screen)
    if y == 13: rect(0, 13, W, TOP - 15, PANEL)
    else: clear_screen()
    centre(y, s.strip(), c, size)
    show_screen()
    sleep(wait)
def on_tank(o, x, y): return abs(x - tx[o]) <= 7 and ty[o] - 9 <= y <= ty[o]
def fire(t, big):  # fly the shell, explode where it hits, returns the report text
    a = aim[t] * pi / 180
    x, y = tx[t] + cos(a) * 10, ty[t] - 6 - sin(a) * 10
    vx, vy, acc = cos(a) * pw[t] * K, -sin(a) * pw[t] * K, wind[0] * WK
    for n in range(1, 4001):  # (gravity takes it below the screen long before 4000 steps)
        vx, vy = vx + acc * DT, vy + G * DT
        x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return "Off screen!"
        if y >= ground[int(x)] or n > 12 and (on_tank(0, x, y) or on_tank(1, x, y)): break
        if y >= TOP: set_pixel(int(x), int(y), COL[t])
        if y >= TOP and n % 8 == 0: show_screen()
    r, cx, cy, dealt, power = (24 if big else 15), int(x), int(y), [0, 0], 45 + 10 * big
    for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, COL[1]), (r, YELLOW)):
        disc(cx, cy, rr, c)
        show_screen()
    for i in range(max(0, cx - r), min(W, cx + r + 1)):
        d = sqrt(r * r - (i - cx) ** 2)
        ground[i] = int(min(H - 1, ground[i] + max(0, cy + d - max(ground[i], cy - d))))
    for o in (0, 1):  # blast damage, then the tank settles onto the new ground: fall damage
        d, fall = sqrt((tx[o] - x) ** 2 + (ty[o] - 4 - y) ** 2), foot(tx[o]) - ty[o]
        dealt[o] = (int(power * (1 - d / (r + 10))) + 5) * (d < r + 10) + max(0, fall - 8) // 2
        hp[o], ty[o] = hp[o] - dealt[o], ty[o] + fall
    s = "".join("P%d -%d  " % (o + 1, dealt[o]) for o in (0, 1) if dealt[o])
    d = int(x - tx[1 - t]) * (1 - 2 * t)  # how far past (+) or short of (-) the enemy
    return s if dealt[1 - t] else s + ("Long by %d", "Short by %d")[d < 0] % abs(d)
def press(ok, k=0):  # show the screen, wait for a fresh press of one of the ok keys
    show_screen()
    while getkey(): sleep(0.02)
    while k not in ok: k = getkey()
    return k
def play(t):  # one game, returns what to do next: 0 play again, 1 main menu, 2 quit
    make_terrain()
    for i in (0, 1): hp[i], heavy[i], aim[i], pw[i] = 100, 3, 45 + 90 * i, 60
    wind[0] = randint(-10, 10)
    draw(2)
    while min(hp) > 0:
        status("PLAYER %d - YOUR TURN" % (t + 1), COL[t], 1)
        big, held, last, fuel, k = False, 0, getkey(), 20, 0
        while k not in OK:  # k = 0 at first: nothing to change, just draw
            if k in BACK: return 1
            for i in (0, 1): aim_line(t, i, None)
            a, p = STEP.get(k, (0, 0))
            aim[t], pw[t] = max(0, min(180, aim[t] + a)), max(1, min(100, pw[t] + p))
            if k == 81 and heavy[t]: big = not big
            nx = tx[t] + (k - 14 if k in (13, 15) else W)  # drive keys |< >| (others: no)
            if fuel and 7 < nx < W - 8 and abs(nx - tx[1 - t]) > 17 and foot(nx) > ty[t] - 4:
                for x in range(max(0, tx[t] - 10), min(W, tx[t] + 11)):
                    for y in range(ty[t] - 17, ty[t] + 1): set_pixel(x, y, gcol(x, y))
                tx[t], ty[t], fuel = nx, foot(nx), fuel - 1
            draw(0)
            aim_line(t, 1, COL[t])
            s, k = "P%d  ANG %d  POW %d  MOVE %d  " % (t + 1, aim[t], pw[t], fuel), 0
            status(s + ("HEAVY!" if big else "heavy x%d" % heavy[t]), COL[t])
            while not (k and (held == 0 or held > 10 and k in STEP)):  # new press, or held
                sleep(0.03)
                k = getkey()
                held, last = held + 1 if k == last else 0, k
        draw(2)
        heavy[t], s, t = heavy[t] - big, fire(t, big), 1 - t  # fire, then the other player
        sleep(0.4)
        if randint(0, 2) == 0: wind[0] = randint(-10, 10)
        draw(2)
        status(s, COL[1 - t], 1.5)
    for i in (0, 1): score[i] += hp[i] > 0  # the survivor (if any) wins
    return menu(("DRAW!", "P1 WINS!", "P2 WINS!")[(hp[0] > 0) + 2 * (hp[1] > 0)])
HELP = ("LEFT/RIGHT  aim", "UP/DOWN  power", "4/6  8/2  big steps",
        "|<  >|  drive", "1  heavy shell", "OK  fire", "DEL  menu / quit")
def menu(title, items=("PLAY AGAIN", "MAIN MENU", "QUIT"), sel=0, old=-1):
    draw(1)
    for d, c in ((1, ORANGE), (0, BLACK)): draw_string(12 + d, 2 + d, title, c, "large")
    s = "P1 %d  P2 %d" % tuple(score)
    draw_string(W - 8 - text_w(s), 8, s, GREY, "small")
    while True:
        for i in (old, sel) if old >= 0 else range(3):  # redraw only what changed
            rect(8, 50 + i * 24, 150, 20, ORANGE if i == sel else PANEL)
            draw_string(18, 53 + i * 24, items[i], BLACK if i == sel else LIGHT, "medium")
        k = press((14, 34) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else 2
        old, sel = sel, (sel - STEP[k][1]) % 3  # up / down
while again != 2:
    make_terrain(220, 330)
    again = sel = menu("BOOM VALLEY 2P", ("2 PLAYERS", "CONTROLS", "QUIT"), sel)
    if sel == 1:
        for h, c in ((134, PANEL), (3, ORANGE)): rect(174, 36, 202, h, c)
        for i in range(7): draw_string(186, 50 + i * 16, HELP[i], LIGHT, "small")
        press(OK)
    while again == 0: again, first = play(first), 1 - first  # take turns going first
status("Thanks for playing!", BLACK, 1.5, 88, "medium")
