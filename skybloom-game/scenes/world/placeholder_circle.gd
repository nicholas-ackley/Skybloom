@tool
class_name PlaceholderCircle
extends Node2D

## A plain flat circle with a text in it, standing in for something round we
## haven't made yet: the village center, a barrel, a table, a stool...
## The node's position is the MIDDLE of the circle.

@export var radius: float = 72.0:
	set(value):
		radius = value
		queue_redraw()
@export var color: Color = Color(0.7, 0.7, 0.72):
	set(value):
		color = value
		queue_redraw()
@export var label: String = "":
	set(value):
		label = value
		queue_redraw()
@export var label_size: int = 16:
	set(value):
		label_size = value
		queue_redraw()
@export var label_color: Color = Color(0.2, 0.18, 0.22):
	set(value):
		label_color = value
		queue_redraw()
## On = the player bumps into it (barrels, tables). Off = you walk over it.
@export var solid: bool = false


func _ready() -> void:
	if Engine.is_editor_hint() or !solid:
		return # collision is only added when the game runs

	var shape := CircleShape2D.new()
	shape.radius = radius
	var collision := CollisionShape2D.new()
	collision.shape = shape
	var body := StaticBody2D.new()
	body.add_child(collision)
	add_child(body)


func _draw() -> void:
	var edge := 2.0 if radius > 20.0 else 1.0
	draw_circle(Vector2.ZERO, radius, color.darkened(0.35))
	draw_circle(Vector2.ZERO, radius - edge, color)
	if radius > 20.0:
		draw_arc(Vector2.ZERO, radius * 0.8, 0.0, TAU, 64, color.darkened(0.15), 1.0)
	if label != "":
		# Small circles may have a text wider than they are
		var width := maxf(radius * 2.0, 60.0)
		draw_string(ThemeDB.fallback_font, Vector2(-width / 2.0, label_size * 0.3), label,
			HORIZONTAL_ALIGNMENT_CENTER, width, label_size, label_color)
