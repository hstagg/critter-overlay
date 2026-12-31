extends SceneTree
## One shower of confetti a celebration (host.gd _celebrate): none before it
## starts, one as it does, no second one when the critter is picked up part
## way through and put down again (its celebration stands still in the hand
## and goes on from there), and one for the next celebration, even when it is
## exactly as long as the last.
## Run: godot --headless --path godot --script res://confetti_test.gd

const Species := preload("res://species.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class Host extends "res://host.gd":
	# The real host, with no window: its confetti is counted, not drawn.
	var showers := 0
	func _confetti() -> void:
		showers += 1


class World extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func run(h, seconds: float) -> void:
	for i in int(seconds * 30.0):
		h.critter.tick(1.0 / 30.0)
		h._celebrate()


func _initialize() -> void:
	Species.redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	var h := Host.new()
	var k = Species.row("kitten")["script"].new()
	k.idles = Species.row("kitten")["idles"]
	k.species = "kitten"
	k.setup(World.new(), 700.0, 1, "sit")
	k.mode_left = INF
	h.critter = k
	h.state = "live"
	run(h, 1.0)
	check(h.showers == 0, "none without a celebration")
	k.start_behaviour("celebrate", 1.6)
	run(h, 0.5)
	check(k.act == "celebrate" and h.showers == 1, "one as it starts (%d)" % h.showers)
	h.state = "held"     # as _on_input picks it up
	k.held = true
	run(h, 1.0)
	h.state = "live"     # as _settle puts it down
	k.held = false
	run(h, 0.2)
	check(k.act == "celebrate", "put down, it is still celebrating")
	check(h.showers == 1, "with no second shower (%d)" % h.showers)
	run(h, 3.0)
	check(k.act != "celebrate" and h.showers == 1, "nor any as it ends (%d)" % h.showers)
	k.start_behaviour("celebrate", 1.6)
	run(h, 0.5)
	check(h.showers == 2, "the next one, exactly as long, has its own (%d)" % h.showers)
	print("CONFETTI TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
