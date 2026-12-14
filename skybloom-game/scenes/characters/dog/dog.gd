class_name Dog
extends CharacterBody2D

## Your companion. Trots after the player and sits down when it's close enough.
## Press E next to it to give it a pat.
## Drawn as simple coloured shapes until a real sprite exists.

@export var follow_distance: float = 20.0
@export var run_speed: float = 58.0
@export var coat_color: Color = Color(0.62, 0.42, 0.24)

var player: Node2D
var facing_left: bool = false
var is_moving: bool = false
var bob_time: float = 0.0

@onready var bark_label: Label = $BarkLabel


func _ready() -> void:
	player = get_tree().get_first_node_in_group("player")
	bark_label.hide()


func _physics_process(delta: float) -> void:
	if player == null:
		return

	var to_player := player.global_position - global_position

	# Left far behind (e.g. stuck behind a wall)? Catch up instantly.
	if to_player.length() > 200.0:
		global_position = player.global_position - to_player.normalized() * follow_distance
		return

	is_moving = to_player.length() > follow_distance
	if is_moving:
		velocity = to_player.normalized() * run_speed
		move_and_slide()
		bob_time += delta * 14.0
	else:
		velocity = Vector2.ZERO
		bob_time = 0.0

	if abs(to_player.x) > 1.0 and (to_player.x < 0) != facing_left:
		facing_left = to_player.x < 0
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and player != null \
			and global_position.distance_to(player.global_position) < 26.0:
		bark()


func bark() -> void:
	bark_label.text = "Woof!"
	bark_label.show()
	await get_tree().create_timer(1.0).timeout
	bark_label.hide()


func _draw() -> void:
	# Origin is at the feet. Flip everything when facing left.
	var f := -1.0 if facing_left else 1.0
	var bob := -absf(sin(bob_time)) if is_moving else 0.0
	var dark := coat_color.darkened(0.35)

	# legs
	for leg_x in [-5.0, -2.0, 3.0, 5.0]:
		draw_rect(Rect2(leg_x * f - 0.5, -3, 1.5, 3), dark)
	# body
	draw_rect(Rect2(-6, -8 + bob, 12, 5), coat_color)
	# tail
	draw_rect(Rect2((-8.0 if f > 0 else 6.0), -10 + bob, 2, 3), dark)
	# head + ear + nose + eye
	var head_x := 3.0 if f > 0 else -9.0
	draw_rect(Rect2(head_x, -12 + bob, 6, 6), coat_color)
	draw_rect(Rect2(head_x + (0.0 if f > 0 else 4.0), -13 + bob, 2, 3), dark)
	draw_rect(Rect2(head_x + (5.0 if f > 0 else 0.0), -9 + bob, 1, 1), Color.BLACK)
	draw_rect(Rect2(head_x + (3.0 if f > 0 else 2.0), -11 + bob, 1, 1), Color.BLACK)
