extends CanvasLayer

## Autoload named "PlayerHealth" (Project > Project Settings > Globals).
## Remembers the player's hearts between levels and draws them in the top left.
## When they run out you wake up at home with full health. You keep your items.

signal health_changed(health: int)

const MAX_HEALTH := 5
const HOME_SCENE := "res://scenes/levels/spawn_house_interior.tscn"
const HEARTS_TEXTURE := preload("res://assets/Combat/hearts.png")
const HEART_SIZE := Vector2(9, 8)

var health := MAX_HEALTH
var hearts: Array[TextureRect] = []


func _ready() -> void:
	for i in MAX_HEALTH:
		var heart := TextureRect.new()
		heart.texture = AtlasTexture.new()
		heart.texture.atlas = HEARTS_TEXTURE
		heart.position = Vector2(8 + i * 22, 8)
		heart.scale = Vector2(2, 2)
		heart.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(heart)
		hearts.append(heart)
	_set_health(MAX_HEALTH)


func take_damage(amount: int) -> void:
	if health <= 0:
		return # already on the way home
	_set_health(health - amount)
	if health == 0:
		_wake_up_at_home()


func heal(amount: int) -> void:
	_set_health(health + amount)


func _wake_up_at_home() -> void:
	SceneManager.change_scene(HOME_SCENE, "Start")
	# Refill while the screen is black
	await get_tree().create_timer(SceneManager.FADE_TIME).timeout
	_set_health(MAX_HEALTH)


func _set_health(value: int) -> void:
	health = clampi(value, 0, MAX_HEALTH)
	for i in MAX_HEALTH:
		# The picture holds a full heart, then an empty one
		var column := 0 if i < health else 1
		hearts[i].texture.region = Rect2(Vector2(column * HEART_SIZE.x, 0), HEART_SIZE)
	health_changed.emit(health)
