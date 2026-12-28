extends NodeState

## Holding up the shield. The player stands still and faces the mouse.
## Whether a hit is blocked is decided in player.gd's take_damage().

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var shield: Shield


func _on_physics_process(_delta : float) -> void:
	_face_mouse()


func _on_next_transitions() -> void:
	if !GameInputEvents.block_input() or Inventory.get_shield() == null:
		transition.emit("Idle")


func _on_enter() -> void:
	_face_mouse()


func _face_mouse() -> void:
	player.aim_at_mouse()
	player.hold_pose("idle", player.player_direction)
	shield.raise(player.player_direction)


func _on_exit() -> void:
	shield.lower()
	animated_sprite_2d.stop()
