extends "res://critters/sword_drawn.gd"
## The turtle, drawn: design/studio/turtle_*.py. The sprout and the hatchling have a shape of their own, so each has a folder of its own:
## art/drawn/turtle, turtle_sprout and turtle_hatchling.

const SHAPES := {"sprout": "turtle_sprout", "hatchling": "turtle_hatchling"}


func _define() -> void:
	species = "turtle"
	speed_range = Vector2(20.0, 28.0)
	super()


func way_out(b: String) -> String:
	# Out of its shell one eye at a time, or slowly, or too soon and straight back in.
	if b == "head_tuck":
		return ["head_tuck-out", "head_tuck-out", "head_tuck-slow", "head_tuck-slow", "head_tuck-false"][rng.randi_range(0, 4)]
	return super(b)


# Its ride on the dragon (dragon_ride-a, turtle_dragon.py): it sets off, is on the crown, leaves it, stands on the floor again, in s; and its size up there.
const RIDE := [1.38, 2.62, 6.62, 7.95, 0.64]


func made_up(clip: String, t_: float, length: float) -> float:
	return smoothstep(RIDE[0], 2.3, t_) if clip == "dragon_ride-a" else super(clip, t_, length)


func carried_size(t_: float, _z: float) -> float:
	# It gets there over the whole walk up, and back over the whole walk down: never while it stands still.
	return lerpf(1.0, RIDE[4], smoothstep(RIDE[0], RIDE[1], t_) - smoothstep(RIDE[2], RIDE[3], t_))
