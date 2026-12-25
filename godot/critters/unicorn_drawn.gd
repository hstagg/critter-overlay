extends "res://critters/drawn.gd"
## The unicorn, drawn: design/studio/unicorn_*.py, packed by pu_export.py. Its clips are in art/drawn/unicorn.
##
## One set of pictures serves its seven colours: a colour is a row in each clip's table (look_row), and lavender is the first.

const Rig := preload("res://critters/unicorn.gd")

var variant := "lavender"


func _define() -> void:
	species = "unicorn"
	shape = "unicorn"
	speed_range = Vector2(42.0, 58.0)      # it was drawn trotting at 50 px a second
	if not has_meta("variant_set"):
		variant = Rig.pick_variant()
	super()


func set_variant(v: String) -> void:
	# Before setup(): a chosen colour (a demo, or a saved visitor).
	variant = v
	set_meta("variant_set", true)


func look_row() -> int:
	return maxi(info.looks.find(variant), 0)


func _plan_climb(h) -> void:
	# It springs as it gets on to the wall, so the climb starts from there and not from the floor.
	var spring: float = info.clips["wall-on"].way.y * unit() if "wall-on" in todo else 0.0
	wall.feet.y -= spring
	super(h)
	wall.feet.y += spring
