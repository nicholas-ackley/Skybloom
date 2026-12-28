"""Turns the market pictures into scenes you can drag into any level.

Writes, relative to skybloom-game/:
  scenes/market/*.tscn          one scene per building, stall and prop, with collision
  tilesets/market_paving.tres   TileSet for the stone paving, paintable as a terrain

Run tools/art/generate_market_assets.py first: it draws the pictures.
Running this again OVERWRITES changes made to those files in the editor.

Usage:  python3 tools/levels/build_market_scenes.py
"""
import math
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game")

# Rows of empty space (and shadow) under the ground line in every market picture
BELOW = 4

# picture: (width, depth) of the solid part. The depth reaches far enough up that
# you can still see the player's head when they walk behind it.
FOOTPRINTS = {
    "house_thatch": (90, 60),
    "house_blue": (82, 60),
    "house_inn": (118, 64),
    "house_small_blue": (72, 60),
    "house_small_red": (72, 60),
    "stall_red": (62, 36),
    "stall_blue": (62, 36),
    "stall_crimson": (62, 36),
    "stall_gold": (62, 36),
    "stall_sky": (62, 36),
    "stall_brown": (62, 36),
    "stall_purple": (62, 36),
    "blossom_tree": (54, 22),
    "lamp": (7, 5),
    "barrel": (16, 9),
    "barrel_apples": (16, 9),
    "crate": (20, 11),
    "crate_lettuce": (20, 11),
    "crate_oranges": (20, 11),
    "sack": (12, 6),
    "pots": (24, 6),
    "bench": (38, 9),
    "bush": (20, 9),
    "bush_berries": (20, 9),
}


def build_scene(name, width, depth):
    picture = f"assets/Objects/Market/{name}.png"
    w, h = Image.open(os.path.join(ROOT, picture)).size
    node = "".join(part.capitalize() for part in name.split("_"))
    text = f"""[gd_scene load_steps=3 format=3]

[ext_resource type="Texture2D" path="res://{picture}" id="1_picture"]

[sub_resource type="RectangleShape2D" id="RectangleShape2D_solid"]
size = Vector2({width}, {depth})

[node name="{node}" type="StaticBody2D"]

[node name="Sprite2D" type="Sprite2D" parent="."]
texture = ExtResource("1_picture")
centered = false
offset = Vector2({-(w // 2)}, {BELOW - h})

[node name="CollisionShape2D" type="CollisionShape2D" parent="."]
position = Vector2(0, {-depth / 2:g})
shape = SubResource("RectangleShape2D_solid")
"""
    path = os.path.join(ROOT, f"scenes/market/{name}.tscn")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def build_tileset():
    corners = {1: "top_left", 2: "top_right", 4: "bottom_left", 8: "bottom_right"}
    looks = [(mask, 0) for mask in range(1, 16)] + [(15, 1), (15, 2), (15, 3)]
    chance = {1: 0.5, 2: 0.25, 3: 0.12}
    lines = [
        '[gd_resource type="TileSet" load_steps=3 format=3]',
        "",
        '[ext_resource type="Texture2D" path="res://assets/Tilesets/Market/paving.png" id="1_paving"]',
        "",
        '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_paving"]',
        'texture = ExtResource("1_paving")',
    ]
    for column, row in looks:
        tile = f"{column}:{row}/0"
        lines += [f"{tile} = 0", f"{tile}/terrain_set = 0", f"{tile}/terrain = 0"]
        lines += [f"{tile}/terrains_peering_bit/{side}_corner = 0"
                  for bit, side in corners.items() if column & bit]
        if row:
            lines.append(f"{tile}/probability = {chance[row]}")
    lines += [
        "",
        "[resource]",
        "terrain_set_0/mode = 1",
        'terrain_set_0/terrain_0/name = "Stone paving"',
        "terrain_set_0/terrain_0/color = Color(0.55, 0.55, 0.6, 1)",
        'sources/0 = SubResource("TileSetAtlasSource_paving")',
        "",
    ]
    with open(os.path.join(ROOT, "tilesets/market_paving.tres"), "w") as f:
        f.write("\n".join(lines))


def is_paved(x, y):
    """The shape of the market square, in pixels."""
    angle = math.atan2(y - 284, x - 540)
    wobble = 1 + 0.03 * math.sin(4 * angle) + 0.025 * math.sin(7 * angle + 1)
    square = (abs(x - 540) / 200) ** 3 + (abs(y - 284) / 126) ** 3 < wobble ** 3
    to_doors = 144 <= y <= 200 and any(abs(x - door) <= 17 for door in (404, 540, 642))
    to_meadow = 400 <= y <= 440 and abs(x - 540) <= 24
    return square or to_doors or to_meadow


def market_paving():
    """Cells of the paving layer: (x, y) -> (column, row) in paving.png."""
    cells = {}
    for y in range(36):
        for x in range(56):
            mask = sum(bit for bit, dx, dy in ((1, 0, 0), (2, 1, 0), (4, 0, 1), (8, 1, 1))
                       if is_paved((x + dx) * 16, (y + dy) * 16))
            if mask:
                mix = (x * 7 + y * 13 + x * y * 5) % 11
                look = {1: 1, 4: 1, 6: 2, 8: 1, 9: 3}.get(mix, 0) if mask == 15 else 0
                cells[(x, y)] = (mask, look)
    return cells


if __name__ == "__main__":
    for piece, (piece_width, piece_depth) in FOOTPRINTS.items():
        build_scene(piece, piece_width, piece_depth)
    build_tileset()
