extends MenuScreen

## The list of saved worlds: pick one to play, make a new one, or delete one.

const CREATE_WORLD := "res://scenes/menus/create_world.tscn"
## Every world opens this for now
const FIRST_LEVEL := "res://scenes/levels/spawn_house_interior.tscn"
const PORTRAIT := preload("res://scenes/menus/portrait.tres")

var worlds: Array = []
var selected := -1

@onready var list: VBoxContainer = $Panel/Rows/Scroll/List
@onready var empty_label: Label = $Panel/Rows/Scroll/List/Empty
@onready var play_button: Button = $Panel/Rows/Buttons/Play
@onready var create_button: Button = $Panel/Rows/Buttons/Create
@onready var delete_button: Button = $Panel/Rows/Buttons/Delete
@onready var back_button: Button = $Panel/Rows/Buttons/Back


func _ready() -> void:
	super()
	play_button.pressed.connect(_play)
	create_button.pressed.connect(go_to.bind(CREATE_WORLD))
	delete_button.pressed.connect(_on_delete_pressed)
	# Clicking anywhere else calls the delete off
	delete_button.focus_exited.connect(_reset_delete)
	back_button.pressed.connect(go_back)
	_show_worlds()


func _show_worlds() -> void:
	for row in list.get_children():
		if row != empty_label:
			list.remove_child(row)
			row.queue_free()

	worlds = SavedWorlds.load_all()
	empty_label.visible = worlds.is_empty()
	var group := ButtonGroup.new() # only one row can be selected at a time
	for i in worlds.size():
		var row := _make_row(worlds[i])
		row.button_group = group
		row.toggled.connect(func(on: bool): if on: _select(i))
		list.add_child(row)

	_select(-1)
	if worlds.is_empty():
		create_button.grab_focus()
	else:
		var first: Button = list.get_child(1) # child 0 is the "no worlds" text
		first.button_pressed = true
		first.grab_focus()


func _make_row(world: Dictionary) -> Button:
	var row := Button.new()
	row.theme_type_variation = "WorldRow"
	row.toggle_mode = true
	row.custom_minimum_size.y = 38

	var portrait := TextureRect.new()
	portrait.texture = PORTRAIT
	portrait.material = CharacterLook.make_material(world)
	portrait.position = Vector2(10, 5)
	portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(portrait)

	row.add_child(_make_row_label(str(world.get("world_name", "?")), 0))
	row.add_child(_make_row_label("Played by " + str(world.get("character_name", "?")), 16, 0.7))
	return row


func _make_row_label(text: String, y: float, strength := 1.0) -> Label:
	var label := Label.new()
	label.text = text
	label.position = Vector2(42, y)
	label.modulate.a = strength
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return label


func _select(index: int) -> void:
	selected = index
	play_button.disabled = index == -1
	delete_button.disabled = index == -1


func _play() -> void:
	if SceneManager.is_changing:
		return
	SavedWorlds.current = worlds[selected]
	MenuMusic.fade_out()
	SceneManager.change_scene(FIRST_LEVEL, "Start")


## The first press asks, the second one deletes.
func _on_delete_pressed() -> void:
	if delete_button.text != "Sure?":
		delete_button.text = "Sure?"
		return
	_reset_delete()
	SavedWorlds.remove_at(selected)
	_show_worlds()


func _reset_delete() -> void:
	delete_button.text = "Delete"
