extends SceneTree
## Every critter that is sent somewhere to nap gets there and sleeps.
##
## host.gd walks it to a showpiece (nobody at the PC) or to the pointer (a
## bonded critter), and it had to stop within 6 px. The dragon stops only
## between hops, so 9 of 12 went back and forth in front of the place for as
## long as nobody was there, and 1 rabbit in 15 hopped over it for a minute or
## more. Each says now how near it can be sure to stop (critter.gd
## stops_within), and the dragon doesn't go to showpieces: it sleeps on its own
## cloud.
## Run: godot --headless --path godot --script res://nap_walk_test.gd

const Species := preload("res://species.gd")
const Host := preload("res://host.gd")

const STEP := 1.0 / 20.0
const LIMIT := 90.0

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


func _initialize() -> void:
	seed(3)
	var main := Main.new()
	root.add_child(main)
	for sp in Species.DATA:
		var late := 0
		var off := 0.0
		var beds := true
		for i in 40:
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
			h.critter.setup(h.world, 300.0 + 37.0 * i, 1, "sit")
			beds = h.critter.beds
			h.y = 700.0
			h.nap_goal = Vector2(1200, 700)
			var t := 0.0
			while t < LIMIT and h.nap_goal != Vector2.INF:
				h.critter.tick(STEP)
				h._walk_to_nap(STEP)
				t += STEP
			if h.nap_goal != Vector2.INF:
				late += 1
			else:
				off = maxf(off, absf(h.critter.position.x - 1200.0))
			h.world.free()
			h.free()
		check(late == 0, "%s: gets to where it naps (%d of 40 never did)" % [sp, late])
		check(off <= (60.0 if sp == "dragon" else 18.0), "%s: naps there, not near there (%.0f px off)" % [sp, off])
		check(beds == (sp != "dragon"), "%s: %s" % [sp, "its cloud is its bed" if sp == "dragon" else "sleeps in a showpiece"])
	check("not h.critter.beds" in FileAccess.get_file_as_string("res://main.gd").get_slice("func _on_went_away", 1).get_slice("\nfunc ", 0),
		"the dragon is sent to no showpiece")
	print("nap_walk_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
