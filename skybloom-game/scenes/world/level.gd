extends Node2D

## Put this script on the root node of every level.
## When the level starts, it moves the player to the spawn point that
## SceneManager asked for (a Marker2D under "SpawnPoints"), and puts the
## dog right next to them.

@export var player: Player
@export var dog: Node2D


func _ready() -> void:
	var spawn_points := get_node_or_null("SpawnPoints")
	if player == null or spawn_points == null:
		return

	var marker := spawn_points.get_node_or_null(SceneManager.next_spawn_name) as Marker2D
	if marker == null:
		# Unknown name (or the game just started): fall back to "Start"
		marker = spawn_points.get_node_or_null("Start") as Marker2D
	if marker == null:
		return

	player.global_position = marker.global_position
	if dog:
		dog.global_position = player.global_position + Vector2(-14, 4)
