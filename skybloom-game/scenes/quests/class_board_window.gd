class_name ClassBoardWindow
extends CanvasLayer

## The class board up close (see class_board.gd), with a button for each class.
## E, Esc or an inventory key closes it, and so does walking away.

@onready var choices: VBoxContainer = $Center/Board/Rows/Choices


func _ready() -> void:
	for kind: PlayerClass.Kind in PlayerClass.NAMES:
		var button := Button.new()
		button.text = PlayerClass.NAMES[kind]
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(_pick.bind(kind))
		choices.add_child(button)


func _enter_tree() -> void:
	Inventory.is_shopping = true


func _exit_tree() -> void:
	Inventory.is_shopping = false


func _unhandled_input(event: InputEvent) -> void:
	for action in ["interact", "ui_cancel", "toggle_inventory", "toggle_quests"]:
		if event.is_action_pressed(action):
			get_viewport().set_input_as_handled()
			queue_free()
			return


func _pick(kind: PlayerClass.Kind) -> void:
	var question := "Make %s your class?" % PlayerClass.NAMES[kind]
	if kind == PlayerClass.Kind.NONE:
		question = "Go without a class? You can come back to the board any time."
	if await DialogBox.ask("", question) == 0:
		PlayerClass.choose(kind)
		queue_free()
