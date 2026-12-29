class_name Player
extends CharacterBody2D

@export var current_tool: DataTypes.Tools = DataTypes.Tools.None
## Seconds you can't be hurt again after a hit (the player blinks)
@export var safe_time_after_hit: float = 0.9
## Stamina each blocked hit costs (you have 100). Out of stamina, the hit gets through.
@export var block_cost: float = 25.0

## Chest height. Weapons and arrows line up with this, not with the feet.
const CHEST := Vector2(0, -8)

## Makes walking faster or slower in every level. The debug console's "speed"
## command changes it.
static var speed_multiplier := 1.0

## Where the character looks: always straight up, down, left or right, because
## the art only has those four. Walking can go diagonally, see walk_state.gd.
var player_direction: Vector2
var knockback: Vector2
var safe_time_left: float = 0.0
var block_time_left: float = 0.0

@onready var animated_sprite_2d: AnimatedSprite2D = $AnimatedSprite2D
@onready var shield: Shield = $Shield


func _physics_process(delta: float) -> void:
	# The tool comes from whatever is selected in the hotbar
	current_tool = Inventory.get_selected_tool()

	var input_dir := GameInputEvents.movement_input()

	face(input_dir)

	if knockback != Vector2.ZERO:
		velocity = knockback
		move_and_slide()
		knockback = knockback.move_toward(Vector2.ZERO, 700.0 * delta)

	block_time_left -= delta
	if safe_time_left > 0.0:
		safe_time_left -= delta
		var blink_on := safe_time_left > 0.0 and fmod(safe_time_left, 0.16) > 0.08
		animated_sprite_2d.modulate.a = 0.35 if blink_on else 1.0


## Turns the character to look the way it's moving. Going diagonally it keeps
## looking the way it already did if that still fits, so it doesn't flip
## around when you add a second key.
func face(direction: Vector2) -> void:
	if direction == Vector2.ZERO or player_direction.dot(direction) > 0.1:
		return
	if absf(direction.x) >= absf(direction.y):
		player_direction = Vector2.RIGHT if direction.x > 0.0 else Vector2.LEFT
	else:
		player_direction = Vector2.DOWN if direction.y > 0.0 else Vector2.UP


## Enemies call this when they touch the player.
func take_damage(amount: int, from_position: Vector2) -> void:
	if safe_time_left > 0.0 or block_time_left > 0.0:
		return
	if shield.blocks(from_position) and PlayerStamina.use(block_cost):
		block_time_left = 0.4
		knockback = from_position.direction_to(global_position) * 70.0
		shield.flash()
		return
	safe_time_left = safe_time_after_hit
	knockback = from_position.direction_to(global_position) * 150.0
	PlayerHealth.take_damage(amount)


## The state to switch to if the player just clicked with a weapon or the
## fishing pole, or is holding up the shield, or "".
func wanted_combat_state() -> String:
	if current_tool == DataTypes.Tools.Sword and GameInputEvents.use_tool():
		return "SwordSwing"
	if current_tool == DataTypes.Tools.Bow and GameInputEvents.use_tool() \
			and Inventory.get_count(Inventory.ARROW) > 0:
		return "BowShot"
	if current_tool == DataTypes.Tools.FishingPole and GameInputEvents.use_tool():
		return "Fishing"
	if GameInputEvents.block_input() and Inventory.get_shield() != null:
		return "Blocking"
	return ""


## Turns the player toward the mouse and returns the exact direction to it.
func aim_at_mouse() -> Vector2:
	var to_mouse := get_global_mouse_position() - (global_position + CHEST)
	if to_mouse.length() < 2.0:
		to_mouse = player_direction if player_direction != Vector2.ZERO else Vector2.DOWN

	# The character art only has four directions, so pick the closest one
	if absf(to_mouse.x) >= absf(to_mouse.y):
		player_direction = Vector2.RIGHT if to_mouse.x > 0.0 else Vector2.LEFT
	else:
		player_direction = Vector2.DOWN if to_mouse.y > 0.0 else Vector2.UP
	return to_mouse.normalized()


## Holds the first picture of an animation, e.g. hold_pose("walk", Vector2.LEFT).
func hold_pose(animation: String, direction: Vector2) -> void:
	var side := "front"
	match direction:
		Vector2.UP: side = "back"
		Vector2.LEFT: side = "left"
		Vector2.RIGHT: side = "right"
	animated_sprite_2d.play(animation + "_" + side)
	animated_sprite_2d.pause()
	animated_sprite_2d.frame = 0
