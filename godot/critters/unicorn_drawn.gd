extends "res://critters/drawn.gd"
## The unicorn, drawn: design/studio/unicorn_*.py. Its clips are in art/drawn/unicorn.
##
## One set of pictures serves its seven colours: a colour is a row in each clip's table, and lavender is the first. It goes about at a trot.

const Today := preload("res://critters/unicorn.gd")
const VARIANTS := Today.VARIANTS

const LIT := ["starry_night", "twilight_neon"]      # the horn of these two glows, as in today's drawings
const HORN := Vector2(29.0, 76.0)      # the upper part of its horn from the middle of its head, in its own units: ahead, and up

var variant := ""
var light: Sprite2D


func _define() -> void:
	species = "unicorn"
	speed_range = Vector2(42.0, 58.0)      # it was drawn trotting at 50 px a second
	if variant == "":
		variant = Today.pick_variant()
	super()


func set_variant(v: String) -> void:
	variant = v
	if light != null:
		light.visible = v in LIT


func _build() -> void:
	super()
	light = Sprite2D.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(1.0, 0.95, 0.72, 0.7), Color(1.0, 0.95, 0.72, 0.28), Color(1.0, 0.95, 0.72, 0.0)])
	g.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	light.texture = tex
	light.visible = variant in LIT
	add_child(light)
	move_child(light, 0)       # behind the pictures: over its face it would be a veil


func _show() -> void:
	super()
	if light != null and light.visible:
		light.position = horn(HORN)
		light.scale = Vector2.ONE * 34.0 * zoom / light.texture.get_width()      # 34 px across at zoom 1


func horn(at: Vector2) -> Vector2:
	# A place on its horn, in its own px, whichever way its head is turned, nodded and leaned.
	var f := _frame()
	var h: PackedFloat32Array = info.clips[cur].head.slice(f * 7, f * 7 + 7)
	var nod := deg_to_rad(h[5])
	var p := Vector2((at.x * cos(nod) - at.y * sin(nod)) * sin(deg_to_rad(h[4])), at.y * cos(nod) + at.x * sin(nod)).rotated(-deg_to_rad(h[6]))
	return Vector2(h[0] + p.x, -h[1] - p.y) * unit()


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
