class_name ShopWindow
extends CanvasLayer

## The window a shop opens (see shop_goods.gd). Click an item to put one in your bag.
## E, Esc or an inventory key closes it, and so does walking away.

const SLOT_TEXTURE := preload("res://assets/UI/inventory/slot_large.png")
const SLOT_HOVER_TEXTURE := preload("res://assets/UI/inventory/slot_large_selected.png")
const HELP_TEXT := "Click an item to take one. Everything is free for now."

var shop_name := ""
var items: Array[ItemData] = []
var columns := 10

@onready var title: Label = $Center/Panel/Rows/Title
@onready var grid: GridContainer = $Center/Panel/Rows/Grid
@onready var item_name_label: Label = $Center/Panel/Rows/ItemName
@onready var item_info_label: Label = $Center/Panel/Rows/ItemInfo


func _ready() -> void:
	title.text = shop_name
	grid.columns = columns
	for item in items:
		_add_slot(item)
	_show_info(null)


func _enter_tree() -> void:
	Inventory.is_shopping = true


func _exit_tree() -> void:
	Inventory.is_shopping = false


func _unhandled_input(event: InputEvent) -> void:
	for action in ["interact", "ui_cancel", "toggle_inventory", "toggle_quests"]:
		if event.is_action_pressed(action):
			get_viewport().set_input_as_handled()
			queue_free()
			return


func _add_slot(item: ItemData) -> void:
	var slot := TextureButton.new()
	slot.texture_normal = SLOT_TEXTURE
	slot.texture_hover = SLOT_HOVER_TEXTURE
	slot.focus_mode = Control.FOCUS_NONE
	slot.pressed.connect(_take.bind(item))
	slot.mouse_entered.connect(_show_info.bind(item))
	slot.mouse_exited.connect(_show_info.bind(null))

	var icon := TextureRect.new()
	icon.texture = item.icon
	icon.position = (SLOT_TEXTURE.get_size() - item.icon.get_size()) / 2
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_child(icon)
	grid.add_child(slot)


func _take(item: ItemData) -> void:
	if Inventory.add_item(item) > 0:
		item_info_label.text = "Your bag is full."
	else:
		_show_info(item)


func _show_info(item: ItemData) -> void:
	if item == null:
		item_name_label.text = ""
		item_info_label.text = HELP_TEXT
		return
	item_name_label.text = item.display_name
	var owned := Inventory.get_count(item)
	if owned > 0:
		item_name_label.text += "  (you have %d)" % owned
	item_info_label.text = item.description
