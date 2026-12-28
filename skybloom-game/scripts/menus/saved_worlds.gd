class_name SavedWorlds

## The list of worlds on the Single Player screen, kept in a small file on the
## player's computer (user://worlds.json).
##
## Each world is a Dictionary:
##     {"world_name", "character_name", "skin", "hair", "outfit"}
## The last three are positions in the color lists in character_look.gd.
##
## Only names and looks are saved for now. Every world opens the same starting
## area, and items and progress are not saved yet.

const FILE_PATH := "user://worlds.json"

## The world being played. Empty if you ran a level directly (F6).
static var current: Dictionary = {}


static func load_all() -> Array:
	if !FileAccess.file_exists(FILE_PATH):
		return []
	var data = JSON.parse_string(FileAccess.get_file_as_string(FILE_PATH))
	if !(data is Array):
		push_warning("Could not read %s, starting with an empty list" % FILE_PATH)
		return []
	return data


static func add(world: Dictionary) -> void:
	var worlds := load_all()
	worlds.push_front(world) # newest on top
	_save_all(worlds)


static func remove_at(index: int) -> void:
	var worlds := load_all()
	worlds.remove_at(index)
	_save_all(worlds)


static func _save_all(worlds: Array) -> void:
	var file := FileAccess.open(FILE_PATH, FileAccess.WRITE)
	if file == null:
		push_error("Could not save the world list: %s" % error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(worlds, "\t"))
