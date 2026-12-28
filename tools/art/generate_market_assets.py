"""Draws the stone market: buildings, stalls, props and paving (original art).

Everything faces the front, like the rest of the game's top-down maps.

Writes, relative to skybloom-game/:
  assets/Objects/Market/*.png         one picture per building, stall and prop
  assets/Tilesets/Market/paving.png   16x16 stone paving tiles

Safe to run again: it only replaces those pictures. If you repaint one by hand,
running this again overwrites your version.

Usage:  python3 tools/art/generate_market_assets.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game")
OBJECTS = os.path.join(ROOT, "assets/Objects/Market")
TILES = os.path.join(ROOT, "assets/Tilesets/Market")

INK = (40, 28, 38)
STONES = [(112, 111, 122), (126, 124, 132), (139, 137, 142), (151, 148, 149), (133, 125, 124), (118, 122, 136)]
WOOD = [(104, 68, 46), (118, 79, 52), (132, 90, 58), (112, 73, 48)]
LEAF = [(26, 58, 46), (36, 76, 52), (48, 94, 56), (64, 112, 60), (86, 134, 66), (112, 156, 78)]
BLOSSOM = [(128, 74, 112), (164, 96, 138), (200, 122, 160), (224, 154, 182), (242, 188, 204), (252, 218, 222)]
BLUE_SLATE = [(66, 84, 112), (76, 97, 126), (88, 110, 138), (72, 88, 120), (98, 120, 144)]
RED_TILE = [(126, 70, 62), (142, 80, 66), (156, 92, 72), (116, 62, 60), (168, 104, 80)]

RED, CREAM, BLUE, GOLD = (194, 72, 60), (232, 218, 190), (70, 120, 184), (222, 164, 62)
BROWN, TAN, PURPLE = (116, 80, 58), (204, 172, 128), (126, 88, 152)
APPLE, ORANGE, LETTUCE, CARROT = (204, 58, 52), (232, 142, 52), (104, 158, 62), (236, 116, 48)
BREAD, TURNIP, EGG, POTATO = (206, 150, 84), (158, 104, 178), (236, 222, 200), (190, 148, 92)


# ---------- random helpers (always give the same result for the same input)

def rnd(a, b=0, seed=0):
    a = np.asarray(np.floor(a)).astype(np.int64)
    b = np.asarray(np.floor(b)).astype(np.int64)
    n = (a * 374761393 + b * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def noise(x, y, scale, seed):
    x, y = np.asarray(x) / scale, np.asarray(y) / scale
    i, j = np.floor(x), np.floor(y)
    f, g = x - i, y - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    top = rnd(i, j, seed) * (1 - f) + rnd(i + 1, j, seed) * f
    bottom = rnd(i, j + 1, seed) * (1 - f) + rnd(i + 1, j + 1, seed) * f
    return top * (1 - g) + bottom * g


def pick(t, colours):
    """t from 0 to 1 -> one of the colours."""
    n = len(colours)
    return np.array(colours, float)[np.clip(np.floor(np.asarray(t) * n), 0, n - 1).astype(int)]


def paint(rgb, mask, colour):
    return np.where(np.asarray(mask)[..., None], colour, rgb)


# ---------- textures: (u, v) -> rgb. u runs right, v runs UP from the bottom

def stone(seed, width, ivy=0.0):
    def tex(u, v):
        row = np.floor(v / 7)
        q = u + np.floor(rnd(row, 0, seed) * 13)
        cell = np.floor(q / 13)
        start = cell * 13 + np.floor(rnd(cell, row, seed + 1) * 5) - 2
        cell = np.where(q < start, cell - 1, cell)
        start = cell * 13 + np.floor(rnd(cell, row, seed + 1) * 5) - 2
        lx, lv = q - start, v - row * 7
        rgb = pick(rnd(cell, row, seed + 2), STONES)
        rgb = rgb + (lv == 5)[..., None] * 20 + (lx == 1)[..., None] * 10 - (lv == 1)[..., None] * 16
        speck = rnd(u, v, seed + 5)
        rgb = rgb + ((speck > .93) * 14 - (speck < .07) * 16)[..., None]
        rgb = paint(rgb, (lv == 0) | (lx == 0), (74, 69, 80))
        for edge in (u, width - 1 - u):  # pale corner stones
            long = 7 + 4 * (row % 2)
            rgb = paint(rgb, (edge < long) & (lv > 0), (172, 165, 156))
            rgb = paint(rgb, (edge < long) & (lv == 5), (186, 179, 170))
            rgb = paint(rgb, (edge == long) & (lv > 0), (74, 69, 80))
        if ivy:
            n = noise(u, v, 9, seed + 7) + noise(u, v, 3, seed + 8) * .35
            rgb = paint(rgb, n > 1.22 - ivy + v / 140, pick(rnd(u / 2, v / 2, seed + 9), LEAF[1:5]))
        moss = (v < 3 + noise(u, 0 * u, 7, seed + 3) * 6) & (rnd(u, v, seed + 4) > .5)
        return paint(rgb, moss, (84, 108, 66))
    return tex


def thatch(seed, height):
    def tex(u, v):
        down = height - v + rnd(u / 2, 0, seed) * 4 + noise(u, 0 * u, 14, seed) * 5
        row = np.floor(down / 11)
        l = down - row * 11
        straw = rnd(u, (v + rnd(u, row, seed) * 7) / 6, seed + 1)
        rgb = pick(straw, [(196, 140, 58), (211, 157, 68), (220, 168, 78), (228, 180, 90), (205, 148, 62)])
        rgb = paint(rgb, l < 1.6, (126, 80, 40))
        rgb = paint(rgb, (l >= 1.6) & (l < 3.6), rgb * .84)
        rgb = rgb * (.92 + .16 * noise(u, v, 16, seed + 3))[..., None]
        moss = noise(u, v, 11, seed + 6) + .2 * rnd(u, v, seed) > .95
        return paint(rgb, moss, (128, 134, 62))
    return tex


def slate(seed, colours):
    def tex(u, v):
        row = np.floor(v / 6)
        q = u + (row % 2) * 4
        cell = np.floor(q / 8)
        l, k = v - row * 6, q - cell * 8
        rgb = pick(rnd(cell, row, seed), colours)
        rgb = rgb + (l == 1)[..., None] * 18
        rgb = paint(rgb, (l == 0) | (k == 0), np.array(colours[0]) * .58)
        moss = (noise(u, v, 10, seed + 6) > .86) & (l > 1)
        return paint(rgb, moss, (92, 120, 80))
    return tex


def wood(seed, plank=5, upright=False, bright=1.0):
    def tex(u, v):
        a, b = (u, v) if upright else (v, u)
        p = np.floor(a / plank)
        l = a - p * plank
        rgb = pick(rnd(p, 0, seed), WOOD) * bright
        rgb = rgb * (.92 + .16 * rnd(b / 6, a, seed + 1))[..., None]
        if plank > 3:
            rgb = paint(rgb + (l == plank - 1)[..., None] * 14, l == 0, (66, 42, 34))
        return rgb
    return tex


def goods(kinds, width, seed):
    """Wooden trays with heaps of round goods, one tray per colour."""
    n = len(kinds)

    def tex(u, v):
        k = np.clip(np.floor(u / width * n), 0, n - 1).astype(int)
        lu = u - np.floor(k * width / n)
        base = np.array(kinds, float)[k]
        j = np.floor(v / 4)
        x = u + (j % 2) * 2
        i = np.floor(x / 5)
        dx, dy = x - i * 5 - 2, v - j * 4 - 1.5
        rgb = base * (.82 + .3 * rnd(i, j, seed))[..., None]
        rgb = paint(rgb, dx * dx + dy * dy * 1.4 > 4.6, base * .48)
        rgb = paint(rgb, (dx == -1) & (dy > 0), np.minimum(255, base * 1.1 + 42))
        return paint(rgb, lu < 2, (136, 94, 60))
    return tex


def flat(colour):
    return lambda u, v: np.broadcast_to(np.array(colour, float), u.shape + (3,))


# ---------- drawing

class Sprite:
    """A see-through canvas. The ground line (y = 0) sits `below` pixels above the
    bottom edge, x = 0 is the centre and y goes UP."""

    def __init__(self, width, height, below=4):
        self.w, self.h = width, height + below
        self.rgb = np.zeros((self.h, self.w, 3))
        self.alpha = np.zeros((self.h, self.w), np.uint8)
        px, py = np.meshgrid(np.arange(self.w), np.arange(self.h))
        self.x = px - width // 2
        self.y = height - 1 - py

    def shadow(self, half_width, low=3, shift=3):
        """Soft shadow on the ground at the foot of the piece."""
        m = (self.y < 2) & (self.y >= -low) & (self.x > -half_width + shift) & (self.x < half_width + shift)
        self._shade(m)

    def round_shadow(self, rx, ry, shift=2):
        self._shade(((self.x - shift) / rx) ** 2 + (self.y / ry) ** 2 < 1)

    def _shade(self, mask):
        self.rgb[mask] = (24, 30, 44)
        self.alpha[mask] = 70

    def shape(self, mask, tex, x0=0, y0=0, shade=1.0, outline=True):
        """Fill mask with a texture whose bottom-left corner is at (x0, y0)."""
        if outline:
            m = np.pad(mask, 1)
            grown = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
            ring = grown[1:-1, 1:-1] & ~mask
            self.rgb[ring] = INK
            self.alpha[ring] = 255
        colours = tex(self.x - x0, self.y - y0) * shade
        self.rgb[mask] = colours[mask]
        self.alpha[mask] = 255

    def rect(self, x0, y0, w, h, tex, shade=1.0, outline=True):
        self.shape(self.box(x0, y0, w, h), tex, x0, y0, shade, outline)

    def box(self, x0, y0, w, h):
        return (self.x >= x0) & (self.x < x0 + w) & (self.y >= y0) & (self.y < y0 + h)

    def darken(self, mask, amount=.72):
        m = mask & (self.alpha == 255)
        self.rgb[m] = self.rgb[m] * amount

    def save(self, name):
        out = np.dstack([np.clip(self.rgb, 0, 255).astype(np.uint8), self.alpha])
        Image.fromarray(out).save(os.path.join(OBJECTS, name + ".png"))


def door(s, cx, w=16, h=27):
    def arch(e):
        a = s.x - cx + .5
        straight = h - w / 2
        return (s.y >= 0) & (np.abs(a) < w / 2 + e) & (
            (s.y < straight) | (a ** 2 + (s.y - straight) ** 2 < (w / 2 + e) ** 2))

    def surround(u, v):
        angle = np.floor(np.arctan2(v - (h - w / 2), u) * 4)
        block = np.where(v < h - w / 2, np.floor(v / 6), angle + 20)
        return pick(rnd(block, u > 0, 5), [(168, 160, 150), (182, 174, 162), (156, 148, 142)])

    def planks(u, v):
        p = np.floor(u / 4)
        rgb = pick(rnd(p, 3, 9), [(122, 76, 46), (136, 87, 52), (112, 68, 42)])
        rgb = paint(rgb, u - p * 4 == 0, (74, 44, 32))
        rgb = paint(rgb, (np.abs(v - 7) < 1) | (np.abs(v - 18) < 1), (66, 64, 76))
        return paint(rgb, (np.abs(u - 12) < 1) & (np.abs(v - 12) < 1), (236, 192, 92))

    s.shape(arch(4), surround, cx, 0)
    s.shape(arch(0), planks, cx - w // 2, 0)
    s.rect(cx - w // 2 - 3, -2, w + 6, 3, flat((150, 146, 148)))


def window(s, cx, y0, w=12, h=12, flowers=True):
    x0 = cx - w // 2
    s.rect(x0 - 2, y0 - 2, w + 4, h + 4, flat((132, 88, 56)))

    def pane(u, v):
        rgb = np.where(((u - v) < 1)[..., None], (250, 206, 112), (228, 168, 80)).astype(float)
        cross = (u == w // 2) | (u == w // 2 - 1) | (v == h // 2)
        return paint(rgb, cross, (92, 58, 42))
    s.rect(x0, y0, w, h, pane, outline=False)
    if flowers:
        s.rect(x0 - 3, y0 - 6, w + 6, 4, flat((112, 72, 46)))
        t = rnd(s.x / 2, s.y / 2, 77 + cx)
        bloom = s.box(x0 - 3, y0 - 3, w + 6, 4) & (t > .2)
        colours = [(60, 100, 54), (70, 118, 58), (214, 96, 104), (240, 206, 110), (236, 226, 232)]
        s.shape(bloom, lambda u, v: pick(rnd(s.x / 2, s.y / 2, 77 + cx), colours), outline=False)


def side_roof(s, cx, y0, w, h, tex, slant=5):
    """Roof whose ridge runs left to right: we see its front slope."""
    t = (s.y - y0) / h
    half = w / 2 - slant * t
    m = (s.y >= y0) & (s.y < y0 + h) & (np.abs(s.x - cx + .5) < half)
    s.shape(m, tex, cx - w // 2, y0)
    s.darken(m & (s.y < y0 + 3), .78)                      # thick eave
    s.darken(m & (s.x > cx + half - 4), .85)
    s.rect(cx - w // 2 + slant - 1, y0 + h - 2, w - 2 * slant + 2, 4,
           lambda u, v: paint(tex(u, v * 0 + 4) * 1.1, u % 9 == 0, (84, 54, 40)))


def front_roof(s, cx, y0, w, rise, depth, wall_tex, roof_tex, base):
    """Roof whose ridge points at us: a stone gable with a slope on each side."""
    a = np.abs(s.x - cx + .5)
    edge = y0 + rise * (1 - a / (w / 2))                   # height of the roof edge
    inside = a < w / 2
    slope = inside & (s.y >= edge) & (s.y < edge + depth)
    s.shape(slope, roof_tex, cx - w // 2, y0)
    s.darken(slope & (s.x >= cx), .8)
    s.shape(slope & (a < 2), flat(np.array(roof_tex(np.zeros((1, 1)) + 3, np.zeros((1, 1)) + 3)[0, 0]) * 1.05),
            outline=False)
    gable = (a < w / 2 - 5) & (s.y >= base) & (s.y < edge)
    s.shape(gable, wall_tex, cx - w // 2 + 5, 0, outline=False)
    board = inside & (s.y >= edge - 3) & (s.y < edge + 1)
    s.shape(board, wood(3, 99))
    s.darken(gable & (s.y >= edge - 6) & (s.y < edge - 4), .7)


def chimney(s, cx, y0, h):
    s.rect(cx - 6, y0, 12, h, stone(40, 99))
    s.darken(s.box(cx + 3, y0, 3, h), .8)
    s.rect(cx - 7, y0 + h, 14, 4, flat((168, 160, 152)))
    s.rect(cx - 4, y0 + h + 2, 8, 2, flat((36, 30, 38)), outline=False)


def wall(s, cx, w, h, seed, ivy=0.0):
    s.rect(cx - w // 2, 0, w, h, stone(seed, w, ivy))


def bakery():
    s = Sprite(112, 112)
    s.shadow(44)
    wall(s, 0, 88, 40, 100, .38)
    side_roof(s, 0, 36, 102, 44, thatch(3, 44))
    s.darken(s.box(-44, 32, 88, 3), .6)
    chimney(s, 28, 62, 28)
    door(s, 0)
    window(s, -28, 14)
    window(s, 28, 14)
    s.save("house_thatch")


def smithy():
    s = Sprite(104, 104)
    s.shadow(40)
    wall(s, 0, 80, 40, 130, .30)
    roof = slate(5, BLUE_SLATE)
    side_roof(s, 0, 36, 94, 40, roof)
    s.darken(s.box(-40, 32, 80, 3), .6)
    front_roof(s, 0, 44, 36, 20, 16, stone(133, 26), roof, 40)
    window(s, 0, 45, 8, 8, flowers=False)
    door(s, 0)
    window(s, -26, 14)
    window(s, 26, 14)
    s.save("house_blue")


def inn():
    s = Sprite(136, 128)
    s.shadow(58)
    wall(s, 0, 116, 42, 160, .34)
    straw = thatch(7, 46)
    side_roof(s, 0, 38, 130, 46, straw)
    s.darken(s.box(-58, 34, 116, 3), .6)
    chimney(s, 42, 66, 32)
    s.rect(-54, 0, 56, 44, stone(171, 56, .2))
    front_roof(s, -26, 38, 68, 34, 22, stone(171, 58), straw, 38)
    window(s, -26, 44, 12, 12)
    door(s, -26, 18, 29)
    window(s, 20, 14)
    window(s, 44, 14)
    s.save("house_inn")


def cottage(name, seed, tiles, ivy, flip):
    s = Sprite(88, 104)
    s.shadow(35)
    wall(s, 0, 70, 36, seed, ivy)
    front_roof(s, 0, 30, 84, 34, 26, stone(seed, 74, ivy), tiles, 30)
    window(s, 0, 42, 10, 10, flowers=False)
    door(s, -12 * flip)
    window(s, 17 * flip, 13)
    s.save(name)


def stall(name, stripe, stripe2, kinds, seed):
    s = Sprite(72, 64)
    s.shadow(30)
    # Back posts and back shelf, in the shade of the awning
    s.rect(-26, 0, 52, 36, wood(seed, 5), .55)
    s.rect(-26, 25, 52, 7, goods(kinds[::-1], 52, seed + 4), .8)
    # Counter: a tilted tray of goods with a plank front
    s.rect(-27, 0, 54, 12, wood(seed + 5, 6))
    s.rect(-27, 12, 54, 10, goods(kinds, 54, seed + 7))
    for x in (-30, 27):
        s.rect(x, 0, 4, 38, wood(seed + 1, 99, True, 1.05))
    # Striped awning with a scalloped edge
    width, stripe_w = 70, 10
    a = s.x + width // 2
    k = np.floor(a / stripe_w)
    l = a - k * stripe_w
    inside = (a >= 0) & (a < width)
    top = 36 + 22
    taper = np.clip((s.y - 38) / 20, 0, 1) * 5
    cloth = inside & (np.abs(s.x + .5) < width / 2 - taper) & (s.y >= 38) & (s.y < top)
    scallop = inside & (s.y < 38) & (s.y >= 33 + np.where((l == 0) | (l == stripe_w - 1), 2, (l == 1) | (l == stripe_w - 2)))

    def fabric(u, v):
        rgb = np.where((k % 2 == 0)[..., None], stripe, stripe2).astype(float)
        rgb = rgb * (1 + .07 * np.sin(l / stripe_w * np.pi))[..., None]
        rgb = paint(rgb, l == 0, rgb * .86)
        return rgb * (.97 + .06 * rnd(s.x, s.y / 3, seed))[..., None]
    s.shape(cloth | scallop, fabric)
    s.darken(scallop, .84)
    s.darken(cloth & (s.y >= top - 7), .86)                # the back slope
    ridge = cloth & (s.y == top - 8)
    s.rgb[ridge] = np.minimum(255, s.rgb[ridge] * 1.12 + 10)
    s.darken(s.box(-26, 29, 52, 4) & ~scallop, .75)
    s.save(name)


def foliage(s, cx, cy, r, colours, seed, squash=.82):
    dx, dy = (s.x - cx) / r, (s.y - cy) / (r * squash)
    angle = np.arctan2(dy, dx)
    q = dx * dx + dy * dy
    m = q <= (1 - .06 * np.abs(np.sin(angle * 5.5 + seed))) ** 2
    row = (-s.y + 3 * np.sin((s.x + seed * 5) * .55)) / 6
    l = row - np.floor(row)
    light = .62 - .5 * dx + .62 * dy - .25 * q
    level = light * 3.3 + noise(s.x, s.y, 6, seed) * 1.5 + .3 + np.where(l < .25, .7, np.where(l > .86, -.8, 0))
    s.shape(m, lambda u, v: np.array(colours, float)[np.clip(level, 0, 5).astype(int)])
    return m


def blossom_tree():
    s = Sprite(60, 92)
    s.shadow(26)
    s.rect(-26, 0, 52, 9, stone(500, 52))
    s.rect(-26, 9, 52, 17, flat((170, 163, 156)))

    def soil(u, v):
        return pick(rnd(u / 2, v / 2, 6), [(70, 112, 54), (88, 134, 60), (60, 98, 50), (236, 170, 190)])
    s.rect(-22, 12, 44, 11, soil)
    s.darken(s.box(-14, 13, 32, 6), .8)
    s.rect(-4, 15, 8, 34, wood(8, 3, True, .85))
    foliage(s, 0, 64, 27, BLOSSOM, 6)
    s.save("blossom_tree")


def lamp():
    s = Sprite(20, 52)
    s.round_shadow(7, 3)
    s.rect(-1, 0, 3, 36, lambda u, v: np.where((u == 0)[..., None], (92, 88, 104), (58, 54, 68)).astype(float))
    s.rect(-3, 0, 7, 4, flat((74, 70, 84)))
    s.rect(-4, 36, 9, 9, flat((255, 208, 108)))
    s.rect(-1, 38, 3, 5, flat((255, 244, 196)), outline=False)
    s.shape((s.y >= 46) & (s.y < 49) & (np.abs(s.x) < 6 - (s.y - 46) * 1.5), flat((76, 72, 88)))
    s.save("lamp")


def barrel(name, fill=None):
    s = Sprite(24, 24)
    s.round_shadow(10, 4)
    half = 6.2 + 2 * np.sin(np.clip(s.y / 17, 0, 1) * np.pi)
    body = (s.y >= 0) & (s.y < 17) & (np.abs(s.x) <= half)

    def staves(u, v):
        rgb = np.where(((s.x + 12) // 3 % 2 == 0)[..., None], (142, 96, 60), (126, 84, 54)).astype(float)
        rgb = paint(rgb, (s.x + 12) % 3 == 0, rgb * .8)
        rgb = paint(rgb, (s.y == 4) | (s.y == 13), (128, 126, 138))
        rgb = paint(rgb, (s.y == 3) | (s.y == 12), (90, 88, 98))
        return rgb * (1.12 - .45 * np.abs((s.x + 2.5) / 9))[..., None]
    s.shape(body, staves)
    lid = (s.x / 7) ** 2 + ((s.y - 17) / 2.8) ** 2 <= 1
    s.shape(lid, flat((160, 112, 70)))
    inner = (s.x / 5.5) ** 2 + ((s.y - 17) / 1.9) ** 2 <= 1
    s.shape(inner, goods([fill], 99, 3) if fill else flat((104, 68, 46)), -20, 0, outline=False)
    s.save(name)


def crate(name, fill=None):
    s = Sprite(26, 22)
    s.shadow(10, 2, 2)

    def front(u, v):
        edge = (u < 2) | (u >= 18) | (v < 2) | (v >= 9)
        return paint(wood(12, 4)(u, v), edge, (156, 110, 70))
    s.rect(-10, 0, 20, 11, front)
    s.rect(-10, 11, 20, 7, goods([fill], 20, 5) if fill else wood(14, 4, True, 1.15))
    s.save(name)


def sack():
    s = Sprite(18, 17)
    s.round_shadow(7, 3)
    half = np.select([s.y < 1, s.y < 8, s.y < 10, s.y == 10, s.y == 11, s.y < 14], [5, 6, 5, 3, 2, 3], -1)
    m = (s.y >= 0) & (np.abs(s.x) <= half)

    def cloth(u, v):
        rgb = np.where((s.x < -1)[..., None], (216, 188, 140), (196, 170, 126)).astype(float)
        rgb = paint(rgb, s.x > 3, (160, 138, 104))
        return paint(rgb, s.y == 11, (140, 92, 60))
    s.shape(m, cloth)
    s.save("sack")


def pots():
    s = Sprite(30, 18)
    s.round_shadow(12, 3)
    for cx, colour in ((-6, (96, 140, 164)), (7, (204, 122, 82))):
        half = np.select([s.y < 1, s.y < 3, s.y < 7, s.y < 9, s.y == 9, s.y < 12], [3, 4, 5, 4, 2, 3], -1)
        m = (s.y >= 0) & (np.abs(s.x - cx) <= half)
        base = np.array(colour, float)

        def glaze(u, v, base=base, cx=cx):
            d = s.x - cx
            rgb = base * np.where(d < -1, 1.15, np.where(d < 2, 1.0, .78))[..., None]
            return paint(rgb, s.y == 6, rgb * 1.25)
        s.shape(m, glaze)
    s.save("pots")


def bench():
    s = Sprite(44, 18)
    s.shadow(18, 2, 2)
    for x in (-16, 12):
        s.rect(x, 0, 4, 6, wood(2, 99, True, .8))
    s.rect(-19, 5, 38, 3, wood(5, 99, False, .85))
    s.rect(-19, 8, 38, 6, wood(7, 3, False, 1.15))
    s.save("bench")


def bush(name, seed, berries=None):
    s = Sprite(28, 22)
    s.round_shadow(11, 4)
    m = foliage(s, 0, 9, 11, LEAF, seed, .82)
    if berries:
        s.rgb[m & (rnd(s.x, s.y, seed + 3) > .92)] = berries
    s.save(name)


# ---------- paving tiles

def paving():
    """A tile knows which of its 4 corners are paved, so the plaza can have any
    shape. The column is the sum of the paved corners:
        1 = top left, 2 = top right, 4 = bottom left, 8 = bottom right
    Column 0 is empty, 15 is fully paved. Rows 1-3 of column 15 are extra looks.
    Whole stones drop out at the edge, and tiles always agree on shared stones."""
    out = np.zeros((4 * 16, 16 * 16, 4), np.uint8)
    y, x = np.mgrid[0:16, 0:16]
    row = y // 8
    # Row 0 has one stone per tile. Row 1 is shifted half a stone, so its stones
    # are shared with the tiles left and right.
    cx = np.where(row == 0, 8, np.where(x < 8, 0, 16))
    cy = row * 8 + 4
    lx = np.where(row == 0, x, (x + 8) % 16)
    ly = y % 8
    tones = [(136, 136, 143), (128, 129, 138), (147, 146, 151), (140, 136, 138)]
    for look in range(4):
        rgb = np.where((row == 0)[..., None], tones[look], (133, 133, 141)).astype(float)
        rgb += ((ly == 1) | (lx == 1))[..., None] * 12 - ((ly == 7) | (lx == 15))[..., None] * 12
        # The shared stones get the same specks on every tile
        speck = np.where(row == 0, rnd(x, y, 64 + look), rnd(lx, ly, 63))
        rgb += ((speck > .95) * 11 - (speck < .05) * 12)[..., None]
        if look == 1:    # split into two smaller stones
            rgb = paint(rgb, (row == 0) & (x == 7), (92, 90, 102))
            rgb = paint(rgb, (row == 0) & (x == 8), rgb + 12)
        if look == 3:    # cracked
            rgb = paint(rgb, (row == 0) & (np.abs(x - 6 - y // 2) < 1) & (y > 1), rgb * .8)
        mortar = (ly == 0) | (lx == 0)
        rgb = paint(rgb, mortar, (96, 94, 105))
        if look >= 2:    # moss between the stones
            rgb = paint(rgb, mortar & (row == 0) & (rnd(x, y, 70 + look) > .45), (96, 126, 70))
        for mask in range(1, 16):
            if look and mask != 15:
                continue
            c = [bool(mask & b) for b in (1, 2, 4, 8)]
            fx, fy = cx / 16, cy / 16
            paved = (c[0] * (1 - fx) + c[1] * fx) * (1 - fy) + (c[2] * (1 - fx) + c[3] * fx) * fy >= .5
            tile = np.dstack([np.clip(rgb, 0, 255), paved * 255]).astype(np.uint8)
            out[look * 16:look * 16 + 16, mask * 16:mask * 16 + 16] = tile
    Image.fromarray(out).save(os.path.join(TILES, "paving.png"))


def main():
    os.makedirs(OBJECTS, exist_ok=True)
    os.makedirs(TILES, exist_ok=True)
    bakery()
    smithy()
    inn()
    cottage("house_small_blue", 220, slate(11, BLUE_SLATE), .34, 1)
    cottage("house_small_red", 190, slate(9, RED_TILE), .28, -1)
    stall("stall_red", RED, CREAM, [APPLE, LETTUCE, ORANGE], 300)
    stall("stall_blue", BLUE, CREAM, [LETTUCE, TURNIP, LETTUCE], 320)
    stall("stall_crimson", RED, (150, 48, 50), [BREAD, POTATO, EGG], 340)
    stall("stall_gold", GOLD, (244, 212, 128), [ORANGE, EGG, APPLE], 360)
    stall("stall_sky", (92, 150, 204), (226, 226, 220), [TURNIP, (96, 190, 196), APPLE], 380)
    stall("stall_brown", BROWN, TAN, [POTATO, CARROT, LETTUCE], 400)
    stall("stall_purple", PURPLE, CREAM, [(92, 176, 196), (230, 196, 96), (204, 104, 150)], 420)
    blossom_tree()
    lamp()
    barrel("barrel")
    barrel("barrel_apples", APPLE)
    crate("crate")
    crate("crate_lettuce", LETTUCE)
    crate("crate_oranges", ORANGE)
    sack()
    pots()
    bench()
    bush("bush", 60)
    bush("bush_berries", 63, (222, 84, 92))
    paving()


if __name__ == "__main__":
    main()
