extends MenuScreen

## The first thing you see. Any key, click or gamepad button opens the main menu.

const MAIN_MENU := "res://scenes/menus/main_menu.tscn"

@onready var press_any_key: Label = $PressAnyKey


func _process(_delta: float) -> void:
	# Fade the text slowly in and out
	press_any_key.modulate.a = 0.65 + 0.35 * sin(Time.get_ticks_msec() / 400.0)


func _input(event: InputEvent) -> void:
	var is_button := event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton
	if is_button and event.is_pressed() and !event.is_echo():
		get_viewport().set_input_as_handled()
		MenuSounds.click() # not a button, so it has to ask for its click
		go_to(MAIN_MENU)
