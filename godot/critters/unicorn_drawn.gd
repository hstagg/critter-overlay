extends "res://critters/drawn.gd"
## The unicorn, drawn: design/studio/unicorn_*.py. Its clips are in art/drawn/unicorn.
##
## One set of pictures serves its seven colours: a colour is a row in each clip's table, and lavender is the first. It goes about at a trot.

const Today := preload("res://critters/unicorn.gd")
const VARIANTS := Today.VARIANTS

var variant := ""


func _define() -> void:
	species = "unicorn"
	speed_range = Vector2(42.0, 58.0)      # it was drawn trotting at 50 px a second
	if variant == "":
		variant = Today.pick_variant()
	super()


func set_variant(v: String) -> void:
	variant = v


func kind() -> String:
	return variant


func look_name() -> String:
	return "common" if variant == "lavender" else variant
