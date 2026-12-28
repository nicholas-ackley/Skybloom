class_name InventorySlotUI
extends TextureRect

## One square in the hotbar or the inventory window. Built in code by inventory_ui.gd.

signal clicked(index: int)
signal hovered(index: int)

const SMALL_TEXTURE := preload("res://assets/UI/inventory/slot.png")
const SMALL_SELECTED_TEXTURE := preload("res://assets/UI/inventory/slot_selected.png")
const LARGE_TEXTURE := preload("res://assets/UI/inventory/slot_large.png")
const LARGE_SELECTED_TEXTURE := preload("res://assets/UI/inventory/slot_large_selected.png")
const HINTS_TEXTURE := preload("res://assets/UI/inventory/equipment_hints.png")

## Which Inventory.slots entry this shows
var index: int
## Large slots are for the window, small ones for the hotbar
var is_large: bool
## Faint picture of what belongs here, shown while an equipment slot is empty
var hint: AtlasTexture
var icon_rect := TextureRect.new()
var count_label := Label.new()


func _init(slot_index: int, large: bool) -> void:
	index = slot_index
	is_large = large
	if index >= Inventory.SLOT_COUNT:
		var kind := Inventory.EQUIPMENT[index - Inventory.SLOT_COUNT]
		hint = AtlasTexture.new()
		hint.atlas = HINTS_TEXTURE
		hint.region = Rect2((kind - 1) * 16, 0, 16, 16) # - 1 because None has no picture


func _ready() -> void:
	texture = LARGE_TEXTURE if is_large else SMALL_TEXTURE
	custom_minimum_size = texture.get_size()
	mouse_filter = Control.MOUSE_FILTER_STOP

	icon_rect.size = Vector2(16, 16)
	icon_rect.position = (custom_minimum_size - icon_rect.size) / 2
	icon_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(icon_rect)

	count_label.position = custom_minimum_size - Vector2(18, 11)
	count_label.size = Vector2(18, 11)
	count_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	count_label.add_theme_font_size_override("font_size", 8)
	count_label.add_theme_color_override("font_color", Color.WHITE)
	count_label.add_theme_color_override("font_outline_color", Color(0.17, 0.09, 0.06))
	count_label.add_theme_constant_override("outline_size", 3)
	count_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(count_label)

	mouse_entered.connect(func(): hovered.emit(index))


func show_slot(slot, is_selected: bool, is_held: bool) -> void:
	if is_selected or is_held:
		texture = LARGE_SELECTED_TEXTURE if is_large else SMALL_SELECTED_TEXTURE
	else:
		texture = LARGE_TEXTURE if is_large else SMALL_TEXTURE
	icon_rect.texture = slot.item.icon if slot != null else hint
	# The picked-up item fades in its old slot so you can see where it came from
	icon_rect.modulate.a = 0.4 if is_held else 1.0
	count_label.text = str(slot.count) if slot != null and slot.count > 1 else ""


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		clicked.emit(index)
		accept_event()
