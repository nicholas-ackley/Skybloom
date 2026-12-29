extends Node

## Autoload named "Notebook" (Project > Project Settings > Globals).
## Remembers which notes the player has found. The notes themselves are files in
## resources/notes/, see note_data.gd. The book that shows them is
## scenes/map/notes_book.tscn.
## From anywhere: Notebook.discover(note)

signal notes_changed
## Only for notes found while playing, not the ones known from the start
signal note_found(note: NoteData)

const NOTE_FOLDER := "res://resources/notes"

var notes: Array[NoteData] = []
# Used like sets: note id -> true
var found_ids: Dictionary[String, bool] = {}
var unread_ids: Dictionary[String, bool] = {}


func _ready() -> void:
	for file in ResourceLoader.list_directory(NOTE_FOLDER):
		var note := load(NOTE_FOLDER.path_join(file)) as NoteData
		if note != null:
			notes.append(note)
	notes.sort_custom(func(a: NoteData, b: NoteData) -> bool:
		return a.resource_path.naturalnocasecmp_to(b.resource_path) < 0)

	start_over()
	Inventory.inventory_changed.connect(_find_carried)
	PlayerClass.class_changed.connect(_on_class_changed)


## Back to what the player knows at the beginning.
func start_over() -> void:
	found_ids.clear()
	unread_ids.clear()
	for note in notes:
		if note.known_from_start or _is_carrying(note.item):
			found_ids[note.id] = true
	notes_changed.emit()


## Adds a note to the book. Does nothing if it's already there.
func discover(note: NoteData) -> void:
	if note == null or is_found(note):
		return
	found_ids[note.id] = true
	unread_ids[note.id] = true
	notes_changed.emit()
	note_found.emit(note)


func is_found(note: NoteData) -> bool:
	return note.id in found_ids


func is_unread(note: NoteData) -> bool:
	return note.id in unread_ids


func mark_read(note: NoteData) -> void:
	if unread_ids.erase(note.id):
		notes_changed.emit()


func get_section(section: NoteData.Section) -> Array[NoteData]:
	return notes.filter(func(note: NoteData) -> bool: return note.section == section)


func _find_carried() -> void:
	for note in notes:
		if !is_found(note) and _is_carrying(note.item):
			discover(note)


## Also counts what the player is wearing.
func _is_carrying(item: ItemData) -> bool:
	return item != null and Inventory.slots.any(
		func(slot) -> bool: return slot != null and slot.item.id == item.id)


## Picking the Knight finds the note with the id "class_knight", and so on.
func _on_class_changed() -> void:
	var id := "class_" + PlayerClass.get_title().to_lower()
	for note in notes:
		if note.id == id:
			discover(note)
