class_name FishingPole
extends Node2D

## The fishing pole in the player's hand. Hidden until start_charging() is called.
## Hold to swing it back, then cast() throws the bobber. The longer it's held,
## the further the bobber goes. reel_in() brings it back.

const BOBBER_SCENE := preload("res://scenes/fishing/bobber.tscn")
const CAST_SOUND := preload("res://assets/Sounds/pole_cast.wav")

const LINE_COLOR := Color(0.95, 0.94, 0.88, 0.85)
const BAR_SIZE := Vector2(20, 3)
## Where the charge bar goes, measured from the player's feet
const BAR_POSITION := Vector2(-10, -31)

## Seconds of holding for the longest cast
@export var full_charge_time: float = 1.0
## Even a quick click swings it back for this long
@export var min_charge_time: float = 0.12

@export_group("Cast distance in pixels (a tile is 16)")
@export var min_distance: float = 22.0
@export var max_distance: float = 92.0

@export_group("How far the pole leans up from the ground, in degrees")
@export var rest_lean: float = 35.0
@export var back_lean: float = 130.0
@export var cast_lean: float = 10.0

## True from the first pull until the bobber is back and the pole is put away
var is_fishing := false
var is_charging := false
var charge_time: float = 0.0
var aim := Vector2.RIGHT
## Current lean of the pole in degrees: 0 = flat toward the water, 90 = straight up
var lean: float = 35.0
var bobber: Bobber
var lean_tween: Tween

@onready var sprite: Sprite2D = $Sprite2D
@onready var pole_length: float = sprite.texture.get_width() + sprite.offset.x


func _ready() -> void:
	hide()


func _physics_process(delta: float) -> void:
	if !is_fishing:
		return
	if is_charging:
		var was_full := get_charge() >= 1.0
		charge_time += delta
		lean = lerpf(rest_lean, back_lean, ease(get_charge(), 0.6))
		if get_charge() >= 1.0 and !was_full:
			_flash() # it won't go any further
	elif !is_instance_valid(bobber):
		_finish()
		return
	_update_pole()
	queue_redraw() # the line and the charge bar


## 0 = shortest cast, 1 = longest.
func get_charge() -> float:
	return clampf(charge_time / full_charge_time, 0.0, 1.0)


func start_charging(direction: Vector2) -> void:
	is_fishing = true
	is_charging = true
	charge_time = 0.0
	lean = rest_lean
	aim_at(direction)
	_update_pole()
	show()


## direction can point anywhere, not just the four walking directions
func aim_at(direction: Vector2) -> void:
	aim = direction
	# Behind the body when aiming away from us (see sword.gd)
	position.y = -9.0 if aim.y < -0.7 else -7.0
	# Held to the side when aiming up or down, so it doesn't cover the face
	position.x = roundf(5.0 * (1.0 - absf(aim.x)))


func can_cast() -> bool:
	return is_charging and charge_time >= min_charge_time


func cast() -> void:
	is_charging = false
	_swing_to(cast_lean, 0.1)
	lean_tween.tween_property(self, "lean", rest_lean, 0.4).set_trans(Tween.TRANS_SINE)

	var player := get_parent() as Node2D
	bobber = BOBBER_SCENE.instantiate() as Bobber
	bobber.pole = self
	bobber.start = player.position + aim * 8.0
	bobber.target = player.position + aim * lerpf(min_distance, max_distance, get_charge())
	bobber.position = bobber.start
	player.get_parent().add_child(bobber)
	SoundEffect.play(self, CAST_SOUND, lerpf(1.15, 0.9, get_charge()))


## Pulls the bobber back. Does nothing while it's still flying or already on its way.
func reel_in() -> void:
	if is_instance_valid(bobber) and bobber.reel_in():
		_swing_to(75.0, 0.2)


## Stops fishing at once, wherever the bobber is.
func put_away() -> void:
	if is_instance_valid(bobber):
		bobber.queue_free()
	_finish()


## The end of the pole, where the line starts.
func get_tip() -> Vector2:
	return to_global(_tip_offset())


## The pole leans toward or away from the water, seen from above at an angle.
## So pointing at or away from us it looks shorter than from the side.
func _tip_offset() -> Vector2:
	var angle := deg_to_rad(lean)
	return (aim * cos(angle) + Vector2.UP * sin(angle) * 0.8) * pole_length


func _update_pole() -> void:
	var tip := _tip_offset()
	sprite.rotation = tip.angle()
	sprite.scale.x = maxf(tip.length() / pole_length, 0.25)
	sprite.flip_v = tip.x < 0.0 # keeps the reel under the pole


func _swing_to(new_lean: float, seconds: float) -> void:
	if lean_tween != null:
		lean_tween.kill()
	lean_tween = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	lean_tween.tween_property(self, "lean", new_lean, seconds)


func _draw() -> void:
	if is_charging:
		var corner := BAR_POSITION - position
		draw_rect(Rect2(corner - Vector2.ONE, BAR_SIZE + Vector2.ONE * 2.0), Color(0.17, 0.09, 0.11))
		var color := Color(0.36, 0.78, 0.3).lerp(Color(0.94, 0.76, 0.24), get_charge())
		draw_rect(Rect2(corner, Vector2(roundf(BAR_SIZE.x * get_charge()), BAR_SIZE.y)), color)
	elif is_instance_valid(bobber):
		_draw_line_to(to_local(bobber.get_line_end()))


## The fishing line. It hangs down a little once the bobber floats.
func _draw_line_to(end: Vector2) -> void:
	var from := _tip_offset()
	var middle := (from + end) / 2.0 + Vector2(0, bobber.line_sag * from.distance_to(end))
	var points := PackedVector2Array()
	for i in 13:
		var t := i / 12.0
		points.append(from.lerp(middle, t).lerp(middle.lerp(end, t), t))
	draw_polyline(points, LINE_COLOR, 1.0)


func _flash() -> void:
	sprite.modulate = Color(3, 3, 3)
	create_tween().tween_property(sprite, "modulate", Color.WHITE, 0.2)


func _finish() -> void:
	hide()
	is_fishing = false
	is_charging = false
	bobber = null
	if lean_tween != null:
		lean_tween.kill()
