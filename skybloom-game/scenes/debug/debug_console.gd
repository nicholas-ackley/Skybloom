extends CanvasLayer

## Autoload named "DebugConsole" (Project > Project Settings > Globals).
## A window to type commands in while testing, like "give sword" or "go village".
## Open and close it with ` (left of the 1 key) or F1. Change the keys in
## Project > Project Settings > Input Map (toggle_console).
## The commands themselves are in debug_commands.gd, which also says how to add one.
##
## Up and Down bring back earlier commands, Tab finishes the word you're typing.
## The game is paused while the console is open.
## It only works when you run the game from Godot or export it with debug on, so
## players of a finished game can't open it.

const TYPED_COLOR := Color(1.0, 0.86, 0.5)

var is_open := false
# Everything typed so far, oldest first
var history: Array[String] = []
var history_index := 0

@onready var output: RichTextLabel = $Screen/Panel/Rows/Output
@onready var input: LineEdit = $Screen/Panel/Rows/Input
@onready var commands: DebugCommands = $Commands


func _ready() -> void:
	hide()
	input.text_submitted.connect(_on_text_submitted)
	_write("Type help to see the commands. Tab finishes a word, Up brings back the last command.")
	if !OS.is_debug_build():
		set_process(false)
		set_process_input(false)


func _process(_delta: float) -> void:
	# A command like "go" fades to another level
	if is_open and SceneManager.is_changing:
		close()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_console"):
		if is_open:
			close()
		else:
			open()
	elif !is_open:
		return
	elif event.is_action_pressed("ui_cancel"):
		close()
	elif event.is_action_pressed("ui_up", true):
		_show_history(-1)
	elif event.is_action_pressed("ui_down", true):
		_show_history(1)
	elif event.is_action_pressed("ui_focus_next", true):
		_complete()
	elif event.is_action_pressed("ui_page_up", true):
		_scroll(-1)
	elif event.is_action_pressed("ui_page_down", true):
		_scroll(1)
	else:
		return
	get_viewport().set_input_as_handled()


func _unhandled_input(_event: InputEvent) -> void:
	if is_open:
		get_viewport().set_input_as_handled() # nothing behind the console should react


func open() -> void:
	# Both of these pause the game themselves and unpause it when they're done
	if SceneManager.is_changing or DialogBox.is_open:
		return
	is_open = true
	get_tree().paused = true
	show()
	input.clear()
	input.grab_focus()


func close() -> void:
	is_open = false
	input.release_focus()
	hide()
	get_tree().paused = SceneManager.is_changing or MapScreen.is_open


func _on_text_submitted(line: String) -> void:
	input.clear()
	line = line.strip_edges()
	if line == "":
		return
	if history.is_empty() or history[-1] != line:
		history.append(line)
	history_index = history.size()

	if line.to_lower() == "clear":
		output.clear()
		return
	_write("> " + line, TYPED_COLOR)
	_write(commands.run(line))


func _write(text: String, color := Color.WHITE) -> void:
	output.push_color(color)
	output.add_text(text + "\n")
	output.pop()


func _show_history(step: int) -> void:
	history_index = clampi(history_index + step, 0, history.size())
	_set_input(history[history_index] if history_index < history.size() else "")


## Finishes the word being typed. If it could be several, it goes as far as they
## are the same and lists them.
func _complete() -> void:
	var found := commands.get_completions(input.text)
	if found.is_empty():
		return
	var word_start := input.text.rfind(" ") + 1
	var word := found[0]
	for other in found:
		while !other.begins_with(word):
			word = word.left(-1)
	if found.size() == 1:
		word += " "
	else:
		_write(", ".join(found), Color(1, 1, 1, 0.6))
	_set_input(input.text.left(word_start) + word)


func _set_input(text: String) -> void:
	input.text = text
	input.caret_column = text.length()


func _scroll(direction: int) -> void:
	output.get_v_scroll_bar().value += direction * output.size.y * 0.8
