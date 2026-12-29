"""Generates the placeholder pixel art for the beginner quests: a fish, a coin
and the class board on the blacksmith's wall.

Run from the repo root:  python3 tools/art/generate_quest_assets.py
Writes PNGs into skybloom-game/assets/Placeholders/quests/, over anything you
painted there. Needs Pillow. Keep the same picture sizes when you replace them.
"""

import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                       "skybloom-game", "assets", "Placeholders", "quests")

PALETTE = {
    ".": (0, 0, 0, 0),
    "k": (43, 24, 28, 255),     # outline
    "b": (92, 150, 190, 255),   # fish back
    "B": (62, 108, 152, 255),   # fins
    "w": (214, 232, 236, 255),  # belly
    "y": (240, 194, 72, 255),   # coin
    "Y": (255, 234, 150, 255),  # coin shine
    "o": (190, 130, 44, 255),   # coin shadow
}

FISH = [
    "................",
    "................",
    "................",
    "......kkkk......",
    ".....kBBBBk.....",
    "kk..kkbbbbkkk...",
    "kBkkbbbbbbbbbk..",
    "kBBbbbbbbbbkbbk.",
    ".kBbbbbbbbbbbbbk",
    "kBBbwwwwwwwwwwk.",
    "kBkkwwwwwwwwwk..",
    "kk..kkwwwwkkk...",
    "......kBBk......",
    ".......kk.......",
    "................",
    "................",
]

COIN = [
    "..kkkk..",
    ".kYYyyk.",
    "kYyooyyk",
    "kYyoyyyk",
    "kyyoyyok",
    "kyyooyok",
    ".kyyook.",
    "..kkkk..",
]


def save(img, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(os.path.join(OUT_DIR, name))


def picture(rows):
    img = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (y, len(row))
        for x, c in enumerate(row):
            img.putpixel((x, y), PALETTE[c])
    return img


def class_board():
    """Three planks in a frame, with a paper note for each of the five choices."""
    img = Image.new("RGBA", (48, 26))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 47, 25), fill=(98, 58, 34), outline=PALETTE["k"])
    for y in (2, 10, 18):
        draw.rectangle((2, y, 45, y + 5), fill=(146, 92, 50))
        draw.line((2, y, 45, y), fill=(172, 114, 64))
    for x, y in ((5, 4), (20, 3), (35, 5), (12, 14), (28, 15)):
        draw.rectangle((x, y, x + 7, y + 8), fill=(236, 220, 180), outline=(150, 118, 80))
        draw.line((x + 2, y + 3, x + 5, y + 3), fill=(120, 84, 60))
        draw.line((x + 2, y + 5, x + 4, y + 5), fill=(120, 84, 60))
        draw.point((x + 3, y), fill=(206, 58, 66))
    return img


if __name__ == "__main__":
    save(picture(FISH), "small_fish.png")
    save(picture(COIN), "coin.png")
    save(class_board(), "class_board.png")
