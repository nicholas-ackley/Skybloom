@tool
class_name GroundDetail
extends Node2D

## Paints shading, grass blades and pebbles over plain ground tiles, so they
## don't look flat. Put it right below the ground layers in the scene tree.
## It follows whatever you paint on those layers, also in the editor. The look
## itself is in ground_detail.gdshader.

const NONE := 0.0
const GRASS := 0.5
const PATH := 1.0

## The ground layers, bottom one first. The top tile on each spot counts.
@export var layers: Array[TileMapLayer] = []:
	set(value):
		layers = value
		_queue_rebuild()
## Rows in the tileset picture that are grass
@export var grass_rows: Array[int] = [0, 1]:
	set(value):
		grass_rows = value
		_queue_rebuild()
## Rows in the tileset picture that are dirt path
@export var path_rows: Array[int] = [2]:
	set(value):
		path_rows = value
		_queue_rebuild()

## The part of the map that has ground, in pixels
var area := Rect2i()
var rebuild_queued := false


func _ready() -> void:
	material = ShaderMaterial.new()
	material.shader = preload("res://scenes/world/ground_detail.gdshader")
	for layer in layers:
		if layer and !layer.changed.is_connected(_queue_rebuild):
			layer.changed.connect(_queue_rebuild)
	_rebuild()


func _queue_rebuild() -> void:
	if !is_node_ready() or rebuild_queued:
		return
	rebuild_queued = true
	_rebuild.call_deferred()


## Makes a picture of the whole map that says for every pixel what kind of
## ground it is. The shader reads it to know what to draw where. It goes by the
## tiles' own pixels, so curved edges work too.
func _rebuild() -> void:
	rebuild_queued = false
	area = Rect2i()
	for layer in layers:
		if layer and layer.tile_set and layer.get_used_rect().has_area():
			var size := layer.tile_set.tile_size
			var used := layer.get_used_rect()
			var pixels := Rect2i(used.position * size, used.size * size)
			area = area.merge(pixels) if area.has_area() else pixels
	if area.has_area():
		var kinds := Image.create_empty(area.size.x, area.size.y, false, Image.FORMAT_RGBA8)
		for layer in layers:
			if layer and layer.tile_set:
				_stamp_layer(layer, kinds)
		kinds.convert(Image.FORMAT_R8)
		material.set_shader_parameter("kinds", ImageTexture.create_from_image(kinds))
		material.set_shader_parameter("first_pixel", area.position)
	queue_redraw()


func _stamp_layer(layer: TileMapLayer, kinds: Image) -> void:
	var tile_size := layer.tile_set.tile_size
	var tile_pictures := {} # source id: the tileset picture
	var fills := {} # source id and kind: the same size, filled with that kind
	for cell in layer.get_used_cells():
		var id := layer.get_cell_source_id(cell)
		var source := layer.tile_set.get_source(id) as TileSetAtlasSource
		if source == null:
			continue
		if !tile_pictures.has(id):
			var picture := source.texture.get_image()
			if picture.is_compressed():
				picture.decompress()
			picture.convert(Image.FORMAT_RGBA8)
			tile_pictures[id] = picture

		var tile := layer.get_cell_atlas_coords(cell)
		var kind := NONE
		if tile.y in grass_rows:
			kind = GRASS
		elif tile.y in path_rows:
			kind = PATH
		var key := [id, kind]
		if !fills.has(key):
			var size: Vector2i = tile_pictures[id].get_size()
			fills[key] = Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
			fills[key].fill(Color(kind, 0, 0))
		# Only lands where the tile itself isn't see-through
		kinds.blit_rect_mask(fills[key], tile_pictures[id], source.get_tile_texture_region(tile),
			cell * tile_size - area.position)


func _draw() -> void:
	draw_rect(area, Color.WHITE)
