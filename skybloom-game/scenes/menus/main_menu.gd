extends MenuScreen

const SINGLE_PLAYER := "res://scenes/menus/single_player.tscn"

@onready var single_player: Button = $Buttons/SinglePlayer
@onready var quit: Button = $Buttons/Quit


func _ready() -> void:
	super()
	single_player.pressed.connect(go_to.bind(SINGLE_PLAYER))
	quit.pressed.connect(get_tree().quit)
	single_player.grab_focus() # so the arrow keys and Enter work right away
