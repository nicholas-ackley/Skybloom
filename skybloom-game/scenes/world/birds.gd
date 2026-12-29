class_name Birds
extends AudioStreamPlayer

## Add one of these to an outdoor level for birdsong in the background.
## The recording plays, the birds rest for a bit, then it plays again.
## Volume dB in the Inspector sets how loud they are.

## Shortest and longest rest between songs, in seconds
@export var min_rest: float = 6.0
@export var max_rest: float = 20.0

@onready var timer: Timer = $Timer


func _ready() -> void:
	timer.timeout.connect(play)
	finished.connect(func(): timer.start(randf_range(min_rest, max_rest)))
	timer.start(2.0) # let the level fade in first
