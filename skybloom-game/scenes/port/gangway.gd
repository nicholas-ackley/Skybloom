@tool
class_name Gangway
extends Node2D

## The bridge the airship lets down, one plank after the other. The node's
## position is the top end, at the ship's hatch.

@export var width: float = 14.0:
	set(value):
		width = value
		queue_redraw()
## How far down it reaches when it's all the way out
@export var full_length: float = 34.0
@export var plank_height: float = 4.0
@export var seconds_per_plank: float = 0.09
@export var color: Color = Color(0.66, 0.45, 0.27):
	set(value):
		color = value
		queue_redraw()
## How far it's out right now. 0 = pulled up.
@export var length: float = 0.0:
	set(value):
		length = value
		queue_redraw()


func let_down() -> void:
	await _slide_to(full_length)


func pull_up() -> void:
	await _slide_to(0.0)


func _slide_to(new_length: float) -> void:
	var seconds := absf(new_length - length) / plank_height * seconds_per_plank
	var tween := create_tween()
	tween.tween_property(self, "length", new_length, seconds)
	await tween.finished


func _draw() -> void:
	for i in int(length / plank_height):
		var plank := Rect2(-width / 2.0, i * plank_height, width, plank_height)
		draw_rect(plank, color if i % 2 == 0 else color.lightened(0.1))
		draw_rect(Rect2(plank.position + Vector2(0, plank_height - 1.0), Vector2(width, 1)), color.darkened(0.4))
	if length >= plank_height:
		# Brass rails on both sides
		var reach := floorf(length / plank_height) * plank_height
		for x: float in [-width / 2.0 - 1.0, width / 2.0]:
			draw_rect(Rect2(x, 0, 1, reach), Color(0.84, 0.64, 0.28))
