class_name Sword
extends Node2D

## The sword in the player's hand. Hidden until swing() is called.
## One swing: pull back, slash (this is when it hurts), a gust of wind flies off,
## follow through. Tweak the times below to change how heavy it feels.

signal struck

const GUST_SCENE := preload("res://scenes/weapons/gust.tscn")

@export var wind_up_time: float = 0.09
@export var strike_time: float = 0.11
@export var follow_through_time: float = 0.17

var is_swinging := false
var is_striking := false

@onready var blade: Sprite2D = $Blade
@onready var slash: Sprite2D = $Slash
@onready var hit_shape: CollisionShape2D = $HitComponent/CollisionShape2D


func _ready() -> void:
	hide()
	hit_shape.disabled = true


## direction is one of Vector2.UP / DOWN / LEFT / RIGHT
func swing(direction: Vector2) -> void:
	is_swinging = true
	rotation = direction.angle()
	# Mirror when facing left so the swing still comes from above
	scale.y = -1.0 if direction == Vector2.LEFT else 1.0
	# One pixel further back or forward, so the player's Y-sort draws the
	# sword behind the body when facing away from us
	position.y = -9.0 if direction == Vector2.UP else -7.0

	blade.rotation_degrees = -85.0
	slash.hide()
	show()

	# Run on physics ticks so the hit area is never skipped
	var tween := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tween.tween_property(blade, "rotation_degrees", -135.0, wind_up_time) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tween.tween_callback(_start_strike.bind(direction))
	tween.tween_property(blade, "rotation_degrees", 80.0, strike_time)
	tween.tween_callback(_end_strike)
	tween.tween_property(blade, "rotation_degrees", 100.0, follow_through_time) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tween.tween_callback(_finish)


func _start_strike(direction: Vector2) -> void:
	is_striking = true
	hit_shape.disabled = false
	struck.emit()

	# Play the slash trail. It outlasts the strike a little, then fades.
	slash.frame = 0
	slash.show()
	var trail := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	trail.tween_property(slash, "frame", slash.hframes - 1, strike_time + follow_through_time * 0.8)
	trail.tween_callback(slash.hide)

	# The wind chases the blade and leaves once the slash is halfway around
	var wind := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	wind.tween_interval(strike_time * 0.5)
	wind.tween_callback(_release_gust.bind(direction))


func _release_gust(direction: Vector2) -> void:
	var player := get_parent() as Node2D
	var gust := GUST_SCENE.instantiate() as Gust
	gust.direction = direction
	gust.position = player.position + Player.CHEST + direction * 16.0
	player.get_parent().add_child(gust)


func _end_strike() -> void:
	is_striking = false
	hit_shape.disabled = true


func _finish() -> void:
	hide()
	is_swinging = false
