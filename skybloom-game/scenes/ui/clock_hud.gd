extends PanelContainer

## The small clock in the top right corner. The time itself is in GameClock.

const HAND_COLOR := Color(0.17, 0.09, 0.06)

@onready var face: TextureRect = $Row/Face
@onready var day_label: Label = $Row/Text/Day
@onready var time_label: Label = $Row/Text/Time


func _ready() -> void:
	face.draw.connect(_draw_hands)


func _process(_delta: float) -> void:
	day_label.text = "Day %d" % GameClock.day
	time_label.text = GameClock.get_time_text()
	face.queue_redraw()


func _draw_hands() -> void:
	var middle := face.size / 2.0
	var hours := GameClock.minute / 60.0
	var hour_hand := Vector2.UP.rotated(hours / 12.0 * TAU) * 4.5
	var minute_hand := Vector2.UP.rotated(fmod(hours, 1.0) * TAU) * 7.0
	face.draw_line(middle, middle + minute_hand, HAND_COLOR, 1.0)
	face.draw_line(middle, middle + hour_hand, HAND_COLOR, 2.0)
