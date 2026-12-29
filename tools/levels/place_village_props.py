"""One-time: puts the plants, street lamps, fire pit, wind and ground shading into the village.

Adds to scenes/levels/spawn_village.tscn, so your own edits there stay. It
stops if the props are already in. Only needed again after build_village.py.

Usage:  python3 tools/levels/place_village_props.py
"""
import base64
import math
import os
import random
import re
import sys

from build_village import (BUILDINGS, CENTER, ROAD_POINTS, ROADS, ROOT, curve, in_field, in_pond,
                           on_land, on_road)

LEVEL = os.path.join(ROOT, "scenes/levels/spawn_village.tscn")
FIRE_PIT = (836, 590)
PLANTS = ("bush", "berry_bush", "tall_grass", "flowers_red", "flowers_blue", "flowers_white")
rng = random.Random(21)


def read_things(level):
    """(x, y, half width, height, space below) of everything standing in the level."""
    things = []
    for name, x, y in re.findall(r'\[node name="(\w+)"[^\]]* parent="Objects"[^\]]*\]\nposition = Vector2\((\S+), (\S+)\)', level):
        x, y = float(x), float(y)
        kind = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
        if kind in BUILDINGS:
            w, h, _, roof = BUILDINGS[kind][:4]
            things.append((x, y, w / 2 + 14, h + roof + 4, 26))
        elif name == "PlayerHouse":
            things.append((x, y, 60, 80, 26))
        elif name == "HotAirBalloon":
            things.append((x, y, 44, 110, 20))
        elif name.startswith("Tree"):
            things.append((x, y, 18, 14, 22))
        elif name != "Player" and not name.startswith("Fence"):
            things.append((x, y, 26, 20, 20))
    return things


def is_free(x, y, things, road_gap):
    if not all(on_land(x + dx, y + dy) for dx, dy in ((-20, 0), (20, 0), (0, -26), (0, 16))):
        return False
    if any(in_pond(x + dx, y + dy) for dx in (-14, 0, 14) for dy in (-10, 0, 10)):
        return False
    if any(in_field(x + dx, y + dy) for dx in (-24, 0, 24) for dy in (-26, 0, 26)):
        return False
    if math.dist((x, y), CENTER) < 104 + road_gap or any(math.dist((x, y), p) < 18 + road_gap for p in ROAD_POINTS):
        return False
    return not any(abs(x - tx) < half and ty - h < y < ty + below for tx, ty, half, h, below in things)


def lamp_spots(things):
    """Four around the center, then along the roads, switching sides."""
    spots = [(CENTER[0] + dx, CENTER[1] + dy) for dx, dy in ((-86, -76), (86, -76), (-86, 84), (86, 84))]
    side = 1
    for road in ROADS:
        points = curve(road)
        walked = 90.0
        for a, b in zip(points, points[1:]):
            step = math.dist(a, b)
            walked += step
            if walked < 150 or step == 0:
                continue
            for s in (side, -side):
                x = round(b[0] - (b[1] - a[1]) / step * 25 * s)
                y = round(b[1] + (b[0] - a[0]) / step * 25 * s) + 3
                if is_free(x, y, things, 3) and all(math.dist((x, y), p) > 95 for p in spots):
                    spots.append((x, y))
                    walked, side = 0.0, -s
                    break
    return spots


def plant_spots(things):
    """Little groups of the same plant, some alone, close together but not on top of each other."""
    spots = []
    for _ in range(420):
        if len(spots) >= 170:
            break
        cx, cy = rng.randint(80, 1610), rng.randint(90, 940)
        kind = rng.choices(PLANTS, (5, 3, 6, 2, 2, 3))[0]
        is_bush = "bush" in kind
        for _ in range(rng.randint(1, 2) if is_bush else rng.randint(2, 5)):
            x, y = round(cx + rng.uniform(-26, 26)), round(cy + rng.uniform(-18, 18))
            if is_free(x, y, things, 12 if is_bush else 7) and \
                    all(math.dist((x, y), p[1:]) > (22 if is_bush or "bush" in p[0] else 12) for p in spots):
                spots.append((kind, x, y))
    return sorted(spots, key=lambda s: s[2])


def flatten_grass(level):
    """The shading replaces the odd darker grass squares, so turn those into normal grass."""
    def swap(match):
        data = bytearray(base64.b64decode(match[2]))
        for cell in range(2, len(data), 12):
            if data[cell + 8] == 1:  # the tile's row
                data[cell + 8] = 0
        return match[1] + base64.b64encode(data).decode() + '"'
    return re.sub(r'(\[node name="Ground"[^\]]*\]\ntile_map_data = PackedByteArray\(")([^"]*)"', swap, level)


def main():
    with open(LEVEL) as f:
        level = f.read()
    if "GroundDetail" in level:
        sys.exit("The props are already in the village.")

    ext = '[ext_resource type="Script" path="res://scenes/world/ground_detail.gd" id="ground_detail"]\n' \
          '[ext_resource type="PackedScene" path="res://scenes/world/wind.tscn" id="wind"]\n'
    for name in PLANTS + ("street_lamp", "fire_pit"):
        ext += f'[ext_resource type="PackedScene" path="res://scenes/props/{name}.tscn" id="{name}"]\n'

    things = read_things(level) + [FIRE_PIT + (44, 34, 34)]
    lamps = lamp_spots(things)
    plants = plant_spots(things + [(x, y, 18, 16, 18) for x, y in lamps])

    def node(parent, name, scene, x, y):
        return f'[node name="{name}" parent="{parent}" instance=ExtResource("{scene}")]\nposition = Vector2({x}, {y})\n\n'

    props = node("Objects", "FirePit", "fire_pit", *FIRE_PIT)
    props += '[node name="StreetLamps" type="Node2D" parent="Objects"]\ny_sort_enabled = true\n\n'
    for i, (x, y) in enumerate(lamps):
        props += node("Objects/StreetLamps", f"StreetLamp{i + 1}", "street_lamp", x, y)
    props += '[node name="Plants" type="Node2D" parent="Objects"]\ny_sort_enabled = true\n\n'
    count = {}
    for kind, x, y in plants:
        count[kind] = count.get(kind, 0) + 1
        root = "".join(part.capitalize() for part in kind.split("_"))
        props += node("Objects/Plants", f"{root}{count[kind]}", kind, x, y)

    detail = '[node name="GroundDetail" type="Node2D" parent="." node_paths=PackedStringArray("layers")]\n' \
             'script = ExtResource("ground_detail")\nlayers = [NodePath("../Ground"), NodePath("../Paths")]\n\n'
    wind = '[node name="Wind" parent="." instance=ExtResource("wind")]\n\n'

    level = flatten_grass(level)
    level = level.replace("[ext_resource", ext + "[ext_resource", 1)
    level = level.replace('[node name="Bridge"', detail + '[node name="Bridge"', 1)
    level = level.replace('[node name="Exits"', props + wind + '[node name="Exits"', 1)
    with open(LEVEL, "w") as f:
        f.write(level)
    print(f"{len(lamps)} lamps, {len(plants)} plants: {count}")


if __name__ == "__main__":
    main()
