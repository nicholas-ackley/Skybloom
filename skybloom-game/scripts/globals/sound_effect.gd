class_name SoundEffect

## Plays a one-off sound at a spot in the level:
##     SoundEffect.play(self, preload("res://assets/Sounds/slime_hit.wav"))
##
## The sound belongs to the level, not to the thing that made it, so it keeps
## playing after an arrow or slime is gone. It removes itself when it ends.


## pitch: 1.0 = as recorded, higher = higher. It's varied a little every time,
## so repeated hits don't sound like a machine.
static func play(source: Node2D, sound: AudioStream, pitch: float = 1.0) -> void:
	var player := AudioStreamPlayer2D.new()
	player.stream = sound
	player.pitch_scale = pitch * randf_range(0.92, 1.08)
	player.position = source.global_position
	player.finished.connect(player.queue_free)
	source.get_tree().current_scene.add_child(player)
	player.play()
