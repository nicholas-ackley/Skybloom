extends MenuScreen

## Name a world and a character and pick how the character looks.
## "Create" adds them to the Single Player list. It doesn't build a new world
## yet: every world opens the same starting area.

## The four ways the character can face, as rows in rhen_spritesheet.png
const FACING_ROWS := [0, 3, 1, 2]
const FRAME_SIZE := Vector2(48, 48)

var facing := 0
var look := {"skin": 0, "hair": 0, "outfit": 0}

@onready var preview: TextureRect = $Panel/Rows/Columns/Character/Preview
@onready var character_name: LineEdit = $Panel/Rows/Columns/Choices/CharacterName
@onready var world_name: LineEdit = $Panel/Rows/Columns/Choices/WorldName
@onready var message: Label = $Panel/Rows/Message
@onready var create_button: Button = $Panel/Rows/Buttons/Create


func _ready() -> void:
	super()
	$Panel/Rows/Columns/Character/Turn/Left.pressed.connect(_turn.bind(-1))
	$Panel/Rows/Columns/Character/Turn/Right.pressed.connect(_turn.bind(1))
	_setup_picker($Panel/Rows/Columns/Choices/Skin, "skin", CharacterLook.SKINS)
	_setup_picker($Panel/Rows/Columns/Choices/Hair, "hair", CharacterLook.HAIRS)
	_setup_picker($Panel/Rows/Columns/Choices/Outfit, "outfit", CharacterLook.OUTFITS)

	for box: LineEdit in [character_name, world_name]:
		box.text_changed.connect(func(_text): message.text = "")
	# Enter in a name box moves on to the next step
	character_name.text_submitted.connect(func(_text): world_name.grab_focus())
	world_name.text_submitted.connect(func(_text): _create())
	create_button.pressed.connect(_create)
	$Panel/Rows/Buttons/Back.pressed.connect(go_back)

	preview.texture = preview.texture.duplicate() # turning it shouldn't turn other pictures
	_turn(0)
	_show_look()
	character_name.grab_focus()


## A picker is a row with a Left button, a Value label and a Right button.
func _setup_picker(row: Control, part: String, choices: Array) -> void:
	var value: Label = row.get_node("Value")
	value.text = choices[0][0]
	var change := func(step: int) -> void:
		look[part] = wrapi(look[part] + step, 0, choices.size())
		value.text = choices[look[part]][0]
		_show_look()
	row.get_node("Left").pressed.connect(change.bind(-1))
	row.get_node("Right").pressed.connect(change.bind(1))


func _show_look() -> void:
	preview.material = CharacterLook.make_material(look)


func _turn(step: int) -> void:
	facing = wrapi(facing + step, 0, FACING_ROWS.size())
	var in_frame := Rect2(12, 6, 24, 32) # the part of the 48x48 frame with the character in it
	in_frame.position.y += FACING_ROWS[facing] * FRAME_SIZE.y
	preview.texture.region = in_frame


func _create() -> void:
	var new_character := character_name.text.strip_edges()
	var new_world := world_name.text.strip_edges()
	if new_character == "":
		message.text = "Your character needs a name."
		character_name.grab_focus()
		return
	if new_world == "":
		message.text = "Your world needs a name."
		world_name.grab_focus()
		return

	var world := look.duplicate()
	world["character_name"] = new_character
	world["world_name"] = new_world
	SavedWorlds.add(world)
	go_back() # the new world is at the top of the list
