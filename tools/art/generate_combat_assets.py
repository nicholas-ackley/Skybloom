"""Generates the placeholder pixel art for combat: weapons, wind, slime, hearts.

Run from the repo root:  python3 tools/art/generate_combat_assets.py
Writes PNGs into skybloom-game/assets/Combat/. Needs Pillow.
Swap any of them for hand-drawn art, keeping the same frame sizes.
Everything is drawn pointing RIGHT; the game rotates it to face the attack.
"""

import math
import os

from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game", "assets", "Combat")

PALETTE = {
    ".": (0, 0, 0, 0),
    "k": (43, 24, 28, 255),      # outline
    "w": (244, 248, 252, 255),   # bright steel
    "s": (182, 198, 214, 255),   # steel
    "d": (122, 140, 164, 255),   # dark steel
    "g": (236, 186, 82, 255),    # gold
    "G": (170, 112, 44, 255),    # dark gold
    "b": (146, 92, 50, 255),     # wood
    "B": (98, 58, 34, 255),      # dark wood
    "f": (246, 206, 160, 255),   # skin
    "v": (74, 140, 66, 255),     # green sleeve
    "t": (232, 226, 206, 255),   # string
    "r": (206, 58, 66, 255),     # red
    "R": (146, 34, 52, 255),     # dark red
    "p": (255, 164, 160, 255),   # pink shine
    "e": (74, 52, 58, 255),      # empty heart
    "1": (92, 62, 150, 255),     # slime, dark
    "2": (138, 98, 206, 255),    # slime
    "3": (186, 152, 240, 255),   # slime, light
}


def from_rows(rows):
    img = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (y, row)
        for x, c in enumerate(row):
            img.putpixel((x, y), PALETTE[c])
    return img


def sheet(frames):
    w, h = frames[0].size
    img = Image.new("RGBA", (w * len(frames), h))
    for i, frame in enumerate(frames):
        img.paste(frame, (i * w, 0))
    return img


def save(img, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(os.path.join(OUT_DIR, name))


SWORD_ICON = [
    "............kkk.",
    "...........kwwk.",
    "..........kwwsk.",
    ".........kwwsk..",
    "........kwwsk...",
    ".......kwwsk....",
    "......kwwsk.....",
    ".kk..kwwsk......",
    ".kgkkwwsk.......",
    "..kgkwsk........",
    "...kggk.........",
    "..kbkggk........",
    ".kbBk.kgk.......",
    "kgBk...kk.......",
    "kGk.............",
    ".k..............",
]

# The sleeve and fist are part of the picture so the arm swings with the blade.
# The shoulder (what it rotates around) is at the left edge, middle row.
SWORD_HELD = [
    ".......kk...................",
    ".......kgk..................",
    "kkkkkkkkgkkkkkkkkkkkkkkkk...",
    "kvvfffBfgwwwwwwwwwwwwwwwwkk.",
    "kvvfffbfgsssssssssssssssswwk",
    "kkkkkkkkgddddddddddddddddkk.",
    ".......kgkkkkkkkkkkkkkkkk...",
    ".......kk...................",
]

ARROW = [
    "kk.........kk..",
    "krkkkkkkkkkkwk.",
    ".krbbbbbbbbkswk",
    "krkkkkkkkkkkwk.",
    "kk.........kk..",
]

HEART = [
    ".kkk.kkk.",
    "krrrkrrrk",
    "krprrrrrk",
    "krrrrrrRk",
    ".krrrrRk.",
    "..krrRk..",
    "...kRk...",
    "....k....",
]


def bow_icon():
    """16x16 bow, curving toward the top right, string across the diagonal."""
    img = Image.new("RGBA", (16, 16))
    wood = {}
    for step in range(200):
        a = math.radians(-108 + 126 * step / 199)
        for r, c in ((9, "b"), (8, "B")):
            wood[(round(4.5 + math.cos(a) * r), round(10.5 + math.sin(a) * r))] = c
    for (x, y) in wood:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < 16 and 0 <= y + dy < 16:
                img.putpixel((x + dx, y + dy), PALETTE["k"])
    for i in range(3, 13):
        img.putpixel((i - 1, i), PALETTE["t"])
    for (x, y), c in wood.items():
        if 0 <= x < 16 and 0 <= y < 16:
            img.putpixel((x, y), PALETTE["g" if abs(x + 15 - y - 21) < 2 and abs(x - 11) < 2 else c])
    return img


def bow_held(pull, nocked=True):
    """Bow pointing right, string pulled back by `pull` pixels, with an arrow on it if nocked."""
    w, h = 28, 23
    img = Image.new("RGBA", (w, h))
    mid = h // 2
    limb = {}
    for y in range(1, h - 1):
        t = abs(y - mid) / (mid - 1)
        limb[y] = round(17 - 6 * t * t - 3 * t * pull / 9)  # bends more the further it's pulled
    for y, x in limb.items():  # wooden limb with an outline
        for dx, c in ((-1, "k"), (0, "b"), (1, "B"), (2, "k")):
            img.putpixel((x + dx, y), PALETTE[c])
    for y in (0, h - 1):
        for dx in range(3):
            img.putpixel((limb[1] - 1 + dx, y), PALETTE["k"])
    back = 10 - pull
    for y in range(1, h - 1):  # string: straight, or a V when pulled
        t = abs(y - mid) / (mid - 1)
        img.putpixel((round(back + (limb[1] - 1 - back) * t), y), PALETTE["t"])
    for dy in (-1, 0, 1):  # the hand holding it
        img.putpixel((17, mid + dy), PALETTE["f"])
        img.putpixel((18, mid + dy), PALETTE["f"])
    if nocked:  # the whole arrow slides back with the string
        tip = back + 16
        for x in range(back, tip):
            img.putpixel((x, mid), PALETTE["b"])
        for dy in (-1, 1):
            img.putpixel((back, mid + dy), PALETTE["r"])
            img.putpixel((back + 1, mid + dy), PALETTE["r"])
            img.putpixel((tip - 1, mid + dy), PALETTE["s"])
        img.putpixel((tip, mid), PALETTE["w"])
        img.putpixel((tip + 1, mid), PALETTE["w"])
        for dy in (-1, 0, 1):  # fingers on the string
            img.putpixel((back - 1, mid + dy), PALETTE["f"])
    return img


WIND_CORE = (255, 255, 255)
WIND_MID = (206, 240, 246)
WIND_EDGE = (134, 206, 222)


def slash_frame(tail, lead, thickness, alpha):
    """A crescent from angle `tail` to `lead` (degrees, 0 = right), fattest near the lead."""
    size, outer = 72, 33
    img = Image.new("RGBA", (size, size))
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = math.degrees(math.atan2(dy, dx))
            if r > outer or not tail <= a <= lead:
                continue
            t = (a - tail) / (lead - tail)
            thick = thickness * math.sin(math.pi * min(1.0, t ** 1.4 * 0.96 + 0.02))
            depth = outer - r
            if depth > thick:
                continue
            k = depth / max(thick, 0.01)
            if t < 0.35 and (x + y) % 2:  # dithered tail
                continue
            rgb = WIND_EDGE if k > 0.72 else WIND_MID if k > 0.4 else WIND_CORE
            img.putpixel((x, y), rgb + (alpha,))
    return img


def gust_frame(i, count):
    """Curved streaks of wind flying right, breaking apart over time, with leaves in it."""
    w, h = 48, 56
    img = Image.new("RGBA", (w, h))
    age = i / (count - 1)
    mid = (h - 1) / 2

    def put(x, y, rgb, alpha):
        x, y = round(x), round(y)
        if 0 <= x < w and 0 <= y < h and alpha > 0:
            img.putpixel((x, y), rgb + (alpha,))

    # Bow-wave: nested arcs, the front one longest and brightest
    for n, (front, half, thick, rgb) in enumerate((
            (42, 24, 6, WIND_CORE), (33, 18, 4, WIND_MID), (25, 12, 3, WIND_EDGE))):
        half = half * (0.7 + 0.3 * min(1, age * 2.5))
        for step in range(int(-half * 2), int(half * 2) + 1):
            dy = step / 2
            t = abs(dy) / half
            if math.sin(dy * 0.55 + n * 2.1 + i * 0.6) < age * 2.0 - 1.4:
                continue  # gaps open as it fades
            for k in range(max(1, round(thick * (1 - t) * (1.15 - age)))):
                put(front - 15 * t * t - k, mid + dy, rgb, int(250 * (1 - age * 0.55)))
    # Trailing speed lines
    for n, (dy, x0, length) in enumerate(((-15, 10, 13), (-7, 2, 16), (0, 0, 20), (8, 4, 15), (16, 11, 12))):
        length *= 1 - age * 0.75
        for x in range(int(length)):
            bend = math.sin((x + i * 3 + n * 4) * 0.35) * 1.2
            put(x0 + age * 10 + x, mid + dy * (1 + age * 0.25) + bend,
                WIND_MID if n % 2 else WIND_CORE, int(210 * (1 - age * 0.6)))
    # Leaves caught in the wind
    for n, (x, dy) in enumerate(((20, -12), (30, 5), (14, 12), (24, -3))):
        lx = x + i * 2.5
        ly = mid + dy + math.sin(i * 1.3 + n * 2) * 3
        put(lx, ly, (98, 158, 70), 255)
        put(lx + 1, ly - (i + n) % 2, (142, 196, 92), 255)
    return img


def slime_frame(width, height, blink=False):
    """A blob sitting on the bottom of a 24x20 frame."""
    w, h = 24, 20
    img = Image.new("RGBA", (w, h))
    cx, base = (w - 1) / 2, h - 1
    inside = set()
    for y in range(h):
        for x in range(w):
            up = (base - y) / height
            if 0 <= up <= 1:
                half = width / 2 * math.sqrt(max(0, 1 - up ** 2.4)) * (0.93 if y == base else 1)
                if abs(x - cx) <= half:
                    inside.add((x, y))
    for (x, y) in inside:
        edge = any((x + a, y + b) not in inside for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        up = (base - y) / height
        c = "k" if edge else "3" if up > 0.72 else "1" if up < 0.25 else "2"
        img.putpixel((x, y), PALETTE[c])
    top = round(base - height)
    img.putpixel((8, top + 3), PALETTE["w"])  # shine
    img.putpixel((9, top + 3), PALETTE["w"])
    eye_y = round(base - height * 0.5)
    for ex in (8, 15):
        for dy in ([1] if blink else [0, 1, 2]):
            img.putpixel((ex, eye_y + dy), PALETTE["k"])
        if blink:
            img.putpixel((ex + (1 if ex == 8 else -1), eye_y + 1), PALETTE["k"])
    return img


def splat_frame(i):
    """The slime bursting into droplets."""
    img = Image.new("RGBA", (24, 20))
    for n in range(9):
        a = math.pi * (n / 8)
        dist = 3 + i * 3.5
        x = 10 + math.cos(a) * dist
        y = 15 - math.sin(a) * dist * 0.8 + i * i * 0.6
        size = (6, 3, 2)[i] if n % 2 else (4, 3, 1)[i]
        for a2 in range(max(size, 1)):
            for b2 in range(max(size, 1)):
                px, py = int(x + a2), int(y + b2)
                if 0 <= px < 24 and 0 <= py < 20:
                    img.putpixel((px, py), PALETTE["3" if a2 + b2 == 0 else "2"])
    return img


def main():
    save(from_rows(SWORD_ICON), "sword_icon.png")
    save(bow_icon(), "bow_icon.png")
    save(from_rows(SWORD_HELD), "sword_held.png")
    save(from_rows(ARROW), "arrow.png")
    empty = [row.translate(str.maketrans("rRp", "eee")) for row in HEART]
    save(sheet([from_rows(HEART), from_rows(empty)]), "hearts.png")
    save(sheet([
        bow_held(0, nocked=False),                                  # 0 just shot
        bow_held(1), bow_held(3), bow_held(5), bow_held(7), bow_held(9),  # 1-5 pulled further and further
    ]), "bow_held.png")
    save(sheet([
        slash_frame(-115, -40, 9, 255),
        slash_frame(-105, 35, 13, 255),
        slash_frame(-80, 85, 12, 255),
        slash_frame(-35, 95, 9, 230),
        slash_frame(5, 98, 6, 190),
        slash_frame(45, 100, 3, 140),
    ]), "slash.png")
    save(sheet([gust_frame(i, 7) for i in range(7)]), "gust.png")
    save(sheet([
        slime_frame(18, 13),              # 0 resting
        slime_frame(21, 10),              # 1 squashed, about to jump
        slime_frame(15, 17),              # 2 in the air
        slime_frame(20, 11, blink=True),  # 3 hurt
        splat_frame(0), splat_frame(1), splat_frame(2),
    ]), "slime.png")


if __name__ == "__main__":
    main()
