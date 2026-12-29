class_name Wind
extends AudioStreamPlayer

## Add one of these to an outdoor level. Every so often a gust blows: you hear
## it, and every plant in the level sways.

## Seconds between gusts
@export var interval: float = 45.0
## Each wait is up to this many seconds shorter or longer, so it doesn't feel
## like a timer. 0 = exactly the same every time.
@export var randomness: float = 6.0
## Seconds before the first gust after entering the level
@export var first_gust: float = 12.0

@onready var timer: Timer = $Timer


func _ready() -> void:
	timer.timeout.connect(_on_timeout)
	timer.start(first_gust)


func _on_timeout() -> void:
	blow()
	timer.start(interval + randf_range(-randomness, randomness))


func blow() -> void:
	pitch_scale = randf_range(0.9, 1.1)
	play()
	await get_tree().create_timer(1.0).timeout # let the sound build up first
	get_tree().call_group("plants", "sway")
