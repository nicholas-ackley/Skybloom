class_name Plant
extends Area2D

## A bush, flower patch or clump of grass. It rustles when the player walks
## through it, and shakes hard and drops leaves when you press E next to it.
## The node's position is where it meets the ground, so Y-sorting works.
## "Art" sits 8 pixels higher because the player's body does too: that way you
## walk behind and in front of a plant at the right moment.

const RUSTLE := preload("res://assets/Sounds/leaves_rustle.wav")

## How far it leans when shaken, in degrees. Flowers lean more than bushes.
@export var shake_angle: float = 12.0
## Higher = a lighter, thinner rustle
@export var rustle_pitch: float = 1.0

var player_is_near: bool = false
var shaking: Tween

@onready var sprite: Sprite2D = $Art/Sprite2D
@onready var leaves: CPUParticles2D = $Art/Leaves


func _ready() -> void:
	add_to_group("plants") # wind.gd makes this whole group sway
	collision_layer = 0
	collision_mask = 2 # layer 2 is "Player"
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	sprite.flip_h = randf() < 0.5 # so a row of them doesn't look copied


func _unhandled_input(event: InputEvent) -> void:
	if player_is_near and event.is_action_pressed("interact"):
		shake()


## The full shake, with falling leaves. This is the place to drop berries
## or seeds later.
func shake() -> void:
	_lean(shake_angle, 6)
	leaves.restart()
	SoundEffect.play(self, RUSTLE, rustle_pitch)


## A slow lean, used by the wind
func sway() -> void:
	if shaking and shaking.is_running():
		return
	shaking = create_tween().set_trans(Tween.TRANS_SINE)
	shaking.tween_interval(randf_range(0.0, 0.8)) # not all at the same moment
	for angle: float in [0.8, 0.3, 0.7, 0.0]:
		shaking.tween_property(sprite, "skew", deg_to_rad(shake_angle * angle), 0.9)


func _lean(angle: float, swings: int) -> void:
	if shaking:
		shaking.kill()
	shaking = create_tween().set_trans(Tween.TRANS_SINE)
	var side := 1.0 if randf() < 0.5 else -1.0
	for i in swings:
		# Each swing goes the other way and a bit less far
		var amount := angle * side * (1.0 - float(i) / swings)
		shaking.tween_property(sprite, "skew", deg_to_rad(amount), 0.07)
		side = -side
	shaking.tween_property(sprite, "skew", 0.0, 0.08)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		player_is_near = true
		_lean(shake_angle * 0.5, 3)
		SoundEffect.play(self, RUSTLE, rustle_pitch * 1.3)


func _on_body_exited(body: Node2D) -> void:
	if body is Player:
		player_is_near = false
