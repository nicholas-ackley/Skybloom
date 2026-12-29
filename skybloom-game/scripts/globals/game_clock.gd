extends Node

## Autoload named "GameClock" (Project > Project Settings > Globals).
## Counts the days and the time of day. clock_hud.gd shows it.
## It only runs while you're in a level, and stops while the game is paused.
## The time isn't saved yet: every start of the game is day 1, 8:00 AM.

signal new_day(day: int)

const MINUTES_PER_DAY := 24 * 60
## Game minutes that pass per real second. At 1.5 a whole day takes 16 minutes.
const MINUTES_PER_SECOND := 1.5
const START_MINUTE := 8 * 60.0

var day := 1
## Minutes since midnight
var minute := START_MINUTE


func _process(delta: float) -> void:
	if get_tree().get_first_node_in_group("player") == null:
		return # on the title screen or in a menu
	minute += delta * MINUTES_PER_SECOND
	if minute >= MINUTES_PER_DAY:
		minute -= MINUTES_PER_DAY
		day += 1
		new_day.emit(day)


## "8:30 AM". Moves in steps of ten minutes, so it's calm to look at.
func get_time_text() -> String:
	var shown := int(minute / 10.0) * 10
	@warning_ignore("integer_division")
	var hour := shown / 60
	var hour_12 := 12 if hour % 12 == 0 else hour % 12
	return "%d:%02d %s" % [hour_12, shown % 60, "AM" if hour < 12 else "PM"]
