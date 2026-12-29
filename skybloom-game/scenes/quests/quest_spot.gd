class_name QuestSpot
extends Area2D

## An invisible circle that ticks off a quest step when the player walks in.
## Put quest_spot.tscn in a level and fill in the step.

## The quest's id, from its file in resources/quests/
@export var quest_id: String = "explore_island"
## Exactly as written under "Steps" in that quest
@export var step: String = ""


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		QuestLog.add_step(quest_id, step)
