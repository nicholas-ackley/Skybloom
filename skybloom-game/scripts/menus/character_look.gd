class_name CharacterLook

## The skin, hair and outfit colors you can pick on the Create World screen.
## character_colors.gdshader swaps the colors in Rhen's art for the picked ones.
## The first choice in each list is Rhen's own color. Add a line to add a choice.

const SHADER := preload("res://scripts/menus/character_colors.gdshader")

## Each choice: name, then the colors in the same order as in the art
const SKINS := [
	["Fair", Color8(246, 204, 160), Color8(208, 150, 116)],
	["Tan", Color8(222, 168, 118), Color8(180, 122, 82)],
	["Brown", Color8(168, 112, 74), Color8(128, 80, 54)],
	["Deep", Color8(116, 74, 52), Color8(86, 52, 40)],
]
const HAIRS := [
	["Ginger", Color8(214, 112, 52), Color8(164, 72, 38), Color8(246, 164, 88)],
	["Blond", Color8(228, 186, 92), Color8(178, 130, 58), Color8(250, 224, 146)],
	["Brown", Color8(122, 78, 50), Color8(86, 52, 36), Color8(160, 110, 72)],
	["Black", Color8(62, 56, 72), Color8(44, 38, 50), Color8(98, 92, 116)],
	["Silver", Color8(188, 196, 210), Color8(134, 142, 164), Color8(232, 238, 246)],
]
const OUTFITS := [
	["Forest", Color8(76, 138, 70), Color8(48, 96, 54), Color8(116, 176, 88)],
	["Sky", Color8(66, 126, 186), Color8(42, 84, 136), Color8(116, 176, 222)],
	["Rose", Color8(186, 74, 88), Color8(132, 46, 64), Color8(226, 122, 126)],
	["Dusk", Color8(116, 82, 160), Color8(78, 54, 116), Color8(158, 124, 202)],
	["Sun", Color8(212, 158, 58), Color8(160, 108, 38), Color8(242, 200, 104)],
]


## A material for the player's sprite, showing the look saved in a world.
static func make_material(world: Dictionary) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	var from: Array[Color] = []
	var to: Array[Color] = []
	for part in [[SKINS, "skin"], [HAIRS, "hair"], [OUTFITS, "outfit"]]:
		var choices: Array = part[0]
		var picked := clampi(int(world.get(part[1], 0)), 0, choices.size() - 1)
		from.append_array(choices[0].slice(1))
		to.append_array(choices[picked].slice(1))
	material.set_shader_parameter("from_colors", PackedColorArray(from))
	material.set_shader_parameter("to_colors", PackedColorArray(to))
	return material
