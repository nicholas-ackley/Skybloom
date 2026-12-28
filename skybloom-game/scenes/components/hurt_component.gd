class_name HurtComponent
extends Area2D

@export var tool : DataTypes.Tools = DataTypes.Tools.None
## On for enemies: the sword, its wind and arrows all hurt this. "tool" is ignored.
@export var hurt_by_weapons : bool = false

signal hurt
## Same moment as "hurt", but hands over the whole HitComponent (for knockback)
signal hit_by(hit_component: HitComponent)

const WEAPONS := [DataTypes.Tools.Sword, DataTypes.Tools.Bow]


func _on_area_entered(area: Area2D) -> void:
	var hit_component = area as HitComponent
	if hit_component == null:
		return

	var is_hit: bool
	if hurt_by_weapons:
		is_hit = hit_component.current_tool in WEAPONS
	else:
		is_hit = tool == hit_component.current_tool

	if is_hit:
		hurt.emit(hit_component.hit_damage)
		hit_by.emit(hit_component)
