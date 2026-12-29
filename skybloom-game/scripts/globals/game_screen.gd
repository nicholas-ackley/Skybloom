extends Node

## Autoload named "GameScreen" (Project > Project Settings > Globals).
## Makes the game fill the whole screen while the pixel art stays crisp.
## F11 switches between full screen and a normal window.
##
## Every game pixel is drawn as a square of 2x2, 3x3, 4x4... screen pixels. If the
## screen isn't an exact fit you see a little more of the world, not black bars.
##
## The game starts in full screen because of Project Settings > Display > Window >
## Size > Mode. That also makes F5 open its own window instead of the Game tab.

## The least you ever see, in game pixels. The menus and windows need this much.
const SMALLEST_VIEW := Vector2i(640, 360)
## How big the window is when it isn't full screen
const WINDOW_SIZE := Vector2i(1280, 720)

## The window size the view was last fitted to
var fitted_size := Vector2i.ZERO

@onready var window := get_window()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS # keep fitting while the game is paused
	# The view is always made to fit below, so Godot shouldn't change its shape too
	window.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	# Not _input(), because the title screen takes every key before autoloads get it
	window.window_input.connect(_on_window_input)
	_fit_view()


func _process(_delta: float) -> void:
	# Not the size_changed signal: it's about the view, so it misses some window changes
	if window.size != fitted_size:
		_fit_view()


func _fit_view() -> void:
	fitted_size = window.size
	var fits := window.size / SMALLEST_VIEW
	var pixel_size := maxi(mini(fits.x, fits.y), 1)
	var view := (window.size / pixel_size).max(SMALLEST_VIEW)
	window.content_scale_size = view


func _on_window_input(event: InputEvent) -> void:
	if event is InputEventKey and event.keycode == KEY_F11 and event.pressed and !event.echo:
		_toggle_full_screen()


func _toggle_full_screen() -> void:
	if window.mode == Window.MODE_EXCLUSIVE_FULLSCREEN or window.mode == Window.MODE_FULLSCREEN:
		window.mode = Window.MODE_WINDOWED
		window.size = WINDOW_SIZE
		window.move_to_center()
	else:
		window.mode = Window.MODE_EXCLUSIVE_FULLSCREEN
