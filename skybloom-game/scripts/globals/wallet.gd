extends Node

## Autoload named "Wallet" (Project > Project Settings > Globals).
## The player's coins. The number in the top left corner shows them.
## From anywhere: Wallet.earn(10), or Wallet.spend(5), which returns false and
## takes nothing if there aren't enough.

signal coins_changed(coins: int)

const STARTING_COINS := 0

var coins := STARTING_COINS


func earn(amount: int) -> void:
	coins += amount
	coins_changed.emit(coins)


func spend(amount: int) -> bool:
	if coins < amount:
		return false
	coins -= amount
	coins_changed.emit(coins)
	return true
