class_name Gust
extends HitComponent

## The wind that flies off a sword swing. It does no damage (hit_damage is 0)
## but blows enemies back. Set direction before adding it to the level.

@export var speed: float = 190.0
@export var life_time: float = 0.42

var direction := Vector2.RIGHT
var age: float = 0.0

@onready var sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	rotation = direction.angle()


func _physics_process(delta: float) -> void:
	age += delta
	if age >= life_time:
		queue_free()
		return
	var progress := age / life_time
	# Bursts out fast, then runs out of breath
	position += direction * speed * (1.0 - progress) * delta
	sprite.frame = int(progress * sprite.hframes)
	# Too weak to push anything once it has mostly faded
	if progress > 0.6:
		monitorable = false


func get_push(_target: Node2D) -> Vector2:
	return direction * knockback
