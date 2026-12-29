class_name NPC
extends CharacterBody2D

## A placeholder villager. Wanders around where you placed it, stops when the
## player comes close, and talks in the dialog box when you press E.
## Drawn as simple coloured shapes until real sprites exist.

## The player picked an answer to this NPC's question. index is its place in
## "Answers", counting from 0.
signal question_answered(index: int)

@export var npc_name: String = "Villager"
## Picture for the dialog box, 80x80 pixels. Empty = a plain silhouette.
@export var portrait: Texture2D
## Things this NPC says, one after the other
@export_multiline var lines: Array[String] = ["Hello there!"]
## Goes into the notes book after talking to them once. Can be empty.
@export var note: NoteData

@export_group("Question")
## Asked after the lines. Empty = no question.
@export_multiline var question: String = ""
## What the player can answer
@export var answers: Array[String] = ["Yes", "No"]
## What the NPC says back, in the same order as the answers. Can be empty.
@export_multiline var replies: Array[String] = []

@export_group("Looks and walking")
@export var shirt_color: Color = Color(0.3, 0.5, 0.8)
@export var hair_color: Color = Color(0.3, 0.2, 0.1)
@export var walk_speed: float = 18.0
## How far (pixels) it may wander from its starting spot. 0 = stands still.
@export var wander_radius: float = 32.0
## How close the player has to be to talk
@export var talk_distance: float = 28.0

const SKIN_COLOR := Color(0.96, 0.8, 0.65)

var home_position: Vector2
var target_position: Vector2
var facing_left: bool = false
var player: Node2D

@onready var speech_label: Label = $SpeechLabel
@onready var wander_timer: Timer = $WanderTimer


func _ready() -> void:
	home_position = global_position
	target_position = global_position
	player = get_tree().get_first_node_in_group("player")
	speech_label.hide()
	wander_timer.timeout.connect(_pick_new_target)
	wander_timer.start(randf_range(1.0, 3.0))


func _physics_process(_delta: float) -> void:
	if player_is_near():
		# Stand still and look at the player
		velocity = Vector2.ZERO
		_face(player.global_position.x - global_position.x)
		if not speech_label.visible:
			speech_label.show()
	else:
		if speech_label.visible:
			speech_label.hide()
		_walk_to_target()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and player_is_near():
		get_viewport().set_input_as_handled()
		talk()


## Says all the lines, then asks the question if there is one.
func talk() -> void:
	speech_label.hide()
	for line in lines:
		await DialogBox.say(npc_name, line, portrait)
	Notebook.discover(note)
	if question == "":
		return
	var picked := await DialogBox.ask(npc_name, question, answers, portrait)
	if picked < replies.size() and replies[picked] != "":
		await DialogBox.say(npc_name, replies[picked], portrait)
	question_answered.emit(picked)


func player_is_near() -> bool:
	return player != null and global_position.distance_to(player.global_position) < talk_distance


func _walk_to_target() -> void:
	var to_target := target_position - global_position
	if to_target.length() < 2.0:
		velocity = Vector2.ZERO
		return
	velocity = to_target.normalized() * walk_speed
	_face(velocity.x)
	move_and_slide()
	# Bumped into something? Give up on this spot.
	if get_slide_collision_count() > 0:
		target_position = global_position


func _pick_new_target() -> void:
	# Half the time stand around, the other half walk somewhere nearby
	if randf() < 0.5 and wander_radius > 0.0:
		var offset := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * wander_radius
		target_position = home_position + offset
	wander_timer.start(randf_range(2.0, 4.0))


func _face(x_direction: float) -> void:
	if abs(x_direction) > 0.1 and (x_direction < 0) != facing_left:
		facing_left = x_direction < 0
		queue_redraw()


func _draw() -> void:
	# Origin is at the feet. Legs, shirt, head, hair, eyes.
	draw_rect(Rect2(-4, -4, 3, 4), Color(0.25, 0.22, 0.3))
	draw_rect(Rect2(1, -4, 3, 4), Color(0.25, 0.22, 0.3))
	draw_rect(Rect2(-5, -13, 10, 9), shirt_color)
	draw_rect(Rect2(-4, -21, 8, 8), SKIN_COLOR)
	draw_rect(Rect2(-4, -22, 8, 3), hair_color)
	var eye_x := -2.0 if facing_left else 1.0
	draw_rect(Rect2(eye_x - 1, -17, 1, 2), Color.BLACK)
	draw_rect(Rect2(eye_x + 1, -17, 1, 2), Color.BLACK)
