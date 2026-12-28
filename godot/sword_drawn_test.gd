extends SceneTree
## Headless checks for a drawn critter with the toy sword (critters/sword_drawn.gd): it walks upright with it and rests holding it, it puts it
## down for anything it needs its paws for and picks it up after, it turns round without putting it away, no change of pose is a cut, and
## without the sword none of this happens. Like drawn_test.gd it checks nothing where the new drawings are not there.
## Run: godot --headless --path godot --script res://sword_drawn_test.gd

const DT := 1.0 / 30.0
const WHO := ["otter", "squirrel", "panda", "rabbit", "rabbit_lop", "hedgehog", "kitten", "golden_glitter", "golden_lynx", "golden_royal"]
const HELD := ["guard-rest", "guard-sit-rest", "march"]

var fails := 0
var checks := 0
var Drawn
var Kit                       # drawn_test.gd, for its stand-in host


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func one(shape: String, wears: Array):
	var gold := shape.begins_with("golden_")
	var id := "golden_kitten" if gold else shape.trim_suffix("_lop")
	var h = Kit.Host.new()
	h.species = id
	h.world = Kit.World.new()
	h.world.host = h
	get_root().add_child(h)
	h.add_child(h.world)
	var k = load("res://critters/%s_drawn.gd" % id).new()
	k.species = id
	k.version = "lop" if shape.ends_with("_lop") else ""
	k.idles = load("res://species.gd").row(id).get("idles", [])
	if gold:
		k.set_variant(shape.trim_prefix("golden_"))
	h.add_child(k)
	h.critter = k
	k.setup(h.world, 900.0, 1, "sit")
	k.wear(wears)
	return k


func pose(k, c: String, first: bool) -> String:
	var e = k.info.clips[c].start if first else k.info.clips[c].end
	return ("sit" if c == "look_at_cursor" else "walk") if e == null else Drawn.ends_on(e)


func live(k, secs: float, seen: Dictionary, each := Callable()) -> void:
	# Its life, clip by clip. A cut is a clip that does not begin in the pose the last one ended in.
	var was: String = k.cur
	for i in int(secs / DT):
		if each.is_valid():
			each.call(i)
		k.tick(DT)
		if k.cur != was:
			seen.order.append(k.cur)
			if pose(k, was, false) != pose(k, k.cur, true):
				seen.cuts["%s > %s" % [was, k.cur]] = true
			was = k.cur
		seen[k.cur] = seen.get(k.cur, 0.0) + DT


func busy(k) -> Callable:
	# Something of its own to do every ten seconds or so, or it is sent for a walk, as behaviours.gd would.
	var can: Array = k.idles.filter(func(q): return k.can_do(q) and q != "nap")
	return func(i):
		if i % 300 == 299 and k.can_start_behaviour():
			if (i / 300) % 2 == 0:
				k.start_behaviour(can[(i / 600) % can.size()], 3.0)
			else:
				k._go_walk()


func _initialize() -> void:
	seed(3)
	await process_frame
	var only := OS.get_cmdline_user_args()      # one critter or a few, by name
	var ready := WHO.filter(func(id): return (only.is_empty() or id in only) and FileAccess.file_exists("res://art/drawn/%s/clips.json" % id))
	if ready.is_empty():
		print("sword_drawn_test: NOTHING CHECKED. The new drawings (art/drawn) are not here. 0 checks")
		quit(0)
		return
	Drawn = load("res://critters/drawn.gd")
	Kit = load("res://drawn_test.gd")
	for id in ready:
		var k = one(id, ["toy_sword"])
		check(k.armed(), "%s: has the sword's clips and its place" % id)
		if not k.armed():
			continue
		var seen := {"order": [], "cuts": {}}
		for i in 5:                            # it lives as it likes, so ten minutes at a time until it has done everything once
			live(k, 600.0, seen, busy(k))
			if seen.get("march", 0.0) > 30.0 and ["guard-turn", "sword-down", "sword-up", "nap"].all(func(c): return seen.has(c)):
				break
		check(seen.cuts.is_empty(), "%s: ten minutes and more with the sword, no change of pose is a cut (%s)" % [id, seen.cuts])
		var dither: int = range(seen.order.size() - 1).filter(func(i): return seen.order[i] == "sword-away" and seen.order[i + 1] == "sword-out").size()
		check(dither == 0, "%s: it never puts the sword away only to draw it again (%d times)" % [id, dither])
		check(seen.has("nap"), "%s: it lies down for a nap with the sword beside it" % id)
		check(seen.get("march", 0.0) > 30.0 and seen.get("walk", 0.0) == 0.0, "%s: it walks upright with it (%.0f s, and %.0f s on all fours)" % [id, seen.get("march", 0.0), seen.get("walk", 0.0)])
		check(seen.get("guard-rest", 0.0) + seen.get("guard-sit-rest", 0.0) > 5.0 * (seen.get("stand-rest", 0.0) + seen.get("sit-rest", 0.0)), "%s: it rests holding it (%s)" % [id, seen.keys().filter(func(c): return c.ends_with("-rest")).map(func(c): return "%s %.0f" % [c, seen[c]])])
		for c in ["guard-turn", "sword-down", "sword-up"]:
			check(seen.has(c), "%s: %s happens by itself" % [id, c])
		for c in ["sit-down", "stand-up", "flop", "get-up"]:
			check(not seen.has(c) or k._start_of(c) == "loaf", "%s: %s would leave the sword behind" % [id, c])
		# Every idle of its own, from its rest and back to it.
		for b in k.idles.filter(func(q): return k.can_do(q)):
			var h = one(id, ["toy_sword"])
			live(h, 3.0, {"order": [], "cuts": {}})
			h.mode_left = INF
			var did := {"order": [], "cuts": {}}
			h.start_behaviour(b, 3.0)
			live(h, 25.0, did)
			check(did.cuts.is_empty() and (did.has(b) or b == "nap"), "%s: with the sword it still does %s (%s, %s)" % [id, b, did.order.slice(0, 6), did.cuts])
			h.get_parent().free()
		# Walked into, picked up, put down.
		var b = one(id, ["toy_sword"])
		b._go_walk()
		b.mode_left = INF
		var bump := {"order": [], "cuts": {}}
		var poked := [0]
		live(b, 20.0, bump, func(_i):
			poked[0] += int(b.cur == "march" or poked[0] > 0)
			if poked[0] == 30: b.poke())
		check(bump.cuts.is_empty() and bump.has("march-stop") and not bump.has("bump-a") and not bump.has("bump-b"), "%s: walked into, it stops with its sword up (%s)" % [id, bump.order])
		b.held = true
		live(b, 2.0, bump)
		b.held = false
		var n0: int = bump.order.size()
		live(b, 10.0, bump)
		check(bump.order.slice(n0).any(func(c): return c in HELD), "%s: put down, it takes its sword up again (%s)" % [id, bump.order.slice(n0)])
		# No floor ahead for a thing that needs some (the kitten's hunt): it does not put the sword away for it.
		for c in k.idles.filter(func(q): return k.can_do(q) and k.info.clips[q].way.x > 0.0):
			var e = one(id, ["toy_sword"])
			live(e, 6.0, {"order": [], "cuts": {}})
			e.world.right_x = e.position.x + 10.0
			e.world.left_x = e.position.x - 10.0
			e.start_behaviour(c, 3.0)
			var cramped := {"order": [], "cuts": {}}
			live(e, 8.0, cramped)
			check(not cramped.has("sword-away") and not cramped.has(c), "%s: no room for %s, and the sword stays up (%s)" % [id, c, cramped.order])
			e.get_parent().free()
		# To meet somebody it goes as ever, and its paws are free when it gets there.
		var p = one(id, ["toy_sword"])
		p.paired = true
		p.stand_by()
		live(p, 12.0, {"order": [], "cuts": {}})
		check(p.cur == "stand-rest", "%s: waiting for a friend it stands with its paws free (%s)" % [id, p.cur])
		# And without it nothing changes.
		var bare := {"order": [], "cuts": {}}
		var n = one(id, [])
		live(n, 300.0, bare, busy(n))
		check(bare.order.all(func(c): return not (c.begins_with("guard") or c.begins_with("sword") or c.begins_with("march"))), "%s: without the sword it is as it was" % id)
		n.wear(["toy_sword"])
		live(n, 30.0, bare)
		check(bare.cuts.is_empty() and n.armed(), "%s: given the sword, it takes it up without a cut (%s)" % [id, bare.cuts])
		for q in [k, b, p, n]:
			q.get_parent().free()
	print("sword_drawn_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
