extends CanvasLayer

## The map (M to open, M or Esc to close) and the notes book behind the small tab
## on its side. Change the key in Project > Project Settings > Input Map (toggle_map).
## Loaded as an autoload named "MapScreen". The game is paused while it's open.
##
## The picture is made from the level itself, see level_map.gd. To put another
## icon on it, add a MapMarker to the level, see map_marker.gd.

## The level the map shows. Inside its houses the arrow points at their door.
const LEVEL := "res://scenes/levels/spawn_village.tscn"
const UNKNOWN_ICON := preload("res://assets/Placeholders/map/unknown.png")
const HELP_TEXT := "Click a place to read about it."
const UNKNOWN_TEXT := "You haven't been here yet."

var is_open := false
var level_map: LevelMap
var new_note_tween: Tween

@onready var screen: Control = $Screen
@onready var map_page: Control = $Screen/MapPage
@onready var picture: TextureRect = $Screen/MapPage/Picture
@onready var icons: Control = $Screen/MapPage/Picture/Icons
@onready var you_are_here: TextureRect = $Screen/MapPage/Picture/YouAreHere
@onready var place_name: Label = $Screen/MapPage/PlaceName
@onready var notes_tab: Button = $Screen/MapPage/NotesTab
@onready var unread_dot: ColorRect = $Screen/MapPage/NotesTab/UnreadDot
@onready var book: NotesBook = $Screen/NotesBook
@onready var map_tab: Button = $Screen/NotesBook/MapTab
@onready var new_note: Label = $NewNote


func _ready() -> void:
	screen.hide()
	new_note.hide()
	notes_tab.pressed.connect(show_book)
	map_tab.pressed.connect(show_map)
	Notebook.note_found.connect(_on_note_found)


func _process(_delta: float) -> void:
	if !is_open:
		return
	if SceneManager.is_changing: # the debug console can do that
		close()
	# Blinks slowly, so it's easy to spot
	you_are_here.modulate.a = 0.4 if Time.get_ticks_msec() % 1200 > 900 else 1.0


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_map"):
		if is_open:
			close()
		else:
			open()
		get_viewport().set_input_as_handled()
	elif is_open:
		if event.is_action_pressed("ui_cancel"):
			close()
		get_viewport().set_input_as_handled() # nothing behind the map should react


func open() -> void:
	# Not in the menus, and not on top of a shop, a talk or a fade
	if get_tree().get_first_node_in_group("player") == null or get_tree().paused \
			or Inventory.is_shopping:
		return
	InventoryUI.set_open(false)
	is_open = true
	get_tree().paused = true
	new_note.hide() # it would cover the tab
	screen.show()
	show_map()


func close() -> void:
	is_open = false
	screen.hide()
	get_tree().paused = SceneManager.is_changing


func show_map() -> void:
	book.hide()
	map_page.show()
	if level_map == null:
		level_map = LevelMap.new(LEVEL, Vector2i(picture.size))
		picture.texture = level_map.picture
	place_name.text = HELP_TEXT
	unread_dot.visible = !Notebook.unread_ids.is_empty()
	_show_icons()
	_show_player()


func show_book() -> void:
	map_page.hide()
	book.show()
	book.refresh()


func _show_icons() -> void:
	for icon in icons.get_children():
		icons.remove_child(icon)
		icon.queue_free()
	for place in level_map.places:
		var note: NoteData = place.note
		var is_found := Notebook.is_found(note)
		var icon := TextureButton.new()
		icon.texture_normal = note.icon if is_found else UNKNOWN_ICON
		icon.position = _to_map(place.position) - icon.texture_normal.get_size() / 2.0
		icon.focus_mode = Control.FOCUS_NONE
		icon.mouse_entered.connect(_on_icon_hovered.bind(icon, note.title if is_found else UNKNOWN_TEXT))
		icon.mouse_exited.connect(_on_icon_hovered.bind(null, HELP_TEXT))
		icon.pressed.connect(_on_icon_pressed.bind(note))
		icons.add_child(icon)


func _show_player() -> void:
	var level := get_tree().current_scene.scene_file_path
	var player := get_tree().get_first_node_in_group("player") as Player
	you_are_here.visible = level == LEVEL or level in level_map.exits
	if you_are_here.visible:
		var spot := player.global_position if level == LEVEL else level_map.exits[level]
		# The tip of the arrow is at the bottom
		you_are_here.position = _to_map(spot) - Vector2(8, 22)


func _to_map(level_position: Vector2) -> Vector2:
	return (level_position / level_map.level_size * picture.size).round()


func _on_icon_hovered(icon: TextureButton, text: String) -> void:
	place_name.text = text
	for other: TextureButton in icons.get_children():
		other.modulate = Color(1.3, 1.3, 1.3) if other == icon else Color.WHITE


func _on_icon_pressed(note: NoteData) -> void:
	show_book()
	book.show_note(note)


## A short line under the clock.
func _on_note_found(note: NoteData) -> void:
	new_note.text = "New note: %s  (M)" % note.title
	new_note.modulate.a = 1.0
	new_note.show()
	if new_note_tween:
		new_note_tween.kill()
	new_note_tween = create_tween()
	new_note_tween.tween_interval(3.0)
	new_note_tween.tween_property(new_note, "modulate:a", 0.0, 0.5)
	new_note_tween.tween_callback(new_note.hide)
