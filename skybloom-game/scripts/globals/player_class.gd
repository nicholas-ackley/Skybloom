extends Node

## Autoload named "PlayerClass" (Project > Project Settings > Globals).
## Remembers which class the player picked on the board at the blacksmith's.
##
## The classes don't do anything yet. To make one matter, check it from anywhere:
##     if PlayerClass.current == PlayerClass.Kind.ARCHER:
##         ...

signal class_changed

## UNDECIDED = hasn't used the board yet. NONE = picked "None" on it.
enum Kind { UNDECIDED, MAGE, KNIGHT, ARCHER, ASSASSIN, NONE }

const NAMES := {
	Kind.MAGE: "Mage",
	Kind.KNIGHT: "Knight",
	Kind.ARCHER: "Archer",
	Kind.ASSASSIN: "Assassin",
	Kind.NONE: "None",
}

var current := Kind.UNDECIDED


## Works at any time, also to change class later on.
func choose(kind: Kind) -> void:
	current = kind
	class_changed.emit()
	QuestLog.add_progress("choose_class")


## Whether the board lets you pick. Once you have a real class it's settled.
## When there is a way to master a class, let the player choose again here.
func can_choose() -> bool:
	return current == Kind.UNDECIDED or current == Kind.NONE


## The name to show for the player's class, or "" without one.
func get_title() -> String:
	return "" if can_choose() else NAMES[current]
