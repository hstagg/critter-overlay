extends SceneTree
## Headless checks for the otter's two moves of its own (critters/otter_drawn.gd): the pool is there in its dive and in nothing else, it shakes the
## water off after it, and only then; it sleeps in the nest it made, and the nest goes when it wakes. Picked up in the middle of either, it leaves
## nothing behind. With no room for them it does neither. Like drawn_test.gd it checks nothing where the new drawings are not there.
## Run: godot --headless --path godot --script res://otter_water_test.gd

const DT := 1.0 / 30.0

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func seen(k, id: String) -> bool:
	# Is any piece of the pool, the nest or the shaken-off water showing?
	return k._things.any(func(w): return w.id == id and w.node != null and w.node.visible and w.node.modulate.a > 0.0)


func run(k, secs: float, each: Callable) -> Array:
	# Its life, tick by tick: the clips it went through.
	var order := [k.cur]
	for i in int(secs / DT):
		k.tick(DT)
		if k.cur != order[-1]:
			order.append(k.cur)
		if each.call():
			break
	return order


func nothing(k, when: String) -> void:
	for id in ["pool", "spray", "nest"]:
		check(not seen(k, id), "%s, no %s is left" % [when, id])


func _initialize() -> void:
	seed(5)
	await process_frame
	var Drawn = load("res://critters/otter_drawn.gd") if ResourceLoader.exists("res://critters/otter_drawn.gd") else null
	var list = JSON.parse_string(FileAccess.get_file_as_string("res://art/drawn/otter/clips.json")) if FileAccess.file_exists("res://art/drawn/otter/clips.json") else null
	if Drawn == null or list == null or not list.clips.has("dive"):
		print("otter_water_test: NOTHING CHECKED. The otter's dive (art/drawn/otter) is not here. 0 checks")
		quit(0)
		return
	var Kit = load("res://drawn_test.gd")
	var one := func():
		var h = Kit.Host.new()
		h.species = "otter"
		h.world = Kit.World.new()
		h.world.host = h
		get_root().add_child(h)
		h.add_child(h.world)
		var k = Drawn.new()
		k.species = "otter"
		k.idles = Drawn.ROW.idles
		h.add_child(k)
		h.critter = k
		k.setup(h.world, 900.0, 1, "sit")
		k.wear([])
		return k
	for way in [1, -1]:
		var k = one.call()
		k.facing = way
		k.want_facing = way
		k.face_shown = way
		k.standing = true
		var at := {"pool": {}, "spray": {}, "nest": {}}
		var note := func():
			for id in at:
				if seen(k, id):
					at[id][k.cur] = true
			return false
		k.start_behaviour("dive", 7.0)
		var did: Array = run(k, 16.0, func(): return note.call() or k.cur == "shake_off")
		check(did.has("dive") and did.slice(did.find("dive")).slice(0, 3) == ["dive", "sit-down", "shake_off"], "it dives, sits down and shakes (%s)" % [did])
		check(k.cur == "shake_off" and k.facing == -way and k.face_shown == -way, "it comes out, and shakes, facing the other way")
		run(k, 8.0, note)
		check(at.pool.keys() == ["dive"] and at.spray.keys() == ["shake_off"], "the pool in its dive and the water in its shake, and nowhere else (%s)" % at)
		for id in at:
			at[id].clear()         # not a new `at`: `note` would go on writing in the old one
		k._go_sit()
		k.mode_left = INF
		k.start_behaviour("shake_off", 1.0)
		check(run(k, 6.0, note).has("shake_off"), "it shakes when it is asked to")
		check(at.spray.is_empty(), "dry, it shakes and nothing flies")
		k.start_behaviour("nest", 10.0)
		did = run(k, 90.0, func(): return note.call() or k.cur == "wake" and k.cur_t > k._len() - 0.1)
		var from := did.find("nest")
		check(from >= 0 and did.slice(from).slice(0, 3) == ["nest", "settle", "nap"], "it builds its nest, settles and sleeps in it (%s)" % [did])
		check(at.nest.has("nest") and at.nest.has("settle") and at.nest.has("nap"), "the nest is there while it sleeps (%s)" % at)
		run(k, 3.0, func(): return false)
		nothing(k, "awake")
		k.get_parent().free()
	# What it does next is drawn by lot: once in five it turned round first, and never shook itself. With the toy sword it lays that down first;
	# it used to draw it and put it away for ever.
	for with in [[["sit-down"], []], [["sword-out", "guard-down", "sword-down"], ["toy_sword"]]]:
		var astray := []
		for n in 40:
			var d = one.call()
			d.wear(with[1])
			d.rng.seed = n
			d.standing = true
			d.start_behaviour("dive", 7.0)
			var did: Array = run(d, 24.0, func(): return d.cur == "shake_off")
			did = did.slice(did.find("dive"))
			var spray := [false]
			run(d, 1.5, func():
				spray[0] = spray[0] or d.cur == "shake_off" and seen(d, "spray")
				return false)
			if did != ["dive"] + with[0] + ["shake_off"] or not spray[0]:
				astray.append(did)
			d.get_parent().free()
		check(astray.is_empty(), "out of the pool, wearing %s, it always shakes the water off (%d of 40 did not: %s)" % [with[1], astray.size(), astray.slice(0, 1)])
	for b in ["dive", "nest"]:
		for after in [0.5, 2.5, 5.0]:
			var k = one.call()
			k.start_behaviour(b, 10.0)
			run(k, 12.0, func(): return k.cur == b and k.cur_t > after)
			check(k.cur == b and seen(k, "pool" if b == "dive" else "nest") == (b == "dive" or after < 3.0 or after > 7.0), "%s: under way at %.1f s" % [b, after])
			k.held = true
			run(k, 0.5, func(): return false)
			nothing(k, "%s, picked up at %.1f s" % [b, after])
			k.held = false
			run(k, 4.0, func(): return false)
			nothing(k, "%s, put down again" % b)
			k.get_parent().free()
	var k = one.call()
	k.start_behaviour("nest", 10.0)
	run(k, 20.0, func(): return k.cur == "nap")
	k.held = true
	run(k, 0.5, func(): return false)
	nothing(k, "picked up asleep in its nest")
	k.get_parent().free()
	k = one.call()
	k.world.right_x = k.position.x + 40.0
	k.world.left_x = k.position.x - 40.0
	check(not k.can_do("dive") and not k.can_do("nest"), "with no room in front of it, neither")
	k.get_parent().free()
	print("otter_water_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
