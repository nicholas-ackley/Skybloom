class_name Wind
extends AudioStreamPlayer

## Add one of these to an outdoor level. Every so often a gust blows: you hear
## it, and every plant in the level sways.

## Wind recordings. Each gust fades in and out of a random part of a random one,
## so they never sound quite the same. Must be longer than gust_length.
@export var variations: Array[AudioStream]
## Seconds one gust lasts, fades included
@export var gust_length: float = 8.0
## Seconds between gusts
@export var interval: float = 45.0
## Each wait is up to this many seconds shorter or longer, so it doesn't feel
## like a timer. 0 = exactly the same every time.
@export var randomness: float = 6.0
## Seconds before the first gust after entering the level
@export var first_gust: float = 12.0

## How loud a gust gets: the Volume dB set in the Inspector
@onready var loudness: float = volume_linear
@onready var timer: Timer = $Timer


func _ready() -> void:
	timer.timeout.connect(_on_timeout)
	timer.start(first_gust)


func _on_timeout() -> void:
	blow()
	timer.start(interval + randf_range(-randomness, randomness))


func blow() -> void:
	stream = variations.pick_random()
	volume_linear = 0.0
	play(randf_range(0.0, stream.get_length() - gust_length))

	var tween := create_tween()
	tween.tween_property(self, "volume_linear", loudness, gust_length * 0.3)
	# The plants start to move while the wind is still building up
	tween.parallel().tween_callback(get_tree().call_group.bind("plants", "sway")).set_delay(1.0)
	tween.tween_interval(gust_length * 0.2)
	tween.tween_property(self, "volume_linear", 0.0, gust_length * 0.5)
	tween.tween_callback(stop)
