class_name InteractPrompt
extends InteractableComponent

## Lets the player use something with E. Add interact_prompt.tscn to any object:
## while the player is close it shows "[E] ...", and E shows the next line.
##
## To make something happen as well, connect the "interacted" signal
## (see anvil.gd, cauldron.gd and hot_air_balloon.gd).

signal interacted

## What E does here, like "Knock" or "Read"
@export var action: String = "Look"
## Texts to show, one per press of E. Loops back to the start. Can be empty.
@export_multiline var lines: Array[String] = []
## Sound to play on every press of E. Can be empty.
@export var sound: AudioStream

var line_index := 0
var player_is_close := false

@onready var bubble: Label = $Bubble


func _ready() -> void:
	bubble.hide()
	interactable_activated.connect(_on_player_came)
	interactable_deactivated.connect(_on_player_left)


func _unhandled_input(event: InputEvent) -> void:
	if !player_is_close or !event.is_action_pressed("interact"):
		return
	get_viewport().set_input_as_handled()
	if lines.is_empty():
		bubble.hide() # nothing to say, so don't cover up what happens
	else:
		bubble.text = lines[line_index % lines.size()]
		line_index += 1
	if sound != null:
		SoundEffect.play(self, sound)
	interacted.emit()


func _on_player_came() -> void:
	player_is_close = true
	line_index = 0
	bubble.text = "[E] " + action
	bubble.show()


func _on_player_left() -> void:
	player_is_close = false
	bubble.hide()
