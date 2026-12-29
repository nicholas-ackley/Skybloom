class_name NoteData
extends Resource

## One note in the notes book. Make a new one in the FileSystem dock:
## right-click > New > Resource > NoteData, fill in the fields and save it in
## resources/notes/. It shows up in the book by itself, in file name order.
##
## How the player finds it:
## - Places: put a MapMarker (scenes/map/map_marker.gd) in the level.
## - Villagers: set Note on the NPC. Talking to them finds it.
## - Things you carry: set Item below. Having the item finds it.
## - Anything else: call Notebook.discover(note) from your code.

## The buttons in the book, top to bottom. Add new ones at the end, the notes
## remember their section by its number. notes_book.gd has the names and icons.
enum Section { ENEMIES, MASTERY, WEAPONS, NPCS, MAP, GAME }

## Must be unique. The notebook remembers found notes by this id.
@export var id: String
@export var section: Section = Section.GAME
@export var title: String
@export_multiline var text: String
## 16x16. Also the icon on the map, for places.
@export var icon: Texture2D
## Shown instead of the text until the player finds this note
@export_multiline var hint: String
## Finds the note as soon as the player has this item
@export var item: ItemData
## In the book from the beginning
@export var known_from_start: bool = false
