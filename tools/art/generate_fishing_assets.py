"""Generates the placeholder pixel art for fishing: the pole and the bobber.

Run from the repo root:  python3 tools/art/generate_fishing_assets.py
Writes PNGs into skybloom-game/assets/Placeholders/fishing/, over anything you
painted there. Needs Pillow. Keep the same picture sizes when you replace them.
"""

import os

from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                       "skybloom-game", "assets", "Placeholders", "fishing")

PALETTE = {
    ".": (0, 0, 0, 0),
    "k": (43, 24, 28, 255),     # outline
    "b": (146, 92, 50, 255),    # wood
    "B": (98, 58, 34, 255),     # dark wood
    "f": (246, 206, 160, 255),  # hand
    "s": (182, 198, 214, 255),  # reel
    "t": (232, 226, 206, 255),  # line
    "r": (206, 58, 66, 255),    # red
    "w": (244, 248, 252, 255),  # white
}

ICON = [
    "............kk..",
    "...........kbkt.",
    "..........kbk.t.",
    ".........kbk..t.",
    "........kbk...t.",
    ".......kbk....t.",
    "......kbk.....t.",
    ".....kbk......t.",
    "....kbk......krk",
    "...kBkkk.....krk",
    "..kBkssk.....kwk",
    ".kBBkssk......k.",
    "kBBk.kk.........",
    "kBk.............",
    ".k..............",
    "................",
]

# Pointing right. The hand is at the left, the tip (where the line starts) at the right edge.
HELD = [
    "....kkkkkkk.................",
    "kkkkffkBBBBkkkkkkkkkk.......",
    "kBBBffBBBbbbbbbbbbbbbbbbbbbb",
    "kkkkffkkkkkkkkkkkkkkk.......",
    ".....ksssk..................",
    "......kkk...................",
]

# Two pictures side by side: in the air, and floating with the bottom under water
BOBBER = [
    "..k....k..",
    ".krk..krk.",
    "krrrkkrrrk",
    "krrrkkrrrk",
    "kwwwk.....",
    ".kwk......",
    "..k.......",
]


def save(rows, name):
    img = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (name, y, len(row))
        for x, c in enumerate(row):
            img.putpixel((x, y), PALETTE[c])
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(os.path.join(OUT_DIR, name))


if __name__ == "__main__":
    save(ICON, "fishing_pole_icon.png")
    save(HELD, "fishing_pole_held.png")
    save(BOBBER, "bobber.png")
