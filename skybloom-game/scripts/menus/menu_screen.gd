class_name MenuScreen
extends Control

## The base for every menu scene. It hides the hearts, hotbar and inventory,
## keeps the title music going, and takes you back a screen on Esc.

## Where Esc and the Back button go. Empty means nowhere.
@export_file("*.tscn") var back_scene: String


func _enter_tree() -> void:
	_show_game_ui(false)


func _exit_tree() -> void:
	_show_game_ui(true)


func _ready() -> void:
	MenuMusic.start()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and back_scene != "":
		get_viewport().set_input_as_handled()
		go_back()


func go_to(scene_path: String) -> void:
	if !SceneManager.is_changing:
		get_tree().change_scene_to_file(scene_path)


func go_back() -> void:
	go_to(back_scene)


func _show_game_ui(shown: bool) -> void:
	for ui: CanvasLayer in [InventoryUI, PlayerHUD]:
		ui.visible = shown
		# Disabled also stops keys like I and 1-9 from working behind the menu
		ui.process_mode = Node.PROCESS_MODE_INHERIT if shown else Node.PROCESS_MODE_DISABLED
