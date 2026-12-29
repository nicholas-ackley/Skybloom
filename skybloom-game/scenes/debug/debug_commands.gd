class_name DebugCommands
extends Node

## Every command the debug console knows (see debug_console.gd).
##
## To add your own:
## 1. Write a function at the bottom that takes the typed words and returns the
##    text to show:
##        func _hello(words: PackedStringArray) -> String:
##            return "Hello!"
## 2. Add a line for it in _ready():
##        _add("Other", "hello", "", "Says hello.", _hello)
## It then shows up in "help" and Tab completes it by itself.

const ITEM_FOLDER := "res://resources/items"
const QUEST_FOLDER := "res://resources/quests"
const LEVEL_FOLDER := "res://scenes/levels"
const SLIME_SCENE := preload("res://scenes/characters/slime/slime.tscn")
const MAX_AMOUNT := 9999
const NEED_PLAYER := "You have to be in the game for that. Start a world, or type: go village"

# Each command is {"group", "usage", "about", "run", "options"}, found by its name
var commands: Dictionary[String, Dictionary] = {}
# Found by id, like "green_apple"
var items: Dictionary[String, ItemData] = {}
var quests: Dictionary[String, QuestData] = {}
# Short name, like "village", to the scene's path
var levels: Dictionary[String, String] = {}


func _ready() -> void:
	_find_items(ITEM_FOLDER)
	_find_quests()
	_find_levels()

	# Group, name, what comes after it, what it does, function, words Tab can fill in.
	# <this> has to be typed, [this] can be left out.
	_add("Items", "give", "<item> [amount]", "Puts an item in your bag.", _give, _names_in.bind(items))
	_add("Items", "take", "<item> [amount]", "Removes an item from your bag. All of it without an amount.", _take, _names_in.bind(items))
	_add("Items", "items", "[part of a name]", "Lists the items you can give.", _items)
	_add("Items", "coins", "[amount]", "Sets how many coins you have.", _coins)

	_add("Player", "heal", "", "Refills hearts, armor and stamina.", _heal)
	_add("Player", "hurt", "[amount]", "Hurts you, armor first. At 0 hearts you wake up at home.", _hurt)
	_add("Player", "god", "", "Nothing can hurt you. Type it again to turn it off.", _god)
	_add("Player", "stamina", "", "Stamina never runs down. Type it again to turn it off.", _stamina)
	_add("Player", "speed", "<number>", "Walking speed. 1 is normal, 3 is three times as fast.", _speed)
	_add("Player", "noclip", "", "Walk through walls until you leave the level. Type it again to turn it off.", _noclip)
	_add("Player", "class", "[name]", "Changes your class. \"class reset\" is like never having picked one.", _class, _class_names)

	_add("World", "go", "<place> [spot]", "Takes you to a level.", _go, _names_in.bind(levels))
	_add("World", "tp", "<x> <y>", "Moves you inside this level. \"info\" shows where you are.", _tp)
	_add("World", "reload", "", "Starts this level over.", _reload)
	_add("World", "time", "[hour:minute]", "Sets the clock, like 18:30.", _time)
	_add("World", "day", "[number]", "Sets which day it is.", _day)
	_add("World", "wind", "", "Blows a gust of wind now.", _wind)

	_add("Testing", "slime", "[amount]", "Puts slimes around you.", _slime)
	_add("Testing", "killall", "", "Kills every enemy in the level.", _killall)
	_add("Testing", "bite", "", "Makes a fish bite as soon as you close the console. Cast your line first.", _bite)
	_add("Testing", "quests", "", "Lists the quests and how far along you are.", _quests)
	_add("Testing", "quest", "<finish or reset> <quest or all>", "Finishes a quest or starts it over.", _quest, _quest_options)
	_add("Testing", "notes", "[all or reset]", "Fills the notes book or starts it over.", _notes,
		func() -> Array: return ["all", "reset"])

	_add("Console", "help", "[command]", "Shows the commands, or how to use one.", _help, _names_in.bind(commands))
	_add("Console", "info", "", "Shows where you are, the frame rate and which cheats are on.", _info)
	_add("Console", "hitboxes", "", "Shows collision shapes. Type it again to hide them.", _hitboxes)
	_add("Console", "gamespeed", "<number>", "Slow motion or fast forward for the whole game. 1 is normal.", _gamespeed)


## Runs what was typed and returns the text to show.
func run(line: String) -> String:
	var words := line.to_lower().split(" ", false)
	if words.is_empty():
		return ""
	var command_name := words[0].trim_prefix("/")
	if command_name not in commands:
		return "There is no command \"%s\". Type help to see them all." % command_name
	return commands[command_name].run.call(words.slice(1))


## Everything the last word of this line could become.
func get_completions(line: String) -> Array[String]:
	var words := line.to_lower().split(" ")
	var options: Array = commands.keys()
	if words.size() > 1:
		if words[0] not in commands or !commands[words[0]].options.is_valid():
			return []
		options = commands[words[0]].options.call()
	var found: Array[String] = []
	for option: String in options:
		if option.begins_with(words[-1]):
			found.append(option)
	found.sort()
	return found


func _add(group: String, command_name: String, usage: String, about: String,
		function: Callable, options := Callable()) -> void:
	commands[command_name] = {
		"group": group, "usage": usage, "about": about, "run": function, "options": options,
	}


func _names_in(dictionary: Dictionary) -> Array:
	return dictionary.keys()


#region Finding things

func _find_items(folder: String) -> void:
	for file in ResourceLoader.list_directory(folder):
		if file.ends_with("/"):
			_find_items(folder.path_join(file.trim_suffix("/")))
			continue
		var item := load(folder.path_join(file)) as ItemData
		if item != null:
			items[item.id] = item


func _find_quests() -> void:
	for file in ResourceLoader.list_directory(QUEST_FOLDER):
		var quest := load(QUEST_FOLDER.path_join(file)) as QuestData
		if quest != null:
			quests[quest.id] = quest


## "spawn_village.tscn" becomes "village", "inn_interior.tscn" becomes "inn".
func _find_levels() -> void:
	for file in ResourceLoader.list_directory(LEVEL_FOLDER):
		if file.ends_with(".tscn"):
			var short := file.get_basename().trim_prefix("spawn_") \
				.trim_suffix("_interior").trim_suffix("_placeholder")
			levels[short] = LEVEL_FOLDER.path_join(file)


## The names of the markers under "SpawnPoints" in a level.
func _get_spots(level_path: String) -> Array[String]:
	var spots: Array[String] = []
	var state := (load(level_path) as PackedScene).get_state()
	for i in state.get_node_count():
		if str(state.get_node_path(i, true)).ends_with("SpawnPoints"):
			spots.append(str(state.get_node_name(i)))
	return spots


func _get_player() -> Player:
	return get_tree().get_first_node_in_group("player") as Player


func _is_number(words: PackedStringArray, index: int) -> bool:
	return index < words.size() and words[index].is_valid_float()


func _how_to_use(command_name: String) -> String:
	var command := commands[command_name]
	return "%s %s\n%s" % [command_name, command.usage, command.about]


## Splits ["green", "apple", "3"] into the item's id and the amount.
## The amount is -1 if there is none.
func _read_item(words: PackedStringArray) -> Dictionary:
	var amount := -1
	if words.size() > 1 and words[-1].is_valid_int():
		amount = clampi(words[-1].to_int(), 1, MAX_AMOUNT)
		words = words.slice(0, -1)
	return {"id": "_".join(words), "amount": amount}


func _unknown_item(id: String) -> String:
	var similar := items.keys().filter(func(other: String) -> bool: return id in other)
	if similar.is_empty():
		return "There is no item \"%s\". Type items to see them all." % id
	return "There is no item \"%s\". Did you mean: %s?" % [id, ", ".join(similar)]

#endregion
#region Items

func _give(words: PackedStringArray) -> String:
	if words.is_empty():
		return _how_to_use("give")
	var wanted := _read_item(words)
	if wanted.id not in items:
		return _unknown_item(wanted.id)
	var item := items[wanted.id]
	var amount: int = maxi(wanted.amount, 1)
	var left_over := Inventory.add_item(item, amount)
	if left_over == amount:
		return "Your bag is full."
	var text := "Got %d %s." % [amount - left_over, item.display_name]
	if left_over > 0:
		text += " Your bag is full, %d didn't fit." % left_over
	return text


func _take(words: PackedStringArray) -> String:
	if words.is_empty():
		return _how_to_use("take")
	var wanted := _read_item(words)
	if wanted.id not in items:
		return _unknown_item(wanted.id)
	var item := items[wanted.id]
	var amount := Inventory.get_count(item)
	if amount == 0:
		return "You have no %s in your bag." % item.display_name
	if wanted.amount != -1:
		amount = mini(wanted.amount, amount)
	Inventory.remove_item(item, amount)
	return "Removed %d %s." % [amount, item.display_name]


func _items(words: PackedStringArray) -> String:
	var search := "_".join(words)
	var found := items.keys().filter(func(id: String) -> bool: return search in id)
	found.sort()
	return "No item has that in its name." if found.is_empty() else ", ".join(found)


func _coins(words: PackedStringArray) -> String:
	if !words.is_empty():
		if !words[0].is_valid_int() or words[0].to_int() < 0:
			return _how_to_use("coins")
		Wallet.earn(words[0].to_int() - Wallet.coins)
	return "You have %d coins." % Wallet.coins

#endregion
#region Player

func _heal(_words: PackedStringArray) -> String:
	PlayerHealth.refill()
	PlayerStamina.refill()
	return "Hearts, armor and stamina are full."


func _hurt(words: PackedStringArray) -> String:
	if _get_player() == null:
		return NEED_PLAYER
	if PlayerHealth.is_invincible:
		return "God mode is on. Type god to turn it off first."
	var amount := 1
	if !words.is_empty():
		if !words[0].is_valid_int() or words[0].to_int() < 1:
			return _how_to_use("hurt")
		amount = words[0].to_int()
	PlayerHealth.take_damage(amount)
	return "%d hearts and %d armor left." % [PlayerHealth.health, PlayerHealth.armor]


func _god(_words: PackedStringArray) -> String:
	PlayerHealth.is_invincible = !PlayerHealth.is_invincible
	return "God mode is %s." % _on_off(PlayerHealth.is_invincible)


func _stamina(_words: PackedStringArray) -> String:
	PlayerStamina.is_endless = !PlayerStamina.is_endless
	PlayerStamina.refill()
	return "Endless stamina is %s." % _on_off(PlayerStamina.is_endless)


func _speed(words: PackedStringArray) -> String:
	if !_is_number(words, 0):
		return _how_to_use("speed")
	Player.speed_multiplier = clampf(words[0].to_float(), 0.1, 10.0)
	return "Walking speed is now %s times normal." % Player.speed_multiplier


func _noclip(_words: PackedStringArray) -> String:
	var player := _get_player()
	if player == null:
		return NEED_PLAYER
	# Turning off what it bumps into, not the shape, so doors still work
	if player.has_meta("old_mask"):
		player.collision_mask = player.get_meta("old_mask")
		player.remove_meta("old_mask")
	else:
		player.set_meta("old_mask", player.collision_mask)
		player.collision_mask = 0
	return "Walking through walls is %s." % _on_off(player.has_meta("old_mask"))


func _class_names() -> Array:
	return PlayerClass.NAMES.values().map(
		func(title: String) -> String: return title.to_lower()) + ["reset"]


func _class(words: PackedStringArray) -> String:
	if words.is_empty():
		var title: String = PlayerClass.NAMES.get(PlayerClass.current, "not picked yet")
		return "Your class: %s. You can type: %s" % [title, ", ".join(_class_names())]
	if words[0] == "reset":
		PlayerClass.current = PlayerClass.Kind.UNDECIDED
		PlayerClass.class_changed.emit()
		_reset_quest("choose_class")
		return "You haven't picked a class any more, and the quest starts over."
	for kind: PlayerClass.Kind in PlayerClass.NAMES:
		if PlayerClass.NAMES[kind].to_lower() == words[0]:
			PlayerClass.choose(kind)
			return "Your class is now: %s." % PlayerClass.NAMES[kind]
	return "There is no class \"%s\". You can type: %s" % [words[0], ", ".join(_class_names())]

#endregion
#region World

func _go(words: PackedStringArray) -> String:
	if words.is_empty():
		return "%s\nPlaces: %s" % [_how_to_use("go"), ", ".join(levels.keys())]

	# The last word can be a spot: "go friends house" or "go village frominn"
	var place := "_".join(words)
	var wanted_spot := ""
	if place not in levels and words.size() > 1:
		place = "_".join(words.slice(0, -1))
		wanted_spot = words[-1]
	if place not in levels:
		return "There is no place \"%s\". Places: %s" % ["_".join(words), ", ".join(levels.keys())]

	var spots := _get_spots(levels[place])
	var spot := "Start"
	if wanted_spot != "":
		var matches := spots.filter(
			func(other: String) -> bool: return other.to_lower() == wanted_spot)
		if matches.is_empty():
			return "%s has no spot \"%s\". Spots: %s" % [place, wanted_spot, ", ".join(spots)]
		spot = matches[0]
	elif "Start" not in spots and !spots.is_empty():
		spot = spots[0]
	MenuMusic.fade_out() # in case you came straight from a menu
	SceneManager.change_scene(levels[place], spot)
	return "Going to %s." % place


func _tp(words: PackedStringArray) -> String:
	var player := _get_player()
	if player == null:
		return NEED_PLAYER
	if !_is_number(words, 0) or !_is_number(words, 1):
		return _how_to_use("tp")
	player.global_position = Vector2(words[0].to_float(), words[1].to_float())
	return "Moved to %d %d." % [player.global_position.x, player.global_position.y]


func _reload(_words: PackedStringArray) -> String:
	if _get_player() == null:
		return NEED_PLAYER
	SceneManager.change_scene(get_tree().current_scene.scene_file_path, SceneManager.next_spawn_name)
	return "Starting the level over."


func _time(words: PackedStringArray) -> String:
	if !words.is_empty():
		var parts := words[0].split(":")
		var hour := parts[0].to_int()
		var minute := parts[1].to_int() if parts.size() > 1 else 0
		for part in parts:
			if !part.is_valid_int():
				return _how_to_use("time")
		if parts.size() > 2 or hour < 0 or hour > 23 or minute < 0 or minute > 59:
			return "Hours go from 0 to 23 and minutes from 0 to 59, like 18:30."
		GameClock.minute = hour * 60.0 + minute
	return "It's day %d, %s." % [GameClock.day, GameClock.get_time_text()]


func _day(words: PackedStringArray) -> String:
	if !words.is_empty():
		if !words[0].is_valid_int() or words[0].to_int() < 1:
			return _how_to_use("day")
		GameClock.day = words[0].to_int()
		GameClock.new_day.emit(GameClock.day)
	return "It's day %d, %s." % [GameClock.day, GameClock.get_time_text()]


func _wind(_words: PackedStringArray) -> String:
	for node in get_tree().current_scene.find_children("*", "AudioStreamPlayer", true, false):
		if node is Wind:
			node.blow()
			return "Whoosh! Close the console to see and hear it."
	return "There is no wind in this level."

#endregion
#region Testing

func _slime(words: PackedStringArray) -> String:
	var player := _get_player()
	if player == null:
		return NEED_PLAYER
	var amount := 1
	if !words.is_empty():
		if !words[0].is_valid_int() or words[0].to_int() < 1:
			return _how_to_use("slime")
		amount = mini(words[0].to_int(), 50)

	var placed := 0
	for i in amount:
		var slime := SLIME_SCENE.instantiate() as Slime
		var spot := _find_free_spot(player, slime.collision_mask)
		if spot == Vector2.INF:
			slime.free()
			continue
		slime.position = player.get_parent().to_local(spot)
		player.get_parent().add_child(slime)
		placed += 1
	if placed == 0:
		return "There is no room for a slime here."
	return "Added %d slime%s." % [placed, "" if placed == 1 else "s"]


## A random place near the player with nothing solid in it, or Vector2.INF.
func _find_free_spot(player: Player, solid_layers: int) -> Vector2:
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = CircleShape2D.new()
	query.shape.radius = 7.0
	query.collision_mask = solid_layers
	for attempt in 40:
		var spot := player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(35.0, 80.0)
		query.transform = Transform2D(0.0, spot + Vector2(0, -4))
		if player.get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty():
			return spot
	return Vector2.INF


func _killall(_words: PackedStringArray) -> String:
	var count := 0
	for enemy in get_tree().get_nodes_in_group("enemies"):
		var damage := enemy.get_node_or_null("DamageComponent") as DamageComponent
		if damage != null and damage.current_damage < damage.max_damage:
			damage.apply_damage(damage.max_damage)
			count += 1
	return "Killed %d." % count


func _bite(_words: PackedStringArray) -> String:
	for bobber in get_tree().current_scene.find_children("*", "Node2D", true, false):
		if bobber is Bobber and bobber.is_floating():
			bobber.bite_left = 0.0
			bobber.wait_left = 0.0
			return "A fish bites as soon as you close the console. Click quickly!"
	return "Cast your fishing pole into the water first."


func _quests(_words: PackedStringArray) -> String:
	var lines: Array[String] = []
	for id in quests:
		var entry := QuestLog.get_entry(id)
		var progress := "not started"
		if QuestLog.is_done(id):
			progress = "done"
		elif !entry.is_empty():
			progress = "%d/%d" % [entry.progress, quests[id].goal_amount]
		lines.append("%s: %s" % [id, progress])
	return "\n".join(lines)


func _quest_options() -> Array:
	return ["finish", "reset", "all"] + quests.keys()


func _quest(words: PackedStringArray) -> String:
	if words.size() < 2 or words[0] not in ["finish", "reset"]:
		return _how_to_use("quest")
	var wanted := "_".join(words.slice(1))
	if wanted != "all" and wanted not in quests:
		return "There is no quest \"%s\". Quests: %s" % [wanted, ", ".join(quests.keys())]
	for id: String in quests.keys() if wanted == "all" else [wanted]:
		if words[0] == "finish":
			_finish_quest(id)
		else:
			_reset_quest(id)
	return _quests([])


func _finish_quest(id: String) -> void:
	QuestLog.start(quests[id])
	QuestLog.get_entry(id).steps_done = quests[id].steps.duplicate()
	QuestLog.add_progress(id, quests[id].goal_amount)


func _reset_quest(id: String) -> void:
	QuestLog.start(quests[id])
	var entry := QuestLog.get_entry(id)
	entry.progress = 0
	entry.steps_done = []
	QuestLog.quests_changed.emit()


func _notes(words: PackedStringArray) -> String:
	if !words.is_empty():
		if words[0] == "all":
			for note in Notebook.notes:
				Notebook.discover(note)
		elif words[0] == "reset":
			Notebook.start_over()
		else:
			return _how_to_use("notes")
	return "You found %d of %d notes." % [Notebook.found_ids.size(), Notebook.notes.size()]

#endregion
#region Console

func _help(words: PackedStringArray) -> String:
	if !words.is_empty():
		return _how_to_use(words[0]) if words[0] in commands else "There is no command \"%s\"." % words[0]
	var groups: Dictionary[String, Array] = {}
	for command_name in commands:
		groups.get_or_add(commands[command_name].group, []).append(command_name)
	var lines: Array[String] = []
	for group in groups:
		lines.append("%s: %s" % [group, ", ".join(groups[group])])
	lines.append("Type help and a command to see how to use it, like: help give")
	return "\n".join(lines)


func _info(_words: PackedStringArray) -> String:
	var lines: Array[String] = []
	var player := _get_player()
	if player != null:
		lines.append("Level: %s, at %d %d" % [
			get_tree().current_scene.scene_file_path.get_file(),
			player.global_position.x, player.global_position.y])
	lines.append("Day %d, %s. %d frames per second" % [
		GameClock.day, GameClock.get_time_text(), Engine.get_frames_per_second()])

	var cheats: Array[String] = []
	if PlayerHealth.is_invincible:
		cheats.append("god")
	if PlayerStamina.is_endless:
		cheats.append("stamina")
	if player != null and player.has_meta("old_mask"):
		cheats.append("noclip")
	if Player.speed_multiplier != 1.0:
		cheats.append("speed %s" % Player.speed_multiplier)
	if Engine.time_scale != 1.0:
		cheats.append("gamespeed %s" % Engine.time_scale)
	lines.append("Cheats on: %s" % (", ".join(cheats) if !cheats.is_empty() else "none"))
	return "\n".join(lines)


func _hitboxes(_words: PackedStringArray) -> String:
	var tree := get_tree()
	tree.debug_collisions_hint = !tree.debug_collisions_hint
	# What's already in the level has to be told to draw itself again
	for node in tree.root.find_children("*", "CollisionShape2D", true, false):
		node.queue_redraw()
	for node in tree.root.find_children("*", "CollisionPolygon2D", true, false):
		node.queue_redraw()
	for node in tree.root.find_children("*", "TileMapLayer", true, false):
		node.enabled = !node.enabled
		node.enabled = !node.enabled
	return "Collision shapes are %s." % ("showing" if tree.debug_collisions_hint else "hidden")


func _gamespeed(words: PackedStringArray) -> String:
	if !_is_number(words, 0):
		return _how_to_use("gamespeed")
	Engine.time_scale = clampf(words[0].to_float(), 0.1, 5.0)
	return "The game runs at %s times normal speed." % Engine.time_scale


func _on_off(is_on: bool) -> String:
	return "on" if is_on else "off"

#endregion
