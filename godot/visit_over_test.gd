extends SceneTree
## A critter whose visit is over leaves.
##
## host.gd's leave() sets a roamer walking to the nearer side, and
## _left_the_screen() keeps it walking. But it is still given moves on its way
## out (main.gd's evaluator, a tickle, a hello), and a move ends in a sit.
## _left_the_screen() held that sit for good, as it holds the walk: the critter
## sat or slept where it was until somebody popped it, joined no more pairs and
## kept a newcomer's place. Every release up to 3.5.0.
##
## Each species leaves from the middle of the screen, given moves by the real
## evaluator, as host.gd and main.gd do it, and a nap two seconds in. Checks
## that every one is gone in five minutes. Left to the evaluator alone, 19 of
## 25 kittens were still there.
##
## The dragon has fifteen: it does more on its way. Of 568, half were gone in
## 90 s and the last in 338 s, so five minutes failed about one run in 70.
## Run: godot --headless --path godot --script res://visit_over_test.gd

const Species := preload("res://species.gd")
const Host := preload("res://host.gd")
const Behaviours := preload("res://behaviours.gd")

const STEP := 1.0 / 20.0
const LIMIT := 300.0
const LONGER := {"dragon": 900.0}

var fails := 0
var checks := 0


class Main extends Node:
	var area := Rect2(0, 0, 1920, 1040)


class World extends Node:
	var floor_y := 0.0
	var left_x := 100.0
	var right_x := 1820.0
	var look_at := Vector2.INF
	var host = null
	func mouse_local() -> Vector2:
		return Vector2(400, -200)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func leaver(main: Node, sp: String) -> Node:
	# host.gd's roamer without its window, its visit just over.
	var h = Host.new()
	h.main = main
	h.species = sp
	h.size = int(float(Species.row(sp).get("window", Host.WINDOW)))
	h.world = World.new()
	h.world.host = h
	root.add_child(h.world)
	h.critter = Species.row(sp).script.new()
	h.critter.species = sp
	h.critter.idles = Species.row(sp).idles
	h.world.add_child(h.critter)
	h.critter.setup(h.world, 960.0, 1, "sit")
	h.leave()
	return h


func last_gone(main: Node, sp: String) -> float:
	# Four of them: when the last is off the screen, or its limit.
	var ev = Behaviours.new()
	var out := []
	for i in 4:
		out.append(leaver(main, sp))
	var t := 0.0
	while t < LONGER.get(sp, LIMIT) and not out.is_empty():
		if absf(t - 2.0) < STEP * 0.5:
			for h in out:
				h.critter.start_behaviour("nap", 3.0)
		ev.tick(STEP, out.map(func(h): return h.critter), 0.0)
		for h in out.duplicate():
			h.critter.tick(STEP)
			if h._left_the_screen(STEP):
				out.erase(h)
				h.world.free()
				h.free()
		t += STEP
	for h in out:
		h.world.free()
		h.free()
	return t


func _initialize() -> void:
	seed(1)
	var main := Main.new()
	root.add_child(main)
	for sp in Species.DATA:
		check(last_gone(main, sp) < LONGER.get(sp, LIMIT), "%s, its visit over, leaves" % sp)
	print("visit_over_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
