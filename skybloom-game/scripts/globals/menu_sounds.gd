extends Node

## Autoload named "MenuSounds" (Project > Project Settings > Globals).
## Gives every button in the game a click, and a soft pop when the mouse moves
## onto it. New buttons get both by themselves, there is nothing to set up.
## Inventory slots only click, because the mouse crosses so many of them.
##
## It has to be first in the Globals list, so it's ready before any button is.

const CLICK_SOUND := "res://assets/Sounds/menu_click.wav"
const HOVER_SOUND := "res://assets/Sounds/menu_hover.wav"
## 0 is the sound's own loudness, lower is quieter
const CLICK_VOLUME_DB := -6.0
const HOVER_VOLUME_DB := -12.0

var click_player := AudioStreamPlayer.new()
var hover_player := AudioStreamPlayer.new()


func _enter_tree() -> void:
	# Not in _ready(), which would miss the inventory tabs
	get_tree().node_added.connect(_on_node_added)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS # keep going while the game is paused
	# load, not preload: Godot reads this script before it has imported new sounds
	click_player.stream = load(CLICK_SOUND)
	click_player.volume_db = CLICK_VOLUME_DB
	add_child(click_player)
	hover_player.stream = load(HOVER_SOUND)
	hover_player.volume_db = HOVER_VOLUME_DB
	add_child(hover_player)


func click() -> void:
	click_player.play()


func hover() -> void:
	hover_player.play()


func _on_node_added(node: Node) -> void:
	if node is BaseButton:
		# A button can leave the tree and come back, only connect it once
		if !node.pressed.is_connected(click):
			node.pressed.connect(click)
			node.mouse_entered.connect(_on_button_hovered.bind(node))
	elif node is InventorySlotUI and !node.clicked.is_connected(_on_slot_clicked):
		node.clicked.connect(_on_slot_clicked)


func _on_button_hovered(button: BaseButton) -> void:
	if !button.disabled:
		hover()


func _on_slot_clicked(_index: int) -> void:
	click()
