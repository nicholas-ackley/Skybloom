"""One-time generator for the blank rooms inside the village buildings.

Writes scenes/levels/<building>_interior.tscn for every building in ROOMS, all
from plain rectangles (placeholder_block.gd) and circles (placeholder_circle.gd).

After this ran once, the rooms are meant to be edited in the Godot editor.
Running it again OVERWRITES those edits. To redo only some rooms, name them:

Usage:  python3 tools/levels/build_interiors.py [blacksmith bar ...]
"""
import sys

from build_spawn_area import Scene, T, VILLAGE, ZOOM, block, col, encode_cells, exit_area, fill, spawns

WOOD = (140, 95, 58)
DARK_WOOD = (100, 66, 42)
STONE = (120, 120, 132)
CLOTH = (170, 90, 110)
SHEET = (240, 240, 230)

# Rectangles: (node name, x, y, width, height, colour, label), x,y = bottom middle
# Circles:    (node name, x, y, radius, colour, label),        x,y = middle
# The floor starts at x 16, y 32. The door is in the middle of the bottom wall.
ROOMS = {
    "blacksmith": dict(tiles=(16, 11), spawn="FromBlacksmith", goods="blacksmith_goods", things=[
        ("Forge", 48, 60, 40, 24, (214, 110, 50), "Forge"),
        ("WeaponRack", 200, 46, 56, 12, DARK_WOOD, "Rack"),
        ("Counter", 152, 104, 96, 16, WOOD, ""),
        ("Anvil", 56, 100, 10, STONE, "Anvil"),
        ("Barrel", 32, 144, 8, DARK_WOOD, ""),
        ("Crate", 224, 154, 20, 16, WOOD, ""),
    ]),
    "grocery_store": dict(tiles=(18, 11), spawn="FromGroceryStore", goods="grocery_goods", things=[
        ("ShelfLeft", 56, 48, 64, 14, DARK_WOOD, "Shelf"),
        ("ShelfRight", 232, 48, 64, 14, DARK_WOOD, "Shelf"),
        ("Counter", 144, 92, 96, 16, WOOD, ""),
        ("BinTop", 48, 108, 40, 16, (110, 145, 80), "Bin"),
        ("BinBottom", 48, 148, 40, 16, (110, 145, 80), "Bin"),
        ("BarrelTop", 244, 104, 10, DARK_WOOD, ""),
        ("BarrelBottom", 244, 140, 10, DARK_WOOD, ""),
    ]),
    "clothing_store": dict(tiles=(16, 11), spawn="FromClothingStore", things=[
        ("RackTop", 56, 60, 48, 10, CLOTH, "Rack"),
        ("RackBottom", 56, 104, 48, 10, CLOTH, "Rack"),
        ("Mirror", 120, 46, 18, 12, (170, 205, 215), ""),
        ("Counter", 184, 84, 64, 16, WOOD, "Counter"),
        ("MannequinLeft", 180, 130, 7, (215, 190, 165), ""),
        ("MannequinRight", 216, 130, 7, (215, 190, 165), ""),
    ]),
    "inn": dict(tiles=(20, 11), spawn="FromInn", things=[
        ("KeyShelf", 96, 44, 40, 10, DARK_WOOD, "Keys"),
        ("Counter", 96, 88, 80, 16, WOOD, "Counter"),
        ("BedLeft", 200, 76, 20, 40, (80, 110, 170), "Bed"),
        ("BedMiddle", 244, 76, 20, 40, (80, 110, 170), "Bed"),
        ("BedRight", 288, 76, 20, 40, (80, 110, 170), "Bed"),
        ("Table", 248, 136, 14, WOOD, "Table"),
        ("StoolLeft", 222, 136, 5, DARK_WOOD, ""),
        ("StoolRight", 274, 136, 5, DARK_WOOD, ""),
        ("Hearth", 34, 142, 24, 22, (214, 110, 50), "Fire"),
    ]),
    "bar": dict(tiles=(18, 11), spawn="FromBar", things=[
        ("BottleShelf", 120, 44, 120, 10, DARK_WOOD, "Bottles"),
        ("Counter", 120, 84, 144, 16, WOOD, "Counter"),
        ("Stool1", 72, 94, 5, DARK_WOOD, ""),
        ("Stool2", 104, 94, 5, DARK_WOOD, ""),
        ("Stool3", 136, 94, 5, DARK_WOOD, ""),
        ("Stool4", 168, 94, 5, DARK_WOOD, ""),
        ("Keg", 252, 52, 12, WOOD, "Keg"),
        ("TableLeft", 64, 136, 14, WOOD, "Table"),
        ("TableRight", 224, 124, 14, WOOD, "Table"),
    ]),
    "alchemist": dict(tiles=(14, 11), spawn="FromAlchemist", things=[
        ("BookShelf", 48, 46, 48, 12, DARK_WOOD, "Books"),
        ("PotionShelf", 176, 46, 48, 12, DARK_WOOD, "Potions"),
        ("Cauldron", 72, 92, 14, (85, 130, 90), "Pot"),
        ("Counter", 168, 96, 56, 16, WOOD, "Counter"),
        ("PlantLeft", 30, 146, 8, (90, 140, 80), ""),
        ("PlantRight", 194, 146, 8, (90, 140, 80), ""),
    ]),
    "friends_house": dict(tiles=(14, 10), spawn="FromFriendsHouse", things=[
        ("Bed", 188, 80, 20, 40, (90, 150, 100), "Bed"),
        ("Bookshelf", 48, 46, 32, 12, DARK_WOOD, "Books"),
        ("Stove", 112, 50, 24, 16, STONE, "Stove"),
        ("Table", 96, 94, 14, WOOD, "Table"),
        ("StoolLeft", 70, 94, 5, DARK_WOOD, ""),
        ("StoolRight", 122, 94, 5, DARK_WOOD, ""),
        ("Chest", 30, 138, 16, 12, (190, 140, 50), ""),
    ]),
    "balloonist": dict(tiles=(16, 10), spawn="FromBalloonist", things=[
        ("Workbench", 60, 52, 56, 16, WOOD, "Workbench"),
        ("Shelf", 196, 46, 48, 12, DARK_WOOD, "Shelf"),
        ("MapTable", 184, 96, 48, 20, WOOD, "Maps"),
        ("Basket", 56, 108, 14, (190, 145, 85), "Basket"),
        ("Crate", 224, 138, 16, 14, DARK_WOOD, ""),
    ]),
    "port_shop": dict(tiles=(16, 11), spawn="FromPortShop", goods="port_goods", things=[
        ("ShelfLeft", 56, 48, 64, 14, DARK_WOOD, "Shelf"),
        ("ShelfRight", 200, 48, 64, 14, DARK_WOOD, "Shelf"),
        ("Counter", 128, 92, 96, 16, WOOD, ""),
        ("CrateTop", 34, 118, 20, 18, WOOD, "Box"),
        ("CrateBottom", 34, 150, 20, 18, WOOD, "Box"),
        ("Barrel", 226, 146, 9, DARK_WOOD, ""),
    ]),
}


def build_room(name, tiles, spawn, things, goods=""):
    w, h = tiles
    middle = w * T // 2
    bottom = h * T
    floor, walls = {}, {}
    fill(walls, 0, 0, w - 1, h - 1, "wall")
    fill(floor, 1, 2, w - 2, h - 2, "floor")
    fill(floor, w // 2 - 1, h - 1, w // 2, h - 1, "floor")  # the doorway
    for cell in floor:
        del walls[cell]

    s = Scene()
    s.ext_res("Script", "res://scenes/world/level.gd", "level")
    s.ext_res("TileSet", "res://tilesets/placeholder_tileset.tres", "2_tiles")
    s.ext_res("PackedScene", "res://scenes/characters/player/player.tscn", "player", "uid://cki8tavtw740x")
    s.ext_res("Script", "res://scenes/world/placeholder_block.gd", "6_block")
    if any(len(t) == 6 for t in things):
        s.ext_res("Script", "res://scenes/world/placeholder_circle.gd", "circle")
    s.ext_res("Script", "res://scenes/world/scene_exit.gd", "7_exit")
    s.ext_res("AudioStream", "res://assets/Sounds/door_open.wav", "door_sound")
    if goods:
        s.ext_res("PackedScene", f"res://scenes/shops/{goods}.tscn", "goods")

    root = name.title().replace("_", "") + "Interior"
    s.node(f'[node name="{root}" type="Node2D" node_paths=PackedStringArray("player")]',
           script='ExtResource("level")', player='NodePath("Objects/Player")')
    s.node('[node name="Background" type="ColorRect" parent="."]',
           offset_left="-400.0", offset_top="-300.0", offset_right="800.0", offset_bottom="600.0",
           mouse_filter="2", color=col((16, 20, 24)))
    # Floor and walls are separate layers so each can get its own art
    for layer, grid in (("Floor", floor), ("Walls", walls)):
        s.node(f'[node name="{layer}" type="TileMapLayer" parent="."]',
               tile_map_data=f'PackedByteArray("{encode_cells(grid)}")', tile_set='ExtResource("2_tiles")')
    s.node('[node name="FloorDecor" type="Node2D" parent="."]')
    block(s, "FloorDecor", "Doormat", middle, bottom - 2, 30, 10, (120, 90, 50), solid=False)
    s.node('[node name="Objects" type="Node2D" parent="."]', y_sort_enabled="true")
    s.node('[node name="Player" parent="Objects" instance=ExtResource("player")]',
           position=f"Vector2({middle}, {bottom - 22})")

    for thing in things:
        if len(thing) == 7:
            node, x, y, tw, th, color, label = thing
            bed = dict(top=6, top_color=SHEET) if label == "Bed" else {}
            block(s, "Objects", node, x, y, tw, th, color, label, **bed)
        else:
            node, x, y, radius, color, label = thing
            props = dict(position=f"Vector2({x}, {y})", script='ExtResource("circle")',
                         radius=f"{float(radius)}", color=col(color))
            if label:
                props.update(label=f'"{label}"', label_size="8", label_color="Color(1, 1, 1, 0.9)")
            s.node(f'[node name="{node}" type="Node2D" parent="Objects"]', **props, solid="true")
        if node == "Counter":
            # Anything put under Goods is drawn on top of the counter
            s.node('[node name="Goods" type="Node2D" parent="Objects/Counter"]',
                   position=f"Vector2(0, {-th // 2})")
            if goods:
                s.node('[node name="ShopGoods" parent="Objects/Counter/Goods" instance=ExtResource("goods")]')

    s.node('[node name="Camera2D" type="Camera2D" parent="."]',
           position=f"Vector2({middle}, {bottom // 2 + 4})", zoom=ZOOM)
    s.node('[node name="Exits" type="Node2D" parent="."]')
    exit_area(s, "ToVillage", middle, bottom + 6, 32, 8, VILLAGE, spawn)
    s.nodes[-2] += '\nsound = ExtResource("door_sound")'
    spawns(s, {"FromOutside": (middle, bottom - 22)})
    s.write(f"scenes/levels/{name}_interior.tscn")


if __name__ == "__main__":
    for room in sys.argv[1:] or ROOMS:
        build_room(room, **ROOMS[room])
