class_name HitComponent
extends Area2D

@export var current_tool : DataTypes.Tools = DataTypes.Tools.None
@export var hit_damage : int = 1
## How hard this shoves an enemy it hits (pixels per second). 0 = no shove.
@export var knockback : float = 0.0


## The shove a target gets: straight away from this. Arrow and Gust override it
## to push the way they are flying.
func get_push(target: Node2D) -> Vector2:
	return global_position.direction_to(target.global_position) * knockback
