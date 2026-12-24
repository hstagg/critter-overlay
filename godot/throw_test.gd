extends SceneTree
## Throwing a critter, as a number: a hand's strokes played into host.gd
## through its own press, drag and release, and how far the critter goes.
##
## A tester said critters "can no longer be thrown around easily". The code
## was the same in every release from 3.0.0, but unlike 2.0's. There every
## drag threw, and the pointer's speed was read only while it moved. 3.x read
## it over the last 0.12 s whatever it did, so a hand that stopped a tenth of
## a second before its finger lifted threw nothing, however hard the flick
## (2026-12-23). A stop that short is now let off; a longer one, or a slow
## carry, still sets the critter down where it is.
##
## The strokes are modelled, not recorded: a hand reaching a point speeds up
## and slows down along one smooth curve (minimum jerk), here with a rest
## after it before the button comes up. Each is played at 60 frames a second,
## as the game runs while a critter is held (main.gd _pace_frames), and at 30
## for a slower PC, from eight places within a frame, since where the frames
## fall changes what the game sees. The table says how many of the eight threw it
## (200 px or more, or off the screen) and the middle distance.
## Run: godot --headless --path godot --script res://throw_test.gd

const Host := preload("res://host.gd")
const WinPool := preload("res://win_pool.gd")

const PHASES := 8
const THREW := 200.0        # px: further than this is a throw
const OFF := 9999.0         # it left the screen
const START := Vector2(50000, 5000)

# name, px, seconds of movement, how much of it before the button comes up,
# the rests tried after it (s), and what it must do: throw | down | either.
const STROKES := [
	["mouse flick, let go in mid swing", 500.0, 0.20, 0.6, [0.0], "throw"],
	["mouse flick", 500.0, 0.20, 1.0, [0.0, 0.05, 0.1, 0.15], "throw"],
	["touchpad flick", 200.0, 0.18, 1.0, [0.0, 0.05, 0.1, 0.15], "throw"],
	["touchpad, slow", 250.0, 0.30, 1.0, [0.0, 0.05, 0.1, 0.15], "throw at 60"],
	["flick, then a rest", 500.0, 0.20, 1.0, [0.3, 0.5], "down"],
	["carried and set down", 700.0, 0.90, 1.0, [0.0, 0.05, 0.1, 0.2, 0.4], "down"],
	["nudged along", 60.0, 0.40, 1.0, [0.0, 0.1, 0.3], "down"],
	["a click that slipped", 30.0, 0.04, 1.0, [0.08, 0.1], "down"],
	["quick move, 400 px", 400.0, 0.35, 1.0, [0.0, 0.05, 0.1, 0.15, 0.3], "either"],
	["quick move, 600 px", 600.0, 0.45, 1.0, [0.0, 0.05, 0.1, 0.15, 0.3], "either"],
	["carried fast and set down", 900.0, 0.60, 1.0, [0.0, 0.1, 0.3], "either"],
]

var fails := 0
var checks := 0
var main: Node


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubMain extends Node:
	# What a host asks of main.gd, on a screen too wide for a slide to cross.
	var area := Rect2(0, 0, 100000, 10000)
	var screen_rect := Rect2i(0, 0, 100000, 10000)
	var vsync_taken := false
	var no_passthrough := true
	var win_pool := WinPool.new()
	func layer(_win: Window) -> void:
		pass
	func note_throw() -> void:
		pass
	func play_sound(_sound: String, _sp := "") -> void:
		pass


func along(px: float, time: float, t: float) -> Vector2:
	# Where the hand is t seconds into a stroke to the right.
	var u := clampf(t / time, 0.0, 1.0)
	return START + Vector2(px * u * u * u * (10.0 + u * (6.0 * u - 15.0)), 0.0)


func button(h: Node, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.position = h._critter_box().get_center()
	h._on_input(e)


func play(px: float, time: float, cut: float, rest: float, fps: float, phase: float) -> float:
	# How far the critter goes after the button comes up: 0 where it is.
	var up := time * cut + rest
	Host.hand = START
	Host.hand_t = 0.0
	var h = Host.new()
	main.add_child(h)
	h.setup(main, "kitten", 1.0, "roam", "sit", START + Vector2(0, 30))
	button(h, true)
	assert(h.state == "held")
	var t := phase / fps
	while t < up:
		Host.hand = along(px, time, t)
		Host.hand_t = t
		h.tick(1.0 / fps)
		t += 1.0 / fps
	# The first frame after the button came up is told so before it ticks.
	Host.hand = along(px, time, up)
	Host.hand_t = t
	var from: Vector2 = h.foot
	button(h, false)
	var went := OFF if h.state == "thrown" else 0.0
	while h.state == "sliding":
		h.tick(1.0 / fps)
		went = from.distance_to(h.feet_on_screen())
	h.release_window()
	h.free()
	return went


func _initialize() -> void:
	await process_frame
	main = StubMain.new()
	root.add_child(main)
	main.add_child(main.win_pool)
	print("%-34s %18s %18s" % ["", "30 frames a second", "60 frames a second"])
	for s in STROKES:
		for rest in s[4]:
			var says := "%s, %d ms rest" % [s[0], roundi(rest * 1000)]
			var cells := []
			for fps in [30, 60]:
				var went := []
				for p in PHASES:
					went.append(play(s[1], s[2], s[3], rest, fps, (p + 0.5) / PHASES))
				went.sort()
				var threw := went.filter(func(d): return d >= THREW).size()
				var mid: float = went[PHASES / 2]
				cells.append("%d of %d, %s" % [threw, PHASES, "off" if mid == OFF else "%d px" % mid])
				if s[5] == "throw" or (s[5] == "throw at 60" and fps == 60):
					check(threw == PHASES, "%s at %d fps throws it every time: %d of %d" % [says, fps, threw, PHASES])
				elif s[5] == "down":
					check(threw == 0, "%s at %d fps leaves it where it was put: thrown %d of %d" % [says, fps, threw, PHASES])
			print("%-34s %18s %18s" % [says, cells[0], cells[1]])
	Host.hand = Vector2.INF
	main.free()
	print("THROW TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
