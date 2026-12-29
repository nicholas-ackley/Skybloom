extends Node

## Autoload named "PlayerHealth" (Project > Project Settings > Globals).
## Remembers the player's hearts and armor points between levels.
## player_hud.gd draws them.
##
## Armor points come from what you wear (Inventory). They soak up damage before
## your hearts do, and slowly come back when you haven't been hit for a while.
## When the hearts run out you wake up at home with full health. You keep your items.

signal health_changed(health: int)
signal armor_changed(armor: int, max_armor: int)

const MAX_HEALTH := 5
const HOME_SCENE := "res://scenes/levels/spawn_house_interior.tscn"
## Seconds without being hit before armor starts coming back
const ARMOR_WAIT := 6.0
## Seconds per armor point after that
const ARMOR_STEP := 2.0

var health := MAX_HEALTH
var armor := 0
var max_armor := 0
var armor_timer := ARMOR_STEP
## The debug console's "god" command turns this on
var is_invincible := false


func _ready() -> void:
	max_armor = Inventory.get_total_armor()
	armor = max_armor
	Inventory.inventory_changed.connect(_on_inventory_changed)


func _process(delta: float) -> void:
	if armor >= max_armor:
		return
	armor_timer -= delta
	if armor_timer <= 0.0:
		armor_timer = ARMOR_STEP
		_set_armor(armor + 1)


func take_damage(amount: int) -> void:
	if health <= 0 or is_invincible:
		return # already on the way home, or cheating
	armor_timer = ARMOR_WAIT
	var soaked := mini(armor, amount)
	if soaked > 0:
		_set_armor(armor - soaked)
	if amount > soaked:
		_set_health(health - (amount - soaked))
	if health == 0:
		_wake_up_at_home()


func heal(amount: int) -> void:
	_set_health(health + amount)


## Full hearts and armor.
func refill() -> void:
	_set_health(MAX_HEALTH)
	_set_armor(max_armor)


func _wake_up_at_home() -> void:
	SceneManager.change_scene(HOME_SCENE, "Start")
	# Refill while the screen is black
	await get_tree().create_timer(SceneManager.FADE_TIME).timeout
	refill()


func _on_inventory_changed() -> void:
	# New armor starts empty and fills up, so taking it off and on again is no free refill
	max_armor = Inventory.get_total_armor()
	_set_armor(armor)


func _set_health(value: int) -> void:
	health = clampi(value, 0, MAX_HEALTH)
	health_changed.emit(health)


func _set_armor(value: int) -> void:
	armor = clampi(value, 0, max_armor)
	armor_changed.emit(armor, max_armor)
