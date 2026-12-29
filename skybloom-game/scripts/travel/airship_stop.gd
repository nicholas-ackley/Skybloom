class_name AirshipStop
extends Resource

## One place the airship can fly to. To add a place:
## 1. Make its level, with airship.tscn under "Objects" and a Marker2D named
##    "FromAirship" under "SpawnPoints", at the foot of the ship's bridge.
## 2. In the FileSystem dock: right-click > New > Resource > AirshipStop, fill in
##    the fields and save it in resources/airship_stops/.
## The captain then offers it by itself, in file name order.

## What the captain calls it. Keep it short, it goes on a button.
@export var title: String
## The level to load
@export_file("*.tscn") var scene: String
