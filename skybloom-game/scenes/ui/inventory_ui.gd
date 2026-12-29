extends CanvasLayer

## The hotbar and shield slot (always on screen) and the inventory window
## (I or Tab to open, Esc to close). Q opens the same window on its Quests tab.
## Change the keys in Project > Project Settings > Input Map (toggle_inventory, toggle_quests).
## Loaded as an autoload named "InventoryUI", so it shows up in every level.
##
## In the hotbar: 1-9 or the mouse wheel pick a slot. The selected item is the tool you use.
## In the open window: click an item to pick it up, then click another slot to move it.
## Dropping onto the same item stacks them, onto a different item swaps them.
## Armor and shields go in the slots around the character, or the one by the hotbar.

enum Page { ITEMS, QUESTS }

## Played when armor is put on. Add the sound as assets/Sounds/equip.ogg (or .wav
## or .mp3) and it works by itself. No file just means silence.
const EQUIP_SOUND_PATH := "res://assets/Sounds/equip"

var page := Page.ITEMS
var slot_uis: Array[InventorySlotUI] = []
var held_index := -1
var hovered_index := -1

@onready var window: TextureRect = $Root/Window
@onready var quest_page: QuestPage = $Root/QuestPage
@onready var tabs: HBoxContainer = $Root/Tabs
@onready var items_tab: Button = $Root/Tabs/Items
@onready var quests_tab: Button = $Root/Tabs/Quests
@onready var rings: VBoxContainer = $Root/Window/Rings
@onready var armor_grid: GridContainer = $Root/Window/ArmorGrid
@onready var item_grid: GridContainer = $Root/Window/ItemGrid
@onready var portrait: TextureRect = $Root/Window/Portrait
@onready var player_name_label: Label = $Root/Window/PlayerName
@onready var player_class_label: Label = $Root/Window/PlayerClass
@onready var health_label: Label = $Root/Window/Stats/Health
@onready var armor_label: Label = $Root/Window/Stats/Armor
@onready var item_name_label: Label = $Root/Window/ItemName
@onready var item_info_label: Label = $Root/Window/ItemInfo
@onready var hotbar: PanelContainer = $Root/Hotbar
@onready var hotbar_slots: HBoxContainer = $Root/Hotbar/Slots
@onready var shield_bar: PanelContainer = $Root/ShieldBar
@onready var selected_name_label: Label = $Root/SelectedName
@onready var pickup_label: Label = $Root/PickupLabel
@onready var held_icon: TextureRect = $Root/HeldIcon

var pickup_tween: Tween


func _ready() -> void:
	for i in Inventory.SLOT_COUNT:
		if i < Inventory.HOTBAR_SIZE:
			_add_slot(hotbar_slots, i, false)
		else:
			_add_slot(item_grid, i, true)
	for i in Inventory.EQUIPMENT.size():
		var is_ring := Inventory.EQUIPMENT[i] == DataTypes.EquipSlots.Ring
		_add_slot(rings if is_ring else armor_grid, Inventory.SLOT_COUNT + i, true)
	# The same shield slot again, next to the hotbar
	_add_slot(shield_bar, Inventory.SHIELD_INDEX, false)

	Inventory.inventory_changed.connect(refresh)
	Inventory.selected_slot_changed.connect(func(_index): refresh())
	Inventory.item_added.connect(_on_item_added)
	Inventory.item_equipped.connect(_on_item_equipped)
	PlayerHealth.health_changed.connect(func(_health): _show_stats())
	PlayerHealth.armor_changed.connect(func(_armor, _max_armor): _show_stats())
	PlayerClass.class_changed.connect(_show_character)
	items_tab.pressed.connect(set_open.bind(true, Page.ITEMS))
	quests_tab.pressed.connect(set_open.bind(true, Page.QUESTS))
	set_open(false)


func _add_slot(parent: Container, index: int, is_large: bool) -> void:
	var slot_ui := InventorySlotUI.new(index, is_large)
	slot_ui.clicked.connect(_on_slot_clicked)
	slot_ui.hovered.connect(_on_slot_hovered)
	parent.add_child(slot_ui)
	slot_uis.append(slot_ui)


func _process(_delta: float) -> void:
	var mouse := hotbar.get_global_mouse_position()
	Inventory.mouse_over_ui = Inventory.is_open or Inventory.is_shopping \
		or hotbar.get_global_rect().has_point(mouse) \
		or shield_bar.get_global_rect().has_point(mouse)
	held_icon.position = mouse - held_icon.size / 2


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_inventory"):
		_toggle_page(Page.ITEMS)
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("toggle_quests"):
		_toggle_page(Page.QUESTS)
		get_viewport().set_input_as_handled()
		return
	if Inventory.is_open and event.is_action_pressed("ui_cancel"):
		set_open(false)
		get_viewport().set_input_as_handled()
		return

	# Number keys 1-9 pick a hotbar slot
	if event is InputEventKey and event.pressed and !event.echo:
		if event.keycode >= KEY_1 and event.keycode <= KEY_9:
			Inventory.select_slot(event.keycode - KEY_1)

	# Mouse wheel cycles through the hotbar
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			Inventory.select_slot(Inventory.selected_index + 1)
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			Inventory.select_slot(Inventory.selected_index - 1)


## Opens the window on this page, or closes it if this page is already showing.
func _toggle_page(which: Page) -> void:
	set_open(!(Inventory.is_open and page == which), which)


func set_open(open: bool, which := Page.ITEMS) -> void:
	Inventory.is_open = open
	page = which
	window.visible = open and page == Page.ITEMS
	quest_page.visible = open and page == Page.QUESTS
	tabs.visible = open
	items_tab.set_pressed_no_signal(page == Page.ITEMS)
	quests_tab.set_pressed_no_signal(page == Page.QUESTS)
	held_index = -1
	hovered_index = -1
	_show_character()
	_show_stats()
	refresh()


func _on_slot_clicked(index: int) -> void:
	if !window.visible:
		# Bag not showing: clicking the hotbar just selects
		if index < Inventory.HOTBAR_SIZE:
			Inventory.select_slot(index)
		return

	if held_index == -1:
		if Inventory.slots[index] != null:
			held_index = index
	else:
		if !Inventory.move_slot(held_index, index):
			item_info_label.text = "That doesn't go there."
			return # keep holding it
		held_index = -1
	refresh()


func _on_slot_hovered(index: int) -> void:
	hovered_index = index
	_show_item_info()


func _on_item_added(item: ItemData, amount: int) -> void:
	pickup_label.text = "+%d %s" % [amount, item.display_name]
	pickup_label.modulate.a = 1.0
	if pickup_tween:
		pickup_tween.kill()
	pickup_tween = create_tween()
	pickup_tween.tween_interval(1.0)
	pickup_tween.tween_property(pickup_label, "modulate:a", 0.0, 0.5)


func _on_item_equipped(_item: ItemData) -> void:
	for extension in [".ogg", ".wav", ".mp3"]:
		if ResourceLoader.exists(EQUIP_SOUND_PATH + extension):
			SoundEffect.play_everywhere(load(EQUIP_SOUND_PATH + extension))
			return


func refresh() -> void:
	for slot_ui in slot_uis:
		var i := slot_ui.index
		slot_ui.show_slot(Inventory.slots[i], i == Inventory.selected_index, i == held_index)

	var item := Inventory.get_selected_item()
	selected_name_label.text = item.display_name if item != null and !Inventory.is_open else ""
	if selected_name_label.text != "" and item.tool == DataTypes.Tools.Bow:
		selected_name_label.text += " (arrows: %d)" % Inventory.get_count(Inventory.ARROW)

	var held = Inventory.slots[held_index] if held_index != -1 else null
	held_icon.texture = held.item.icon if held != null else null
	_show_item_info()


## The name and look picked on the Create World screen. Plain Rhen without one.
func _show_character() -> void:
	player_name_label.text = SavedWorlds.current.get("character_name", "Rhen")
	player_class_label.text = PlayerClass.get_title()
	portrait.material = CharacterLook.make_material(SavedWorlds.current)


func _show_stats() -> void:
	health_label.text = "%d/%d" % [PlayerHealth.health, PlayerHealth.MAX_HEALTH]
	armor_label.text = "%d/%d" % [PlayerHealth.armor, PlayerHealth.max_armor]


## Fills the strip below the bag with whatever the mouse is over.
func _show_item_info() -> void:
	var slot = Inventory.slots[hovered_index] if hovered_index != -1 else null
	if slot == null:
		item_name_label.text = ""
		item_info_label.text = "Click an item to pick it up, then click a slot to place it."
		return
	item_name_label.text = slot.item.display_name
	if slot.count > 1:
		item_name_label.text += "  x%d" % slot.count
	item_info_label.text = slot.item.description
	if slot.item.armor > 0:
		item_info_label.text += "  +%d armor" % slot.item.armor
