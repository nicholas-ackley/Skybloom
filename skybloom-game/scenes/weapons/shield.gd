class_name Shield
extends Node2D

## The shield in the player's hand. Hidden until raise() is called.

# Frames in shield_held.png
const FRAME_FRONT := 0
const FRAME_SIDE := 1
const FRAME_BACK := 2

var is_raised := false
var facing := Vector2.DOWN

@onready var sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	hide()


## direction is one of Vector2.UP / DOWN / LEFT / RIGHT
func raise(direction: Vector2) -> void:
	is_raised = true
	facing = direction
	# One pixel further back or forward, so the player's Y-sort draws the
	# shield behind the body when facing away from us
	position.y = -9.0 if direction == Vector2.UP else -7.0
	match direction:
		Vector2.UP:
			sprite.frame = FRAME_BACK
			sprite.position = Vector2(0, -5)
		Vector2.DOWN:
			sprite.frame = FRAME_FRONT
			sprite.position = Vector2(0, 3)
		_:
			sprite.frame = FRAME_SIDE
			sprite.position = Vector2(direction.x * 7, 1)
	sprite.flip_h = direction == Vector2.LEFT
	show()


func lower() -> void:
	is_raised = false
	hide()


## True if something hitting from this position would land on the shield.
func blocks(from_position: Vector2) -> bool:
	var to_attacker := (from_position - get_parent().global_position as Vector2).normalized()
	# Covers a bit more than the quarter in front of the player
	return is_raised and facing.dot(to_attacker) > 0.5


func flash() -> void:
	sprite.modulate = Color(3, 3, 3)
	create_tween().tween_property(sprite, "modulate", Color.WHITE, 0.2)
