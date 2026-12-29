"""One-time generator for the village island (placeholder art).

Everything it draws is flat colours, meant to be replaced by real art.

Writes, relative to skybloom-game/:
  assets/Placeholders/village_tiles.png   flat tiles with curved edges
  tilesets/village_tileset.tres           TileSet using them, paintable as terrains
  scenes/village/*.tscn                   one scene per building and thing to use
  scenes/levels/spawn_village.tscn        the island: roads, shops, farm, bridge east

After this ran once, the scenes are meant to be edited in the Godot editor.
Running it again OVERWRITES those edits. After that, run place_village_props.py
and build_port.py (it swaps the bridge for the airship port).

Usage:  python3 tools/levels/build_village.py
"""
import base64
import math
import os
import random
import struct

from PIL import Image

from build_spawn_area import (FUTURE, INTERIOR, ROOT, T, Scene, block, col, exit_area, fill, npc,
                              player, slimes, spawns)

W, H = 100, 68                 # map size in tiles
CENTER = (704, 500)            # middle of the center circle, in pixels
CIRCLE_RADIUS = 72
BRIDGE_ROWS = (31, 32)

# ---------- tiles
#
# A tile knows which of its 4 corners are filled, so edges can curve. The column
# in village_tiles.png is the sum of the filled corners:
#     1 = top left, 2 = top right, 4 = bottom left, 8 = bottom right
# Column 0 is empty and column 15 is completely filled.

# name: (row, colour, edge colour)
KINDS = {
    "grass": (0, (124, 179, 90), (88, 138, 66)),
    "grass2": (1, (114, 168, 82), (114, 168, 82)),
    "path": (2, (214, 188, 138), (184, 158, 110)),
    "water": (3, (74, 144, 208), (150, 200, 232)),
    "soil": (4, (138, 90, 52), (107, 66, 38)),
    "cliff": (5, (138, 120, 102), (100, 86, 76)),
    "cliff_low": (6, (112, 97, 86), (82, 70, 66)),
}
CORNERS = {1: (0, 0), 2: (1, 0), 4: (0, 1), 8: (1, 1)}


def filled(mask, x, y):
    """Is this spot of the tile (0 to 1) filled? Rounds the corners off."""
    total = 0
    for bit, (cx, cy) in CORNERS.items():
        if mask & bit:
            total += (x if cx else 1 - x) * (y if cy else 1 - y)
    return total >= 0.5


def build_tiles_png():
    img = Image.new("RGBA", (T * 16, T * len(KINDS)))
    for row, colour, edge in KINDS.values():
        for mask in range(1, 16):
            for y in range(T):
                for x in range(T):
                    if not filled(mask, (x + .5) / T, (y + .5) / T):
                        continue
                    near = mask != 15 and not all(
                        filled(mask, (x + .5 + dx) / T, (y + .5 + dy) / T)
                        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
                    img.putpixel((mask * T + x, row * T + y), (edge if near else colour) + (255,))
    img.save(os.path.join(ROOT, "assets/Placeholders/village_tiles.png"))


def outline(mask):
    """Polygons around the filled corners of a tile, for collision."""
    ring = [(1, -8, -8), (2, 8, -8), (8, 8, 8), (4, -8, 8)]
    if mask in (6, 9):  # two opposite corners: two separate triangles
        return [outline(bit)[0] for bit in CORNERS if mask & bit]
    points = []
    for (bit, x, y), (next_bit, nx, ny) in zip(ring, ring[1:] + ring[:1]):
        if mask & bit:
            points += [x, y]
        if bool(mask & bit) != bool(mask & next_bit):
            points += [(x + nx) // 2, (y + ny) // 2]
    return [points]


def build_tileset():
    names = ["grass", "path", "water", "soil", "cliff"]
    lines = [
        '[gd_resource type="TileSet" load_steps=3 format=3]',
        "",
        '[ext_resource type="Texture2D" path="res://assets/Placeholders/village_tiles.png" id="1_tiles"]',
        "",
        '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_village"]',
        'texture = ExtResource("1_tiles")',
    ]
    for kind, (row, _colour, _edge) in KINDS.items():
        for mask in range(0 if kind == "grass" else 1, 16):
            tile = f"{mask}:{row}/0"
            lines.append(f"{tile} = 0")
            # The open side of the grass is solid, so nobody walks off the island.
            # (Column 0 of the grass is an invisible wall for the open sky.)
            solid = 15 - mask if kind == "grass" else mask if kind == "water" else 0
            if solid:
                for i, points in enumerate(outline(solid)):
                    numbers = ", ".join(str(p) for p in points)
                    lines.append(f"{tile}/physics_layer_0/polygon_{i}/points = PackedVector2Array({numbers})")
            if kind in names and mask:
                lines += [f"{tile}/terrain_set = {names.index(kind)}", f"{tile}/terrain = 0"]
                for bit, side in ((8, "bottom_right"), (4, "bottom_left"), (1, "top_left"), (2, "top_right")):
                    if mask & bit:
                        lines.append(f"{tile}/terrains_peering_bit/{side}_corner = 0")
    lines += [
        "",
        "[resource]",
        "physics_layer_0/collision_layer = 1",
    ]
    for i, name in enumerate(names):
        lines += [f"terrain_set_{i}/mode = 1",
                  f'terrain_set_{i}/terrain_0/name = "{name.capitalize()}"',
                  f"terrain_set_{i}/terrain_0/color = {col(KINDS[name][1])}"]
    lines += [
        'custom_data_layer_0/name = "blocks_arrows"',  # off: arrows fly over sky and water
        "custom_data_layer_0/type = 1",
        'sources/0 = SubResource("TileSetAtlasSource_village")',
        "",
    ]
    with open(os.path.join(ROOT, "tilesets/village_tileset.tres"), "w") as f:
        f.write("\n".join(lines))


def encode(cells):
    """cells: (x, y) -> (column, row). Returns Godot's TileMapLayer tile_map_data."""
    data = struct.pack("<H", 0)
    for (x, y), (column, row) in sorted(cells.items(), key=lambda c: (c[0][1], c[0][0])):
        data += struct.pack("<hhHHHH", x, y, 0, column, row, 0)
    return base64.b64encode(data).decode()


def cells_for(kind, is_inside):
    """Tiles covering every spot where is_inside(x, y) (in pixels) is true."""
    cells = {}
    for y in range(H):
        for x in range(W):
            mask = sum(bit for bit, (cx, cy) in CORNERS.items() if is_inside((x + cx) * T, (y + cy) * T))
            if mask:
                cells[(x, y)] = (mask, KINDS[kind][0])
    return cells


# ---------- the shape of things, in pixels

def on_island(x, y):
    a = math.atan2((y - 500) / 420, (x - 700) / 610)
    edge = (1.02 + 0.045 * math.sin(2 * a + 0.6) + 0.055 * math.sin(3 * a + 2.0)
            + 0.035 * math.sin(5 * a + 0.4) + 0.025 * math.sin(8 * a + 1.0) + 0.012 * math.sin(13 * a))
    return math.hypot((x - 700) / 610, (y - 500) / 420) < edge


def on_east_island(x, y):
    a = math.atan2(y - 512, x - 1535)
    return math.hypot((x - 1535) / 80, (y - 512) / 82) < 1 + 0.08 * math.sin(3 * a + 1)


def on_land(x, y):
    return on_island(x, y) or on_east_island(x, y)


def curve(points):
    """A smooth line through the points, as many small steps."""
    ends = [points[0]] + list(points) + [points[-1]]
    line = []
    for p0, p1, p2, p3 in zip(ends, ends[1:], ends[2:], ends[3:]):
        steps = max(2, int(math.dist(p1, p2) / 5))
        for i in range(steps):
            t = i / steps
            line.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                for a, b, c, d in zip(p0, p1, p2, p3)))
    return line + [points[-1]]


ROADS = [
    # Main road: your house, the center, the bridge, the east island
    [(224, 372), (226, 400), (250, 450), (330, 498), (460, 508), (600, 500)],
    [(800, 500), (930, 484), (1060, 508), (1180, 520), (1300, 512), (1610, 512)],
    [(264, 460), (290, 520), (304, 570)],                              # farm
    [(704, 244), (696, 330), (706, 420)],                              # inn
    [(356, 248), (364, 340), (410, 420), (440, 500)],                  # friend's house
    [(528, 306), (540, 380), (590, 420), (640, 450)],                  # clothing store
    [(904, 292), (890, 370), (830, 420), (770, 456)],                  # bar
    [(1100, 368), (1096, 440), (1070, 500)],                           # blacksmith
    [(500, 664), (506, 694), (560, 682), (604, 620), (650, 560)],                  # grocery store
    [(1096, 718), (1090, 748), (1040, 756), (984, 700), (970, 600), (950, 490)],    # alchemist
    [(812, 782), (806, 812), (760, 800), (722, 740), (704, 570)],                  # balloonist
]
ROAD_POINTS = [p for road in ROADS for p in curve(road)]


def on_road(x, y):
    if math.dist((x, y), CENTER) < 104:
        return True
    return any(abs(x - px) < 18 and abs(y - py) < 18 and math.dist((x, y), (px, py)) < 18 for px, py in ROAD_POINTS)


def in_pond(x, y):
    a = math.atan2(y - 776, x - 430)
    return math.hypot((x - 430) / 62, (y - 776) / 40) < 1 + 0.12 * math.sin(2 * a + 1) + 0.08 * math.sin(3 * a)


def in_field(x, y):
    return 216 <= x <= 392 and 592 <= y <= 688


def cliff_cells():
    """Rock under the southern edge, deeper towards the middle, with a ragged bottom."""
    rng = random.Random(4)
    ragged = [rng.choice((0, 0, 1, 1, 2)) for _ in range(W + 1)]

    def deep(x, y, share):
        inner = max(0.0, 1 - ((x - 700) / 620) ** 2) if x < 1360 else 0.35
        depth = int((1 + 5 * inner) * share) + (ragged[int(x // T)] if share == 1 else 0)
        return any(on_land(x, y - k * T) for k in range(depth + 1))

    cells = cells_for("cliff_low", lambda x, y: deep(x, y, 1))
    upper = cells_for("cliff", lambda x, y: deep(x, y, 0.45))
    return cells, upper


# ---------- buildings and things to use

# file: (wall width, wall height, wall colour, roof height, roof colour, label, what the door says)
BUILDINGS = {
    "blacksmith": (112, 52, (150, 146, 152), 26, (72, 76, 92), "Blacksmith",
                   ["The forge is hot, but the shop isn't open yet.", "Clang! Clang! Someone is busy in there."]),
    "friends_house": (88, 48, (222, 214, 180), 26, (92, 148, 92), "Friend's House",
                      ["Nobody answers. They must be out in the village."]),
    "inn": (136, 64, (206, 176, 130), 34, (170, 74, 60), "The Inn",
            ["All rooms are being cleaned. Come back later!"]),
    "bar": (108, 50, (150, 104, 66), 26, (96, 62, 46), "Bar",
            ["You hear laughing and clinking mugs.", "Closed until sundown."]),
    "clothing_store": (100, 50, (226, 190, 204), 26, (164, 96, 140), "Clothing Store",
                       ["New outfits are still being sewn."]),
    "grocery_store": (108, 50, (198, 128, 96), 26, (64, 132, 132), "Grocery Store",
                      ["Fresh food is on its way.", "It smells like apples."]),
    "alchemist": (84, 56, (112, 98, 132), 40, (84, 56, 116), "Alchemist",
                  ["A voice whispers: \"Not yet, dear. It's still bubbling.\""]),
    "balloonist": (96, 50, (160, 192, 208), 26, (226, 164, 72), "Balloonist",
                   ["No flights today. The balloon is out back, though!"]),
}


def prompt(s, parent, action, lines, x=0, y=6):
    texts = ", ".join('"%s"' % line.replace('"', '\\"') for line in lines)
    s.node(f'[node name="InteractPrompt" parent="{parent}" instance=ExtResource("prompt")]',
           position=f"Vector2({x}, {y})", action=f'"{action}"', lines=f"Array[String]([{texts}])")


def build_buildings():
    for name, (w, h, wall, roof_h, roof, label, lines) in BUILDINGS.items():
        s = Scene()
        s.ext_res("Script", "res://scenes/world/placeholder_block.gd", "6_block")
        s.ext_res("PackedScene", "res://scenes/components/interact_prompt.tscn", "prompt")
        root = "".join(part.capitalize() for part in name.split("_"))
        s.node(f'[node name="{root}" type="StaticBody2D"]', script='ExtResource("6_block")',
               size=f"Vector2({w}, {h})", color=col(wall), top_height=f"{float(roof_h)}", top_color=col(roof),
               label=f'"{label}"')
        block(s, ".", "Door", 0, 0, 14, 19, (90, 60, 40), solid=False)
        prompt(s, ".", "Knock", lines)
        s.write(f"scenes/village/{name}.tscn")


def particles(s, name, y, **props):
    s.node(f'[node name="{name}" type="CPUParticles2D" parent="."]', position=f"Vector2(0, {y})",
           emitting="false", one_shot="true", **props)


def thing(name, root, width, depth, action, lines, y=6):
    """The start of a scene with a script, a solid foot and a prompt."""
    s = Scene()
    s.ext_res("Script", f"res://scenes/village/{name}.gd", "1_script")
    s.ext_res("PackedScene", "res://scenes/components/interact_prompt.tscn", "prompt")
    s.node(f'[node name="{root}" type="StaticBody2D"]', script='ExtResource("1_script")')
    s.node('[node name="CollisionShape2D" type="CollisionShape2D" parent="."]',
           position=f"Vector2(0, {-depth / 2:g})", shape=s.rect_shape(width, depth))
    prompt(s, ".", action, lines, y=y)
    return s


def build_things():
    s = thing("anvil", "Anvil", 16, 7, "Hammer", [])
    particles(s, "Sparks", -16, amount="14", lifetime="0.4", explosiveness="1.0", direction="Vector2(0, -1)",
              spread="70.0", initial_velocity_min="40.0", initial_velocity_max="80.0", gravity="Vector2(0, 220)",
              color="Color(1, 0.8, 0.35, 1)")
    s.write("scenes/village/anvil.tscn")

    s = thing("cauldron", "Cauldron", 18, 9, "Stir", [])
    particles(s, "Bubbles", -18, amount="10", lifetime="0.9", explosiveness="0.5", direction="Vector2(0, -1)",
              spread="30.0", initial_velocity_min="10.0", initial_velocity_max="24.0", gravity="Vector2(0, -10)",
              scale_amount_min="1.0", scale_amount_max="2.0")
    s.write("scenes/village/cauldron.tscn")

    s = thing("hot_air_balloon", "HotAirBalloon", 20, 10, "Light the burner", [])
    s.node('[node name="Balloon" type="Node2D" parent="."]')
    s.write("scenes/village/hot_air_balloon.tscn")


# ---------- the level

def tile_layer(s, parent, name, cells, tiles="village", groups=""):
    s.node(f'[node name="{name}" type="TileMapLayer" parent="{parent}"{groups}]',
           tile_map_data=f'PackedByteArray("{encode(cells)}")', tile_set=f'ExtResource("{tiles}")')


def sign(s, name, x, y, text, lines):
    """A sign you can read. The text on it is short, E shows the rest."""
    block(s, "Objects", name, x, y, 30, 11, (120, 80, 45), text)
    prompt(s, f"Objects/{name}", "Read", lines)


def tree_spots(taken):
    """Trees around the shore and in the gaps, away from roads and everything in taken."""
    rng = random.Random(11)
    spots = []
    for _ in range(4000):
        x, y = rng.randint(90, 1320), rng.randint(110, 920)
        room = all(on_land(x + dx, y + dy) for dx, dy in ((-30, 0), (30, 0), (0, -36), (0, 26)))
        if not room or in_pond(x, y) or math.dist((x, y), CENTER) < 190:
            continue
        if any(math.dist((x, y), p) < 46 for p in ROAD_POINTS):
            continue
        if any(abs(x - tx) < tw / 2 + 24 and ty - th - 16 < y < ty + 34 for tx, ty, tw, th in taken):
            continue
        near_shore = not on_island(700 + (x - 700) * 1.18, 500 + (y - 500) * 1.18)
        if rng.random() > (1 if near_shore else 0.25) or any(math.dist((x, y), p) < 58 for p in spots):
            continue
        spots.append((x, y))
        if len(spots) == 46:
            break
    return sorted(spots, key=lambda p: p[1])


def build_village():
    grass = cells_for("grass", on_land)
    for (x, y), (mask, _row) in grass.items():
        if mask == 15 and (x * 7 + y * 13) % 11 == 0:
            grass[(x, y)] = (15, KINDS["grass2"][0])
    ground = {(x, y): (0, 0) for y in range(H) for x in range(W)}  # invisible walls in the sky
    ground.update(grass)
    # The bridge covers the gap between the islands, plus the curved shore at each end
    bridge = {}
    west = max(x for x in range(W // 2, W) if x * T < 1420 and all(
        grass.get((x, y), (0, 0))[0] == 15 for y in BRIDGE_ROWS))
    east = min(x for x in range(west + 2, W) if all(grass.get((x, y), (0, 0))[0] == 15 for y in BRIDGE_ROWS))
    fill(bridge, west + 1, BRIDGE_ROWS[0], east - 1, BRIDGE_ROWS[1], (10, 0))
    for cell in bridge:
        del ground[cell]
    low, high = cliff_cells()
    paths = {c: t for c, t in cells_for("path", on_road).items() if grass.get(c, (0, 0))[0] == 15}

    s = Scene()
    s.ext_res("PackedScene", "res://scenes/houses/door.tscn", "8_door", "uid://b4ubcy44ovgei")
    s.ext_res("PackedScene", "res://scenes/object/tree/small_tree.tscn", "9_tree", "uid://mi126qi5e08f")
    s.ext_res("TileSet", "res://tilesets/village_tileset.tres", "village")
    s.ext_res("Script", "res://scenes/world/placeholder_circle.gd", "circle")
    s.ext_res("PackedScene", "res://scenes/components/interact_prompt.tscn", "prompt")
    village_header(s)
    tile_layer(s, ".", "CliffLow", low)
    tile_layer(s, ".", "Cliff", high)
    tile_layer(s, ".", "Ground", ground)
    tile_layer(s, ".", "Paths", paths)
    tile_layer(s, ".", "Bridge", bridge, "2_tiles")
    tile_layer(s, ".", "Pond", cells_for("water", in_pond),
               groups=' groups=["water"]')  # the fishing pole looks for this group
    tile_layer(s, ".", "Field", cells_for("soil", in_field))
    s.node('[node name="FloorDecor" type="Node2D" parent="."]')
    s.node('[node name="AddCenter" type="Node2D" parent="FloorDecor"]', position="Vector2(%d, %d)" % CENTER,
           script='ExtResource("circle")', radius=f"{float(CIRCLE_RADIUS)}", color=col((186, 184, 190)))
    s.node('[node name="Objects" type="Node2D" parent="."]', y_sort_enabled="true")
    player(s, 224, 404, camera=(W * T, H * T))

    # Nick's fountain, in the middle of the center circle
    s.ext_res("PackedScene", "res://scenes/props/fountain.tscn", "fountain")
    s.node('[node name="Fountain" parent="Objects" instance=ExtResource("fountain")]',
           position="Vector2(%d, %d)" % (CENTER[0], CENTER[1] - 4))

    # Your house has the real door scene on it
    block(s, "Objects", "PlayerHouse", 224, 380, 88, 48, (225, 205, 160), top=26, top_color=(170, 70, 60))
    s.node('[node name="Door" parent="Objects/PlayerHouse" instance=ExtResource("8_door")]', position="Vector2(0, -8)")

    spots = {
        "friends_house": (356, 258), "clothing_store": (528, 316), "inn": (704, 254), "bar": (904, 302),
        "blacksmith": (1100, 378), "alchemist": (1096, 728), "balloonist": (812, 792), "grocery_store": (500, 676),
    }
    taken = [(224, 380, 88, 74), (304, 714, 230, 160), (930, 830, 70, 110)]
    for name, (x, y) in spots.items():
        s.ext_res("PackedScene", f"res://scenes/village/{name}.tscn", name)
        node = "".join(part.capitalize() for part in name.split("_"))
        s.node(f'[node name="{node}" parent="Objects" instance=ExtResource("{name}")]', position=f"Vector2({x}, {y})")
        taken.append((x, y, BUILDINGS[name][0], BUILDINGS[name][1] + BUILDINGS[name][3]))
    for name, node, x, y in (("anvil", "Anvil", 1172, 398), ("cauldron", "Cauldron", 1160, 748),
                             ("hot_air_balloon", "HotAirBalloon", 926, 820)):
        s.ext_res("PackedScene", f"res://scenes/village/{name}.tscn", name)
        s.node(f'[node name="{node}" parent="Objects" instance=ExtResource("{name}")]', position=f"Vector2({x}, {y})")
        taken.append((x, y, 40, 30))

    # Farm: fence with a gap for the road, sign and a few placeholder crops
    fence = (150, 110, 70)
    for name, x, y, w, h in (("FenceTopLeft", 241, 578, 82, 4), ("FenceTopRight", 367, 578, 82, 4),
                             ("FenceBottom", 304, 706, 208, 4), ("FenceLeft", 202, 706, 4, 132),
                             ("FenceRight", 406, 706, 4, 132)):
        block(s, "Objects", name, x, y, w, h, fence)
    sign(s, "FarmSign", 258, 552, "Farm", ["Your farm. Good soil, plenty of sun!"])
    for y, top in ((624, (90, 190, 80)), (664, (150, 90, 200))):
        for x in range(240, 380, 32):
            block(s, "Objects", f"Crop_{x}_{y}", x, y, 6, 6, (70, 150, 60), solid=False, top=4, top_color=top)

    sign(s, "CenterSign", 604, 462, "Map", [
        "North: The Inn. Northwest: Clothing Store, Friend's House.",
        "Northeast: Bar, Blacksmith. East: the bridge.",
        "South: Balloonist, Alchemist, Grocery Store."])
    sign(s, "LowlandsSign", 1510, 484, "East", ["The Lowlands. Mind your step."])

    for i, (x, y) in enumerate(tree_spots(taken)):
        s.node(f'[node name="Tree{i + 1}" parent="Objects" instance=ExtResource("9_tree")]', position=f"Vector2({x}, {y})")

    npc(s, "Mira", 412, 290, (60, 120, 190), (60, 30, 20),
        ["Oh! You're up early.", "My garden's all sky-lilies this year.", "Have you seen the bridge east? Nobody knows where it goes."])
    npc(s, "Bram", 520, 752, (110, 130, 70), (150, 150, 150),
        ["Fish don't bite up here. Too much wind.", "Your farm plot's ready for planting, you know."], wander=16)
    npc(s, "Pip", 890, 600, (230, 160, 50), (200, 120, 40),
        ["I saw slimes down in the south meadow!", "Race you to the bridge!"], wander=40)
    slimes(s, ((570, 830), (640, 872)))

    s.node('[node name="Exits" type="Node2D" parent="."]')
    exit_area(s, "ToHouse", 224, 382, 14, 8, INTERIOR, "FromOutside")
    exit_area(s, "ToFutureArea", 1588, 512, 16, 160, FUTURE, "FromVillage")
    spawns(s, {"Start": (224, 404), "FromHouse": (224, 404), "FromFutureArea": (1552, 512)})
    s.write("scenes/levels/spawn_village.tscn")


def village_header(s):
    """Like common() in build_spawn_area.py, but the ground has several layers."""
    s.ext_res("Script", "res://scenes/world/level.gd", "1_level")
    s.ext_res("TileSet", "res://tilesets/placeholder_tileset.tres", "2_tiles")
    s.ext_res("PackedScene", "res://scenes/characters/player/player.tscn", "3_player", "uid://cki8tavtw740x")
    s.ext_res("PackedScene", "res://scenes/characters/npc/npc.tscn", "5_npc")
    s.ext_res("Script", "res://scenes/world/placeholder_block.gd", "6_block")
    s.ext_res("Script", "res://scenes/world/scene_exit.gd", "7_exit")
    s.node('[node name="SpawnVillage" type="Node2D" node_paths=PackedStringArray("player")]',
           script='ExtResource("1_level")', player='NodePath("Objects/Player")')
    s.node('[node name="Sky" type="ColorRect" parent="."]', offset_right=f"{float(W * T)}",
           offset_bottom=f"{float(H * T)}", mouse_filter="2", color=col((168, 220, 245)))


if __name__ == "__main__":
    build_tiles_png()
    build_tileset()
    build_buildings()
    build_things()
    build_village()
