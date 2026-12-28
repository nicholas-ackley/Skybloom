extends Control

## The sky behind every menu: drifting clouds and the floating island.
## Positions come from the clock, so nothing jumps when you change menus.

## How far right of the middle the island sits on this screen
@export var island_shift := 0.0
## Darkens the sky so a panel on top is easier to read
@export_range(0.0, 1.0) var dim := 0.0

const SLIDE_SPEED := 5.0
const CLOUD_LOOP := 1000.0

## Shared by all menus, so the island slides over from where the last one had it
static var shift_now := 0.0

@onready var island: Sprite2D = $Middle/Island
@onready var clouds: Node2D = $Middle/Clouds
@onready var island_y := island.position.y


func _ready() -> void:
	$Dim.color.a = dim
	_process(0.0)


func _process(delta: float) -> void:
	var seconds := Time.get_ticks_msec() / 1000.0

	shift_now = lerpf(shift_now, island_shift, minf(delta * SLIDE_SPEED, 1.0))
	island.position = Vector2(roundf(shift_now), island_y + roundf(sin(seconds * 0.9) * 3.0))

	for i in clouds.get_child_count():
		var speed := 5.0 + 2.0 * (i % 3)
		var x := fmod(i * 230.0 + seconds * speed, CLOUD_LOOP) - CLOUD_LOOP / 2.0
		clouds.get_child(i).position.x = roundf(x)
