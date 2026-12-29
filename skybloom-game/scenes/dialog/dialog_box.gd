extends CanvasLayer

## The box people talk in: a portrait, a name, the text, and answers to pick from.
## Loaded as an autoload named "DialogBox", so any script can use it.
##
## Say something:
##     await DialogBox.say("Mira", "Oh! You're up early.")
##
## Ask something. You get back the number of the picked answer, counting from 0:
##     var picked := await DialogBox.ask("Mira", "Do you like slimes?", ["Yes", "No"])
##     if picked == 0:
##         ...
##
## Both take a portrait picture as an optional last argument. Leave the name
## empty ("") for text that nobody says, like a sign.
## The game is paused while the box is open.
##
## Villagers do all of this by themselves, see npc.gd.

signal _continued
signal _answered(index: int)

## How fast the text appears
@export var letters_per_second: float = 45.0

var is_open := false
var shown_letters := 0.0
# Goes up with every new text, so _close_soon() can tell if another one followed
var text_count := 0

@onready var screen: Control = $Screen
@onready var speaker: Control = $Screen/Box/Speaker
@onready var portrait_picture: TextureRect = $Screen/Box/Speaker/PortraitFrame/Portrait
## The picture set in the scene is for everyone who has no portrait of their own yet
@onready var placeholder_portrait: Texture2D = portrait_picture.texture
@onready var name_label: Label = $Screen/Box/Speaker/NamePlate/Name
@onready var text_label: Label = $Screen/Box/Right/TextPanel/Text
@onready var next_hint: Label = $Screen/Box/Right/TextPanel/NextHint
@onready var answer_list: VBoxContainer = $Screen/Box/Right/Answers


func _ready() -> void:
	screen.gui_input.connect(_on_screen_input)
	hide()


## Shows a text and waits until the player continues.
func say(speaker_name: String, text: String, portrait: Texture2D = null) -> void:
	_show_text(speaker_name, text, [], portrait)
	await _continued
	_close_soon()


## Shows a text with answers and waits until the player picks one.
func ask(speaker_name: String, text: String, answers: Array[String] = ["Yes", "No"], portrait: Texture2D = null) -> int:
	_show_text(speaker_name, text, answers, portrait)
	var picked: int = await _answered
	_close_soon()
	return picked


func _show_text(speaker_name: String, text: String, answers: Array[String], portrait: Texture2D) -> void:
	text_count += 1
	is_open = true
	get_tree().paused = true

	speaker.visible = speaker_name != ""
	name_label.text = speaker_name
	portrait_picture.texture = portrait if portrait != null else placeholder_portrait
	text_label.text = text
	text_label.visible_characters = 0
	shown_letters = 0.0
	next_hint.hide()

	_clear_answers()
	for i in answers.size():
		var button := Button.new()
		button.text = answers[i]
		button.pressed.connect(_pick.bind(i))
		# The mouse and the keys move the same highlight
		button.mouse_entered.connect(button.grab_focus)
		answer_list.add_child(button)
	show()


func _process(delta: float) -> void:
	if !is_open or _is_all_shown():
		return
	shown_letters += letters_per_second * delta
	text_label.visible_characters = int(shown_letters)
	if text_label.visible_characters >= text_label.text.length():
		_show_all()


func _is_all_shown() -> bool:
	return text_label.visible_characters == -1


## The whole text is there: now the player can continue or answer.
func _show_all() -> void:
	text_label.visible_characters = -1
	if answer_list.get_child_count() == 0:
		next_hint.show()
	else:
		answer_list.show()
		answer_list.get_child(0).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if !is_open:
		return
	if event.is_action_pressed("interact") or event.is_action_pressed("ui_accept"):
		_continue()
	elif event.is_action_pressed("walk_down"):
		_move_highlight(1)
	elif event.is_action_pressed("walk_up"):
		_move_highlight(-1)
	get_viewport().set_input_as_handled()


func _on_screen_input(event: InputEvent) -> void:
	# A click next to the answers shouldn't pick one
	if event.is_action_pressed("hit") and !answer_list.visible:
		_continue()


## First shows the rest of the text, then goes on to whatever comes next.
func _continue() -> void:
	if !_is_all_shown():
		_show_all()
	elif answer_list.visible:
		var index := _highlighted()
		if index != -1:
			answer_list.get_child(index).pressed.emit()
	elif next_hint.visible:
		next_hint.hide()
		_continued.emit()


func _pick(index: int) -> void:
	if !answer_list.visible:
		return
	answer_list.hide()
	_answered.emit(index)


func _highlighted() -> int:
	for button: Button in answer_list.get_children():
		if button.has_focus():
			return button.get_index()
	return -1


func _move_highlight(step: int) -> void:
	if answer_list.visible:
		var index := posmod(_highlighted() + step, answer_list.get_child_count())
		answer_list.get_child(index).grab_focus()


func _clear_answers() -> void:
	answer_list.hide()
	for button in answer_list.get_children():
		answer_list.remove_child(button)
		button.queue_free()


## Closes the box unless another text follows right away. The short wait also
## keeps the click that closed the box from swinging your sword.
func _close_soon() -> void:
	var count := text_count
	await get_tree().physics_frame
	await get_tree().physics_frame
	if count != text_count:
		return
	is_open = false
	hide()
	_clear_answers()
	get_tree().paused = false
