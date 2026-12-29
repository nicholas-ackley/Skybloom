extends NodeState

## Fishing. Hold the mouse button to swing the pole back, let go to cast. The
## player then waits by the water until you click again or start walking, which
## reels the bobber in. Picking another item or opening the inventory puts the
## pole away.

const WALK_KEYS: Array[StringName] = [&"walk_up", &"walk_down", &"walk_left", &"walk_right"]

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var pole: FishingPole

## Where the player looks. Kept here so walking keys don't turn them mid-cast.
var facing := Vector2.DOWN


func _on_physics_process(_delta : float) -> void:
	if !pole.is_fishing:
		return
	if player.current_tool != DataTypes.Tools.FishingPole or Inventory.is_open:
		pole.put_away()
		return

	if pole.is_charging:
		if player.knockback != Vector2.ZERO:
			pole.put_away() # an enemy got you
			return
		pole.aim_at(_face_mouse())
		if pole.can_cast() and !GameInputEvents.hold_tool():
			pole.cast()
	elif GameInputEvents.use_tool() or _wants_to_walk() or player.knockback != Vector2.ZERO:
		pole.reel_in()
	player.player_direction = facing
	player.hold_pose("idle", facing)


func _on_next_transitions() -> void:
	if !pole.is_fishing:
		transition.emit("Idle")


func _on_enter() -> void:
	pole.start_charging(_face_mouse())


func _face_mouse() -> Vector2:
	var aim := player.aim_at_mouse()
	facing = player.player_direction
	player.hold_pose("idle", facing)
	return aim


## Only a fresh key press counts, so a key you still hold from walking up to
## the water doesn't reel the bobber straight back in.
func _wants_to_walk() -> bool:
	return WALK_KEYS.any(func(key: StringName) -> bool: return Input.is_action_just_pressed(key))


func _on_exit() -> void:
	animated_sprite_2d.stop()
