class_name QuestData
extends Resource

## One quest. Make a new one in the FileSystem dock:
## right-click > New > Resource > QuestData, then fill in the fields.

## Must be unique. The quest log finds quests by this id.
@export var id: String
@export var title: String
@export_multiline var description: String
## What to do, shown next to the counter, like "Collect wood logs"
@export var goal: String
## How many times it has to be done
@export_range(1, 999) var goal_amount: int = 1
## For quests made of different things to do, like places to visit. They show as
## a list that gets ticked off. Set Goal Amount to how many there are, and call
## QuestLog.add_step(id, "the step") from your code. Leave empty for other goals.
@export var steps: Array[String] = []
## Picking up this item counts towards the goal by itself.
## Leave empty for other goals and call QuestLog.add_progress(id) from your code.
@export var goal_item: ItemData
