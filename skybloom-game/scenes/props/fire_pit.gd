extends StaticBody2D

## Keeps the crackling going. The sound fades out as you walk away from it.

@onready var crackle: AudioStreamPlayer2D = $Crackle


func _ready() -> void:
	crackle.finished.connect(crackle.play)
	crackle.play()
