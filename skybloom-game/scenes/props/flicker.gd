class_name Flicker
extends Sprite2D

## Makes a glow breathe a little, for lamps and fire.

## How much the brightness changes: 0 = steady, 1 = all the way to dark
@export_range(0.0, 1.0) var amount: float = 0.1
## How fast it changes
@export var speed: float = 2.0

var time: float = randf() * 100.0 # so two lamps don't pulse together

@onready var full_alpha: float = modulate.a


func _process(delta: float) -> void:
	time += delta * speed
	# Two waves that don't line up look random
	var wave := (sin(time) + sin(time * 2.7)) * 0.25 + 0.5
	modulate.a = full_alpha * (1.0 - amount * wave)
