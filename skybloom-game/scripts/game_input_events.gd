class_name GameInputEvents

static var direction: Vector2


## The direction the held movement keys point in, with a length of 0 or 1.
## Two keys together (like up and right) go diagonally, at the same speed as
## going straight. Opposite keys cancel out.
static func movement_input() -> Vector2:
	direction = Vector2(
		Input.get_axis("walk_left", "walk_right"),
		Input.get_axis("walk_up", "walk_down")
	).normalized()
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
