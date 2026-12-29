class_name Airship
extends StaticBody2D

## The flying ship. Press E at the foot of its bridge, pick a place, and it
## lets down the bridge, takes you aboard and flies off. In the next level the
## ship there comes down with you and lets you out.
##
## The places come from resources/airship_stops/, see airship_stop.gd.
## The node's position is the middle of the bottom of the ship.

const STOP_FOLDER := "res://resources/airship_stops"
## The marker under "SpawnPoints" where you get off
const SPAWN_NAME := "FromAirship"
const STAY := "Stay here"
const WIND := preload("res://assets/Sounds/Wind/wind1.ogg")

@export var captain_name: String = "Captain"
@export_multiline var question: String = "Welcome aboard! Where shall we go?"
## Where the ship flies to when it leaves, and comes from when it lands
@export var sky_offset: Vector2 = Vector2(70, -260)
## Seconds to fly there
@export var flight_time: float = 2.6
@export var walk_speed: float = 40.0
## How far the camera looks up during the trip, so the balloon is in view too
@export var look_up: float = 56.0

var is_busy := false
var time := 0.0

@onready var body: Node2D = $Body
@onready var bobbing: Node2D = $Body/Bobbing
@onready var propeller: Sprite2D = $Body/Bobbing/Propeller
@onready var smoke: CPUParticles2D = $Body/Bobbing/Smoke
@onready var gangway: Gangway = $Body/Bobbing/Gangway
@onready var foot: Marker2D = $Foot
@onready var prompt: InteractPrompt = $Foot/InteractPrompt


func _ready() -> void:
	prompt.interacted.connect(_on_interacted)
	if SceneManager.next_spawn_name == SPAWN_NAME:
		_arrive.call_deferred() # after level.gd has placed the player


func _process(delta: float) -> void:
	time += delta
	bobbing.position.y = roundf(sin(time * 1.6) * 1.5)
	# Slow while waiting, fast while flying
	propeller.frame = int(time * (16.0 if is_busy else 5.0)) % propeller.hframes


func _on_interacted() -> void:
	if is_busy:
		return
	is_busy = true
	var stops := get_other_stops()
	var answers: Array[String] = []
	for stop in stops:
		answers.append(stop.title)
	answers.append(STAY)

	var picked := await DialogBox.ask(captain_name, question, answers)
	if picked < stops.size():
		_depart(stops[picked])
	else:
		is_busy = false


## Every place the ship can fly to from here.
func get_other_stops() -> Array[AirshipStop]:
	var stops: Array[AirshipStop] = []
	for file in ResourceLoader.list_directory(STOP_FOLDER):
		var stop := load(STOP_FOLDER.path_join(file)) as AirshipStop
		# The editor may save the scene as a uid://, so turn that into a path first
		if stop != null and ResourceUID.ensure_path(stop.scene) != get_tree().current_scene.scene_file_path:
			stops.append(stop)
	return stops


func _depart(stop: AirshipStop) -> void:
	var player := get_tree().get_first_node_in_group("player") as Player
	_hold(player)
	_look_up(look_up)
	await gangway.let_down()
	await _walk(player, foot.global_position)
	await _walk(player, gangway.global_position)
	player.hide()
	await gangway.pull_up()

	SoundEffect.play_everywhere(WIND)
	smoke.speed_scale = 1.5
	var tween := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(body, "position", sky_offset, flight_time)
	# Fade out while the ship is still climbing
	await get_tree().create_timer(flight_time * 0.7, false).timeout
	process_mode = Node.PROCESS_MODE_ALWAYS # the fade pauses the game
	SceneManager.change_scene(stop.scene, SPAWN_NAME)


## The player just came here by ship: fly down, then let them walk out.
func _arrive() -> void:
	var player := get_tree().get_first_node_in_group("player") as Player
	is_busy = true
	_hold(player)
	player.hide()
	_look_up(look_up, 0.0)
	body.position = sky_offset
	smoke.speed_scale = 1.5
	var tween := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(body, "position", Vector2.ZERO, flight_time)
	await tween.finished
	smoke.speed_scale = 0.5

	await gangway.let_down()
	player.global_position = gangway.global_position
	player.show()
	await _walk(player, foot.global_position)
	_look_up(0.0)
	await gangway.pull_up()
	_let_go(player)
	is_busy = false


## Takes the controls away, so the player can't walk off during the trip.
func _hold(player: Player) -> void:
	prompt.hide()
	player.process_mode = Node.PROCESS_MODE_DISABLED
	# The legs still have to move
	player.animated_sprite_2d.process_mode = Node.PROCESS_MODE_PAUSABLE
	player.animated_sprite_2d.speed_scale = 1.0
	player.animated_sprite_2d.modulate.a = 1.0
	player.hold_pose("walk", player.player_direction)
	player.z_index = 1 # in front of the ship while on its bridge


func _let_go(player: Player) -> void:
	player.z_index = 0
	player.animated_sprite_2d.process_mode = Node.PROCESS_MODE_INHERIT
	player.process_mode = Node.PROCESS_MODE_INHERIT
	prompt.show()


func _look_up(distance: float, seconds: float = 0.8) -> void:
	var camera := get_viewport().get_camera_2d()
	if seconds == 0.0:
		camera.offset.y = -distance
		return
	var tween := create_tween().set_trans(Tween.TRANS_SINE)
	tween.tween_property(camera, "offset:y", -distance, seconds)


func _walk(player: Player, target: Vector2) -> void:
	var way := target - player.global_position
	if way.length() < 1.0:
		return
	player.player_direction = Vector2.ZERO # so face() always turns
	player.face(way)
	var side := "front"
	match player.player_direction:
		Vector2.UP: side = "back"
		Vector2.LEFT: side = "left"
		Vector2.RIGHT: side = "right"
	player.animated_sprite_2d.play("walk_" + side)
	var tween := create_tween()
	tween.tween_property(player, "global_position", target, way.length() / walk_speed)
	await tween.finished
	player.hold_pose("walk", player.player_direction)
