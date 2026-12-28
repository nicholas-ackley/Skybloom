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
const CELL := 16

## The ground layers, bottom one first. The top tile on each spot counts.
@export var layers: Array[TileMapLayer] = []:
	set(value):
		layers = value
		_queue_rebuild()
## Atlas positions of the tiles that are grass
@export var grass_tiles: Array[Vector2i] = [Vector2i(0, 0), Vector2i(1, 0)]:
	set(value):
		grass_tiles = value
		_queue_rebuild()
## Atlas positions of the tiles that are dirt path
@export var path_tiles: Array[Vector2i] = [Vector2i(2, 0)]:
	set(value):
		path_tiles = value
		_queue_rebuild()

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


## Makes a tiny picture with one pixel per tile saying what kind of ground it
## is. The shader reads it to know what to draw where.
func _rebuild() -> void:
	rebuild_queued = false
	area = Rect2i()
	for layer in layers:
		if layer and layer.get_used_rect().has_area():
			area = layer.get_used_rect() if !area.has_area() else area.merge(layer.get_used_rect())
	if area.has_area():
		var kinds := Image.create_empty(area.size.x, area.size.y, false, Image.FORMAT_R8)
		for layer in layers:
			if layer == null:
				continue
			for cell in layer.get_used_cells():
				var tile := layer.get_cell_atlas_coords(cell)
				var kind := NONE
				if tile in grass_tiles:
					kind = GRASS
				elif tile in path_tiles:
					kind = PATH
				var spot := cell - area.position
				kinds.set_pixel(spot.x, spot.y, Color(kind, 0, 0))
		material.set_shader_parameter("kinds", ImageTexture.create_from_image(kinds))
		material.set_shader_parameter("first_cell", area.position)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(area.position * CELL, area.size * CELL), Color.WHITE)
