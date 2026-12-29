extends StaticBody2D

## Press E to light the burner: the balloon floats up on its rope and comes back down.

@export var lift_height: float = 28.0

var is_flying := false

@onready var prompt: InteractPrompt = $InteractPrompt
@onready var balloon: Node2D = $Balloon


func _ready() -> void:
	prompt.interacted.connect(_on_interacted)
	balloon.draw.connect(_draw_balloon)


func _on_interacted() -> void:
	if is_flying:
		return
	is_flying = true
	var tween := create_tween()
	tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(balloon, "position:y", -lift_height, 2.0)
	tween.tween_interval(1.0)
	tween.tween_property(balloon, "position:y", 0.0, 2.5)
	tween.tween_callback(func() -> void: is_flying = false)


func _process(_delta: float) -> void:
	if is_flying:
		queue_redraw() # the rope gets longer


func _draw() -> void:
	# Shadow and rope stay on the ground
	draw_rect(Rect2(-11, -3, 22, 5), Color(0, 0, 0, 0.2))
	draw_line(Vector2(14, 0), Vector2(8, balloon.position.y - 4.0), Color(0.45, 0.35, 0.25), 1.0)
	draw_rect(Rect2(12, -4, 3, 5), Color(0.35, 0.24, 0.15))


func _draw_balloon() -> void:
	# Basket, ropes, balloon
	balloon.draw_line(Vector2(-8, -12), Vector2(-12, -38), Color(0.35, 0.27, 0.2), 1.0)
	balloon.draw_line(Vector2(8, -12), Vector2(12, -38), Color(0.35, 0.27, 0.2), 1.0)
	balloon.draw_rect(Rect2(-9, -13, 18, 13), Color(0.6, 0.42, 0.25))
	balloon.draw_circle(Vector2(0, -62), 30.0, Color(0.8, 0.3, 0.25))
	balloon.draw_rect(Rect2(-29, -67, 58, 10), Color(0.95, 0.88, 0.72))
