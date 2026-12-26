extends SceneTree
## Headless checks for the unicorn's arrival (arrival.gd): it comes small and grows, nothing on the way jumps, it lands on the stage's floor at its
## own size and is given back to its own window; caught, paused or gone on the way, it is itself at once and the stage goes back to the pool; on
## a screen too small for it there is no show.
##
## The drawings are not in git until they are approved. Without them it checks nothing, and says so.
## Run: godot --headless --path godot --script res://arrival_test.gd

const Species := preload("res://species.gd")
const WinPool := preload("res://win_pool.gd")

var fails := 0
var checks := 0
const DT := 1.0 / 30.0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 0.0
	var left_x := 72.0
	var right_x := 1848.0
	var look_at := Vector2.INF
	var host = null
	func mouse_local() -> Vector2:
		return Vector2(400, -200)


class Main:
	var area := Rect2(0, 0, 1920, 1040)
	var win_pool: Node
	var no_passthrough := true
	func layer(_w) -> void:
		pass


class Host extends Node:
	# What the arrival, pairs.gd and dragon_pairs.gd use of host.gd.
	var critter: Node2D
	var species := ""
	var world: Node
	var spin := Node2D.new()
	var track := Node2D.new()
	var win = null
	var y := 900.0
	var zoom := 1.0
	var state := "live"
	var leaving := false
	var parked := false
	var kind := "roam"
	var centre_off := Vector2.ZERO
	var size := 240
	var foot_drop := 50.0
	var aura: Node2D = null
	var edges := PackedFloat32Array()
	var main
	func feet_on_screen() -> Vector2:
		return Vector2(critter.position.x, y)
	func place() -> void:
		track.position = Vector2(-critter.position.x, foot_drop)
	func seen() -> Vector2:
		# Where its feet are drawn on the screen, whichever window has it.
		var at: Vector2 = track.transform * critter.position
		return track.get_parent().transform * at


func host(main, sp: String, script, x: float, variant := "") -> Host:
	var h := Host.new()
	h.main = main
	h.species = sp
	h.world = World.new()
	h.world.host = h
	get_root().add_child(h)
	h.add_child(h.world)
	h.add_child(h.spin)
	h.spin.add_child(h.track)
	h.spin.position = Vector2(120, 120)
	h.win = main.win_pool.take()
	var k = script.new()
	k.species = sp
	k.idles = Species.row(sp).get("idles", [])
	if variant != "":
		k.set_variant(variant)
	h.track.add_child(k)
	k.setup(h.world, x, 1, "sit")
	k.mode_left = 1e9
	h.critter = k
	return h


func run(h: Host, e, secs: float) -> Dictionary:
	var got := {"jump": 0.0, "big": 0.0, "small": 9.0, "clips": [], "at": Vector2.INF}
	var t := 0.0
	while t < secs:
		h.critter.tick(DT)
		h.place()
		if is_instance_valid(e) and not e.done:
			e._process(DT)
		t += DT
		if is_instance_valid(e) and not e.done and e.holder.visible:
			var s: float = e.holder.transform.get_scale().x
			got.big = maxf(got.big, s)
			got.small = minf(got.small, s)
			var p: Vector2 = h.seen()
			if got.at != Vector2.INF:
				got.jump = maxf(got.jump, p.distance_to(got.at))
			got.at = p
		if got.clips.is_empty() or got.clips[-1] != h.critter.cur:
			got.clips.append(h.critter.cur)
	return got


func _initialize() -> void:
	await process_frame
	var ready := FileAccess.file_exists("res://art/drawn/unicorn/clips.json")
	if not ready:
		print("arrival_test: NOTHING CHECKED. The new drawings (art/drawn) are not here: they are not in git until they are approved. 0 checks")
		quit(0)
		return
	var main := Main.new()
	main.win_pool = WinPool.new()
	get_root().add_child(main.win_pool)
	var Uni = load("res://critters/unicorn_drawn.gd")
	for way in 6:
		var h := host(main, "unicorn", Uni, 700.0, "lavender")
		check(h.critter.make_entrance(), "there is room for it")
		var e = h.get_node("Arrival")
		check(not e.holder.visible and h.track.get_parent() == e.holder, "it is not there until the star is")
		var got := run(h, e, e.LAND + 0.2)
		check(got.small < 0.3 and absf(got.big - 1.0) < 0.01, "it grows from far away to its own size: %.2f to %.2f" % [got.small, got.big])
		check(got.jump < 22.0, "nothing on its way jumps: %.1f px in a frame" % got.jump)
		check(absf(h.y - e.at.y - e.FLOOR) < 1.0 and absf(h.critter.lift) < 1.0, "it is on the floor: %.1f, up %.1f" % [h.y - e.at.y, h.critter.lift])
		var here: Vector2 = h.seen()
		check(here.distance_to(Vector2(h.critter.position.x, h.y) - e.at) < 1.0, "it is drawn where it stands: %s, not %s" % [here, Vector2(h.critter.position.x, h.y) - e.at])
		check(main.area.grow(1.0).has_point(Vector2(h.critter.position.x, h.y)), "on the screen")
		var clips: Array = got.clips
		got = run(h, e, e.END - e.LAND + 1.0)
		clips.append_array(got.clips)
		check(got.jump < 14.0, "nor after it has landed: %.1f px in a frame" % got.jump)
		check(["gallop", "gallop-stop", "prance", "hello"].all(func(c): return c in clips), "it plays it all: %s" % [clips])
		check(e.done and h.track.get_parent() == h.spin and not h.critter.paired, "it is back in its own window")
		run(h, null, 6.0)
		check(h.critter.scene == "" and h.critter.mode != "act" or h.critter.act != "", "and lives as usual: %s" % h.critter.mode)
		h.free()
	for how in ["held", "parked", "gone"]:
		for at in [0.3, 2.0, 5.0]:
			var h := host(main, "unicorn", Uni, 700.0, "sky")
			h.critter.make_entrance()
			var e = h.get_node("Arrival")
			var w: Window = e.win
			run(h, e, at)
			match how:
				"held":
					h.state = "held"
					h.critter.held = true
				"parked":
					h.parked = true
				"gone":
					h.free()
			if how != "gone":
				run(h, e, 1.0)
				check(h.track.get_parent() == h.spin and h.spin.is_ancestor_of(h.critter), "%s after %.1f s, it is in its own window" % [how, at])
				check(h.critter.lift < 1.0 and not h.critter.paired, "%s after %.1f s, it is itself: up %.1f" % [how, at, h.critter.lift])
				h.free()
			await process_frame
			check(not is_instance_valid(w) or w.is_queued_for_deletion() or w in main.win_pool.spare, "%s after %.1f s, the stage is given back" % [how, at])
	var h2 := host(main, "unicorn", Uni, 300.0, "sky")
	main.area = Rect2(0, 0, 640, 360)
	check(not h2.critter.make_entrance() and h2.track.get_parent() == h2.spin, "no show on a tiny screen")
	h2.free()
	print("arrival_test: %d checks, %d fails" % [checks, fails])
	quit(1 if fails > 0 else 0)
