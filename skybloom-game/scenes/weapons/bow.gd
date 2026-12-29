class_name Bow
extends Node2D

## The bow in the player's hand. Hidden until start_drawing() is called.
## Hold to pull the string back, then release() lets the arrow go. The further
## it's pulled, the faster and further the arrow flies and the more it hurts.
## Every shot uses one arrow from the inventory.

const ARROW_SCENE := preload("res://scenes/weapons/arrow.tscn")
const RELEASE_SOUND := preload("res://assets/Sounds/bow_release.wav")

# Frames in bow_held.png: 0 is just after a shot, 1 to 5 are pulled further and further
const FRAME_SHOT := 0
const FRAME_FIRST_PULL := 1
const FRAME_FULL_PULL := 5

## Seconds of holding to pull it all the way back
@export var full_draw_time: float = 0.9
## Even a quick click pulls it back for this long
@export var min_draw_time: float = 0.12
@export var lower_time: float = 0.15

@export_group("Arrow at the weakest and the full pull")
@export var min_arrow_speed: float = 110.0
@export var max_arrow_speed: float = 260.0
@export var min_damage: int = 1
@export var max_damage: int = 3
@export var min_knockback: float = 50.0
@export var max_knockback: float = 130.0

## True from the first pull until the bow is lowered again
var is_shooting := false
var is_drawing := false
var draw_time: float = 0.0
var aim := Vector2.RIGHT

@onready var sprite: Sprite2D = $Sprite2D
@onready var draw_sound: AudioStreamPlayer2D = $DrawSound


func _ready() -> void:
	hide()


func _physics_process(delta: float) -> void:
	if !is_drawing:
		return
	var was_full := get_charge() >= 1.0
	draw_time += delta
	sprite.frame = FRAME_FIRST_PULL + int(get_charge() * (FRAME_FULL_PULL - FRAME_FIRST_PULL))
	if get_charge() >= 1.0 and !was_full:
		_flash() # it won't get any stronger


## How far the string is pulled back: 0 = barely, 1 = all the way.
func get_charge() -> float:
	return clampf(draw_time / full_draw_time, 0.0, 1.0)


func start_drawing(direction: Vector2) -> void:
	is_shooting = true
	is_drawing = true
	draw_time = 0.0
	sprite.frame = FRAME_FIRST_PULL
	aim_at(direction)
	draw_sound.play()
	show()


## direction can point anywhere, not just the four walking directions
func aim_at(direction: Vector2) -> void:
	aim = direction
	rotation = aim.angle()
	# Behind the body when aiming away from us (see sword.gd)
	position.y = -9.0 if aim.y < -0.7 else -7.0


func can_release() -> bool:
	return is_drawing and draw_time >= min_draw_time


func release() -> void:
	is_drawing = false
	draw_sound.stop()
	sprite.frame = FRAME_SHOT
	_shoot_arrow(get_charge())

	var tween := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tween.tween_interval(lower_time)
	tween.tween_callback(_finish)


## Puts the bow away without shooting.
func cancel() -> void:
	is_drawing = false
	draw_sound.stop()
	_finish()


func _shoot_arrow(charge: float) -> void:
	if !Inventory.remove_item(Inventory.ARROW):
		return
	var player := get_parent() as Node2D
	var arrow := ARROW_SCENE.instantiate() as Arrow
	arrow.direction = aim
	arrow.speed = lerpf(min_arrow_speed, max_arrow_speed, charge)
	arrow.knockback = lerpf(min_knockback, max_knockback, charge)
	# Whole numbers only, so the top damage needs a full pull
	arrow.hit_damage = min_damage + int(charge * (max_damage - min_damage))
	arrow.position = player.position + aim * 8.0
	player.get_parent().add_child(arrow)
	# A weak shot sounds duller
	SoundEffect.play(self, RELEASE_SOUND, lerpf(0.8, 1.1, charge))


func _flash() -> void:
	sprite.modulate = Color(3, 3, 3)
	create_tween().tween_property(sprite, "modulate", Color.WHITE, 0.2)


func _finish() -> void:
	hide()
	is_shooting = false
