extends NodeState

@export var player: Player
@export var animated_sprite_2d: AnimatedSprite2D
@export var speed: int = 50
## Speed while holding the dash key
@export var dash_speed: int = 90
## Stamina used per second of dashing (you have 100)
@export var dash_cost: float = 28.0

 
func _on_process(_delta : float) -> void:
	pass


func _on_physics_process(delta : float) -> void:
	var direction: Vector2 = GameInputEvents.movement_input()
	
	if direction == Vector2.UP:
		animated_sprite_2d.play("walk_back")
	elif direction == Vector2.RIGHT:
		animated_sprite_2d.play("walk_right")
	elif direction == Vector2.DOWN:
		animated_sprite_2d.play("walk_front")
	elif direction == Vector2.LEFT:
		animated_sprite_2d.play("walk_left")
	
	if direction != Vector2.ZERO:
		player.player_direction = direction
	
	var is_dashing := direction != Vector2.ZERO and GameInputEvents.dash_input() \
		and PlayerStamina.use(dash_cost * delta)
	# Legs move faster too
	animated_sprite_2d.speed_scale = 1.6 if is_dashing else 1.0
	player.velocity = direction * (dash_speed if is_dashing else speed)
	player.move_and_slide()


func _on_next_transitions() -> void:
	# You can attack or block without stopping first
	var combat := player.wanted_combat_state()
	if combat != "":
		transition.emit(combat)
		return
	if !GameInputEvents.is_movement_input():
		transition.emit("Idle")
	
func _on_enter() -> void:
	pass


func _on_exit() -> void:
	animated_sprite_2d.speed_scale = 1.0
	animated_sprite_2d.stop()
