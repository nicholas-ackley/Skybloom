"""One-time: builds the airship port and the first places the ship flies to.

- scenes/levels/spawn_village.tscn: takes out the bridge and the little east
  island, makes that side of the village island bigger and puts the port there.
  Your other edits in the level stay. It stops if the port is already in.
- scenes/levels/lowlands.tscn and far_island.tscn: rough places to land.
  These are only written with the port, so later edits are safe.

Only needed again after build_village.py and place_village_props.py.

Usage:  python3 tools/levels/build_port.py
"""
import math
import os
import random
import re
import sys

import build_village as village
from build_spawn_area import (ROOT, T, Scene, block, col, common, fill, npc, player, slimes, spawns)
from build_village import cells_for, encode, sign, tile_layer

LEVEL = os.path.join(ROOT, "scenes/levels/spawn_village.tscn")
WIDTH, HEIGHT = 112, 76          # the new map size in tiles. Same shape as the map screen's picture
WALL_ROWS = 68                   # rows with invisible walls in the sky, as before
PLANKS = (10, 0)                 # the bridge tile in placeholder_tileset.tres

PORT_LAND = (1395, 500, 165, 165)      # x, y, half width, half height of the added land
PIER_ROWS = (31, 33)
PIER_END = 107                   # last column of the pier
SHIP = (1640, 478)
SHOP = (1400, 446)
PLAZA = (1450, 520, 84, 50)
PROPS = {  # scene: spots
    "crate": ((1490, 455), (1512, 462), (1434, 606), (1592, 509), (1716, 506)),
    "crate_stack": ((1476, 598), (1330, 452), (1712, 540)),
    "barrel": ((1466, 446), (1412, 612), (1296, 452), (1576, 507)),
    "sacks": ((1446, 580), (1540, 482)),
    "mooring_post": ((1568, 546), (1616, 546), (1664, 546)),
    "cargo_crane": ((1512, 606),),
}
LAMPS = ((1524, 484), (1408, 566))
SKIFF = (1622, 606)


def in_oval(x, y, oval, wobble=0.0):
    cx, cy, rx, ry = oval
    a = math.atan2((y - cy) / ry, (x - cx) / rx)
    edge = 1 + wobble * (math.sin(3 * a + 1) + 0.6 * math.sin(5 * a + 2))
    return math.hypot((x - cx) / rx, (y - cy) / ry) < edge


def on_land(x, y):
    return village.on_island(x, y) or in_oval(x, y, PORT_LAND, 0.035)


def on_road(x, y):
    if in_oval(x, y, PLAZA) or math.dist((x, y), village.CENTER) < 104:
        return True
    points = [p for p in village.ROAD_POINTS if p[0] < 1420]
    points += [(SHOP[0], y) for y in range(SHOP[1], 512, 4)] + [(x, 520) for x in range(1450, 1550, 4)]
    return any(math.dist((x, y), p) < 18 for p in points)


def cliffs(land, depth_at, seed, width):
    """Rock under the land's southern edge, ragged at the bottom. Returns the lower and upper part."""
    rng = random.Random(seed)
    ragged = [rng.choice((0, 0, 1, 1, 2)) for _ in range(width + 1)]

    def deep(x, y, share):
        depth = int((1 + 5 * depth_at(x)) * share) + (ragged[int(x // T)] if share == 1 else 0)
        return any(land(x, y - k * T) for k in range(depth + 1))

    return (cells_for("cliff_low", lambda x, y: deep(x, y, 1)),
            cells_for("cliff", lambda x, y: deep(x, y, 0.45)))


def pier_cells(grass, start, end, rows):
    """Planks from the last solid grass tile out to the end."""
    rows = range(rows[0], rows[1] + 1)
    first = min(max(x for x in range(start, end) if grass.get((x, y), (0, 0))[0] == 15) for y in rows) + 1
    return {(x, y): PLANKS for y in rows for x in range(first, end + 1)}


def set_size(width, height):
    village.W, village.H = width, height  # cells_for() goes over this many tiles


# ---------- the village

def put_port_in_village():
    with open(LEVEL) as f:
        level = f.read()
    if 'name="Airship"' in level:
        sys.exit("The port is already in the village.")

    set_size(WIDTH, WALL_ROWS)
    grass = cells_for("grass", on_land)
    ground = {(x, y): (0, 0) for y in range(WALL_ROWS) for x in range(WIDTH)}
    ground.update(grass)
    pier = pier_cells(grass, 80, PIER_END, PIER_ROWS)
    for cell in pier:
        del ground[cell]
    paths = {c: t for c, t in cells_for("path", on_road).items() if grass.get(c, (0, 0))[0] == 15}

    def depth_at(x):
        port = 0.55 * max(0.0, 1 - ((x - PORT_LAND[0]) / PORT_LAND[2]) ** 2)
        return max(0.0, 1 - ((x - 700) / 620) ** 2, port)

    low, high = cliffs(on_land, depth_at, 4, WIDTH)

    def replace(pattern, new, count=1):
        nonlocal level
        level, found = re.subn(pattern, lambda _match: new, level, flags=re.S)
        assert found == count, (pattern, found)

    def replace_node(name, new="", parent=r"[^\"]*"):
        replace(rf'\[node name="{name}"[^\]]*parent="{parent}"[^\]]*\].*?(?=\n\[|\Z)', new)

    for name, cells in (("CliffLow", low), ("Cliff", high), ("Ground", ground), ("Paths", paths)):
        replace(rf'(?<=\[node name="{name}" type="TileMapLayer" parent="\."\]\ntile_map_data = PackedByteArray\(")[^"]*',
                encode(cells))
    replace_node("Bridge", '[node name="Pier" type="TileMapLayer" parent="."]\n'
                 f'tile_map_data = PackedByteArray("{encode(pier)}")\ntile_set = ExtResource("2_tiles")\n', r"\.")
    replace(r"offset_right = 1600\.0\noffset_bottom = 1088\.0",
            f"offset_right = {WIDTH * T}.0\noffset_bottom = {HEIGHT * T}.0")
    replace("limit_right = 1600", f"limit_right = {WIDTH * T}")

    # Things that stood on the little east island, at the bridge or where the port is now
    replace_node("InteractPrompt", parent="Objects/LowlandsSign")
    replace_node("CollisionShape2D", parent="Exits/ToFutureArea")
    replace(r'\[sub_resource type="RectangleShape2D" id="RectangleShape2D_1"\]\nsize = Vector2\(16, 160\)\n\n', "")
    for name in ("LowlandsSign", "ToFutureArea", "FromFutureArea", "StreetLamp12", "TallGrass50", "TallGrass51",
                 "TallGrass52", "TallGrass53", "FlowersRed14"):
        replace_node(name)

    replace_node("Bridge", '[node name="Port" parent="QuestSpots" instance=ExtResource("quest_spot")]\n'
                 'position = Vector2(1500, 520)\nstep = "The airship port"\n', "QuestSpots")
    replace_node("Bridge", '[node name="Port" type="Marker2D" parent="MapMarkers"]\nposition = Vector2(1620, 500)\n'
                 'script = ExtResource("map_marker")\nnote = ExtResource("place_port")\nfind_distance = 110.0\n',
                 "MapMarkers")
    replace("place_bridge", "place_port", 2)
    replace("East: the bridge", "East: the airship port")
    replace(r"Have you ever crossed the bridge to the east\?", "Have you ever taken the airship down to the ground?")
    replace(r"Me neither\. Nobody knows where it goes\.", "Me neither. They say it's dark down there.")
    replace(r"Want to race me to the bridge\?", "Want to race me to the airship port?")
    level = re.sub(r"\n{3,}", "\n\n", level)

    # The new things
    s = Scene()
    add_port_scenes(s)
    s.ext_res("PackedScene", "res://scenes/port/skiff.tscn", "skiff")
    s.ext_res("PackedScene", "res://scenes/village/port_shop.tscn", "port_shop")
    s.ext_res("Resource", "res://resources/notes/npc_nettie.tres", "npc_nettie")
    place(s, "PortShop", "port_shop", *SHOP)
    place(s, "Airship", "airship", *SHIP)
    s.nodes[-1] += '\ncaptain_name = "Captain Brass"'
    place(s, "Skiff", "skiff", *SKIFF)
    s.node('[node name="PortCargo" type="Node2D" parent="Objects"]', y_sort_enabled="true")
    for name, spots in PROPS.items():
        for i, (x, y) in enumerate(spots):
            node = "".join(part.capitalize() for part in name.split("_"))
            place(s, f"{node}{i + 1}", name, x, y, "Objects/PortCargo")
    for i, (x, y) in enumerate(LAMPS):
        place(s, f"PortLamp{i + 1}", "street_lamp", x, y, "Objects/StreetLamps")
    sign(s, "PortSign", 1350, 484, "Port", ["The Airship Port. Walk to the end of the dock to fly somewhere."])
    npc(s, "Nettie", 1470, 540, (70, 120, 120), (190, 90, 50),
        ["Mind the crates! This all came in this morning.",
         "Want to go somewhere? Stand by the ship on the dock and call the captain.",
         "He lets the bridge down for anyone."], wander=20)
    s.nodes[-1] += '\nnote = ExtResource("npc_nettie")'

    level = level.replace("[ext_resource", "\n".join(s.ext) + "\n[ext_resource", 1)
    level = level.replace('[node name="Wind"', "\n\n".join(s.nodes) + '\n\n[node name="Wind"', 1)
    markers = {"FromAirship": (SHIP[0], SHIP[1] + 32), "FromPortShop": (SHOP[0], SHOP[1] + 24)}
    text = "".join(f'[node name="{name}" type="Marker2D" parent="SpawnPoints"]\nposition = Vector2({x}, {y})\n\n'
                   for name, (x, y) in markers.items())
    level = level.replace('[node name="MapMarkers"', text + '[node name="MapMarkers"', 1)
    with open(LEVEL, "w") as f:
        f.write(level)


def add_port_scenes(s):
    for name in ("airship",) + tuple(PROPS):
        s.ext_res("PackedScene", f"res://scenes/port/{name}.tscn", name)


def place(s, node, scene, x, y, parent="Objects"):
    s.node(f'[node name="{node}" parent="{parent}" instance=ExtResource("{scene}")]', position=f"Vector2({x}, {y})")


# ---------- places to land

def build_lowlands():
    """The ground. Dark, like the first draft of it at the end of the old bridge."""
    w, h = 44, 28
    ship = (150, 200)
    grid = {}
    fill(grid, 0, 0, w - 1, h - 1, "void")
    fill(grid, 1, 1, w - 2, h - 2, "dark")
    fill(grid, 14, 14, 34, 15, "darkpath")
    fill(grid, 4, 13, 14, 16, "bridge")  # the landing platform

    s = Scene()
    common(s, "Lowlands", grid, background=(16, 20, 24))
    add_port_scenes(s)
    player(s, ship[0], ship[1] + 32, camera=(w * T, h * T))
    place(s, "Airship", "airship", *ship)
    s.nodes[-1] += '\ncaptain_name = "Captain Brass"\nquestion = "Seen enough? Where to next?"'
    for i, (name, x, y) in enumerate((("crate_stack", 92, 268), ("crate", 124, 266), ("barrel", 222, 226))):
        place(s, f"Cargo{i + 1}", name, x, y)
    block(s, "Objects", "ComingSoonSign", 340, 206, 150, 14, (120, 80, 45), "The Lowlands: coming soon!")
    for i, (x, y) in enumerate(((246, 214), (246, 276), (430, 214), (500, 276))):
        block(s, "Objects", f"Lamp{i + 1}", x, y, 4, 14, (40, 45, 55), top=5, top_color=(110, 230, 220))
    for i, (x, y) in enumerate(((290, 110), (400, 350), (560, 150), (120, 370), (600, 330))):
        block(s, "Objects", f"Rock{i + 1}", x, y, 18, 12, (70, 78, 88))
    slimes(s, ((400, 120), (470, 350), (580, 240), (520, 100)))
    spawns(s, {"Start": (ship[0], ship[1] + 32), "FromAirship": (ship[0], ship[1] + 32)})
    s.write("scenes/levels/lowlands.tscn")


def build_far_island():
    """A small empty sky island."""
    w, h = 64, 46
    set_size(w, h)
    ship = (820, 330)
    oval = (400, 370, 290, 200)

    def land(x, y):
        return in_oval(x, y, oval, 0.045)

    def road(x, y):
        return in_oval(x, y, (400, 370, 60, 36)) or (400 <= x <= 720 and abs(y - 368) < 18)

    grass = cells_for("grass", land)
    ground = {(x, y): (0, 0) for y in range(h) for x in range(w)}
    ground.update(grass)
    pier = pier_cells(grass, 30, 57, (22, 24))
    for cell in pier:
        del ground[cell]
    paths = {c: t for c, t in cells_for("path", road).items() if grass.get(c, (0, 0))[0] == 15}
    low, high = cliffs(land, lambda x: max(0.0, 0.8 * (1 - ((x - 400) / 300) ** 2)), 9, w)

    s = Scene()
    village.village_header(s)
    s.nodes[0] = s.nodes[0].replace("SpawnVillage", "FarIsland")
    s.nodes[1] = f'[node name="Sky" type="ColorRect" parent="."]\noffset_right = {w * T}.0\n' \
                 f"offset_bottom = {h * T}.0\nmouse_filter = 2\ncolor = {col((168, 220, 245))}"
    s.ext_res("TileSet", "res://tilesets/village_tileset.tres", "village")
    s.ext_res("PackedScene", "res://scenes/components/interact_prompt.tscn", "prompt")
    s.ext_res("PackedScene", "res://scenes/object/tree/small_tree.tscn", "tree", "uid://mi126qi5e08f")
    s.ext_res("Script", "res://scenes/world/ground_detail.gd", "ground_detail")
    add_port_scenes(s)
    for name in ("wind", "birds", "island_music"):
        s.ext_res("PackedScene", f"res://scenes/world/{name}.tscn", name)
    kinds = ("bush", "tall_grass", "flowers_blue", "flowers_white")
    for name in kinds:
        s.ext_res("PackedScene", f"res://scenes/props/{name}.tscn", name)

    tile_layer(s, ".", "CliffLow", low)
    tile_layer(s, ".", "Cliff", high)
    tile_layer(s, ".", "Ground", ground)
    tile_layer(s, ".", "Paths", paths)
    s.node('[node name="GroundDetail" type="Node2D" parent="." node_paths=PackedStringArray("layers")]',
           script='ExtResource("ground_detail")', layers='[NodePath("../Ground"), NodePath("../Paths")]')
    tile_layer(s, ".", "Pier", pier, "2_tiles")
    s.node('[node name="Objects" type="Node2D" parent="."]', y_sort_enabled="true")
    player(s, ship[0], ship[1] + 32, camera=(w * T, h * T))
    place(s, "Airship", "airship", *ship)
    s.nodes[-1] += '\ncaptain_name = "Captain Brass"\nquestion = "Seen enough? Where to next?"'
    place(s, "Crate1", "crate", 724, 362)
    place(s, "Barrel1", "barrel", 902, 362)
    for i, x in enumerate((740, 800, 860)):
        place(s, f"MooringPost{i + 1}", "mooring_post", x, 402)
    sign(s, "ComingSoonSign", 400, 344, "???", ["Nothing here yet. This island is waiting for ideas!"])

    rng = random.Random(5)
    spots = []
    for kind, amount, gap in (("tree", 16, 52),) + tuple((k, 9, 24) for k in kinds):
        placed = 0
        while placed < amount:
            x, y = rng.randint(120, 680), rng.randint(180, 560)
            room = all(land(x + dx, y + dy) for dx, dy in ((-26, 0), (26, 0), (0, -30), (0, 24)))
            near_road = any(road(x + dx, y + dy) for dx in (-22, 0, 22) for dy in (-20, 0, 34))
            if not room or near_road or any(math.dist((x, y), p) < gap for p in spots):
                continue
            spots.append((x, y))
            placed += 1
            place(s, "".join(part.capitalize() for part in kind.split("_")) + str(placed), kind, x, y)

    for node, name in (("Wind", "wind"), ("Birds", "birds"), ("IslandMusic", "island_music")):
        s.node(f'[node name="{node}" parent="." instance=ExtResource("{name}")]')
    spawns(s, {"Start": (ship[0], ship[1] + 32), "FromAirship": (ship[0], ship[1] + 32)})
    s.write("scenes/levels/far_island.tscn")


if __name__ == "__main__":
    put_port_in_village()
    build_lowlands()
    build_far_island()
