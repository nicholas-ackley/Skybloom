extends Node

## Autoload named "Inventory" (Project > Project Settings > Globals).
## Holds the player's items in one long list of slots:
## first the hotbar, then the bag, then what the player is wearing (EQUIPMENT).
## Call Inventory.add_item(...) from anywhere.

signal inventory_changed
signal selected_slot_changed(index: int)
signal item_added(item: ItemData, amount: int)
## Armor, a shield or a ring was put on
signal item_equipped(item: ItemData)

const HOTBAR_SIZE := 9
const BAG_SIZE := 40
## Hotbar + bag. Picked-up items only ever go into these.
const SLOT_COUNT := HOTBAR_SIZE + BAG_SIZE

## What each equipment slot takes. The inventory window shows them in this order:
## the armor pairs left to right, top to bottom, then the rings.
const EQUIPMENT: Array[DataTypes.EquipSlots] = [
	DataTypes.EquipSlots.Head, DataTypes.EquipSlots.Back,
	DataTypes.EquipSlots.Chest, DataTypes.EquipSlots.Hands,
	DataTypes.EquipSlots.Legs, DataTypes.EquipSlots.Waist,
	DataTypes.EquipSlots.Feet, DataTypes.EquipSlots.Shield,
	DataTypes.EquipSlots.Ring, DataTypes.EquipSlots.Ring, DataTypes.EquipSlots.Ring,
]
## The shield has its own spot next to the hotbar as well
const SHIELD_INDEX := SLOT_COUNT + 7

const STARTING_ITEMS: Array[ItemData] = [
	preload("res://resources/items/axe.tres"),
	preload("res://resources/items/hoe.tres"),
	preload("res://resources/items/watering_can.tres"),
	preload("res://resources/items/sword.tres"),
	preload("res://resources/items/bow.tres"),
	preload("res://resources/items/fishing_pole.tres"),
]
# Starts in the bag, so there is something to try the equipment slots with
const STARTING_BAG_ITEMS: Array[ItemData] = [
	preload("res://resources/items/leather_cap.tres"),
	preload("res://resources/items/leather_tunic.tres"),
	preload("res://resources/items/leather_trousers.tres"),
	preload("res://resources/items/leather_boots.tres"),
]
## What the bow shoots. Every shot uses one up (see scenes/weapons/bow.gd).
const ARROW := preload("res://resources/items/arrow.tres")
## How many arrows a new game starts with
const STARTING_ARROWS := 30
const STARTING_SHIELD := preload("res://resources/items/wooden_shield.tres")

# Each slot is either null (empty) or {"item": ItemData, "count": int}
var slots: Array = []
var selected_index := 0
var is_open := false
## True while a shop window or the class board is showing, so clicks there don't swing tools.
var is_shopping := false
## True while the mouse is over the inventory UI, so clicks there don't swing tools.
var mouse_over_ui := false


func _ready() -> void:
	slots.resize(SLOT_COUNT + EQUIPMENT.size())
	for item in STARTING_ITEMS:
		add_item(item, 1)
	add_item(ARROW, STARTING_ARROWS)
	for i in STARTING_BAG_ITEMS.size():
		slots[HOTBAR_SIZE + i] = {"item": STARTING_BAG_ITEMS[i], "count": 1}
	slots[SHIELD_INDEX] = {"item": STARTING_SHIELD, "count": 1}


## Adds items, stacking onto matching slots first. Returns how many did not fit.
func add_item(item: ItemData, amount: int = 1) -> int:
	var start_amount := amount

	# 1. Top up stacks of the same item that aren't full yet
	for i in SLOT_COUNT:
		if amount <= 0:
			break
		var slot = slots[i]
		if slot != null and slot.item.id == item.id and slot.count < item.max_stack:
			var added: int = min(amount, item.max_stack - slot.count)
			slot.count += added
			amount -= added

	# 2. Put whatever is left into empty slots (hotbar first, then the bag)
	for i in SLOT_COUNT:
		if amount <= 0:
			break
		if slots[i] == null:
			var added: int = min(amount, item.max_stack)
			slots[i] = {"item": item, "count": added}
			amount -= added

	if amount < start_amount:
		item_added.emit(item, start_amount - amount)
		inventory_changed.emit()
	return amount


## Removes items (for crafting, selling...). Worn equipment is left alone. Returns false and removes nothing if there aren't enough.
func remove_item(item: ItemData, amount: int = 1) -> bool:
	if get_count(item) < amount:
		return false

	for i in range(SLOT_COUNT - 1, -1, -1):
		var slot = slots[i]
		if amount <= 0:
			break
		if slot != null and slot.item.id == item.id:
			var removed: int = min(amount, slot.count)
			slot.count -= removed
			amount -= removed
			if slot.count == 0:
				slots[i] = null

	inventory_changed.emit()
	return true


func get_count(item: ItemData) -> int:
	var total := 0
	for i in SLOT_COUNT:
		var slot = slots[i]
		if slot != null and slot.item.id == item.id:
			total += slot.count
	return total


## Moves slot a into slot b. Matching items stack together, otherwise they swap places.
## Returns false and moves nothing if an item doesn't belong in an equipment slot.
func move_slot(from_index: int, to_index: int) -> bool:
	if from_index == to_index:
		return true
	var from_slot = slots[from_index]
	var to_slot = slots[to_index]
	if from_slot != null and !can_place(from_slot.item, to_index):
		return false
	if to_slot != null and !can_place(to_slot.item, from_index):
		return false

	if from_slot != null and to_slot != null and from_slot.item.id == to_slot.item.id:
		var moved: int = min(from_slot.count, to_slot.item.max_stack - to_slot.count)
		to_slot.count += moved
		from_slot.count -= moved
		if from_slot.count == 0:
			slots[from_index] = null
	else:
		slots[from_index] = to_slot
		slots[to_index] = from_slot
		# Swapping can also put something on when dragging worn gear onto the bag
		if from_slot != null and to_index >= SLOT_COUNT:
			item_equipped.emit(from_slot.item)
		elif to_slot != null and from_index >= SLOT_COUNT:
			item_equipped.emit(to_slot.item)

	inventory_changed.emit()
	return true


## Anything fits in the hotbar and bag. Equipment slots only take their own kind.
func can_place(item: ItemData, index: int) -> bool:
	return index < SLOT_COUNT or item.equip_slot == EQUIPMENT[index - SLOT_COUNT]


func get_shield() -> ItemData:
	var slot = slots[SHIELD_INDEX]
	return slot.item if slot != null else null


## Armor points of everything the player is wearing, shield included.
func get_total_armor() -> int:
	var total := 0
	for i in range(SLOT_COUNT, slots.size()):
		if slots[i] != null:
			total += slots[i].item.armor
	return total


func select_slot(index: int) -> void:
	selected_index = wrapi(index, 0, HOTBAR_SIZE)
	selected_slot_changed.emit(selected_index)


func get_selected_item() -> ItemData:
	var slot = slots[selected_index]
	return slot.item if slot != null else null


func get_selected_tool() -> DataTypes.Tools:
	var item := get_selected_item()
	return item.tool if item != null else DataTypes.Tools.None
