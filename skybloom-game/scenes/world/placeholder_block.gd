@tool
class_name PlaceholderBlock
extends StaticBody2D

## A plain coloured rectangle that stands in for art we haven't made yet:
## houses, furniture, fences, crops, signs...
## Change the size, colour and label in the Inspector and it redraws right away.
##
## The node's position is the BOTTOM-CENTRE of the block. That way Y-sorting
## works: the player is drawn behind a house when standing above it, and in
## front when standing below it.

## Width and height of the solid part, in pixels
@export var size: Vector2 = Vector2(16, 16):
	set(value):
		size = value
		queue_redraw()
@export var color: Color = Color(0.6, 0.6, 0.6):
	set(value):
		color = value
		queue_redraw()
## Extra band drawn on top that you can walk behind, like a roof. 0 = none.
@export var top_height: float = 0.0:
	set(value):
		top_height = value
		queue_redraw()
@export var top_color: Color = Color(0.55, 0.2, 0.2):
	set(value):
		top_color = value
		queue_redraw()
## Text written on the block so you can tell what it is
@export var label: String = "":
	set(value):
		label = value
		queue_redraw()
## Off = the player walks straight over it (rugs, crops, doormats)
@export var solid: bool = true


func _ready() -> void:
	if Engine.is_editor_hint():
		return # only draw in the editor, collision is added when the game runs

	if solid:
		var shape := RectangleShape2D.new()
		shape.size = size
		var collision := CollisionShape2D.new()
		collision.shape = shape
		collision.position = Vector2(0, -size.y / 2.0)
		add_child(collision)
	else:
		collision_layer = 0


func _draw() -> void:
	var body := Rect2(-size.x / 2.0, -size.y, size.x, size.y)
	draw_rect(body, color)
	draw_rect(body, color.darkened(0.35), false, 1.0)

	if top_height > 0.0:
		var top := Rect2(-size.x / 2.0 - 2.0, -size.y - top_height, size.x + 4.0, top_height)
		draw_rect(top, top_color)
		draw_rect(top, top_color.darkened(0.35), false, 1.0)

	if label != "":
		var font := ThemeDB.fallback_font
		var font_size := 8
		var text_y := -size.y / 2.0 + font_size / 2.0 - 1.0
		draw_string(font, Vector2(-size.x / 2.0, text_y), label,
			HORIZONTAL_ALIGNMENT_CENTER, size.x, font_size, Color(1, 1, 1, 0.9))
