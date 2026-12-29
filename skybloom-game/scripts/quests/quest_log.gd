extends Node

## Autoload named "QuestLog" (Project > Project Settings > Globals).
## Remembers which quests the player has and how far along they are.
## From anywhere: QuestLog.start(quest), QuestLog.add_progress("quest_id"),
## or QuestLog.add_step("quest_id", "a step") for quests with a list of steps.
## The Quests tab in inventory_ui.tscn shows what's in here.

signal quests_changed
## A quest moved forward. It may be done now, check is_done().
signal quest_progressed(quest: QuestData)

## Quests the player has from the beginning. Empty this list to start with none.
const STARTING_QUESTS: Array[QuestData] = [
	preload("res://resources/quests/explore_island.tres"),
	preload("res://resources/quests/choose_class.tres"),
	preload("res://resources/quests/first_fish.tres"),
	preload("res://resources/quests/first_purchase.tres"),
]

# Each entry is {"quest": QuestData, "progress": int, "steps_done": Array}, oldest first
var entries: Array[Dictionary] = []
var has_pointed_out := false


func _ready() -> void:
	Inventory.item_added.connect(_on_item_added)
	for quest in STARTING_QUESTS:
		start(quest)


## Tells a new player where to find their quests. Only the first time.
func point_out_quests() -> void:
	if has_pointed_out or entries.is_empty():
		return
	has_pointed_out = true
	PlayerHUD.show_message("You have quests! Press Q to see them.")


## Gives the player a quest. Does nothing if they already have it or finished it.
func start(quest: QuestData) -> void:
	if !get_entry(quest.id).is_empty():
		return
	entries.append({"quest": quest, "progress": 0, "steps_done": []})
	quests_changed.emit()


## Moves a quest forward. Does nothing if the player doesn't have it.
func add_progress(quest_id: String, amount: int = 1) -> void:
	var entry := get_entry(quest_id)
	if entry.is_empty() or is_done(quest_id):
		return
	entry.progress = mini(entry.progress + amount, entry.quest.goal_amount)
	quests_changed.emit()
	quest_progressed.emit(entry.quest)


## Ticks off one step of a quest. Doing the same step again changes nothing.
func add_step(quest_id: String, step: String) -> void:
	var entry := get_entry(quest_id)
	if entry.is_empty() or step in entry.steps_done:
		return
	if step not in entry.quest.steps:
		push_warning("Quest \"%s\" has no step \"%s\"" % [quest_id, step])
		return
	entry.steps_done.append(step)
	add_progress(quest_id)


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
