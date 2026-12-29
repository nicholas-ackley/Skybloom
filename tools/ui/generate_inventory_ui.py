"""Generates the placeholder pixel art for the inventory window, hotbar and HUD.

Run from the repo root:  python3 tools/ui/generate_inventory_ui.py
Writes PNGs into skybloom-game/assets/UI/ and assets/Items/armor/. Needs Pillow.
These are rough placeholders; swap them for hand-drawn art any time,
keeping the same sizes so the UI scenes line up.
"""

import os

from PIL import Image, ImageDraw

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game", "assets")

OUTLINE = (43, 24, 16, 255)
LEATHER = (110, 58, 34, 255)
LEATHER_DK = (78, 40, 24, 255)
LEATHER_LT = (142, 80, 46, 255)
GOLD = (222, 168, 78, 255)
GOLD_DK = (150, 98, 42, 255)
PAGE = (238, 216, 164, 255)
PAGE_SH = (220, 192, 134, 255)
PAGE_DK = (190, 154, 98, 255)
PAGE_EDGE = (250, 238, 204, 255)
SLOT_FILL = (204, 170, 112, 255)
SLOT_FILL_DK = (182, 146, 92, 255)
HINT = (176, 138, 84, 255)
HINT_DK = (150, 112, 66, 255)

PALETTE = {
    ".": (0, 0, 0, 0),
    "k": OUTLINE,
    "l": (176, 112, 62, 255),    # leather, light
    "m": (142, 84, 46, 255),     # leather
    "n": (104, 58, 34, 255),     # leather, dark
    "g": GOLD,
    "G": GOLD_DK,
    "w": (236, 244, 250, 255),   # bright steel
    "s": (166, 184, 204, 255),   # steel
    "d": (112, 130, 156, 255),   # dark steel
    "e": (74, 52, 58, 255),      # used up
}

# Item icons, 16x16
SHIELD = [
    "................",
    "..kkkkkkkkkkkk..",
    ".kssssswwsssssk.",
    ".kslllmggmmmmdk.",
    ".kslllmggmmmmdk.",
    ".kslllmggmmmmdk.",
    ".ksggggwwggggdk.",
    ".ksggggwsggggdk.",
    ".kslllmggmmnndk.",
    ".kslllmggmmnndk.",
    "..kslmmggmnndk..",
    "..kslmmggmnndk..",
    "...kslmggnndk...",
    "....kssggddk....",
    ".....kkssdk.....",
    ".......kkk......",
]
CAP = [
    "................",
    "................",
    ".....kkkkkk.....",
    "...kkllllmmkk...",
    "..kllllmmmmmnk..",
    "..klllmmmmmmnk..",
    ".klllmmmmmmmnnk.",
    ".kllmmmmmmmmnnk.",
    ".kGGGGGggGGGGGk.",
    ".kmmmmmggmmmnnk.",
    ".kmmkkkkkkkknnk.",
    ".kmmk......knnk.",
    ".kmmk......knnk.",
    "..kkk......kkk..",
    "................",
    "................",
]
TUNIC = [
    "................",
    "..kkkk....kkkk..",
    ".kllmmkkkkmmnnk.",
    "kllllmmkkmmmnnnk",
    "kllmllmmmmmmnnnk",
    "klmklllmmmmnkmnk",
    "kkkklllGGmmnkkkk",
    "...klllmmmmnk...",
    "...klllGGmmnk...",
    "...klllmmmmnk...",
    "...kGGGggGGGk...",
    "...klllmmmmnk...",
    "...klllmmmmnk...",
    "...kllmmmmnnk...",
    "...kkkkkkkkkk...",
    "................",
]
TROUSERS = [
    "................",
    "...kkkkkkkkkk...",
    "...kGGGggGGGk...",
    "...klllmmmmnk...",
    "...klllmmmmnk...",
    "...kllmmmmmnk...",
    "...kllmkkmmnk...",
    "...kllmkkmmnk...",
    "...kllmkkmmnk...",
    "...kllmkkmmnk...",
    "...kllmkkmmnk...",
    "...kllmkkmmnk...",
    "...klmmkkmnnk...",
    "...kkkkkkkkkk...",
    "................",
    "................",
]
BOOTS = [
    "................",
    "................",
    "..kkkkk.kkkkk...",
    "..kGGGk.kGGGk...",
    "..kllmk.kllmk...",
    "..kllmk.kllmk...",
    "..kllmk.kllmk...",
    "..kllmk.kllmk...",
    "..kllmkkkllmkk..",
    "..kllmmmkllmmmk.",
    "..klmmmmklmmmnk.",
    "..knnnnnknnnnnk.",
    "..kkkkkkkkkkkkk.",
    "................",
    "................",
    "................",
]
# Only used as outlines in empty slots until real items exist
CAPE = [
    "................",
    "....kkkkkkkk....",
    "...kmmmmmmmmk...",
    "...kmmkkkkmmk...",
    "..kmmmmmmmmmmk..",
    "..kmmmmmmmmmmk..",
    "..kmmmmmmmmmmk..",
    "..kmmkmmmmkmmk..",
    ".kmmmkmmmmkmmmk.",
    ".kmmmkmmmmkmmmk.",
    ".kmmmkmmmmkmmmk.",
    ".kmmmkmmmmkmmmk.",
    ".kmmkkmmmmkkmmk.",
    ".kkk..kkkk..kkk.",
    "................",
    "................",
]
GLOVES = [
    "................",
    "......kkkk......",
    "....kkmkmmkk....",
    "...kmkmkmkmmk...",
    "...kmkmkmkmmk...",
    "...kmkmkmkmmk...",
    "...kmmmmmmmmk...",
    ".kkkmmmmmmmmk...",
    ".kmmmmmmmmmmk...",
    "..kmmmmmmmmmk...",
    "...kkmmmmmmk....",
    "....kmmmmmmk....",
    "....kkkkkkkk....",
    "....kmmmmmmk....",
    "....kkkkkkkk....",
    "................",
]
BELT = [
    "................",
    "................",
    "................",
    "................",
    ".....kkkkkk.....",
    "kkkkkkmmmmkkkkkk",
    "kmmmmkmkkmkmmmmk",
    "kmmmmkmkkmmmkmmk",
    "kmmmmkmkkmkmmmmk",
    "kkkkkkmmmmkkkkkk",
    ".....kkkkkk.....",
    "................",
    "................",
    "................",
    "................",
    "................",
]
RING = [
    "................",
    "......kkkk......",
    ".....kmmmmk.....",
    "......kmmk......",
    ".....kkkkkk.....",
    "....kmmmmmmk....",
    "...kmmkkkkmmk...",
    "...kmk....kmk...",
    "...kmk....kmk...",
    "...kmk....kmk...",
    "...kmmkkkkmmk...",
    "....kmmmmmmk....",
    ".....kkkkkk.....",
    "................",
    "................",
    "................",
]

# The raised shield seen from the side, when facing left or right
SHIELD_SIDE = [
    "......",
    ".kkkk.",
    ".kssk.",
    ".kmlsk",
    ".kmlsk",
    ".kmlsk",
    ".kmgsk",
    ".kmgwk",
    ".kmgsk",
    ".knlsk",
    ".knlsk",
    ".knlk.",
    ".knsk.",
    ".kkk..",
    "......",
    "......",
]

ARMOR_POINT = [
    "kkkkkkkkk",
    "kwwsssddk",
    "kwsssdddk",
    "kwsssdddk",
    "kwsssdddk",
    ".kssdddk.",
    "..ksddk..",
    "...kkk...",
]

# Order matches the EquipSlots enum in data_type.gd, starting after None
EQUIP_ICONS = [CAP, TUNIC, TROUSERS, BOOTS, CAPE, GLOVES, BELT, SHIELD, RING]

PANEL_H = 146
LEFT_W, RIGHT_W = 134, 234


def from_rows(rows):
    img = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (y, row)
        for x, c in enumerate(row):
            img.putpixel((x, y), PALETTE[c])
    return img


def recolor(rows, table):
    return from_rows(["".join(table.get(c, c) for c in row) for row in rows])


def sheet(frames):
    w, h = frames[0].size
    img = Image.new("RGBA", (w * len(frames), h))
    for i, frame in enumerate(frames):
        img.paste(frame, (i * w, 0))
    return img


def make_hint(rows):
    """An icon flattened into a faint stamp, for empty equipment slots."""
    img = Image.new("RGBA", (16, 16))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel((x, y), HINT_DK if c == "k" else HINT)
    return img


def draw_panel(d, x0, y0, x1, y1):
    """A wooden frame around a sheet of parchment."""
    d.rectangle([x0, y0, x1, y1], fill=LEATHER, outline=OUTLINE)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=LEATHER_LT)
    d.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=LEATHER_LT)
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=LEATHER_DK)
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=PAGE, outline=OUTLINE)
    d.line([(x0 + 5, y0 + 5), (x1 - 5, y0 + 5)], fill=PAGE_EDGE)
    d.line([(x0 + 5, y1 - 5), (x1 - 5, y1 - 5)], fill=PAGE_SH)
    for cx in (x0, x1):  # gold studs on the corners
        for cy in (y0, y1):
            sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1)
            for a in range(1, 4):
                for b in range(1, 4):
                    d.point((cx + sx * a, cy + sy * b), fill=GOLD if a + b < 5 else GOLD_DK)


def make_window():
    """Left: character and equipment. Right: bag grid with an info strip below."""
    img = Image.new("RGBA", (LEFT_W + RIGHT_W - 1, PANEL_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_panel(d, 0, 0, LEFT_W - 1, PANEL_H - 1)
    right = LEFT_W - 1
    draw_panel(d, right, 0, right + RIGHT_W - 1, PANEL_H - 1)

    # Backdrop the character stands on
    d.ellipse([36, 78, 74, 86], fill=PAGE_SH)
    # Line above the stats
    d.line([(10, 118), (LEFT_W - 11, 118)], fill=PAGE_DK)

    # Wooden bar between the grid and the info strip
    y = 98
    d.rectangle([right + 1, y, right + RIGHT_W - 2, y + 4], fill=LEATHER)
    d.line([(right + 4, y), (right + RIGHT_W - 5, y)], fill=OUTLINE)
    d.line([(right + 4, y + 4), (right + RIGHT_W - 5, y + 4)], fill=OUTLINE)
    return img


def make_quest_window():
    """Same size as the inventory window. Left: quest list. Right: the picked quest."""
    img = Image.new("RGBA", (LEFT_W + RIGHT_W - 1, PANEL_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_panel(d, 0, 0, LEFT_W - 1, PANEL_H - 1)
    draw_panel(d, LEFT_W - 1, 0, LEFT_W + RIGHT_W - 2, PANEL_H - 1)
    d.line([(10, 21), (LEFT_W - 11, 21)], fill=PAGE_DK)  # under the "Quests" heading
    return img


def make_slot(size, border, inner_border, fill=SLOT_FILL):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size - 1, size - 1], fill=fill, outline=border)
    d.line([(1, 1), (size - 2, 1)], fill=inner_border)
    d.line([(1, 1), (1, size - 2)], fill=inner_border)
    return img


def make_hotbar_panel():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 15, 15], radius=2, fill=LEATHER, outline=OUTLINE)
    d.rectangle([2, 2, 13, 13], outline=GOLD_DK)
    d.line([(2, 2), (13, 2)], fill=GOLD)
    return img


def save(img, folder, name):
    path = os.path.join(ASSETS, folder)
    os.makedirs(path, exist_ok=True)
    img.save(os.path.join(path, name))


def main():
    save(make_window(), "UI/inventory", "window.png")
    save(make_quest_window(), "UI/inventory", "quest_window.png")
    save(make_slot(18, PAGE_DK, SLOT_FILL_DK), "UI/inventory", "slot.png")
    save(make_slot(18, GOLD, GOLD_DK), "UI/inventory", "slot_selected.png")
    save(make_slot(22, PAGE_DK, PAGE_SH, (228, 202, 146, 255)), "UI/inventory", "slot_large.png")
    save(make_slot(22, GOLD, GOLD_DK, PAGE_EDGE), "UI/inventory", "slot_large_selected.png")
    save(make_hotbar_panel(), "UI/inventory", "hotbar_panel.png")
    save(sheet([make_hint(icon) for icon in EQUIP_ICONS]), "UI/inventory", "equipment_hints.png")

    # HUD armor points: full, used up, not worn
    used = recolor(ARMOR_POINT, dict.fromkeys("wsd", "e"))
    not_worn = recolor(ARMOR_POINT, dict.fromkeys("wsd", "."))
    save(sheet([from_rows(ARMOR_POINT), used, not_worn]), "UI/hud", "armor_points.png")

    save(from_rows(SHIELD), "Items/armor", "wooden_shield.png")
    save(from_rows(CAP), "Items/armor", "leather_cap.png")
    save(from_rows(TUNIC), "Items/armor", "leather_tunic.png")
    save(from_rows(TROUSERS), "Items/armor", "leather_trousers.png")
    save(from_rows(BOOTS), "Items/armor", "leather_boots.png")

    # Raised shield: front, side (facing right), back of the shield when facing away
    side = Image.new("RGBA", (16, 16))
    side.paste(from_rows(SHIELD_SIDE), (5, 0))
    back = recolor(SHIELD, {"g": "n", "w": "s", "l": "m"})
    save(sheet([from_rows(SHIELD), side, back]), "Combat", "shield_held.png")


if __name__ == "__main__":
    main()
