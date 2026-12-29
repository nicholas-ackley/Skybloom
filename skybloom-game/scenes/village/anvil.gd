extends StaticBody2D

## Press E to hit the anvil: sparks fly.

@onready var prompt: InteractPrompt = $InteractPrompt
@onready var sparks: CPUParticles2D = $Sparks


func _ready() -> void:
	prompt.interacted.connect(_on_interacted)


func _on_interacted() -> void:
	sparks.restart()


func _draw() -> void:
	# Origin is at the bottom centre. Wooden block, then the anvil on top.
	draw_rect(Rect2(-6, -7, 12, 7), Color(0.45, 0.3, 0.18))
	draw_rect(Rect2(-4, -10, 8, 3), Color(0.3, 0.31, 0.36))
	draw_rect(Rect2(-9, -15, 18, 5), Color(0.38, 0.39, 0.45))
