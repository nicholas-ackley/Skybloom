@tool
class_name PlaceholderCircle
extends Node2D

## A plain flat circle on the ground with a text in it, standing in for something
## we haven't made yet. You can walk over it.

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


func _draw() -> void:
	draw_circle(Vector2.ZERO, radius, color.darkened(0.35))
	draw_circle(Vector2.ZERO, radius - 2.0, color)
	draw_arc(Vector2.ZERO, radius * 0.8, 0.0, TAU, 64, color.darkened(0.15), 1.0)
	if label != "":
		draw_string(ThemeDB.fallback_font, Vector2(-radius, 5.0), label,
			HORIZONTAL_ALIGNMENT_CENTER, radius * 2.0, 16, Color(0.2, 0.18, 0.22))
