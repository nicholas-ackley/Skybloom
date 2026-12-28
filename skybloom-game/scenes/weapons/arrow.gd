class_name Arrow
extends HitComponent

## Flies straight until it hits an enemy, hits something solid, or runs out of
## range. Set direction before adding it to the level.
##
## The node itself moves along the ground (so Y-sorting works); the picture and
## the hit shape sit at chest height above it.

@export var speed: float = 260.0
@export var max_range: float = 220.0
## Seconds it stays stuck in a wall or tree
@export var stuck_time: float = 0.8

var direction := Vector2.RIGHT
var travelled: float = 0.0
var is_stuck := false
## Tile layer the arrow is currently above (sky, water, walls), if any
var tiles_below: TileMapLayer

@onready var flight: Node2D = $Flight
@onready var tip: CollisionShape2D = $Tip


func _ready() -> void:
	flight.position = Player.CHEST
	flight.rotation = direction.angle()
	tip.position = Player.CHEST + direction * 5.0
	area_entered.connect(_on_area_entered)
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _physics_process(delta: float) -> void:
	if is_stuck:
		return
	position += direction * speed * delta
	travelled += speed * delta
	if travelled > max_range:
		_fade_out()
	elif tiles_below != null and _tile_blocks_arrows():
		_fade_out(stuck_time)


func get_push(_target: Node2D) -> Vector2:
	return direction * knockback


func _on_area_entered(area: Area2D) -> void:
	var hurt := area as HurtComponent
	if !is_stuck and hurt != null and hurt.hurt_by_weapons:
		is_stuck = true
		queue_free()


func _on_body_entered(body: Node2D) -> void:
	if body is TileMapLayer:
		tiles_below = body # solid for walking, but arrows can fly over sky and water
	elif !is_stuck:
		_fade_out(stuck_time)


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


func _fade_out(wait: float = 0.0) -> void:
	is_stuck = true
	set_deferred("monitorable", false)
	var tween := create_tween()
	tween.tween_interval(wait)
	tween.tween_property(self, "modulate:a", 0.0, 0.2)
	tween.tween_callback(queue_free)
