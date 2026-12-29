"""Generates the placeholder pixel art for the map screen and the notes book.

Run from the repo root:  python3 tools/art/generate_map_assets.py
Writes PNGs into skybloom-game/assets/Placeholders/map/, over anything you
painted there. Needs Pillow. Keep the same picture sizes when you replace them.
"""

import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                       "skybloom-game", "assets", "Placeholders", "map")

OUTLINE = (43, 24, 28, 255)
WOOD = (134, 84, 50, 255)
WOOD_DARK = (92, 54, 36, 255)
STONE = (150, 146, 158, 255)
STONE_DARK = (98, 96, 112, 255)
PAPER = (240, 224, 184, 255)
PAPER_DARK = (214, 190, 144, 255)
RED = (196, 72, 60, 255)
GREEN = (98, 160, 82, 255)
BLUE = (92, 150, 200, 255)
YELLOW = (240, 194, 72, 255)
PURPLE = (142, 92, 176, 255)
PINK = (214, 128, 170, 255)
WHITE = (246, 242, 232, 255)
SKIN = (245, 204, 166, 255)


def save(image, name):
    image.save(os.path.join(OUT_DIR, name + ".png"))


def icon(name, paint):
    """A 16x16 picture. paint() draws the colors, the dark outline is added around them."""
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    paint(ImageDraw.Draw(image))
    result = image.copy()
    for y in range(16):
        for x in range(16):
            if image.getpixel((x, y))[3]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < 16 and 0 <= ny < 16 and image.getpixel((nx, ny))[3]:
                    result.putpixel((x, y), OUTLINE)
                    break
    save(result, name)


def house(roof):
    def paint(d):
        d.polygon([(8, 1), (14, 7), (2, 7), (7, 1)], fill=roof)
        d.rectangle([3, 8, 12, 14], fill=PAPER)
        d.rectangle([6, 10, 9, 14], fill=WOOD_DARK)
    return paint


def inn(d):  # a bed
    d.rectangle([1, 4, 2, 13], fill=WOOD)
    d.rectangle([13, 8, 14, 13], fill=WOOD)
    d.rectangle([3, 9, 12, 11], fill=RED)
    d.rectangle([3, 7, 6, 9], fill=WHITE)


def bar(d):  # a mug
    d.rectangle([3, 5, 10, 14], fill=YELLOW)
    d.rectangle([3, 2, 10, 5], fill=WHITE)
    d.rectangle([11, 6, 13, 11], outline=WOOD)


def blacksmith(d):  # an anvil
    d.rectangle([1, 4, 14, 6], fill=STONE)
    d.rectangle([4, 7, 12, 8], fill=STONE)
    d.rectangle([6, 9, 10, 11], fill=STONE_DARK)
    d.rectangle([3, 12, 13, 14], fill=STONE_DARK)


def clothing(d):  # a shirt
    d.polygon([(4, 2), (11, 2), (14, 6), (12, 8), (3, 8), (1, 6)], fill=PINK)
    d.rectangle([4, 7, 11, 14], fill=PINK)
    d.rectangle([7, 2, 8, 3], fill=WHITE)


def grocery(d):  # an apple
    d.ellipse([2, 4, 13, 14], fill=RED)
    d.rectangle([7, 1, 8, 4], fill=WOOD_DARK)
    d.rectangle([9, 2, 11, 3], fill=GREEN)
    d.rectangle([4, 7, 5, 8], fill=WHITE)


def alchemist(d):  # a flask
    d.rectangle([6, 1, 9, 6], fill=WHITE)
    d.polygon([(6, 6), (9, 6), (14, 13), (12, 14), (3, 14), (1, 13)], fill=PURPLE)


def balloon(d):
    d.ellipse([2, 1, 13, 10], fill=YELLOW)
    d.rectangle([6, 1, 9, 10], fill=RED)
    d.rectangle([6, 12, 9, 14], fill=WOOD)


def square(d):  # a fountain
    d.rectangle([1, 9, 14, 13], fill=STONE)
    d.rectangle([3, 9, 12, 10], fill=BLUE)
    d.rectangle([7, 3, 8, 8], fill=BLUE)
    d.rectangle([4, 4, 5, 6], fill=BLUE)
    d.rectangle([10, 4, 11, 6], fill=BLUE)
    d.rectangle([5, 2, 10, 3], fill=BLUE)


def farm(d):  # a sprout
    d.rectangle([2, 11, 13, 14], fill=WOOD)
    d.rectangle([7, 5, 8, 10], fill=GREEN)
    d.rectangle([3, 3, 6, 6], fill=GREEN)
    d.rectangle([9, 2, 12, 5], fill=GREEN)


def pond(d):  # a fish
    d.ellipse([1, 4, 11, 11], fill=BLUE)
    d.polygon([(10, 7), (14, 3), (14, 12), (10, 8)], fill=BLUE)
    d.point((4, 6), fill=OUTLINE)


def airship(d):
    d.ellipse([1, 1, 14, 8], fill=RED)
    d.rectangle([2, 4, 13, 5], fill=YELLOW)
    d.polygon([(3, 11), (13, 11), (11, 14), (5, 14)], fill=WOOD)


def port_shop(d):  # a crate
    d.rectangle([2, 3, 13, 14], fill=WOOD)
    d.line([3, 13, 12, 4], fill=YELLOW)
    d.rectangle([2, 3, 13, 14], outline=WOOD_DARK)


def skull(d):
    d.rectangle([2, 2, 13, 9], fill=WHITE)
    d.rectangle([4, 10, 11, 13], fill=WHITE)
    d.rectangle([4, 5, 6, 7], fill=OUTLINE)
    d.rectangle([9, 5, 11, 7], fill=OUTLINE)
    d.line([6, 12, 6, 13], fill=OUTLINE)
    d.line([9, 12, 9, 13], fill=OUTLINE)


def star(d):
    d.polygon([(7, 1), (8, 1), (10, 5), (14, 6), (11, 9), (12, 14), (8, 12),
               (7, 12), (3, 14), (4, 9), (1, 6), (5, 5)], fill=YELLOW)


def person(d):
    d.rectangle([5, 2, 10, 7], fill=SKIN)
    d.rectangle([5, 1, 10, 3], fill=WOOD_DARK)
    d.rectangle([3, 9, 12, 14], fill=BLUE)


def folded_map(d):
    d.polygon([(1, 3), (5, 1), (10, 3), (14, 1), (14, 12), (10, 14), (5, 12), (1, 14)], fill=PAPER)
    d.line([5, 2, 5, 11], fill=PAPER_DARK)
    d.line([10, 4, 10, 13], fill=PAPER_DARK)
    d.line([7, 6, 9, 8], fill=RED)
    d.line([9, 6, 7, 8], fill=RED)


def book(d):
    d.rectangle([2, 1, 13, 14], fill=RED)
    d.rectangle([4, 12, 13, 13], fill=WHITE)
    d.rectangle([2, 1, 3, 14], fill=WOOD_DARK)
    d.rectangle([6, 4, 11, 7], fill=YELLOW)


def key(letter):
    def paint(d):
        d.rectangle([1, 1, 14, 14], fill=WHITE)
        d.rectangle([1, 12, 14, 14], fill=STONE)
        for row, line in enumerate(letter):
            for column, dot in enumerate(line):
                if dot == "#":
                    d.point((5 + column, 3 + row), fill=OUTLINE)
    return paint


KEY_ARROWS = ["..##..", ".####.", "######", "..##..", "..##..", "..##.."]
KEY_BAG = [".####.", ".#..#.", "######", "#....#", "#.##.#", "######"]
KEY_HAND = ["######", "#.....", "####..", "#.....", "#.....", "######"]


def class_icon(color):
    def paint(d):  # a shield in the color of the class
        d.rectangle([2, 2, 13, 8], fill=color)
        d.polygon([(2, 8), (13, 8), (8, 14), (7, 14)], fill=color)
        d.rectangle([7, 4, 8, 10], fill=WHITE)
        d.rectangle([5, 6, 10, 7], fill=WHITE)
    return paint


def unknown(d):
    d.ellipse([1, 1, 14, 14], fill=STONE_DARK)
    for x, y in ((6, 4), (7, 4), (8, 4), (9, 4), (5, 5), (10, 5), (10, 6), (9, 7),
                 (8, 8), (7, 8), (7, 9), (8, 9), (7, 11), (8, 11), (5, 6), (9, 5), (6, 5), (9, 6)):
        d.point((x, y), fill=WHITE)


def you_are_here(d):  # points down at the spot
    d.polygon([(2, 2), (13, 2), (8, 13), (7, 13)], fill=RED)
    d.rectangle([6, 4, 9, 6], fill=WHITE)


def slime(d):
    d.ellipse([1, 4, 14, 17], fill=GREEN)
    d.rectangle([0, 14, 15, 15], fill=(0, 0, 0, 0))
    d.rectangle([5, 8, 6, 10], fill=OUTLINE)
    d.rectangle([9, 8, 10, 10], fill=OUTLINE)


def map_frame():
    """The board behind the map. The map itself (400x272) goes at 12, 12."""
    image = Image.new("RGBA", (424, 312), OUTLINE)
    d = ImageDraw.Draw(image)
    d.rectangle([1, 1, 422, 310], fill=WOOD)
    d.rectangle([4, 4, 419, 307], outline=WOOD_DARK)
    d.rectangle([10, 10, 413, 285], fill=OUTLINE)
    d.rectangle([10, 289, 413, 304], fill=PAPER)
    save(image, "map_frame")


def open_book():
    """The notes book: two pages, 28 pixels of edge in the middle."""
    width, height = 520, 304
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle([0, 0, width - 1, height - 1], 6, fill=OUTLINE)
    d.rounded_rectangle([1, 1, width - 2, height - 2], 5, fill=RED)
    d.rectangle([6, 6, width - 7, height - 7], fill=PAPER_DARK)
    d.rectangle([9, 6, width - 10, height - 10], fill=PAPER)
    middle = width // 2
    for i in range(14):  # the pages bend down into the spine
        amount = (14 - i) / 14 * 0.35
        shade = tuple(int(c * (1 - amount)) for c in PAPER[:3]) + (255,)
        d.line([middle + i, 6, middle + i, height - 10], fill=shade)
        d.line([middle - 1 - i, 6, middle - 1 - i, height - 10], fill=shade)
    save(image, "notes_book")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    icon("home", house(RED))
    icon("friends_house", house(GREEN))
    for paint in (inn, bar, blacksmith, clothing, grocery, alchemist, balloon, square,
                  farm, pond, airship, port_shop, skull, star, person, folded_map, book, unknown,
                  you_are_here, slime):
        icon(paint.__name__, paint)
    icon("key_arrows", key(KEY_ARROWS))
    icon("key_bag", key(KEY_BAG))
    icon("key_interact", key(KEY_HAND))
    icon("class_mage", class_icon(PURPLE))
    icon("class_knight", class_icon(STONE_DARK))
    icon("class_archer", class_icon(GREEN))
    icon("class_assassin", class_icon(WOOD_DARK))
    map_frame()
    open_book()


if __name__ == "__main__":
    main()
