class_name ShopGoods
extends InteractPrompt

## The things a shop has to offer, laid out on its counter. Press E to open the shop window.
##
## To change what a shop has, open its scene (blacksmith_goods.tscn or
## grocery_goods.tscn) and edit "Items" in the Inspector.
## What an item costs is its "Price", in the item's own file in resources/items/.

const WINDOW := preload("res://scenes/shops/shop_window.tscn")
const ICON_SIZE := Vector2(16, 16)

@export var shop_name: String = "Shop"
@export var items: Array[ItemData] = []
## How many items go side by side in the shop window
@export var columns: int = 10
## How many of the items to show on the counter, just for looks. 0 = none.
@export var shown_on_counter: int = 5

var window: ShopWindow


func _ready() -> void:
	super()
	interacted.connect(_open)
	interactable_deactivated.connect(_close)


func _open() -> void:
	if is_instance_valid(window):
		return
	InventoryUI.set_open(false)
	window = WINDOW.instantiate()
	window.shop_name = shop_name
	window.items = items
	window.columns = columns
	add_child(window)


## Walking away closes the shop
func _close() -> void:
	if is_instance_valid(window):
		window.queue_free()


func _draw() -> void:
	var shown := mini(shown_on_counter, items.size())
	for i in shown:
		# Spread the picks over the whole list, so they aren't all the same kind
		var item := items[i * items.size() / shown]
		var center := Vector2((i - (shown - 1) / 2.0) * (ICON_SIZE.x + 1.0), 0.0)
		draw_texture_rect(item.icon, Rect2((center - ICON_SIZE / 2.0).round(), ICON_SIZE), false)
