extends CanvasLayer

## Hearts, armor points, the stamina bar and coins in the top left corner. The clock in
## the top right has its own script, clock_hud.gd.
## Loaded as an autoload named "PlayerHUD". It only draws; the numbers live in
## PlayerHealth, PlayerStamina and Wallet.
##
## It also shows short messages at the top of the screen, like quest progress.
## From anywhere: PlayerHUD.show_message("Your bag is full.")

const HEARTS_TEXTURE := preload("res://assets/Combat/hearts.png")
const ARMOR_TEXTURE := preload("res://assets/UI/hud/armor_points.png")
const ICON_SIZE := Vector2(9, 8)
## Always show at least this many armor points, as empty outlines if nothing is worn
const MIN_ARMOR_ICONS := 5

# Columns in hearts.png
const HEART_FULL := 0
const HEART_EMPTY := 1
# Columns in armor_points.png
const ARMOR_FULL := 0
const ARMOR_USED := 1
const ARMOR_NOT_WORN := 2

const STAMINA_FULL := Color(0.36, 0.78, 0.3)
const STAMINA_HALF := Color(0.94, 0.76, 0.24)
const STAMINA_LOW := Color(0.86, 0.2, 0.2)

@onready var hearts: HBoxContainer = $Panel/Rows/Hearts
@onready var armor_points: HBoxContainer = $Panel/Rows/ArmorPoints
@onready var stamina_back: ColorRect = $Panel/Rows/StaminaBar/Back
@onready var stamina_fill: ColorRect = $Panel/Rows/StaminaBar/Back/Fill
@onready var coin_label: Label = $Panel/Rows/Coins/Amount
@onready var message_label: Label = $Message

var message_tween: Tween


func _ready() -> void:
	PlayerHealth.health_changed.connect(_show_hearts)
	PlayerHealth.armor_changed.connect(_show_armor)
	_show_hearts(PlayerHealth.health)
	_show_armor(PlayerHealth.armor, PlayerHealth.max_armor)
	Wallet.coins_changed.connect(_show_coins)
	_show_coins(Wallet.coins)
	QuestLog.quest_progressed.connect(_on_quest_progressed)
	message_label.hide()


func _process(_delta: float) -> void:
	var left := PlayerStamina.stamina / PlayerStamina.MAX_STAMINA
	stamina_fill.size.x = roundf(stamina_back.size.x * left)

	# Green, through yellow at half, to red when nearly empty
	if left > 0.5:
		stamina_fill.color = STAMINA_HALF.lerp(STAMINA_FULL, (left - 0.5) * 2.0)
	else:
		stamina_fill.color = STAMINA_LOW.lerp(STAMINA_HALF, left * 2.0)

	# Blink while exhausted, to show that dashing has to wait
	var blink := PlayerStamina.is_exhausted and Time.get_ticks_msec() % 400 < 200
	stamina_fill.modulate.a = 0.4 if blink else 1.0


## Shows a line at the top of the screen for a few seconds.
func show_message(text: String) -> void:
	message_label.text = text
	message_label.modulate.a = 1.0
	message_label.show()
	if message_tween:
		message_tween.kill()
	message_tween = create_tween()
	message_tween.tween_interval(3.0)
	message_tween.tween_property(message_label, "modulate:a", 0.0, 0.5)
	message_tween.tween_callback(message_label.hide)


func _on_quest_progressed(quest: QuestData) -> void:
	if QuestLog.is_done(quest.id):
		show_message("Quest done: " + quest.title)
	else:
		var progress: int = QuestLog.get_entry(quest.id).progress
		show_message("%s  %d/%d" % [quest.title, progress, quest.goal_amount])


func _show_coins(coins: int) -> void:
	coin_label.text = str(coins)


func _show_hearts(health: int) -> void:
	_set_icon_count(hearts, PlayerHealth.MAX_HEALTH, HEARTS_TEXTURE)
	for i in hearts.get_child_count():
		_set_column(hearts.get_child(i), HEART_FULL if i < health else HEART_EMPTY)


func _show_armor(armor: int, max_armor: int) -> void:
	_set_icon_count(armor_points, maxi(max_armor, MIN_ARMOR_ICONS), ARMOR_TEXTURE)
	for i in armor_points.get_child_count():
		var column := ARMOR_NOT_WORN
		if i < armor:
			column = ARMOR_FULL
		elif i < max_armor:
			column = ARMOR_USED
		_set_column(armor_points.get_child(i), column)


func _set_icon_count(row: HBoxContainer, count: int, picture: Texture2D) -> void:
	while row.get_child_count() > count:
		var extra := row.get_child(-1)
		row.remove_child(extra)
		extra.queue_free()
	while row.get_child_count() < count:
		var icon := TextureRect.new()
		icon.texture = AtlasTexture.new()
		icon.texture.atlas = picture
		icon.custom_minimum_size = ICON_SIZE * 2 # drawn at double size
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(icon)


func _set_column(icon: TextureRect, column: int) -> void:
	icon.texture.region = Rect2(Vector2(column * ICON_SIZE.x, 0), ICON_SIZE)
