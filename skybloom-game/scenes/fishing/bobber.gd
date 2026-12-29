class_name Bobber
extends Node2D

## The float at the end of the fishing line. Flies in an arc from start to
## target. In water it stays there, floating. Anywhere else it comes back.
##
## Water is any TileMapLayer in the group "water" (select the layer, then
## Node > Groups). Only the solid part of a tile counts, not the grassy corners.
##
## Like an arrow, the node moves along the ground and the picture is lifted above it.

signal landed_in_water

const PLOP_SOUND := preload("res://assets/Sounds/water_plop.wav")
const THUD_SOUND := preload("res://assets/Sounds/arrow_hit.wav")

# Pictures in bobber.png
const FRAME_AIR := 0
const FRAME_FLOATING := 1

const RIPPLE_COLOR := Color(0.88, 0.96, 1.0)
## Seconds one ripple takes to spread and fade
const RIPPLE_TIME := 1.1

enum { FLYING, FLOATING, ON_GROUND, REELING }

@export var fly_speed: float = 150.0
@export var reel_speed: float = 260.0
## How many pixels it moves up and down on the water, and how long that takes
@export var bob_height: float = 1.5
@export var bob_time: float = 1.8
## Seconds between ripples while floating
@export var ripple_every: float = 1.8
## Seconds it lies on dry ground before it comes back
@export var ground_time: float = 0.35

var pole: FishingPole
var start: Vector2
var target: Vector2
var state := FLYING
## Seconds in the current state
var state_time: float = 0.0
## How far the picture is above the ground or water
var height: float = 0.0
var start_height: float = 0.0
## How much the fishing line hangs down, see fishing_pole.gd
var line_sag: float = 0.0
## Age of each ripple in seconds
var ripples: Array[float] = []
var next_ripple: float = 0.0

@onready var sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	start_height = 18.0
	_update_picture()


func _physics_process(delta: float) -> void:
	state_time += delta
	match state:
		FLYING: _fly()
		FLOATING: _float(delta)
		ON_GROUND:
			if state_time >= ground_time:
				pole.reel_in()
		REELING: _come_back()
	_update_picture()


## Returns false if it can't be reeled in right now.
func reel_in() -> bool:
	if state == FLYING or state == REELING:
		return false
	if state == FLOATING:
		SoundEffect.play(self, PLOP_SOUND, 1.3)
	start = position
	start_height = height
	ripples.clear()
	_change_state(REELING)
	return true


func is_floating() -> bool:
	return state == FLOATING


## Where the fishing line is tied on.
func get_line_end() -> Vector2:
	return sprite.global_position + Vector2(0, -3)


func _change_state(new_state: int) -> void:
	state = new_state
	state_time = 0.0
	sprite.frame = FRAME_FLOATING if state == FLOATING else FRAME_AIR


func _fly() -> void:
	# A short cast shouldn't be over in a blink
	var distance := start.distance_to(target)
	var t := minf(state_time / (0.25 + distance / fly_speed), 1.0)
	position = start.lerp(target, t)
	height = start_height * (1.0 - t) + (10.0 + distance * 0.35) * 4.0 * t * (1.0 - t)
	if t >= 1.0:
		_land()


func _land() -> void:
	height = 0.0
	if _is_water():
		_change_state(FLOATING)
		SoundEffect.play(self, PLOP_SOUND)
		ripples = [0.0]
		next_ripple = 0.25 # a second ring right behind the splash
		landed_in_water.emit()
	else:
		_change_state(ON_GROUND)
		if !_is_open_sky():
			SoundEffect.play(self, THUD_SOUND)


func _float(delta: float) -> void:
	# Dips under at the splash, then settles into a gentle bob
	var dip := -4.0 * exp(-state_time * 5.0) * cos(state_time * 14.0)
	height = dip + sin(state_time * TAU / bob_time) * bob_height
	line_sag = move_toward(line_sag, 0.12, delta * 0.25)

	for i in ripples.size():
		ripples[i] += delta
	ripples = ripples.filter(func(age: float) -> bool: return age < RIPPLE_TIME)
	next_ripple -= delta
	if next_ripple <= 0.0:
		ripples.append(0.0)
		next_ripple = ripple_every


func _come_back() -> void:
	var tip := pole.get_tip()
	var feet := (pole.get_parent() as Node2D).position
	var t := minf(state_time / (0.15 + start.distance_to(feet) / reel_speed), 1.0)
	position = start.lerp(feet, t)
	# Ends up at the tip of the pole
	height = lerpf(start_height, feet.y - tip.y, t) + 10.0 * 4.0 * t * (1.0 - t)
	line_sag = 0.0
	if t >= 1.0:
		queue_free()


func _update_picture() -> void:
	sprite.position.y = -roundf(height)
	queue_redraw()


func _draw() -> void:
	if state == FLOATING:
		for age in ripples:
			var t := age / RIPPLE_TIME
			_draw_ellipse(3.0 + 9.0 * t, Color(RIPPLE_COLOR, 0.8 * (1.0 - t)), false)
	elif height > 1.0:
		_draw_ellipse(2.5, Color(0, 0, 0, 0.25), true) # shadow


## Rings look flat because we see the water from above at an angle.
func _draw_ellipse(radius: float, color: Color, filled: bool) -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
	if filled:
		draw_circle(Vector2.ZERO, radius, color)
	else:
		draw_arc(Vector2.ZERO, radius, 0.0, TAU, 24, color, 1.0)
	draw_set_transform(Vector2.ZERO)


func _is_water() -> bool:
	for layer in get_tree().get_nodes_in_group("water"):
		if layer is TileMapLayer and _on_solid_part(layer):
			return true
	return false


func _on_solid_part(layer: TileMapLayer) -> bool:
	var spot := layer.to_local(global_position)
	var cell := layer.local_to_map(spot)
	var tile := layer.get_cell_tile_data(cell)
	if tile == null:
		return false
	for i in tile.get_collision_polygons_count(0):
		var shape := tile.get_collision_polygon_points(0, i)
		if Geometry2D.is_point_in_polygon(spot - layer.map_to_local(cell), shape):
			return true
	return false


## Solid tiles that aren't water are the sky around the island, or a wall.
func _is_open_sky() -> bool:
	var query := PhysicsPointQueryParameters2D.new()
	query.position = global_position
	query.collision_mask = 1 # layer 1 is "Ground"
	return get_world_2d().direct_space_state.intersect_point(query).any(
		func(hit: Dictionary) -> bool: return hit.collider is TileMapLayer)
