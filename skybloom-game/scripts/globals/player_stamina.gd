extends Node

## Autoload named "PlayerStamina" (Project > Project Settings > Globals).
## Stamina for dashing and blocking. It refills by itself after a short rest.
## Run it down to nothing and you're exhausted: nothing works until it has
## refilled to EXHAUSTED_UNTIL.

const MAX_STAMINA := 100.0
const REFILL_PER_SECOND := 22.0
## Seconds after last using stamina before it starts refilling
const REFILL_WAIT := 0.7
const EXHAUSTED_UNTIL := 35.0

var stamina := MAX_STAMINA
var is_exhausted := false
var wait_left := 0.0
## The debug console's "stamina" command turns this on
var is_endless := false


func _physics_process(delta: float) -> void:
	if wait_left > 0.0:
		wait_left -= delta
		return
	stamina = minf(stamina + REFILL_PER_SECOND * delta, MAX_STAMINA)
	if stamina >= EXHAUSTED_UNTIL:
		is_exhausted = false


## Spends stamina. Returns false and spends nothing while exhausted.
func use(amount: float) -> bool:
	if is_endless:
		return true
	if is_exhausted:
		return false
	stamina = maxf(stamina - amount, 0.0)
	is_exhausted = stamina == 0.0
	wait_left = REFILL_WAIT
	return true


func refill() -> void:
	stamina = MAX_STAMINA
	is_exhausted = false
