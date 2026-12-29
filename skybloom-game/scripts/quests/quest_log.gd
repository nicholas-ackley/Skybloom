extends Node

## Autoload named "QuestLog" (Project > Project Settings > Globals).
## Remembers which quests the player has and how far along they are.
## From anywhere: QuestLog.start(quest), QuestLog.add_progress("quest_id").
## The Quests tab in inventory_ui.tscn shows what's in here.

signal quests_changed

## Quests the player has from the beginning. Empty this list to start with none.
const STARTING_QUESTS: Array[QuestData] = [
	preload("res://resources/quests/example_quest.tres"),
]

# Each entry is {"quest": QuestData, "progress": int}, oldest first
var entries: Array[Dictionary] = []


func _ready() -> void:
	Inventory.item_added.connect(_on_item_added)
	for quest in STARTING_QUESTS:
		start(quest)


## Gives the player a quest. Does nothing if they already have it or finished it.
func start(quest: QuestData) -> void:
	if !get_entry(quest.id).is_empty():
		return
	entries.append({"quest": quest, "progress": 0})
	quests_changed.emit()


## Moves a quest forward. Does nothing if the player doesn't have it.
func add_progress(quest_id: String, amount: int = 1) -> void:
	var entry := get_entry(quest_id)
	if entry.is_empty() or is_done(quest_id):
		return
	entry.progress = mini(entry.progress + amount, entry.quest.goal_amount)
	quests_changed.emit()


func is_done(quest_id: String) -> bool:
	var entry := get_entry(quest_id)
	return !entry.is_empty() and entry.progress >= entry.quest.goal_amount


## The quest's entry, or an empty dictionary if the player doesn't have it.
func get_entry(quest_id: String) -> Dictionary:
	for entry in entries:
		if entry.quest.id == quest_id:
			return entry
	return {}


func _on_item_added(item: ItemData, amount: int) -> void:
	for entry in entries:
		if entry.quest.goal_item != null and entry.quest.goal_item.id == item.id:
			add_progress(entry.quest.id, amount)
