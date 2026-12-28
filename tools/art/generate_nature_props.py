"""Generates simple placeholder art for plants, street lamps, the fire pit and the clock.

Run from the repo root:  python3 tools/art/generate_nature_props.py
Writes PNGs into skybloom-game/assets/Placeholders/props/. Needs Pillow.
To use your own art, save over a PNG with the same name and size.
Running this script again overwrites it.
"""

import os
import random

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                       "skybloom-game", "assets", "Placeholders", "props")

LEAF_DK, LEAF, LEAF_LT = (58, 104, 58), (84, 142, 70), (124, 182, 88)
STEM = (76, 126, 62)
IRON_DK, IRON = (44, 42, 56), (74, 72, 90)
STONE_DK, STONE, STONE_LT = (86, 84, 96), (128, 126, 136), (166, 164, 170)
WOOD_DK, WOOD = (78, 48, 34), (118, 76, 48)


def new(w, h):
    img = Image.new("RGBA", (w, h))
    return img, ImageDraw.Draw(img)


def save(img, name):
    img.save(os.path.join(OUT_DIR, name + ".png"))


def bush(name, berries=None):
    img, d = new(26, 20)
    lumps = [(1, 7, 13, 19), (12, 7, 24, 19), (5, 1, 20, 17)]
    for box in lumps:
        d.ellipse(box, fill=LEAF_DK)
    for x0, y0, x1, y1 in lumps:
        d.ellipse((x0 + 1, y0 + 1, x1 - 2, y1 - 4), fill=LEAF)
    rng = random.Random(3)
    for _ in range(26):  # little leaf highlights, more of them near the top
        x, y = rng.randint(3, 21), rng.randint(3, 13)
        if img.getpixel((x, y))[:3] == LEAF:
            d.point([(x, y), (x + 1, y)], fill=LEAF_LT if rng.random() < 0.65 else LEAF_DK)
    if berries:
        for x, y in ((6, 11), (10, 6), (14, 10), (17, 5), (20, 12), (12, 14)):
            d.rectangle((x, y, x + 1, y + 1), fill=berries)
            d.point((x, y), fill=(255, 214, 206))
    save(img, name)


def flowers(name, petal, middle):
    img, d = new(16, 14)
    for x, y in ((3, 5), (8, 2), (12, 6)):
        d.line((x, y, x, 13), fill=STEM)
        d.point((x + 1, 11), fill=LEAF_LT)
        d.point((x - 1, 12), fill=LEAF)
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=petal)
        d.point([(x, y - 2), (x, y + 2), (x - 2, y), (x + 2, y)], fill=petal)
        d.point((x, y), fill=middle)
    save(img, name)


def tall_grass():
    img, d = new(18, 14)
    for i, foot in enumerate(range(2, 16)):
        top = 1 + (i * 5) % 7
        tip = foot + round((foot - 8.5) * 0.35)  # the outer blades lean outward
        d.line((foot, 13, tip, top), fill=(LEAF, LEAF_DK, STEM)[i % 3])
        d.point((tip, top), fill=LEAF_LT)
    save(img, "tall_grass")


def street_lamp():
    img, d = new(14, 42)
    d.rectangle((4, 38, 9, 41), fill=IRON_DK)       # foot
    d.rectangle((6, 14, 7, 38), fill=IRON)          # pole
    d.line((7, 14, 7, 38), fill=IRON_DK)
    d.rectangle((4, 13, 9, 14), fill=IRON_DK)       # lantern
    d.rectangle((3, 5, 10, 12), fill=(255, 214, 120))
    d.rectangle((5, 7, 8, 11), fill=(255, 244, 196))
    d.line((3, 5, 3, 12), fill=IRON_DK)
    d.line((10, 5, 10, 12), fill=IRON_DK)
    d.rectangle((2, 3, 11, 4), fill=IRON_DK)
    d.rectangle((4, 1, 9, 2), fill=IRON)
    d.point((6, 0), fill=IRON_DK)
    d.point((7, 0), fill=IRON_DK)
    save(img, "street_lamp")


def fire_pit():
    img, d = new(36, 22)
    d.ellipse((3, 4, 32, 19), fill=(52, 42, 44))    # ash
    d.line((10, 14, 25, 9), fill=WOOD, width=3)     # crossed logs
    d.line((10, 9, 25, 14), fill=WOOD_DK, width=3)
    stones = [(0, 8), (4, 3), (11, 0), (19, 0), (26, 3), (29, 8), (26, 13), (19, 16), (11, 16), (4, 13)]
    for x, y in stones:
        d.rounded_rectangle((x, y, x + 6, y + 5), 2, fill=STONE, outline=STONE_DK)
        d.line((x + 2, y + 1, x + 4, y + 1), fill=STONE_LT)
    save(img, "fire_pit")


def flames():
    """Four frames side by side, 18x22 each."""
    sheet, _ = new(18 * 4, 22)
    shapes = [((9, 1), (4, 9), (13, 7)), ((7, 3), (3, 7), (14, 9)),
              ((10, 0), (5, 7), (14, 10)), ((8, 2), (4, 10), (13, 5))]
    for i, (tip, left, right) in enumerate(shapes):
        img, d = new(18, 22)
        d.polygon([(2, 18), left, (6, 11), tip, (11, 10), right, (15, 18), (12, 21), (5, 21)], fill=(226, 88, 34))
        mid = (tip[0], tip[1] + 6)
        d.polygon([(4, 18), (5, 13), mid, (12, 12), (13, 18), (11, 20), (6, 20)], fill=(248, 160, 48))
        d.polygon([(6, 19), (tip[0], tip[1] + 11), (11, 19)], fill=(255, 232, 140))
        sheet.paste(img, (18 * i, 0))
    save(sheet, "flames")


def glow():
    """A soft circle of light in a few flat steps, tinted by the scene that uses it."""
    img, d = new(96, 96)
    for radius, alpha in ((47, 22), (37, 40), (26, 62), (15, 92)):
        d.ellipse((48 - radius, 48 - radius, 47 + radius, 47 + radius), fill=(255, 255, 255, alpha))
    save(img, "glow")


def clock_face():
    """The round face only. The hands are drawn by clock_hud.gd."""
    img, d = new(23, 23)
    d.ellipse((0, 0, 22, 22), fill=(43, 24, 16))
    d.ellipse((1, 1, 21, 21), fill=(222, 168, 78))
    d.ellipse((3, 3, 19, 19), fill=(250, 238, 204))
    for x, y in ((11, 4), (18, 11), (11, 18), (4, 11)):
        d.point((x, y), fill=(110, 58, 34))
    save(img, "clock_face")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    bush("bush")
    bush("berry_bush", berries=(206, 62, 84))
    flowers("flowers_red", (222, 84, 92), (255, 224, 130))
    flowers("flowers_blue", (108, 140, 232), (255, 240, 180))
    flowers("flowers_white", (250, 246, 236), (244, 190, 72))
    tall_grass()
    street_lamp()
    fire_pit()
    flames()
    glow()
    clock_face()
