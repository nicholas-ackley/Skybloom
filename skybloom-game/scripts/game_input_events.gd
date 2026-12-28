class_name GameInputEvents

static var direction: Vector2


static func movement_input() -> Vector2:
	# Use is_action_pressed so the character keeps moving while held
	if Input.is_action_pressed("walk_left"):
		direction = Vector2.LEFT
	elif Input.is_action_pressed("walk_right"):
		direction = Vector2.RIGHT
	elif Input.is_action_pressed("walk_up"):
		direction = Vector2.UP
	elif Input.is_action_pressed("walk_down"):
		direction = Vector2.DOWN
	else:
		direction = Vector2.ZERO
	return direction

static func is_movement_input() -> bool:
	if direction == Vector2.ZERO:
		return false
	else:
		return true

## Holding Shift
static func dash_input() -> bool:
	return Input.is_action_pressed("dash")


## Holding the right mouse button
static func block_input() -> bool:
	return !Inventory.mouse_over_ui and Input.is_action_pressed("block")


static func use_tool() -> bool:
	# Clicking on the hotbar or the open inventory shouldn't swing the tool
	if Inventory.mouse_over_ui:
		return false
	var use_tool_value: bool = Input.is_action_just_pressed("hit")
	return use_tool_value


## Still holding the button that use_tool() reacts to
static func hold_tool() -> bool:
	return Input.is_action_pressed("hit")
