extends "res://critters/sword_drawn.gd"
## The panda, drawn: design/studio/panda_*.py. Its clips are in art/drawn/panda.
##
## The brown panda is a colouring of it. The bamboo panda is the common one with a sprig in its mouth: a thing it wears, and is never without.

const ALWAYS := {"bamboo": ["sprig"]}
const SPEEDS := {"march": 0.95}       # upright, with the toy sword: 22 px a second
const LOW := 55.0                 # px at zoom 1: a friend no taller than this is leaned on from higher up


func _define() -> void:
	species = "panda"
	speed_range = Vector2(20.0, 30.0)      # it was drawn at 23 px a second
	super()


func look_name() -> String:
	return "brown" if version == "brown" else "common"


func half_name(p) -> String:
	var n := super(p)
	return n + "-low" if n == "panda_snuggle-a" and p.b.critter.head_top_px() < LOW else n
