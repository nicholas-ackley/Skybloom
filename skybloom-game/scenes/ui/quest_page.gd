class_name QuestPage
extends TextureRect

## The Quests tab of the inventory window. The list is on the left, and the
## quest you click shows on the right. It only draws; the quests live in QuestLog.

const TEXT_COLOR := Color(0.36, 0.2, 0.12)
const PICKED_COLOR := Color(0.72, 0.3, 0.1)
const DONE_COLOR := Color(0.36, 0.2, 0.12, 0.55)

var picked_id := ""

@onready var list: VBoxContainer = $Scroll/List
@onready var empty_label: Label = $EmptyLabel
@onready var title_label: Label = $Title
@onready var description_label: Label = $Description
@onready var goal_label: Label = $Goal


func _ready() -> void:
	QuestLog.quests_changed.connect(refresh)
	refresh()


func refresh() -> void:
	if picked_id == "" and !QuestLog.entries.is_empty():
		picked_id = QuestLog.entries[0].quest.id

	for row in list.get_children():
		list.remove_child(row)
		row.queue_free()
	# Quests still to do come first, finished ones go to the bottom
	for show_done in [false, true]:
		for entry in QuestLog.entries:
			if QuestLog.is_done(entry.quest.id) == show_done:
				_add_row(entry.quest, show_done)

	empty_label.visible = QuestLog.entries.is_empty()
	_show_picked()


func _add_row(quest: QuestData, is_done: bool) -> void:
	var color := DONE_COLOR if is_done else TEXT_COLOR
	if quest.id == picked_id:
		color = PICKED_COLOR

	var row := Button.new()
	row.text = quest.title + (" (done)" if is_done else "")
	row.flat = true
	row.focus_mode = Control.FOCUS_NONE
	row.alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_theme_font_size_override("font_size", 8)
	row.add_theme_color_override("font_color", color)
	row.add_theme_color_override("font_hover_color", PICKED_COLOR)
	row.add_theme_color_override("font_pressed_color", PICKED_COLOR)
	row.pressed.connect(_pick.bind(quest.id))
	list.add_child(row)


func _pick(quest_id: String) -> void:
	picked_id = quest_id
	refresh()


func _show_picked() -> void:
	var entry := QuestLog.get_entry(picked_id)
	if entry.is_empty():
		title_label.text = ""
		description_label.text = ""
		goal_label.text = ""
		return
	var quest: QuestData = entry.quest
	title_label.text = quest.title
	description_label.text = quest.description
	for step in quest.steps:
		var mark := "x" if step in entry.steps_done else "  "
		description_label.text += "\n[%s] %s" % [mark, step]
	goal_label.text = "%s  %d/%d" % [quest.goal, entry.progress, quest.goal_amount]
	if QuestLog.is_done(quest.id):
		goal_label.text += "  Done!"
