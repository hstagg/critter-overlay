extends Control
## The Behaviour Book's stamp: the tier a page was seen at, inked over it at a
## slant with the day it was first seen (design/behaviour-book). Drawn, not a
## picture, so it is sharp at any size and either theme.

const Palette := preload("res://gui/palette.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")

const TURN := -11.0            # degrees

var tier := "common"
var date := ""
var _press := 1.0              # 0 to 1: the stamp coming down (press())


static func make(for_tier: String, on := "", side := 108.0) -> Control:
	var s = load("res://gui/stamp.gd").new()
	s.tier = for_tier
	s.date = on
	s.custom_minimum_size = Vector2(side, side)
	s.size = s.custom_minimum_size
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return s


func press() -> void:
	# Comes down on the page: a page looked at for the first time since it was
	# found or bettered.
	_press = 0.0
	var tw := create_tween()
	tw.tween_interval(0.25)
	tw.tween_method(func(v: float):
		_press = v
		queue_redraw(), 0.0, 1.0, 0.22).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


func _draw() -> void:
	if _press <= 0.0:
		return
	var tc := Palette.tier(tier, Palette.is_dark())
	var u := size.x / 104.0
	var grow := lerpf(1.7, 1.0, _press)
	modulate.a = clampf(_press * 1.6, 0.0, 1.0)
	draw_set_transform(size * 0.5, deg_to_rad(TURN), Vector2.ONE * grow)
	draw_circle(Vector2.ZERO, 50.0 * u, tc.tint, true, -1.0, true)
	draw_arc(Vector2.ZERO, 46.5 * u, 0.0, TAU, 72, tc.ink, 3.0 * u, true)
	draw_arc(Vector2.ZERO, 41.0 * u, 0.0, TAU, 72, tc.ink, 1.2 * u, true)
	if date == "":   # a pop-up's: its words would be too small to read
		draw_texture_rect(Icons.badge(tier, 96, tc.ink, tc.ink), Rect2(-25.0 * u, -25.0 * u, 50.0 * u, 50.0 * u), false)
		return
	var side := 24.0 * u
	draw_texture_rect(Icons.badge(tier, 48, tc.ink, tc.ink), Rect2(-side * 0.5, -37.0 * u, side, side), false)
	_words(tier.capitalize(), UI.font(600, true), 16.0 * u, 8.0 * u, tc.ink)
	_words(date, UI.font(800), 11.5 * u, 23.5 * u, tc.ink)


func _words(s: String, f: Font, px: float, base: float, ink: Color) -> void:
	var n := maxi(6, roundi(px))
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x
	while w > size.x * 0.68 and n > 6:   # "Legendary", clear of the ring
		n -= 1
		w = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x
	draw_string(f, Vector2(-w * 0.5, base), s, HORIZONTAL_ALIGNMENT_LEFT, -1, n, ink)
