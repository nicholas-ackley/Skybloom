extends NodeState

## Swinging the sword. The Sword scene does the swing itself; this state turns
## the player, poses the body and steps into the hit.

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var sword: Sword
## Speed of the short step forward during the strike
@export var lunge_speed: float = 70.0

var direction: Vector2


func _ready() -> void:
	sword.struck.connect(_on_struck)


func _on_physics_process(_delta : float) -> void:
	if sword.is_striking:
		player.velocity = direction * lunge_speed
		player.move_and_slide()


func _on_next_transitions() -> void:
	if !sword.is_swinging:
		transition.emit("Idle")


func _on_enter() -> void:
	player.aim_at_mouse()
	direction = player.player_direction
	player.hold_pose("idle", direction)
	sword.swing(direction)


func _on_struck() -> void:
	# Legs apart for the strike
	player.hold_pose("walk", direction)


func _on_exit() -> void:
	animated_sprite_2d.stop()
