class_name LevelMap

## Makes the map picture of a level, straight from its tiles, so the map always
## matches the level when you change it in the editor. Also finds where the map
## icons go and where the doors are.

## The level needs a ColorRect named "Sky" that covers all of it.
const SKY := "Sky"
const TREE_SCENE := "res://scenes/object/tree/small_tree.tscn"
const TREE_COLOR := Color(0.22, 0.42, 0.26)

var picture: ImageTexture
## The size of the level in pixels
var level_size: Vector2
## Each is {"note": NoteData, "position": Vector2}
var places: Array[Dictionary] = []
## The scene behind each door or exit, to where that exit is
var exits: Dictionary[String, Vector2] = {}


func _init(level_path: String, picture_size: Vector2i) -> void:
	# The level is never added to the game, so nothing in it runs
	var level := (load(level_path) as PackedScene).instantiate()
	var sky := level.get_node(SKY) as ColorRect
	level_size = sky.size

	var image := Image.create_empty(int(level_size.x), int(level_size.y), false, Image.FORMAT_RGBA8)
	image.fill(sky.color)
	for layer in level.get_children():
		if layer is TileMapLayer:
			_paint_layer(image, layer)
	image.resize(picture_size.x, picture_size.y, Image.INTERPOLATE_BILINEAR)

	for node in level.find_children("*", "Node2D", true, false):
		var spot := _get_position_in(level, node)
		if node is MapMarker and node.note != null:
			places.append({"note": node.note, "position": spot})
		elif node is SceneExit:
			exits[node.target_scene] = spot
		elif node.scene_file_path == TREE_SCENE:
			var dot := Vector2i(spot * Vector2(picture_size) / level_size)
			image.fill_rect(Rect2i(dot - Vector2i(2, 5), Vector2i(4, 5)), TREE_COLOR)
	level.free()
	picture = ImageTexture.create_from_image(image)


func _paint_layer(image: Image, layer: TileMapLayer) -> void:
	var images: Dictionary[TileSetAtlasSource, Image] = {}
	for cell in layer.get_used_cells():
		var source := layer.tile_set.get_source(layer.get_cell_source_id(cell)) as TileSetAtlasSource
		if source == null:
			continue
		if source not in images:
			images[source] = source.texture.get_image()
			images[source].convert(Image.FORMAT_RGBA8)
		var region := source.get_tile_texture_region(layer.get_cell_atlas_coords(cell))
		var corner := layer.position + layer.map_to_local(cell) - region.size / 2.0
		image.blend_rect(images[source], region, Vector2i(corner))


## Like global_position, which only works for nodes that are in the game.
func _get_position_in(level: Node, node: Node2D) -> Vector2:
	var spot := node.position
	var parent := node.get_parent()
	while parent != level:
		if parent is Node2D:
			spot = parent.transform * spot
		parent = parent.get_parent()
	return spot
