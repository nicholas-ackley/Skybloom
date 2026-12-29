class_name IslandMusic
extends AudioStreamPlayer

## Add one of these to a level to play a song there now and then.
## The first play comes soon after you arrive, then each rest is a random length.
## Volume dB in the Inspector sets how loud it is. Its Process Mode is Always, so
## the song keeps going while the game is paused for a conversation.

## Shortest and longest wait after arriving, in seconds
@export var min_first_wait: float = 5.0
@export var max_first_wait: float = 20.0
## Shortest and longest rest between plays, in seconds
@export var min_rest: float = 60.0
@export var max_rest: float = 150.0

## When the next play may start, in seconds since the game opened. Shared by all
## levels, so going in and out of a shop doesn't start the song over each time.
static var next_play: float = 0.0

@onready var timer: Timer = $Timer


func _ready() -> void:
	timer.timeout.connect(_play_song)
	finished.connect(func(): timer.start(maxf(next_play - _now(), 1.0)))
	timer.start(maxf(next_play - _now(), randf_range(min_first_wait, max_first_wait)))


func _play_song() -> void:
	play()
	next_play = _now() + stream.get_length() + randf_range(min_rest, max_rest)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
