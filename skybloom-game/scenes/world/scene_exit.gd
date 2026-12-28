class_name SceneExit
extends Area2D

## An invisible trigger. When the player walks into it, the screen fades to
## black and another level loads. Give it a CollisionShape2D child for its size.

## The level to load
@export_file("*.tscn") var target_scene: String
## The Marker2D (under "SpawnPoints" in the target level) to put the player on
@export var target_spawn: String = "Start"
## Sound to play when leaving, like a door. Can be empty.
@export var sound: AudioStream


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2 # layer 2 is "Player"
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player and target_scene != "" and !SceneManager.is_changing:
		if sound != null:
			SoundEffect.play_everywhere(sound)
		SceneManager.change_scene(target_scene, target_spawn)
