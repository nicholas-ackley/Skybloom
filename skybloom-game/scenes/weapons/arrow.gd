class_name Arrow
extends HitComponent

## Flies until it hits an enemy, hits something solid, or falls to the ground.
## Set direction, speed and hit_damage before adding it to the level (see bow.gd).
##
## Most arrows break and are gone. With luck (recover_chance) one stays where it
## landed until the player walks over it and gets it back.
##
## Every arrow takes the same time to fall, so a faster one gets further.
##
## The node itself moves along the ground (so Y-sorting works); the picture and
## the hit shape start at chest height above it and sink as the arrow falls.

const PICKUP_SCENE := preload("res://scenes/weapons/arrow_pickup.tscn")
const HIT_SOUND := preload("res://assets/Sounds/arrow_hit.wav")
## How far the nose has tipped down when it lands (radians)
const NOSE_DIP := 0.7

@export var speed: float = 260.0
## Seconds until it has fallen to the ground. Range = speed x fall_time.
@export var fall_time: float = 0.6
## Seconds it stays stuck in a wall or tree
@export var stuck_time: float = 0.8
## Seconds it stays stuck in the ground after falling
@export var ground_time: float = 2.0

## Chance that a shot arrow can be picked up again: 0.18 = 18%
@export_range(0.0, 1.0, 0.01) var recover_chance: float = 0.18

var direction := Vector2.RIGHT
var air_time: float = 0.0
var is_stuck := false
## Tile layer the arrow is currently above (sky, water, walls), if any
var tiles_below: TileMapLayer

@onready var flight: Node2D = $Flight
@onready var tip: CollisionShape2D = $Tip


func _ready() -> void:
	_update_height()
	area_entered.connect(_on_area_entered)
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _physics_process(delta: float) -> void:
	if is_stuck:
		return
	position += direction * speed * delta
	air_time += delta
	_update_height()
	if tiles_below != null and _tile_blocks_arrows():
		_hit_something(stuck_time)
	elif air_time >= fall_time:
		_land()


## Falls slowly at first, then faster and faster, like a real arrow.
func _update_height() -> void:
	var fallen := pow(minf(air_time / fall_time, 1.0), 2.0)
	flight.position = Player.CHEST * (1.0 - fallen)
	# Tips toward the ground, which is clockwise when flying right and
	# counterclockwise when flying left
	flight.rotation = direction.angle() + NOSE_DIP * fallen * direction.x
	tip.position = flight.position + Vector2.from_angle(flight.rotation) * 5.0


func _land() -> void:
	if tiles_below != null:
		_fade_out() # nothing to stick in: it fell into the sky or water
	else:
		_hit_something(ground_time)


func _hit_something(wait: float) -> void:
	SoundEffect.play(self, HIT_SOUND)
	if randf() < recover_chance:
		_wait_for_pickup()
	else:
		_fade_out(wait)


func _draw() -> void:
	# Shadow on the ground, so you can see the arrow coming down
	if !is_stuck:
		draw_line(-direction * 6.0, direction * 6.0, Color(0, 0, 0, 0.25), 1.0)


func get_push(_target: Node2D) -> Vector2:
	return direction * knockback


func _on_area_entered(area: Area2D) -> void:
	var hurt := area as HurtComponent
	if !is_stuck and hurt != null and hurt.hurt_by_weapons:
		# Over the sky or water there is no ground for it to drop on
		if tiles_below == null and randf() < recover_chance:
			_wait_for_pickup()
			_drop_to_ground()
		else:
			is_stuck = true
			queue_free()


func _on_body_entered(body: Node2D) -> void:
	if body is TileMapLayer:
		tiles_below = body # solid for walking, but arrows can fly over sky and water
	elif !is_stuck:
		_hit_something(stuck_time)


func _on_body_exited(body: Node2D) -> void:
	if body == tiles_below:
		tiles_below = null


## Walls are marked with "blocks_arrows" in the TileSet's custom data.
## A tileset without that setting stops arrows on every solid tile.
func _tile_blocks_arrows() -> bool:
	var cell := tiles_below.local_to_map(tiles_below.to_local(tip.global_position))
	var tile := tiles_below.get_cell_tile_data(cell)
	if tile == null:
		return false
	if !tile.has_custom_data("blocks_arrows"):
		return true
	return tile.get_custom_data("blocks_arrows")


## Stops flying and can't hurt anything any more.
func _stop() -> void:
	is_stuck = true
	queue_redraw() # removes the shadow
	set_deferred("monitorable", false)


## Stays here until the player walks over it.
func _wait_for_pickup() -> void:
	_stop()
	add_child.call_deferred(PICKUP_SCENE.instantiate())


## Falls straight down, after bouncing off an enemy.
func _drop_to_ground() -> void:
	var tween := create_tween().set_parallel()
	tween.tween_property(flight, "position", Vector2.ZERO, 0.2)
	tween.tween_property(flight, "rotation", direction.angle() + NOSE_DIP * direction.x, 0.2)


func _fade_out(wait: float = 0.0) -> void:
	_stop()
	var tween := create_tween()
	tween.tween_interval(wait)
	tween.tween_property(self, "modulate:a", 0.0, 0.2)
	tween.tween_callback(queue_free)
