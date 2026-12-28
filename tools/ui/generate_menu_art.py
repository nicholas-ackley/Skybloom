"""Generates the pixel art for the title screen and menus.

Run from the repo root:  python3 tools/ui/generate_menu_art.py
Writes PNGs into skybloom-game/assets/UI/menu/. Needs Pillow and numpy.
The floating island is the one from the game's cover art. Swap any picture for
hand-drawn art any time, keeping the same size so the menu scenes line up.
"""
import math, os, random

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game", "assets", "UI", "menu")
os.makedirs(OUT, exist_ok=True)

def hx(s):
    s = s.lstrip('#'); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

P = {k: hx(v) for k, v in dict(
    sky0='#3f93c4', sky1='#5aaad3', sky2='#7cc0de', sky3='#a6d6e6', sky4='#cde9ec',
    cloud='#f2f8f2', cloud_s='#d6eaec', cloud_d='#b5d6df',
    haze0='#a9d2cc', haze1='#8cc0b0', haze2='#6fa88f', haze3='#5a9479',
    g_dk='#2c5530', g_md='#457f37', g_lf='#6fa83c', g_lt='#9dcb52', g_tip='#c7e27a',
    sage='#86a96a',
    b_dk='#33241a', b_md='#5a3f27', b_lt='#80603a', b_hi='#a4824f', moss='#5d7a33',
    stone='#7d7a68', stone_d='#5c5b4e',
    dirt='#6e4a2a', dirt_d='#4f3420',
    wall='#e3d3a6', wall_d='#bda77a', roof='#4f6f45', roof_d='#3a5536', roof_l='#6b8f52',
    win='#ffd879', win_g='#fff1b8',
    water='#a6dbee', water_l='#e8f7f8', water_d='#7cc0da',
    cream='#f5efd5', cream_l='#fffbeb', cream_d='#ddd2a8', ink='#24402f', shadow='#2f6b73',
    bloom='#f4c6c9', bloom_c='#ffe58a',
).items()}

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

# Every picture is drawn on "img". new_layer() starts an empty one, save() writes it.
W, H = 0, 0
img = None
rng = random.Random(7)

def new_layer(w, h):
    global W, H, img, rng
    W, H = w, h
    img = np.zeros((h, w, 4), np.uint8)
    rng = random.Random(7)

def save(name):
    Image.fromarray(img, "RGBA").save(os.path.join(OUT, name))

def put(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = (*c, 255)

def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            put(x, y, c)

def disc(cx, cy, r, c, squash=1.0):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if ((x - cx) ** 2 + ((y - cy) / squash) ** 2) <= r * r:
                put(x, y, c)

def cloud(cx, cy, w, h, seed, base=P['cloud'], shade=P['cloud_s'], deep=P['cloud_d']):
    r = random.Random(seed)
    puffs = [(cx + r.uniform(-w / 2, w / 2) * (1 - 0.5 * k / (w / 6 + 3)), cy - r.uniform(0, h * 0.5) * (k % 2), r.uniform(h * 0.45, h * 0.9)) for k in range(int(w / 6) + 3)]
    pts = set()
    for px, py, pr in puffs:
        for y in range(int(py - pr), int(py + pr) + 1):
            for x in range(int(px - pr), int(px + pr) + 1):
                if (x - px) ** 2 + (y - py) ** 2 <= pr * pr and y <= cy + h * 0.25:
                    pts.add((x, y))
    bottom = cy + h * 0.25
    for x, y in pts:
        t = (y - (cy - h)) / (bottom - (cy - h) + 1e-6)
        c = base
        if t > 0.72 + BAYER[y % 4, x % 4] * 0.12: c = shade
        if y >= bottom - 1: c = deep
        put(x, y, c)

# far haze cloud bank behind the island
for i, (cx, cy, w, h) in enumerate([(30, 215, 70, 18), (100, 225, 80, 16), (190, 210, 90, 20), (245, 225, 50, 14),
                                     (60, 150, 46, 14), (205, 125, 40, 13), (22, 95, 30, 10)]):
    cloud(cx, cy, w, h, 100 + i, base=P['cloud_s'] if cy > 200 else P['cloud'], shade=P['cloud_d'], deep=P['sky3'])

# ---------------------------------------------------------------- small background islands
def mini_island(cx, cy, rx, depth, seed, tree=False):
    r = random.Random(seed)
    for x in range(int(cx - rx), int(cx + rx) + 1):
        dx = (x - cx) / rx
        if abs(dx) > 1: continue
        top = cy - int(2 * math.sqrt(1 - dx * dx))
        bot = cy + int(depth * (1 - dx * dx) ** 0.8) + r.randint(0, 1)
        for y in range(top, bot + 1):
            c = P['g_lf'] if y <= top + 1 else (P['b_lt'] if x < cx else P['b_md'])
            if y > top + 1 and (y - top) % 4 == 0 and r.random() < 0.5: c = P['b_dk']
            put(x, y, c)
        put(x, top - 1, P['g_lt'] if r.random() < 0.6 else P['g_lf'])
    if tree:
        rect(cx - 1, cy - 7, cx, cy - 2, P['b_md'])
        disc(cx, cy - 10, 5, P['g_md']); disc(cx - 1, cy - 11, 3, P['g_lf'])

# ---------------------------------------------------------------- sky (wider than the screen, for wide monitors)
new_layer(1000, 420)
stops = [(0, 'sky0'), (90, 'sky0'), (170, 'sky1'), (245, 'sky2'), (320, 'sky3'), (380, 'sky4'), (H + 1, 'sky4')]
for y in range(H):
    for (ya, ca), (yb, cb) in zip(stops, stops[1:]):
        if ya <= y < yb:
            t = (y - ya) / (yb - ya)
            for x in range(W):
                put(x, y, P[cb] if t > 0.5 + (BAYER[y % 4, x % 4] - 0.5) * 0.35 else P[ca])

SUN = (738, 128)
for y in range(SUN[1] - 90, SUN[1] + 90):
    for x in range(SUN[0] - 90, SUN[0] + 90):
        d = math.hypot(x - SUN[0], y - SUN[1])
        if d < 90 and (90 - d) / 90 > BAYER[y % 4, x % 4] + 0.25:
            img[y, x, :3] = np.minimum(img[y, x, :3].astype(int) + 22, 255)
disc(*SUN, 13, P['sky4']); disc(*SUN, 11, P['cream_l'])

# a pale bank of clouds on the horizon
for i, (cx, cy, w, h) in enumerate([(40, 290, 110, 22), (150, 300, 90, 18), (255, 280, 100, 24), (360, 298, 90, 18),
                                     (480, 290, 120, 20), (610, 300, 90, 18), (715, 278, 110, 24), (830, 296, 100, 20), (950, 286, 110, 22)]):
    cloud(cx, cy, w, h, 100 + i, base=P['cloud_s'], shade=P['cloud_d'], deep=P['sky3'])

# the ground far below
for x in range(W):
    for y in range(int(338 + 7 * math.sin(x / 31.0) + 4 * math.sin(x / 11.0 + 1)), H):
        put(x, y, P['haze0'])
    for y in range(int(356 + 5 * math.sin(x / 21.0 + 2) + 3 * math.sin(x / 8.0)), H):
        put(x, y, P['haze1'])
for _ in range(260):
    cx, cy, r = rng.uniform(0, W), rng.uniform(362, H), rng.uniform(3, 7)
    near = cy > 385
    disc(cx, cy, r, P['haze3'] if near else P['haze2'])
    disc(cx - r * 0.3, cy - r * 0.35, r * 0.45, P['haze2'] if near else P['haze1'])

mini_island(262, 206, 20, 17, 1, tree=True)
mini_island(774, 222, 14, 12, 2)
mini_island(690, 150, 7, 7, 3)
mini_island(80, 150, 12, 11, 4)
mini_island(910, 190, 17, 15, 5, tree=True)
for bx, by in [(330, 178), (344, 170), (354, 182), (640, 196), (652, 190)]:
    put(bx - 1, by - 1, P['ink']); put(bx, by, P['ink']); put(bx + 1, by - 1, P['ink'])
save("sky.png")

# ---------------------------------------------------------------- clouds that drift by
for i, (w, h) in enumerate([(34, 11), (54, 15), (76, 18)]):
    new_layer(w + 40, h * 2 + 10)
    cloud(W // 2, h + h // 2 + 4, w, h, 40 + i)
    save("cloud_%d.png" % (i + 1))

new_layer(1000, 60)
for i in range(13):
    cloud(rng.randint(-10, 20) + i * 80, 56 + rng.randint(-6, 6), rng.randint(60, 110), rng.randint(16, 24), 300 + i)
save("front_clouds.png")

# ---------------------------------------------------------------- main floating island
new_layer(200, 260)
CX, CY, RX, RY = 100, 60, 86, 15
def in_top(x, y):
    return ((x - CX) / RX) ** 2 + ((y - CY) / RY) ** 2 <= 1

# underside: tapering rock + earth with strata
under = {}
for x in range(CX - RX, CX + RX + 1):
    dx = (x - CX) / RX
    if abs(dx) > 1: continue
    lip = CY + RY * math.sqrt(1 - dx * dx)
    depth = 88 * (1 - abs(dx) ** 1.6) ** 1.3 + 4 * math.sin(x / 5.0) + rng.randint(0, 2)
    under[x] = (int(lip), int(lip + depth))
for x, (y0, y1) in under.items():
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, (y1 - y0))
        band = int((y + 2 * math.sin(x / 7.0)) / 5) % 4
        c = [P['b_md'], P['b_lt'], P['b_md'], P['b_dk']][band]
        if t < 0.12: c = P['b_lt'] if (x + y) % 3 else P['b_hi']
        if x > CX + 20 and BAYER[y % 4, x % 4] < (x - CX - 20) / 90: c = P['b_dk'] if c != P['b_dk'] else c
        if t > 0.8: c = P['b_dk']
        put(x, y, c)
# embedded stones
for _ in range(26):
    x = rng.randint(CX - 60, CX + 60)
    if x not in under: continue
    y0, y1 = under[x]
    if y1 - y0 < 12: continue
    y = rng.randint(y0 + 6, y1 - 4)
    rect(x, y, x + rng.randint(2, 4), y + rng.randint(1, 2), P['stone'])
    put(x, y, P['stone_d'])
# hanging roots and vines
for _ in range(34):
    x = rng.randint(CX - 70, CX + 70)
    if x not in under: continue
    y0, y1 = under[x]
    vine = rng.random() < 0.55
    start = y0 + (rng.randint(1, 3) if vine else max(0, y1 - y0 - rng.randint(3, 10)))
    L = rng.randint(6, 26) if vine else rng.randint(6, 18)
    xx = x
    for i in range(L):
        y = start + i
        if vine:
            put(xx, y, P['g_md'] if i % 3 else P['g_lf'])
            if i % 5 == 2: put(xx + 1, y, P['g_lt'])
        else:
            put(xx, y, P['b_dk'])
        if rng.random() < 0.15: xx += rng.choice((-1, 1))
    if vine and rng.random() < 0.3:
        put(xx, start + L, P['bloom']); put(xx, start + L + 1, P['bloom_c'])

# grass top
for y in range(CY - RY - 1, CY + RY + 1):
    for x in range(CX - RX, CX + RX + 1):
        if in_top(x, y):
            t = (y - (CY - RY)) / (2 * RY)
            c = P['g_lt'] if t < 0.35 else P['g_lf']
            if t > 0.8 and BAYER[y % 4, x % 4] < (t - 0.8) * 4: c = P['g_md']
            put(x, y, c)
# grass lip hanging over the front edge
for x in range(CX - RX, CX + RX + 1):
    dx = (x - CX) / RX
    if abs(dx) >= 1: continue
    lip = int(CY + RY * math.sqrt(1 - dx * dx))
    drop = 2 + (rng.random() < 0.35) + (rng.random() < 0.15) * 2
    for i in range(drop):
        put(x, lip + i, P['g_md'] if i < drop - 1 else P['g_dk'])
# blade tufts along the top
for _ in range(140):
    x, y = rng.randint(CX - RX, CX + RX), rng.randint(CY - RY, CY + RY)
    if in_top(x, y) and in_top(x, y - 2):
        put(x, y, P['sage']); put(x, y - 1, P['g_tip'])

# tilled farm plot with sprouts
for row in range(5):
    y = CY - 6 + row * 3
    for x in range(CX - 18 + row, CX + 34 - row):
        if in_top(x, y + 1):
            put(x, y, P['dirt']); put(x, y + 1, P['dirt_d'])
    for x in range(CX - 16 + row, CX + 32 - row, 4):
        put(x, y - 1, P['g_lt']); put(x - 1, y - 2, P['g_tip']); put(x + 1, y - 2, P['g_lf'])

# stone path from cottage to field
for i, (px, py) in enumerate([(CX - 30, CY + 3), (CX - 25, CY + 5), (CX - 20, CY + 4), (CX - 36, CY + 4)]):
    rect(px, py, px + 2, py + 1, P['stone']); put(px, py + 1, P['stone_d'])

# cottage (left)
hx0, hy = CX - 62, CY + 1          # bottom-left of walls
rect(hx0, hy - 12, hx0 + 20, hy, P['wall'])
rect(hx0 + 15, hy - 12, hx0 + 20, hy, P['wall_d'])
for y in range(hy - 12, hy + 1, 3): rect(hx0, y, hx0 + 20, y, P['wall_d'])
rect(hx0 + 8, hy - 6, hx0 + 12, hy, P['b_md']); put(hx0 + 11, hy - 3, P['win'])   # door
rect(hx0 + 2, hy - 9, hx0 + 5, hy - 6, P['win']); put(hx0 + 3, hy - 8, P['win_g'])  # lit window
rect(hx0 + 15, hy - 9, hx0 + 18, hy - 6, P['win']); put(hx0 + 16, hy - 8, P['win_g'])
for i in range(12):  # roof
    y = hy - 13 - i
    x0, x1 = hx0 - 3 + i, hx0 + 23 - i
    if x0 > x1: break
    rect(x0, y, x1, y, P['roof'] if i % 2 else P['roof_d'])
    put(x0, y, P['roof_l']); put(x1, y, P['roof_d'])
rect(hx0 + 15, hy - 26, hx0 + 17, hy - 19, P['stone']); rect(hx0 + 15, hy - 26, hx0 + 17, hy - 26, P['stone_d'])
for i, (sx, sy) in enumerate([(hx0 + 16, hy - 29), (hx0 + 18, hy - 32), (hx0 + 17, hy - 35)]):  # chimney smoke
    disc(sx, sy, 1.5 + i * 0.4, P['cloud_s'])
for i in range(3):  # moss tufts on roof
    put(hx0 + 4 + i * 6, hy - 14 - (i % 2) * 2, P['g_lt'])
# lantern post
rect(hx0 + 26, hy - 9, hx0 + 26, hy, P['b_dk']); rect(hx0 + 25, hy - 11, hx0 + 27, hy - 9, P['win'])
put(hx0 + 26, hy - 10, P['win_g'])

# fence posts in front of the field
for x in range(CX - 20, CX + 38, 5):
    rect(x, CY + 8, x, CY + 11, P['b_md']); put(x, CY + 8, P['b_hi'])
rect(CX - 20, CY + 9, CX + 37, CY + 9, P['b_lt'])

# big bloom tree (right)
tx, ty = CX + 52, CY + 2
rect(tx - 2, ty - 18, tx + 1, ty, P['b_md']); rect(tx + 1, ty - 18, tx + 1, ty, P['b_dk'])
put(tx - 3, ty, P['b_md']); put(tx + 2, ty, P['b_dk'])
for (dx, dy, r, c) in [(0, -26, 13, P['g_dk']), (-9, -22, 9, P['g_md']), (9, -21, 9, P['g_md']), (0, -30, 10, P['g_md']),
                       (-4, -31, 7, P['g_lf']), (5, -27, 6, P['g_lf']), (-8, -24, 4, P['g_lf']), (-3, -34, 3, P['g_lt'])]:
    disc(tx + dx, ty + dy, r, c)
for _ in range(14):  # blossoms
    a, d = rng.uniform(0, 6.28), rng.uniform(2, 12)
    bx, by = tx + math.cos(a) * d, ty - 26 + math.sin(a) * d * 0.8
    put(bx, by, P['bloom']); put(bx + 1, by, P['cream_l'])

# waterfall off the right edge
wx = CX + 70
wtop = int(CY + RY * math.sqrt(1 - ((wx - CX) / RX) ** 2)) - 3
rect(wx - 6, wtop - 1, wx + 1, wtop, P['water_d'])
for y in range(wtop, H):
    spread = 3 + (y - wtop) // 30
    for x in range(wx - spread, wx + spread + 1):
        c = P['water'] if (x * 3 + y) % 7 > 1 else P['water_l']
        if abs(x - wx) == spread: c = P['water_d']
        fade = (y - wtop) / (H - wtop)
        if BAYER[y % 4, x % 4] < fade * 1.1: continue
        put(x, y, c)

save("island.png")

# ---------------------------------------------------------------- the SKYBLOOM logo
GLYPHS = {
 'S': [".####.", "##..##", "##....", ".####.", "....##", "##..##", ".####."],
 'K': ["##..##", "##.##.", "####..", "###...", "####..", "##.##.", "##..##"],
 'Y': ["##..##", "##..##", ".####.", "..##..", "..##..", "..##..", "..##.."],
 'B': ["#####.", "##..##", "##..##", "#####.", "##..##", "##..##", "#####."],
 'L': ["##....", "##....", "##....", "##....", "##....", "##....", "######"],
 'O': [".####.", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."],
 'M': ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##"],
}
TEXT, PX, TOP = "SKYBLOOM", 7, 22
text_width = sum(len(GLYPHS[ch][0]) for ch in TEXT) * PX + PX * (len(TEXT) - 1)
new_layer(text_width + 6, TOP + 7 * PX + 8)
mask = np.zeros((H, W), bool)
x = 3
for ch in TEXT:
    if ch == 'B':
        bloom_x = x + PX * 2
    for r, row in enumerate(GLYPHS[ch]):
        for c, v in enumerate(row):
            if v == '#':
                mask[TOP + r * PX: TOP + (r + 1) * PX, x + c * PX: x + (c + 1) * PX] = True
    x += (len(GLYPHS[ch][0]) + 1) * PX
outline = np.zeros_like(mask)
for oy in range(-2, 3):
    for ox in range(-2, 3):
        outline |= np.roll(np.roll(mask, oy, 0), ox, 1)
img[np.roll(outline, 4, 0)] = (*P['shadow'], 255)
img[outline] = (*P['ink'], 255)
for y, x in zip(*np.nonzero(mask)):
    rel = (y - TOP) / (7 * PX)
    put(x, y, P['cream_l'] if rel < 0.15 else (P['cream_d'] if rel > 0.82 else P['cream']))
# the little flower growing out of the B
def petal(x, y, c): rect(bloom_x + x * 3, TOP + y * 3, bloom_x + x * 3 + 2, TOP + y * 3 + 2, c)
for y in (-3, -2, -1): petal(0, y, P['g_md'])
petal(-1, -2, P['g_lf']); petal(-2, -3, P['g_lt']); petal(1, -3, P['g_lf'])
for dx, dy in [(0, -6), (-1, -5), (1, -5), (0, -4)]: petal(dx, dy, P['bloom'])
petal(0, -5, P['bloom_c'])
save("logo.png")

# ---------------------------------------------------------------- buttons, panels and boxes
# Stretched by the theme (menu_theme.tres): the 5 pixels along each edge keep their shape.
# Same colors as tools/ui/generate_inventory_ui.py
OUTLINE, GOLD, GOLD_DK = hx('#2b1810'), hx('#dea84e'), hx('#96622a')
WOOD, WOOD_LT, WOOD_DK = hx('#6e3a22'), hx('#8e502e'), hx('#4e2818')
PAGE, PAGE_SH, PAGE_DK = hx('#eed8a4'), hx('#dcc086'), hx('#be9a62')

def box(name, rings, fill, bottom=None):
    """Nested 1-pixel frames from the outside in, then a fill, with the corners cut off."""
    size = 24
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, color in enumerate(rings):
        d.rectangle([i, i, size - 1 - i, size - 1 - i], outline=color)
    n = len(rings)
    d.rectangle([n, n, size - 1 - n, size - 1 - n], fill=fill)
    if bottom:
        d.rectangle([n, size - 2 - n, size - 1 - n, size - 1 - n], fill=bottom)
    for corner in [(0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1)]:
        im.putpixel(corner, (0, 0, 0, 0))
    im.save(os.path.join(OUT, name))

box("button.png", [OUTLINE, GOLD_DK], WOOD, WOOD_DK)
box("button_hover.png", [OUTLINE, GOLD], WOOD_LT, WOOD)
box("button_pressed.png", [OUTLINE, GOLD], WOOD_DK)
box("button_disabled.png", [OUTLINE, WOOD_DK], hx('#5c463a'), hx('#4c382e'))
box("panel.png", [OUTLINE, WOOD, WOOD_LT, OUTLINE], PAGE, PAGE_SH)
box("text_box.png", [WOOD, PAGE_DK], hx('#faeecc'))
box("text_box_focus.png", [OUTLINE, GOLD], hx('#fff6dc'))
box("row.png", [PAGE_DK], PAGE_SH)
box("row_selected.png", [OUTLINE, GOLD], hx('#faeecc'))
