"""Cuts Nick's minerals and fruit sheets into the shop items.

    python3 tools/art/build_shop_items.py MINERALS_SHEET.png FRUITS_SHEET.png

Writes the two item sheets, one ItemData .tres per item, and the two shop scenes
(scenes/shops/). Running it again overwrites any edits made to those in Godot.

Minerals keep their colours; only the background is removed.
Fruits are recoloured to the game's warmer palette and get the same dark outline
as the armor and weapon icons.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GAME = Path(__file__).resolve().parents[2] / "skybloom-game"
CELL = 16
OUTLINE = (43, 24, 18)

# (id, name, description), left to right, top to bottom
MINERALS = [
    ("gold_ore", "Gold Ore", "Rock with gold running through it."),
    ("gold_bar", "Gold Bar", "Heavy, shiny and soft."),
    ("silver_ore", "Silver Ore", "Rock with pale silver flecks."),
    ("silver_bar", "Silver Bar", "Smooth, cool metal."),
    ("copper_ore", "Copper Ore", "Rock with reddish copper in it."),
    ("copper_bar", "Copper Bar", "Warm-coloured, easy to shape."),
    ("carnelian", "Carnelian", "A round stone that glows like embers."),
    ("turquoise", "Turquoise", "A round stone the colour of clear water."),
    ("sand", "Sand", "A small pile of fine sand."),
    ("stone", "Stone", "A plain, solid rock."),
    ("slate", "Slate", "Dark stone that splits into sharp points."),
    ("clay", "Clay", "A dry lump of red clay."),
    ("fire_opal", "Fire Opal", "A cut gem, warm to the touch."),
    ("sapphire", "Sapphire", "A cut gem as deep as the sky."),
    ("emerald", "Emerald", "A cut gem, green as new leaves."),
    ("topaz", "Topaz", "A cut gem full of sunlight."),
    ("ruby", "Ruby", "A cut gem, dark and red."),
    ("amethyst", "Amethyst", "A cut gem with a violet shimmer."),
    ("raw_fire_opal", "Raw Fire Opal", "Uncut fire opal, still in the rock."),
    ("raw_sapphire", "Raw Sapphire", "Uncut sapphire, still in the rock."),
    ("raw_emerald", "Raw Emerald", "Uncut emerald, still in the rock."),
    ("raw_topaz", "Raw Topaz", "Uncut topaz, still in the rock."),
    ("raw_ruby", "Raw Ruby", "Uncut ruby, still in the rock."),
    ("raw_amethyst", "Raw Amethyst", "Uncut amethyst, still in the rock."),
]
# Top-left corner of each 16x16 item on the minerals sheet (at its real size)
MINERAL_COLUMNS = [16, 36, 57, 78, 99, 119]
MINERAL_ROWS = [30, 51, 72, 93]

FRUIT_NAMES = [
    "Red Apple", "Green Apple", "Yellow Apple", "Purple Apple", "Pecan", "Almond", "Pistachio", "Peanut",
    "Red Grapes", "Green Grapes", "Golden Grapes", "Blue Grapes", "Walnut", "Hazelnut", "Acorn", "Brazil Nut",
    "Red Pear", "Green Pear", "Yellow Pear", "Purple Pear", "Coffee Bean", "Cashew", "Green Acorn", "Sunflower Seed",
    "Red Banana", "Green Banana", "Banana", "Purple Banana", "Macadamia Nut", "Coconut", "Pine Cone", "Pumpkin Seed",
    "Red Plum", "Green Plum", "Yellow Plum", "Purple Plum", "Kumquat", "Loquats", "Orange", "Grapefruit",
    "Jujube", "Lime", "Lemon", "Passion Fruit", "Honeydew Melon", "Cantaloupe", "Pumpkin", "Squash",
    "Red Cherries", "Green Cherries", "Golden Cherries", "Black Cherries", "Stuffed Olive", "Green Olive", "Black Olive", "Golden Olives",
    "Red Currants", "Green Currants", "Golden Currants", "Blue Currants", "Avocado", "Mango", "Papaya", "Date",
    "Watermelon", "Watermelon Slice", "Purple Fig", "Green Fig", "Red Fig", "Apricot", "Pomegranate", "Guava",
    "Strawberry", "Blackberry", "Raspberry", "Blueberries", "Cranberries", "Pineapple", "Kiwi", "Dragon Fruit",
]
NUTS = {"Pecan", "Almond", "Pistachio", "Peanut", "Walnut", "Hazelnut", "Acorn", "Brazil Nut", "Coffee Bean",
        "Cashew", "Green Acorn", "Sunflower Seed", "Macadamia Nut", "Coconut", "Pine Cone", "Pumpkin Seed"}
# On these, enclosed white is a gap between stems or berries, not a highlight
GAPPY = {n for n in FRUIT_NAMES if n.endswith(("Cherries", "Currants", "Loquats"))}

# Source colour -> the game's warmer, softer version of it
RECOLOR = {
    (255, 255, 255): (255, 246, 222), (203, 219, 252): (236, 232, 214),
    (102, 57, 49): (104, 56, 36), (143, 86, 59): (146, 88, 48),
    (69, 40, 60): (74, 38, 34), (217, 160, 102): (214, 158, 92),
    (238, 195, 154): (240, 202, 146), (34, 32, 52): (48, 30, 42),
    (75, 105, 47): (78, 108, 52), (106, 190, 48): (124, 172, 66),
    (153, 229, 80): (170, 206, 98), (50, 60, 57): (52, 62, 44),
    (82, 75, 36): (88, 72, 36), (138, 111, 48): (152, 112, 46),
    (143, 151, 74): (148, 150, 76), (55, 148, 110): (74, 138, 92),
    (172, 50, 50): (178, 56, 46), (217, 87, 99): (218, 98, 84),
    (251, 242, 54): (246, 208, 82), (223, 113, 38): (220, 120, 46),
    (118, 66, 138): (122, 68, 118), (215, 123, 186): (210, 132, 164),
    (63, 63, 116): (72, 62, 106), (91, 110, 225): (98, 112, 184),
    (99, 155, 255): (128, 158, 208), (48, 96, 130): (62, 94, 120),
    (89, 86, 82): (98, 80, 64), (155, 173, 183): (176, 172, 158),
}


def load_at_real_size(path, scale):
    pixels = np.array(Image.open(path).convert("RGB"))
    return pixels[scale // 2::scale, scale // 2::scale]


def outside(mask):
    """The part of mask reachable from the edge of the picture."""
    reached = np.zeros_like(mask)
    height, width = mask.shape
    todo = [(y, x) for y in range(height) for x in range(width)
            if y in (0, height - 1) or x in (0, width - 1)]
    while todo:
        y, x = todo.pop()
        if 0 <= y < height and 0 <= x < width and mask[y, x] and not reached[y, x]:
            reached[y, x] = True
            todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return reached


def centered(rgba):
    """Moves the drawing to the middle of its cell."""
    ys, xs = np.nonzero(rgba[..., 3])
    part = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    result = np.zeros((CELL, CELL, 4), np.uint8)
    y, x = (CELL - part.shape[0]) // 2, (CELL - part.shape[1]) // 2
    result[y:y + part.shape[0], x:x + part.shape[1]] = part
    return result


def cut(cell, background):
    alpha = np.where(background, 0, 255).astype(np.uint8)
    return centered(np.dstack([cell, alpha]))


def make_mineral(cell):
    background = (cell == (20, 16, 19)).all(2)
    return cut(cell, background)


def make_fruit(cell, name):
    white = (cell == 255).all(2)
    background = white if name in GAPPY else outside(white)
    recolored = np.array([[RECOLOR[tuple(int(v) for v in p)] for p in row] for row in cell], np.uint8)
    icon = cut(recolored, background)

    solid = np.pad(icon[..., 3] > 0, 1)
    for y in range(-1, CELL + 1):
        for x in range(-1, CELL + 1):
            sides = [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
            inside = [(b, a) for b, a in sides if 0 <= b < CELL and 0 <= a < CELL and solid[b + 1, a + 1]]
            if solid[y + 1, x + 1] or not inside:
                continue
            if 0 <= y < CELL and 0 <= x < CELL:
                icon[y, x] = (*OUTLINE, 255)
            else:  # no room outside, so the fruit's own edge becomes the outline
                for b, a in inside:
                    icon[b, a] = (*OUTLINE, 255)
    return icon


def write_sheet(icons, columns, path):
    rows = -(-len(icons) // columns)
    sheet = np.zeros((rows * CELL, columns * CELL, 4), np.uint8)
    for i, icon in enumerate(icons):
        y, x = i // columns * CELL, i % columns * CELL
        sheet[y:y + CELL, x:x + CELL] = icon
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet).save(path)


def write_item(folder, sheet, position, item_id, name, description):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{item_id}.tres").write_text(f'''[gd_resource type="Resource" script_class="ItemData" load_steps=4 format=3]

[ext_resource type="Script" path="res://scripts/inventory/item_data.gd" id="1_item"]
[ext_resource type="Texture2D" path="res://{sheet}" id="2_atlas"]

[sub_resource type="AtlasTexture" id="AtlasTexture_icon"]
atlas = ExtResource("2_atlas")
region = Rect2({position[0]}, {position[1]}, {CELL}, {CELL})

[resource]
script = ExtResource("1_item")
id = "{item_id}"
display_name = "{name}"
description = "{description}"
icon = SubResource("AtlasTexture_icon")
''', newline="\n")


def write_shop(path, node, title, columns, item_paths):
    resources = "\n".join(f'[ext_resource type="Resource" path="res://{p}" id="item_{i}"]'
                          for i, p in enumerate(item_paths))
    items = ", ".join(f'ExtResource("item_{i}")' for i in range(len(item_paths)))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://scenes/components/interact_prompt.tscn" id="prompt"]
[ext_resource type="Script" path="res://scenes/shops/shop_goods.gd" id="goods"]
[ext_resource type="Script" path="res://scripts/inventory/item_data.gd" id="item_data"]
{resources}

[sub_resource type="RectangleShape2D" id="reach"]
size = Vector2(88, 24)

[node name="{node}" instance=ExtResource("prompt")]
script = ExtResource("goods")
shop_name = "{title}"
columns = {columns}
items = Array[ExtResource("item_data")]([{items}])
action = "Browse"

[node name="CollisionShape2D" parent="." index="0"]
position = Vector2(0, 16)
shape = SubResource("reach")
''', newline="\n")


def main():
    minerals = load_at_real_size(sys.argv[1], 5)
    fruits = load_at_real_size(sys.argv[2], 4)

    icons = [make_mineral(minerals[y:y + CELL, x:x + CELL]) for y in MINERAL_ROWS for x in MINERAL_COLUMNS]
    sheet = "assets/Items/shops/minerals.png"
    write_sheet(icons, 6, GAME / sheet)
    paths = []
    for i, (item_id, name, description) in enumerate(MINERALS):
        write_item(GAME / "resources/items/minerals", sheet, (i % 6 * CELL, i // 6 * CELL), item_id, name, description)
        paths.append(f"resources/items/minerals/{item_id}.tres")
    write_shop(GAME / "scenes/shops/blacksmith_goods.tscn", "BlacksmithGoods", "Blacksmith", 6, paths)

    icons = [make_fruit(fruits[i // 8 * CELL:i // 8 * CELL + CELL, i % 8 * CELL:i % 8 * CELL + CELL], name)
             for i, name in enumerate(FRUIT_NAMES)]
    sheet = "assets/Items/shops/fruits.png"
    write_sheet(icons, 8, GAME / sheet)
    paths = []
    for i, name in enumerate(FRUIT_NAMES):
        item_id = name.lower().replace(" ", "_")
        description = "A crunchy snack from the grocery store." if name in NUTS else "Fresh from the grocery store."
        write_item(GAME / "resources/items/fruits", sheet, (i % 8 * CELL, i // 8 * CELL), item_id, name, description)
        paths.append(f"resources/items/fruits/{item_id}.tres")
    write_shop(GAME / "scenes/shops/grocery_goods.tscn", "GroceryGoods", "Grocery Store", 10, paths)


main()
