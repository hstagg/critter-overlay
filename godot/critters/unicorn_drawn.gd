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


# --- Its arrival (arrival.gd) ----------------------------------------------------------------

func make_entrance() -> bool:
	# Out of the sky on a road of rainbow, in place of trotting in from the side. False if there is no room for it.
	var h = _host()
	var show = load("res://arrival.gd")
	if h == null or h.kind != "roam" or h.parked or not show.fits(h.main.area, h.zoom) or not show.CLIPS.all(has_clip):
		return false
	var e = show.new()
	h.add_child(e)
	e.start(h)
	return true
