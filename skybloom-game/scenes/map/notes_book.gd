class_name NotesBook
extends TextureRect

## The open book behind the tab on the map. The sections are stacked on the left
## page, the notes of the picked section are on the right one. It only draws;
## what the player has found lives in Notebook.

const SECTION_NAMES := {
	NoteData.Section.ENEMIES: "ENEMIES",
	NoteData.Section.MASTERY: "MASTERY",
	NoteData.Section.WEAPONS: "WEAPONS",
	NoteData.Section.NPCS: "NPCS",
	NoteData.Section.MAP: "MAP",
	NoteData.Section.GAME: "GAME",
}
const SECTION_ICONS := {
	NoteData.Section.ENEMIES: preload("res://assets/Placeholders/map/skull.png"),
	NoteData.Section.MASTERY: preload("res://assets/Placeholders/map/star.png"),
	NoteData.Section.WEAPONS: preload("res://assets/Combat/sword_icon.png"),
	NoteData.Section.NPCS: preload("res://assets/Placeholders/map/person.png"),
	NoteData.Section.MAP: preload("res://assets/Placeholders/map/folded_map.png"),
	NoteData.Section.GAME: preload("res://assets/Placeholders/map/book.png"),
}
const UNKNOWN_ICON := preload("res://assets/Placeholders/map/unknown.png")
const SLOT_TEXTURE := preload("res://assets/UI/inventory/slot_large.png")
const PICKED_SLOT_TEXTURE := preload("res://assets/UI/inventory/slot_large_selected.png")
const UNREAD_COLOR := Color(0.85, 0.2, 0.16)

var section := NoteData.Section.ENEMIES
var picked: NoteData

@onready var section_buttons: VBoxContainer = $Sections
@onready var section_title: Label = $SectionTitle
@onready var note_grid: GridContainer = $NoteGrid
@onready var note_icon: TextureRect = $NoteIcon
@onready var note_title: Label = $NoteTitle
@onready var note_text: Label = $NoteText


func _ready() -> void:
	for which: NoteData.Section in SECTION_NAMES:
		var button := Button.new()
		button.text = SECTION_NAMES[which]
		button.icon = SECTION_ICONS[which]
		button.toggle_mode = true
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.focus_mode = Control.FOCUS_NONE
		button.custom_minimum_size.y = 36
		button.pressed.connect(show_section.bind(which))
		button.add_child(_make_dot(Vector2(186, 15)))
		section_buttons.add_child(button)


func show_section(which: NoteData.Section) -> void:
	section = which
	picked = null
	refresh()


func show_note(note: NoteData) -> void:
	section = note.section
	picked = note
	refresh()


func refresh() -> void:
	var notes := Notebook.get_section(section)
	if picked == null:
		# Start on the first one the player knows
		for note in notes:
			if picked == null and Notebook.is_found(note):
				picked = note
	if picked == null and !notes.is_empty():
		picked = notes[0]
	if picked != null:
		Notebook.mark_read(picked)

	section_title.text = SECTION_NAMES[section]
	for i in section_buttons.get_child_count():
		var button: Button = section_buttons.get_child(i)
		var which: NoteData.Section = SECTION_NAMES.keys()[i]
		button.set_pressed_no_signal(which == section)
		button.get_child(0).visible = Notebook.get_section(which).any(Notebook.is_unread)

	for slot in note_grid.get_children():
		note_grid.remove_child(slot)
		slot.queue_free()
	for note in notes:
		_add_slot(note)
	_show_picked()


func _add_slot(note: NoteData) -> void:
	var slot := TextureButton.new()
	slot.texture_normal = PICKED_SLOT_TEXTURE if note == picked else SLOT_TEXTURE
	slot.texture_hover = PICKED_SLOT_TEXTURE
	slot.focus_mode = Control.FOCUS_NONE
	slot.pressed.connect(show_note.bind(note))

	var icon := TextureRect.new()
	icon.texture = _get_icon(note)
	icon.position = ((SLOT_TEXTURE.get_size() - icon.texture.get_size()) / 2.0).floor()
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_child(icon)
	if Notebook.is_unread(note):
		slot.add_child(_make_dot(Vector2(16, 1)))
	note_grid.add_child(slot)


func _show_picked() -> void:
	if picked == null:
		note_icon.texture = null
		note_title.text = ""
		note_text.text = "Nothing here yet."
		return
	var is_found := Notebook.is_found(picked)
	note_icon.texture = _get_icon(picked)
	note_title.text = picked.title if is_found else "???"
	note_text.text = picked.text if is_found else picked.hint


func _get_icon(note: NoteData) -> Texture2D:
	return note.icon if Notebook.is_found(note) else UNKNOWN_ICON


## The red dot on things the player hasn't read yet.
func _make_dot(where: Vector2) -> ColorRect:
	var dot := ColorRect.new()
	dot.color = UNREAD_COLOR
	dot.position = where
	dot.size = Vector2(5, 5)
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return dot
