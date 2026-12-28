extends NodeState

## Shooting the bow. The Bow scene draws back and lets the arrow go; this state
## turns the player and waits for it to finish.

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var bow: Bow


func _on_next_transitions() -> void:
	if !bow.is_shooting:
		transition.emit("Idle")


func _on_enter() -> void:
	var aim := player.aim_at_mouse()
	player.hold_pose("idle", player.player_direction)
	bow.shoot(aim)


func _on_exit() -> void:
	animated_sprite_2d.stop()
