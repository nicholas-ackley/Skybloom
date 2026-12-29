class_name Slime
extends CharacterBody2D

## A simple enemy. Hops around its home spot, hops at the player when they come
## close, and hurts them by touching. Its health is max_damage on the
## DamageComponent: the sword does 2, an arrow 1 to 3
## depending on how far the bow was pulled.

@export var hop_speed: float = 75.0
## How close the player has to be before it attacks
@export var sight_distance: float = 85.0
## How far it hops from its starting spot when nobody is around
@export var wander_radius: float = 40.0
@export var touch_damage: int = 1
@export var touch_distance: float = 13.0

## Goes into the notes book when the player beats one
const NOTE := preload("res://resources/notes/slime.tres")
const HIT_SOUND := preload("res://assets/Sounds/slime_hit.wav")

enum State { REST, HOP, HURT, DEAD }

# Frames in slime.png
const FRAME_REST := 0
const FRAME_SQUASH := 1
const FRAME_AIR := 2
const FRAME_HURT := 3
const FRAME_SPLAT := 4

const HOP_TIME := 0.4
const HOP_HEIGHT := 9.0
const HURT_TIME := 0.25

var state := State.REST
var time_left: float = 0.0
var home_position: Vector2
var knockback: Vector2
var player: Player

@onready var sprite: Sprite2D = $Sprite2D
@onready var hurt_component: HurtComponent = $HurtComponent
@onready var damage_component: DamageComponent = $DamageComponent


func _ready() -> void:
	home_position = global_position
	player = get_tree().get_first_node_in_group("player")
	hurt_component.hit_by.connect(_on_hit_by)
	damage_component.max_damaged_reached.connect(_die)
	_rest()


func _physics_process(delta: float) -> void:
	if state == State.DEAD:
		return

	time_left -= delta
	match state:
		State.REST:
			velocity = Vector2.ZERO
			# Squash down just before jumping, as a warning
			sprite.frame = FRAME_SQUASH if time_left < 0.18 else FRAME_REST
			if time_left <= 0.0:
				_hop()
		State.HOP:
			var progress := 1.0 - maxf(time_left, 0.0) / HOP_TIME
			sprite.position.y = -sin(progress * PI) * HOP_HEIGHT
			if time_left <= 0.0:
				_rest()
		State.HURT:
			velocity = Vector2.ZERO
			if time_left <= 0.0:
				_rest()

	velocity += knockback
	move_and_slide()
	velocity -= knockback
	knockback = knockback.move_toward(Vector2.ZERO, 600.0 * delta)

	if state != State.HURT and _distance_to_player() < touch_distance:
		player.take_damage(touch_damage, global_position)


func _distance_to_player() -> float:
	return global_position.distance_to(player.global_position) if player != null else INF


func _rest() -> void:
	state = State.REST
	sprite.position.y = 0.0
	# Rests less when it's chasing someone
	var is_chasing := _distance_to_player() < sight_distance
	time_left = randf_range(0.35, 0.6) if is_chasing else randf_range(0.8, 2.0)


func _hop() -> void:
	state = State.HOP
	time_left = HOP_TIME
	sprite.frame = FRAME_AIR

	var target := home_position + Vector2.from_angle(randf() * TAU) * randf() * wander_radius
	if _distance_to_player() < sight_distance:
		target = player.global_position
	velocity = global_position.direction_to(target) * hop_speed


func _on_hit_by(hit: HitComponent) -> void:
	if state == State.DEAD:
		return
	# The sword and its wind can land together: keep the stronger shove
	var push := hit.get_push(self)
	if push.length() > knockback.length():
		knockback = push

	state = State.HURT
	time_left = HURT_TIME
	sprite.position.y = 0.0
	sprite.frame = FRAME_HURT
	if hit.hit_damage > 0:
		_flash()
		SoundEffect.play(self, HIT_SOUND)
		damage_component.apply_damage(hit.hit_damage)


func _flash() -> void:
	sprite.modulate = Color(4, 4, 4)
	create_tween().tween_property(sprite, "modulate", Color.WHITE, 0.2)


func _die() -> void:
	state = State.DEAD
	Notebook.discover(NOTE)
	hurt_component.set_deferred("monitoring", false)
	queue_redraw() # removes the shadow
	var tween := create_tween()
	tween.tween_interval(0.08)
	tween.tween_property(sprite, "frame", sprite.hframes - 1, 0.25).from(FRAME_SPLAT)
	tween.tween_callback(queue_free)


func _draw() -> void:
	# Shadow. It stays on the ground while the sprite hops.
	if state != State.DEAD:
		draw_rect(Rect2(-9, -1, 18, 2), Color(0, 0, 0, 0.25))
		draw_rect(Rect2(-6, 1, 12, 1), Color(0, 0, 0, 0.25))
