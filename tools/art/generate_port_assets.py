"""Generates the placeholder pixel art for the airship port.

Run from the repo root:  python3 tools/art/generate_port_assets.py
Writes PNGs into skybloom-game/assets/Placeholders/port/, over anything you
painted there. Needs Pillow. Keep the same picture sizes when you replace them.
"""

import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                       "skybloom-game", "assets", "Placeholders", "port")

CLEAR = (0, 0, 0, 0)
OUTLINE = (43, 24, 28, 255)
WOOD = (150, 98, 58, 255)
WOOD_LIGHT = (184, 130, 80, 255)
WOOD_DARK = (104, 64, 42, 255)
BRASS = (214, 164, 72, 255)
BRASS_DARK = (150, 104, 48, 255)
IRON = (92, 96, 112, 255)
IRON_DARK = (62, 64, 80, 255)
CANVAS = (186, 104, 78, 255)
CANVAS_LIGHT = (212, 138, 104, 255)
CANVAS_DARK = (142, 74, 64, 255)
CLOTH = (222, 204, 164, 255)
GLASS = (150, 214, 226, 255)
DARK = (34, 24, 32, 255)


def picture(name, width, height, paint):
    """paint() draws the colors, the dark outline is added around them."""
    image = Image.new("RGBA", (width, height), CLEAR)
    paint(ImageDraw.Draw(image), image)
    mask = image.getchannel("A")
    result = Image.new("RGBA", image.size, CLEAR)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        moved = Image.new("L", image.size)
        moved.paste(mask, (dx, dy))
        result.paste(OUTLINE, (0, 0), moved)
    result.alpha_composite(image)
    result.save(os.path.join(OUT_DIR, name + ".png"))


def balloon(image):
    """The long balloon that carries the ship."""
    shape = Image.new("L", image.size)
    ImageDraw.Draw(shape).ellipse([8, 4, 166, 62], fill=255)
    colors = Image.new("RGBA", image.size, CANVAS)
    d = ImageDraw.Draw(colors)
    d.ellipse([0, -22, 174, 34], fill=CANVAS_LIGHT)
    d.rectangle([0, 46, 176, 70], fill=CANVAS_DARK)
    for x, bend in ((40, 10), (64, 5), (88, 0), (112, -5), (136, -10)):  # seams
        d.line([(x + bend, 2), (x, 33), (x + bend, 64)], fill=CANVAS_DARK)
    d.rectangle([0, 30, 176, 36], fill=BRASS)  # a brass belt with bolts
    d.line([0, 36, 176, 36], fill=BRASS_DARK)
    for x in range(14, 170, 10):
        d.point((x, 33), fill=BRASS_DARK)
    d.rectangle([0, 0, 22, 70], fill=BRASS)  # caps on both ends
    d.rectangle([154, 0, 176, 70], fill=BRASS)
    d.line([22, 0, 22, 70], fill=BRASS_DARK)
    d.line([154, 0, 154, 70], fill=BRASS_DARK)
    image.paste(colors, (0, 0), shape)


def airship(d, image):
    # Tail fins, behind the balloon
    d.polygon([(6, 8), (30, 18), (30, 28), (4, 26)], fill=CANVAS_DARK)
    d.polygon([(4, 42), (30, 40), (30, 50), (6, 60)], fill=CANVAS_DARK)
    balloon(image)

    for top, bottom in ((40, 34), (64, 62), (112, 114), (136, 146)):  # ropes
        d.line([top, 60, bottom, 100], fill=WOOD_DARK)

    # Smokestack and boiler
    d.rectangle([54, 82, 60, 104], fill=IRON)
    d.rectangle([52, 80, 62, 83], fill=IRON_DARK)
    d.rectangle([64, 90, 80, 106], fill=BRASS)
    d.line([64, 98, 80, 98], fill=BRASS_DARK)
    d.ellipse([68, 92, 75, 99], fill=CLOTH)
    d.line([71, 95, 73, 93], fill=DARK)

    # Cabin at the back
    d.rectangle([28, 88, 50, 108], fill=WOOD_LIGHT)
    d.rectangle([26, 85, 52, 88], fill=CANVAS_DARK)
    d.rectangle([32, 92, 37, 98], fill=GLASS)
    d.rectangle([42, 92, 47, 98], fill=GLASS)

    # Hull: high at the front, like an old ship
    d.polygon([(20, 106), (140, 106), (160, 98), (150, 122), (132, 140), (40, 140), (26, 128)], fill=WOOD)
    d.polygon([(33, 134), (138, 134), (132, 140), (40, 140)], fill=WOOD_DARK)
    for y in (116, 122, 128):
        left = 20 + (y - 106) // 3
        d.line([left, y, 152 - (y - 116), y], fill=WOOD_DARK)
    d.line([20, 106, 140, 106], fill=BRASS)
    d.line([140, 106, 160, 98], fill=BRASS)
    d.line([20, 107, 140, 107], fill=BRASS_DARK)

    # Railing
    for x in range(84, 144, 8):
        d.line([x, 100, x, 105], fill=WOOD_DARK)
    d.line([82, 100, 142, 100], fill=WOOD_LIGHT)
    d.line([142, 100, 158, 94], fill=WOOD_LIGHT)

    for x in (44, 60, 112, 128):  # portholes
        d.ellipse([x - 4, 113, x + 4, 121], fill=BRASS)
        d.ellipse([x - 2, 115, x + 2, 119], fill=GLASS)

    # The hatch the bridge comes out of, in the middle of the picture
    d.rectangle([78, 110, 97, 135], fill=BRASS)
    d.rectangle([80, 112, 95, 135], fill=DARK)


def propeller(d, image):
    """Four pictures of 12x36 next to each other, one turn."""
    for frame, half in enumerate((15, 10, 4, 10)):
        x = frame * 12 + 5
        d.rectangle([x - 1, 17 - half, x + 1, 17 + half], fill=BRASS)
        d.rectangle([x - 2, 14, x + 3, 20], fill=IRON)


def crate_at(d, x, y, w, h, label=None):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=WOOD)
    d.line([x + 2, y + h - 3, x + w - 3, y + 2], fill=WOOD_LIGHT, width=2)
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=WOOD_DARK)
    d.rectangle([x, y, x + w - 1, y + 2], fill=WOOD_LIGHT)
    if label:
        d.rectangle([x + 4, y + 6, x + 9, y + 10], fill=label)


def crate(d, _image):
    crate_at(d, 1, 1, 18, 18)


def crate_stack(d, _image):
    crate_at(d, 1, 19, 18, 18, CLOTH)
    crate_at(d, 20, 19, 18, 18)
    crate_at(d, 9, 1, 18, 18, CANVAS_LIGHT)


def barrel(d, _image):
    d.rounded_rectangle([1, 1, 14, 18], 3, fill=WOOD)
    d.line([5, 2, 5, 17], fill=WOOD_LIGHT)
    d.line([10, 2, 10, 17], fill=WOOD_DARK)
    d.line([1, 5, 14, 5], fill=IRON)
    d.line([1, 14, 14, 14], fill=IRON)


def sacks(d, _image):
    d.ellipse([1, 6, 14, 17], fill=CLOTH)
    d.ellipse([13, 6, 26, 17], fill=(200, 180, 138, 255))
    d.ellipse([7, 1, 20, 12], fill=CLOTH)
    d.line([11, 2, 16, 2], fill=WOOD_DARK)


def mooring_post(d, _image):
    d.rectangle([2, 3, 7, 16], fill=WOOD_DARK)
    d.rectangle([1, 1, 8, 4], fill=WOOD)
    d.rectangle([1, 8, 8, 10], fill=CLOTH)


def cargo_crane(d, _image):
    d.rectangle([4, 66, 24, 73], fill=IRON_DARK)
    d.rectangle([10, 14, 17, 66], fill=WOOD)
    d.line([12, 14, 12, 66], fill=WOOD_LIGHT)
    d.line([16, 40, 46, 11], fill=WOOD_DARK, width=3)
    d.rectangle([4, 8, 58, 13], fill=WOOD)
    d.line([4, 8, 58, 8], fill=WOOD_LIGHT)
    d.ellipse([7, 4, 20, 17], fill=BRASS)
    d.ellipse([11, 8, 16, 13], fill=IRON)
    d.line([54, 14, 54, 26], fill=CLOTH)
    d.line([54, 26, 47, 32], fill=CLOTH)
    d.line([54, 26, 61, 32], fill=CLOTH)
    crate_at(d, 45, 32, 18, 16)


def skiff(d, _image):
    """A little one-person flying boat."""
    d.line([24, 4, 24, 38], fill=WOOD_DARK, width=2)
    d.polygon([(27, 5), (44, 30), (27, 30)], fill=CLOTH)
    d.polygon([(21, 10), (21, 30), (9, 30)], fill=CANVAS_LIGHT)
    d.polygon([(2, 35), (47, 35), (40, 46), (10, 46)], fill=WOOD)
    d.line([2, 35, 47, 35], fill=BRASS)
    d.line([6, 40, 44, 40], fill=WOOD_DARK)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    picture("airship", 176, 142, airship)
    picture("propeller", 48, 36, propeller)
    picture("crate", 20, 20, crate)
    picture("crate_stack", 40, 38, crate_stack)
    picture("barrel", 16, 20, barrel)
    picture("sacks", 28, 19, sacks)
    picture("mooring_post", 10, 18, mooring_post)
    picture("cargo_crane", 66, 75, cargo_crane)
    picture("skiff", 50, 48, skiff)


if __name__ == "__main__":
    main()
