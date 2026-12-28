class_name Bow
extends Node2D

## The bow in the player's hand. Hidden until shoot() is called.
## Draws back, lets an arrow go, then lowers.

const ARROW_SCENE := preload("res://scenes/weapons/arrow.tscn")

@export var draw_time: float = 0.2
@export var lower_time: float = 0.15

var is_shooting := false

@onready var sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	hide()


## aim can point anywhere, not just the four walking directions
func shoot(aim: Vector2) -> void:
	is_shooting = true
	rotation = aim.angle()
	# Behind the body when aiming away from us (see sword.gd)
	position.y = -9.0 if aim.y < -0.7 else -7.0
	sprite.frame = 1 # string pulled back
	show()

	var tween := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tween.tween_interval(draw_time)
	tween.tween_callback(_release_arrow.bind(aim))
	tween.tween_interval(lower_time)
	tween.tween_callback(_finish)


func _release_arrow(aim: Vector2) -> void:
	sprite.frame = 0
	var player := get_parent() as Node2D
	var arrow := ARROW_SCENE.instantiate() as Arrow
	arrow.direction = aim
	arrow.position = player.position + aim * 8.0
	player.get_parent().add_child(arrow)


func _finish() -> void:
	hide()
	is_shooting = false
