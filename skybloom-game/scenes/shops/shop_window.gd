class_name ShopWindow
extends CanvasLayer

## The window a shop opens (see shop_goods.gd). Click an item to buy one.
## Things in your bag that shops want (Sell Price above 0) get a Sell button.
## E, Esc or an inventory key closes it, and so does walking away.

const SLOT_TEXTURE := preload("res://assets/UI/inventory/slot_large.png")
const SLOT_HOVER_TEXTURE := preload("res://assets/UI/inventory/slot_large_selected.png")
const HELP_TEXT := "Click an item to buy one."

var shop_name := ""
var items: Array[ItemData] = []
var columns := 10

@onready var title: Label = $Center/Panel/Rows/Title
@onready var coins_label: Label = $Center/Panel/Rows/Coins
@onready var sell_list: VBoxContainer = $Center/Panel/Rows/SellList
@onready var grid: GridContainer = $Center/Panel/Rows/Grid
@onready var item_name_label: Label = $Center/Panel/Rows/ItemName
@onready var item_info_label: Label = $Center/Panel/Rows/ItemInfo


func _ready() -> void:
	title.text = shop_name
	grid.columns = columns
	for item in items:
		_add_slot(item)
	_show_info(null)
	_show_wallet()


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
	slot.pressed.connect(_buy.bind(item))
	slot.mouse_entered.connect(_show_info.bind(item))
	slot.mouse_exited.connect(_show_info.bind(null))

	var icon := TextureRect.new()
	icon.texture = item.icon
	icon.position = (SLOT_TEXTURE.get_size() - item.icon.get_size()) / 2
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_child(icon)
	grid.add_child(slot)


func _buy(item: ItemData) -> void:
	if Wallet.coins < item.price:
		item_info_label.text = "You need %d coins for that." % item.price
	elif Inventory.add_item(item) > 0:
		item_info_label.text = "Your bag is full."
	else:
		Wallet.spend(item.price)
		QuestLog.add_progress("first_purchase")
		_show_info(item)
		_show_wallet()


## Sells all of this item at once.
func _sell(item: ItemData) -> void:
	var count := Inventory.get_count(item)
	if count == 0 or !Inventory.remove_item(item, count):
		return
	Wallet.earn(count * item.sell_price)
	if item.id == "small_fish":
		QuestLog.add_step("first_fish", "Sell it in a shop")
	_show_wallet()


## The coins, and a button for each kind of thing the player can sell.
func _show_wallet() -> void:
	coins_label.text = "You have %d coins" % Wallet.coins

	for button in sell_list.get_children():
		sell_list.remove_child(button)
		button.queue_free()
	var listed: Array[String] = []
	for i in Inventory.SLOT_COUNT:
		var slot = Inventory.slots[i]
		if slot == null or slot.item.sell_price <= 0 or slot.item.id in listed:
			continue
		listed.append(slot.item.id)
		var count := Inventory.get_count(slot.item)
		var button := Button.new()
		button.text = "Sell %d %s for %d coins" % [count, slot.item.display_name, count * slot.item.sell_price]
		button.icon = slot.item.icon
		button.focus_mode = Control.FOCUS_NONE
		button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		button.pressed.connect(_sell.bind(slot.item))
		sell_list.add_child(button)
	sell_list.visible = !listed.is_empty()


func _show_info(item: ItemData) -> void:
	if item == null:
		item_name_label.text = ""
		item_info_label.text = HELP_TEXT
		return
	item_name_label.text = "%s: %d coins" % [item.display_name, item.price]
	var owned := Inventory.get_count(item)
	if owned > 0:
		item_name_label.text += "  (you have %d)" % owned
	item_info_label.text = item.description
