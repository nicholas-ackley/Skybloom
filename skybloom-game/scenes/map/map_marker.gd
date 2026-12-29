class_name MapMarker
extends Marker2D

## Puts an icon on the map. Add one of these to a level, or inside a building's
## scene, and give it a note. The name and icon come from the note.
## The icon is a "?" until the player has walked close to the marker once.

@export var note: NoteData
## How close the player has to come, in pixels
@export var find_distance: float = 60.0


func _process(_delta: float) -> void:
	if note == null or Notebook.is_found(note):
		return
	var player := get_tree().get_first_node_in_group("player") as Player
	if player != null and global_position.distance_to(player.global_position) < find_distance:
		Notebook.discover(note)
