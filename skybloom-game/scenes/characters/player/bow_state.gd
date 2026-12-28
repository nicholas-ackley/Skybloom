extends NodeState

## Shooting the bow. Hold the mouse button to pull the string back, let go to
## shoot. The player stands still and keeps turning toward the mouse. Picking
## another item or opening the inventory puts the bow away without shooting.

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var bow: Bow


func _on_physics_process(_delta : float) -> void:
	if !bow.is_drawing:
		return
	if player.current_tool != DataTypes.Tools.Bow or Inventory.is_open:
		bow.cancel()
		return
	bow.aim_at(_face_mouse())
	if bow.can_release() and !GameInputEvents.hold_tool():
		bow.release()


func _on_next_transitions() -> void:
	if !bow.is_shooting:
		transition.emit("Idle")


func _on_enter() -> void:
	bow.start_drawing(_face_mouse())


func _face_mouse() -> Vector2:
	var aim := player.aim_at_mouse()
	player.hold_pose("idle", player.player_direction)
	return aim


func _on_exit() -> void:
	animated_sprite_2d.stop()
