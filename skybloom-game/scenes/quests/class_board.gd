class_name ClassBoard
extends Sprite2D

## The wooden board on the blacksmith's wall. Press E to pick a class on it.
## A "!" floats above it until you have picked something.

const WINDOW := preload("res://scenes/quests/class_board_window.tscn")

var window: ClassBoardWindow

@onready var prompt: InteractPrompt = $InteractPrompt
@onready var mark: Label = $Mark


func _ready() -> void:
	prompt.interacted.connect(_open)
	prompt.interactable_deactivated.connect(_close)
	PlayerClass.class_changed.connect(_update_mark)
	_update_mark()


func _process(_delta: float) -> void:
	mark.position.y = -34.0 + roundf(sin(Time.get_ticks_msec() / 250.0))


func _open() -> void:
	if is_instance_valid(window):
		return
	if !PlayerClass.can_choose():
		DialogBox.say("", "You chose %s. Maybe you can change it once you have mastered it." % PlayerClass.get_title())
		return
	InventoryUI.set_open(false)
	window = WINDOW.instantiate()
	add_child(window)


## Walking away closes the board
func _close() -> void:
	if is_instance_valid(window):
		window.queue_free()


func _update_mark() -> void:
	mark.visible = PlayerClass.current == PlayerClass.Kind.UNDECIDED
