extends Node2D

## Makes something float: it slowly goes up and down.

@export var height: float = 2.0
@export var speed: float = 1.3

var time := randf() * TAU

@onready var start_y: float = position.y


func _process(delta: float) -> void:
	time += delta
	position.y = start_y + roundf(sin(time * speed) * height)
