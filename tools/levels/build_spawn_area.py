"""One-time generator for the rough-draft spawn area (placeholder art).

Writes, relative to skybloom-game/:
  assets/Placeholders/placeholder_tiles.png   solid-colour 16x16 tiles
  tilesets/placeholder_tileset.tres           TileSet using them (walls/water/sky are solid)
  scenes/levels/spawn_house_interior.tscn     the house you wake up in
  scenes/levels/future_area_placeholder.tscn  where the path leads (work in progress)

The village outside is written by build_village.py, which uses the helpers in here.

After this ran once, the scenes are meant to be edited in the Godot editor.
Running it again OVERWRITES those edits.

Usage:  python3 tools/levels/build_spawn_area.py
"""
import base64
import os
import struct
import sys

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game")
T = 16
ZOOM = "Vector2(1.7, 1.7)"  # smaller = shows more of the map

# name: (atlas column, colour, solid)
TILES = {
    "grass":     (0, (124, 179, 90), False),
    "grass2":    (1, (114, 168, 82), False),
    "path":      (2, (214, 188, 138), False),
    "soil":      (3, (138, 90, 52), False),
    "tilled":    (4, (107, 66, 38), False),
    "floor":     (5, (176, 128, 80), False),
    "wall":      (6, (90, 74, 106), True),
    "water":     (7, (74, 144, 208), True),
    "sky":       (8, (168, 220, 245), True),
    "cliff":     (9, (122, 106, 90), True),
    "bridge":    (10, (160, 112, 64), False),
    "dark":      (11, (46, 58, 64), False),
    "darkpath":  (12, (79, 90, 96), False),
    "void":      (13, (16, 20, 24), True),
}

# Solid tiles that also stop arrows. Arrows fly over the others (water, open sky).
ARROW_BLOCKERS = ("wall", "cliff", "void")


def build_tiles_png():
    img = Image.new("RGBA", (T * len(TILES), T))
    d = ImageDraw.Draw(img)
    for name, (col, rgb, _solid) in TILES.items():
        x = col * T
        d.rectangle([x, 0, x + T - 1, T - 1], fill=rgb + (255,))
        if name in ("floor", "bridge"):  # plank lines so you can see you're moving
            dark = tuple(int(c * 0.8) for c in rgb) + (255,)
            d.line([x, 7, x + T - 1, 7], fill=dark)
            d.line([x, 15, x + T - 1, 15], fill=dark)
    path = os.path.join(ROOT, "assets/Placeholders/placeholder_tiles.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def build_tileset():
    lines = [
        '[gd_resource type="TileSet" load_steps=3 format=3]',
        "",
        '[ext_resource type="Texture2D" path="res://assets/Placeholders/placeholder_tiles.png" id="1_tiles"]',
        "",
        '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_placeholder"]',
        'texture = ExtResource("1_tiles")',
    ]
    for name, (col, _rgb, solid) in TILES.items():
        lines.append(f"{col}:0/0 = 0")
        if solid:
            lines.append(f"{col}:0/0/physics_layer_0/polygon_0/points = "
                         "PackedVector2Array(-8, -8, 8, -8, 8, 8, -8, 8)")
        if name in ARROW_BLOCKERS:
            lines.append(f"{col}:0/0/custom_data_0 = true")
    lines += [
        "",
        "[resource]",
        "physics_layer_0/collision_layer = 1",
        'custom_data_layer_0/name = "blocks_arrows"',
        "custom_data_layer_0/type = 1",
        'sources/0 = SubResource("TileSetAtlasSource_placeholder")',
        "",
    ]
    with open(os.path.join(ROOT, "tilesets/placeholder_tileset.tres"), "w") as f:
        f.write("\n".join(lines))


def encode_cells(grid):
    """grid: dict (x, y) -> tile name. Returns Godot's TileMapLayer tile_map_data."""
    data = struct.pack("<H", 0)
    for (x, y), name in sorted(grid.items(), key=lambda c: (c[0][1], c[0][0])):
        data += struct.pack("<hhHHHH", x, y, 0, TILES[name][0], 0, 0)
    return base64.b64encode(data).decode()


def fill(grid, x0, y0, x1, y1, name):
    """Fill tiles x0..x1, y0..y1 (inclusive)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            grid[(x, y)] = name


def col(c):
    return "Color(%.3f, %.3f, %.3f, 1)" % tuple(v / 255 for v in c)


class Scene:
    """Tiny helper that writes a .tscn file by hand."""

    def __init__(self):
        self.ext = []
        self.subs = []
        self.nodes = []

    def ext_res(self, kind, path, rid, uid=None):
        u = f' uid="{uid}"' if uid else ""
        self.ext.append(f'[ext_resource type="{kind}"{u} path="{path}" id="{rid}"]')
        return f'ExtResource("{rid}")'

    def rect_shape(self, w, h):
        sid = f"RectangleShape2D_{len(self.subs)}"
        self.subs.append(f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({w}, {h})')
        return f'SubResource("{sid}")'

    def node(self, header, **props):
        body = "\n".join(f"{k} = {v}" for k, v in props.items())
        self.nodes.append(header + ("\n" + body if body else ""))

    def write(self, rel):
        out = "[gd_scene format=3]\n\n" + "\n".join(self.ext) + "\n\n"
        if self.subs:
            out += "\n\n".join(self.subs) + "\n\n"
        out += "\n\n".join(self.nodes) + "\n"
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(out)


def common(s, name, grid, background=None):
    s.ext_res("Script", "res://scenes/world/level.gd", "1_level")
    s.ext_res("TileSet", "res://tilesets/placeholder_tileset.tres", "2_tiles")
    s.ext_res("PackedScene", "res://scenes/characters/player/player.tscn", "3_player", "uid://cki8tavtw740x")
    s.ext_res("PackedScene", "res://scenes/characters/npc/npc.tscn", "5_npc")
    s.ext_res("Script", "res://scenes/world/placeholder_block.gd", "6_block")
    s.ext_res("Script", "res://scenes/world/scene_exit.gd", "7_exit")
    s.node(f'[node name="{name}" type="Node2D" node_paths=PackedStringArray("player")]',
           script='ExtResource("1_level")', player='NodePath("Objects/Player")')
    if background:
        s.node('[node name="Background" type="ColorRect" parent="."]',
               offset_left="-400.0", offset_top="-300.0", offset_right="800.0", offset_bottom="600.0",
               mouse_filter="2", color=col(background))
    s.node('[node name="Ground" type="TileMapLayer" parent="."]',
           tile_map_data=f'PackedByteArray("{encode_cells(grid)}")', tile_set='ExtResource("2_tiles")')
    s.node('[node name="FloorDecor" type="Node2D" parent="."]')
    s.node('[node name="Objects" type="Node2D" parent="."]', y_sort_enabled="true")


def block(s, parent, name, x, y, w, h, color, label="", solid=True, top=0, top_color=None):
    props = dict(position=f"Vector2({x}, {y})", script='ExtResource("6_block")',
                 size=f"Vector2({w}, {h})", color=col(color))
    if top:
        props["top_height"] = f"{float(top)}"
        props["top_color"] = col(top_color)
    if label:
        props["label"] = f'"{label}"'
    if not solid:
        props["solid"] = "false"
    s.node(f'[node name="{name}" type="StaticBody2D" parent="{parent}"]', **props)


def player(s, x, y, camera=None):
    s.node('[node name="Player" parent="Objects" instance=ExtResource("3_player")]', position=f"Vector2({x}, {y})")
    if camera:
        s.node('[node name="Camera2D" type="Camera2D" parent="Objects/Player"]', zoom=ZOOM,
               limit_left="0", limit_top="0", limit_right=str(camera[0]), limit_bottom=str(camera[1]))


def slimes(s, spots):
    s.ext_res("PackedScene", "res://scenes/characters/slime/slime.tscn", "10_slime")
    for i, (x, y) in enumerate(spots):
        s.node(f'[node name="Slime{i + 1}" parent="Objects" instance=ExtResource("10_slime")]',
               position=f"Vector2({x}, {y})")


def npc(s, name, x, y, shirt, hair, lines, wander=24):
    arr = ", ".join('"%s"' % l.replace('"', '\\"') for l in lines)
    s.node(f'[node name="{name}" parent="Objects" instance=ExtResource("5_npc")]',
           position=f"Vector2({x}, {y})", npc_name=f'"{name}"',
           lines=f"Array[String]([{arr}])", shirt_color=col(shirt), hair_color=col(hair),
           wander_radius=f"{float(wander)}")


def exit_area(s, name, x, y, w, h, target, spawn):
    s.node(f'[node name="{name}" type="Area2D" parent="Exits"]', position=f"Vector2({x}, {y})",
           script='ExtResource("7_exit")', target_scene=f'"{target}"', target_spawn=f'"{spawn}"')
    s.node(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Exits/{name}"]',
           shape=s.rect_shape(w, h))


def spawns(s, points):
    s.node('[node name="SpawnPoints" type="Node2D" parent="."]')
    for name, (x, y) in points.items():
        s.node(f'[node name="{name}" type="Marker2D" parent="SpawnPoints"]', position=f"Vector2({x}, {y})")


INTERIOR = "res://scenes/levels/spawn_house_interior.tscn"
VILLAGE = "res://scenes/levels/spawn_village.tscn"
FUTURE = "res://scenes/levels/future_area_placeholder.tscn"


def build_interior():
    grid = {}
    fill(grid, 0, 0, 13, 9, "wall")
    fill(grid, 1, 2, 12, 8, "floor")
    fill(grid, 6, 9, 7, 9, "floor")  # the doorway in the bottom wall

    s = Scene()
    common(s, "SpawnHouseInterior", grid, background=(16, 20, 24))
    block(s, "FloorDecor", "Rug", 120, 124, 56, 36, (150, 60, 60), solid=False)
    block(s, "FloorDecor", "Doormat", 112, 158, 30, 10, (120, 90, 50), solid=False)
    player(s, 40, 100)
    block(s, "Objects", "Bed", 40, 82, 20, 44, (200, 70, 70), "Bed", top=6, top_color=(240, 240, 230))
    block(s, "Objects", "Bookshelf", 88, 44, 32, 22, (110, 70, 40), "Books")
    block(s, "Objects", "Hearth", 184, 46, 24, 22, (230, 130, 40), "Fire", top=6, top_color=(70, 60, 70))
    block(s, "Objects", "Table", 120, 104, 32, 14, (150, 100, 55), "Table")
    block(s, "Objects", "Chest", 192, 132, 16, 12, (190, 140, 50))
    npc(s, "Grandma Elm", 72, 120, (120, 90, 160), (220, 220, 225),
        ["Morning, sleepyhead!", "The wind's calm today. Good day to visit the neighbours.",
         "Take your sword with you. There are slimes about!"], wander=16)
    s.node('[node name="Camera2D" type="Camera2D" parent="."]', position="Vector2(112, 84)", zoom=ZOOM)
    s.node('[node name="Exits" type="Node2D" parent="."]')
    exit_area(s, "ToVillage", 112, 166, 32, 8, VILLAGE, "FromHouse")
    spawns(s, {"Start": (40, 100), "FromOutside": (112, 138)})
    s.write("scenes/levels/spawn_house_interior.tscn")


def build_future_area():
    W, H = 30, 20
    grid = {}
    fill(grid, 0, 0, W - 1, H - 1, "void")
    fill(grid, 1, 1, W - 2, H - 2, "dark")
    fill(grid, 0, 9, 20, 10, "darkpath")

    s = Scene()
    common(s, "FutureAreaPlaceholder", grid, background=(16, 20, 24))
    player(s, 48, 168, camera=(W * T, H * T))
    block(s, "Objects", "ComingSoonSign", 200, 136, 150, 14, (120, 80, 45), "The Lowlands: coming soon!")
    for i, (x, y) in enumerate(((96, 136), (176, 200), (288, 136), (336, 200))):
        block(s, "Objects", f"Lamp{i + 1}", x, y, 4, 14, (40, 45, 55), top=5, top_color=(110, 230, 220))
    for i, (x, y) in enumerate(((120, 80), (260, 260), (400, 120), (60, 280))):
        block(s, "Objects", f"Rock{i + 1}", x, y, 18, 12, (70, 78, 88))
    slimes(s, ((200, 250), (290, 70), (380, 170), (400, 270)))
    s.node('[node name="Exits" type="Node2D" parent="."]')
    exit_area(s, "ToVillage", 8, 160, 16, 32, VILLAGE, "FromFutureArea")
    spawns(s, {"Start": (48, 168), "FromVillage": (48, 168)})
    s.write("scenes/levels/future_area_placeholder.tscn")


if __name__ == "__main__":
    build_tiles_png()
    build_tileset()
    build_interior()
    build_future_area()
    print("done", file=sys.stderr)
