extends StaticBody2D

## Press E to stir: the brew takes the next colour and bubbles.

@export var brew_colors: Array[Color] = [
	Color(0.6, 0.35, 0.8), Color(0.4, 0.8, 0.35), Color(0.95, 0.75, 0.3), Color(0.3, 0.7, 0.85)]

var brew_index := 0

@onready var prompt: InteractPrompt = $InteractPrompt
@onready var bubbles: CPUParticles2D = $Bubbles


func _ready() -> void:
	prompt.interacted.connect(_on_interacted)
	bubbles.color = brew_colors[0]


func _on_interacted() -> void:
	brew_index = (brew_index + 1) % brew_colors.size()
	bubbles.color = brew_colors[brew_index]
	bubbles.restart()
	queue_redraw()


func _draw() -> void:
	# Origin is at the bottom centre. Fire, pot, brew.
	draw_rect(Rect2(-6, -3, 12, 3), Color(0.95, 0.55, 0.2))
	draw_circle(Vector2(0, -9), 9.0, Color(0.24, 0.23, 0.29))
	draw_rect(Rect2(-9, -17, 18, 4), Color(0.33, 0.32, 0.4))
	draw_rect(Rect2(-7, -16, 14, 2), brew_colors[brew_index])
