extends CanvasLayer

## Autoload named "SceneManager" (Project > Project Settings > Globals).
## Moves the player from one level to another with a fade to black.
##
## Use it from anywhere:
##     SceneManager.change_scene("res://scenes/levels/spawn_village.tscn", "FromHouse")
##
## The second argument is the name of a Marker2D under the new level's
## "SpawnPoints" node. level.gd reads it and puts the player there.

const FADE_TIME := 0.4

## The spawn marker the next level should use. level.gd reads this in _ready().
var next_spawn_name := "Start"
## True while a fade is running, so walking into two exits at once does nothing.
var is_changing := false

var fade_rect: ColorRect


func _ready() -> void:
	layer = 100 # draw above everything, the hotbar too
	process_mode = Node.PROCESS_MODE_ALWAYS # keep fading while the game is paused

	fade_rect = ColorRect.new()
	fade_rect.color = Color.BLACK
	fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade_rect.modulate.a = 0.0
	add_child(fade_rect)


func change_scene(scene_path: String, spawn_name: String = "Start") -> void:
	if is_changing:
		return
	is_changing = true
	next_spawn_name = spawn_name

	# Freeze the game so the player can't walk around during the fade
	get_tree().paused = true

	await fade_to(1.0) # fade to black
	get_tree().change_scene_to_file(scene_path)
	# The new level is added at the end of this frame, wait until it's there
	await get_tree().process_frame
	await get_tree().process_frame
	await fade_to(0.0) # fade back in

	get_tree().paused = false
	is_changing = false


func fade_to(alpha: float) -> void:
	var tween := create_tween()
	tween.tween_property(fade_rect, "modulate:a", alpha, FADE_TIME)
	await tween.finished
