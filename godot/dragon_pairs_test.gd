extends SceneTree
## Headless checks for the dragon's pairs (dragon_pairs.gd, pairs.gd): the
## dragon does its own pairs only, one with each kind; in each, the partner
## walks round to the side the dragon faces (behind it, for the duckling), the
## dragon lands and never turns, its clip plays through, the props come and
## fade, a partner lent to its window is given back, and both are let go. Two
## dragons: one walks over and turns to face the other, they go into their
## ring, the other's own picture hides meanwhile, a forced nip pays once, and
## both are themselves again after.
## Run: godot --headless --path godot --script res://dragon_pairs_test.gd

const Species := preload("res://species.gd")
const Pairs := preload("res://pairs.gd")
const DragonPairs := preload("res://dragon_pairs.gd")
const Dragon := preload("res://critters/dragon.gd")

var fails := 0
var checks := 0
var dt := 1.0 / 30.0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 0.0
	var left_x := 0.0
	var right_x := 3000.0
	var look_at := Vector2.INF
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


class Host extends Node:
	# What pairs.gd and dragon_pairs.gd use of host.gd.
	var critter: Node2D
	var species := ""
	var world: Node
	var spin := Node2D.new()
	var track := Node2D.new()
	var y := 500.0
	var zoom := 1.0
	var state := "live"
	var leaving := false
	var kind := "roam"
	var centre_off := Vector2.ZERO
	func feet_on_screen() -> Vector2:
		return Vector2(critter.position.x, y)


func host(sp: String, x: float, face: int) -> Host:
	var h := Host.new()
	h.species = sp
	h.world = World.new()
	get_root().add_child(h)
	h.add_child(h.world)
	h.add_child(h.spin)
	h.spin.add_child(h.track)
	var row: Dictionary = Species.row(sp)
	var k = row.script.new()
	k.species = sp
	k.idles = row.get("idles", [])
	if sp == "dragon":
		k.set_variant("jade")
	h.track.add_child(k)
	k.setup(h.world, x, face, "sit")
	k.mode_left = 1e9
	h.critter = k
	return h


func _reach_back(p) -> float:
	# How far the partner's body reaches back past the near edge of the prop
	# (or the aim, with none), towards the dragon; px, positive is over it.
	var a = p.a.critter
	var kd = p.b.critter
	var r: Rect2 = a.hit_rect()
	var toward := -signf(a.position.x - kd.position.x)
	var near := r.position.x if toward < 0 else r.end.x
	var aim: Vector2 = DragonPairs.aim_fu(p.name)
	var spot: float = kd.position.x + aim.x * kd.face_shown * kd.px() * kd.zoom
	var prop := str(DragonPairs.PAIRS[p.name][5])
	if prop != "":
		var box: Array = Dragon.info().props[prop].box
		spot -= toward * (float(box[0]) + float(box[2])) * kd.PART_SCALE * kd.critter_scale * kd.zoom
	return (spot - near) * -toward


func play(pairs: Pairs, hosts: Array, p, limit: float) -> Dictionary:
	# Runs the pair to its end; what each showed, and what it saw on the way.
	var seen := {"a": [], "b": [], "lent": false, "props": 0, "hidden": false, "faces": {}}
	var t := 0.0
	while t < limit and p in pairs.active:
		for h in hosts:
			h.critter.tick(dt)
		pairs._step(p, dt, 1.0)
		for k in ["a", "b"]:
			var c: String = p.get(k).critter.get("cur") if p.get(k).critter.get("cur") != null else p.get(k).critter.act
			if seen[k].is_empty() or seen[k][-1] != c:
				seen[k].append(c)
		if p.has_meta("holder"):
			seen.lent = true
		if p.a.get("centre_off") != null and p.a.centre_off != Vector2.ZERO:
			seen.centre = p.a.centre_off
		seen.props = maxi(seen.props, p.get_meta("props", []).size())
		if p.b.critter.get("unseen"):
			seen.hidden = true
		if p.stage == "act":
			seen.faces[p.b.critter.face_shown] = true
			if seen.has("start_at") and not p.name in DragonPairs.LENT and p.name != "dragon_ring" \
					and signf(p.a.critter.position.x - p.b.critter.position.x) != seen.side:
				seen.crossed = "%s %s at %.1f s, a.x %.0f b.x %.0f, stage %s" % [p.a.critter.mode, p.a.critter.act, t, p.a.critter.position.x, p.b.critter.position.x, p.stage]
			if seen.has("start_at") and p.name != "dragon_ring" and absf(p.b.critter.position.x - seen.b_x) > 1.0:
				seen.dragon_still = false
				seen.dragon_moved = "%s at %.1f s" % [p.b.critter.cur, t]
			if seen.has("a_x") and not p.name in DragonPairs.LENT + ["dragon_tease"]:
				var drift: float = absf(p.a.critter.position.x - seen.a_x)
				if drift > seen.get("drift", 0.0):
					seen.drift = drift
					seen.drift_at = "%s %s at %.1f s" % [p.a.critter.mode, p.a.critter.act, t]
			if DragonPairs.PAIRS.has(p.name):
				var rb := _reach_back(p)
				if rb > seen.get("reach", -INF):
					seen.reach = rb
					seen.reach_at = "%s %s dragon %s %s t %.1f a.x %.0f b.x %.0f rect %s" % [p.a.critter.pose, p.a.critter.act, p.b.critter.cur, p.b.critter.act, t, p.a.critter.position.x, p.b.critter.position.x, p.a.critter.hit_rect()]
			if not seen.has("side"):
				seen.side = signf(p.a.critter.position.x - p.b.critter.position.x)
				seen.b_x = p.b.critter.position.x
				seen.a_x = p.a.critter.position.x
				seen.start_at = "act start: a.x %.0f b.x %.0f gap %.0f cur %s" % [p.a.critter.position.x, p.b.critter.position.x, p.gap, p.b.critter.cur]
		t += dt
	seen.t = t
	return seen


func _init() -> void:
	var pairs := Pairs.new()

	# The dragon does its own pairs only, one with each kind.
	var kinds := {}
	for n in Pairs.PAIRS:
		var d: Array = Pairs.PAIRS[n]
		if "dragon" in d[3] or "dragon" in d[4]:
			check(DragonPairs.has(n), "%s is one of the dragon's (dragon_pairs.gd)" % n)
			for s in d[3] + d[4]:
				if s != "dragon":
					kinds[s] = kinds.get(s, 0) + 1
	for sp in Species.DATA:
		if sp == "dragon":
			continue
		check(kinds.get(sp, 0) == 1, "one pair with the %s (%d)" % [sp, kinds.get(sp, 0)])
	for i in 200:
		var pick := pairs._pick("kitten", "dragon")
		check(not pick.is_empty() and pick[0] == "dragon_tease", "a kitten and a dragon only ever do theirs (%s)" % [pick])
		if fails > 0:
			break
	check(pairs._pick("dragon", "dragon")[0] == "dragon_ring", "two dragons do their ring")
	check(pairs._pick("custom:x", "dragon").is_empty(), "a homemade critter and the dragon do nothing")

	# Each pair, played through.
	for n in DragonPairs.PAIRS:
		var d: Array = DragonPairs.PAIRS[n]
		for face in [1, -1]:
			var a := host(d[0], 1080.0, 1)
			var b := host("dragon", 1300.0, face)
			# Settle them first: the dragon rests on its cloud.
			for i in 30:
				a.critter.tick(dt)
				b.critter.tick(dt)
			pairs.cool.clear()
			pairs._start(n, a, b, 1.0)
			var p = pairs.active[-1]
			var seen := play(pairs, [a, b], p, 60.0)
			var kd = b.critter
			var clip := DragonPairs.clip_of(n)
			if p.stage != "act" or seen.t >= 59.0:
				print("  %s face %d: stage %s, t %.1f, a.x %.0f a.y %.0f, dragon x %.0f y %.0f, gap %.0f, dy %.0f, a %s, b %s" % [n, face, p.stage, seen.t, a.critter.position.x, a.y, kd.position.x, b.y, p.gap, p.get_meta("dy", 0.0), seen.a, seen.b])
			check(not p in pairs.active, "%s (facing %d) ends (%.1f s)" % [n, face, seen.t])
			check(p.stage == "act" or seen.t < 0, "%s: they got together (%s)" % [n, p.stage])
			check(clip in seen.b, "%s: the dragon plays %s (%s)" % [n, clip, seen.b])
			check(seen.faces.size() == 1 and seen.faces.has(face), "%s: the dragon never turns while they act (%s)" % [n, seen.faces.keys()])
			var side: float = seen.get("side", 0.0)
			check(side == float(face * int(d[3])),
				"%s: the %s stood %s it" % [n, d[0], "in front of" if int(d[3]) > 0 else "behind"])
			if n in DragonPairs.LENT:
				check(seen.lent, "%s: the %s is lent to the dragon's window" % [n, d[0]])
				check(a.track.get_parent() == a.spin, "%s: and given back" % n)
			if str(d[5]) != "":
				check(seen.props > 0, "%s: its %s comes" % [n, d[5]])
			check(not seen.has("crossed"), "%s: the %s stays on its side of the dragon (crossed: %s; %s; %s)" % [n, d[0], seen.get("crossed", ""), seen.get("start_at", ""), seen.a])
			check(seen.get("drift", 0.0) <= 12.0, "%s: the %s holds its spot while they act (%.0f px, %s)" % [n, d[0], seen.get("drift", 0.0), seen.get("drift_at", "")])
			check(seen.get("dragon_still", true), "%s: the dragon stays where it is till the pair ends (%s)" % [n, seen.get("dragon_moved", "")])
			if n == "dragon_campfire":
				check(seen.get("reach", INF) <= 0.0, "%s: the %s keeps clear of its fire (%.0f px over it: %s)" % [n, d[0], seen.get("reach", INF), str(seen.get("reach_at", "")) + " / " + str(seen.get("start_at", ""))])
			check(not a.critter.paired and not kd.paired, "%s: both let go" % n)
			a.queue_free()
			b.queue_free()
	# The props fade after the pair.
	for i in 60:
		pairs.props_left = DragonPairs.tick_left(pairs.props_left, dt)
	check(pairs.props_left.is_empty(), "the props fade when their pairs end (%d left)" % pairs.props_left.size())

	# Two dragons.
	var a := host("dragon", 1000.0, 1)
	var b := host("dragon", 1300.0, -1)
	for i in 30:
		a.critter.tick(dt)
		b.critter.tick(dt)
	var paid := [0]
	pairs.nipped.connect(func(): paid[0] += 1)
	DragonPairs.force_nip = true
	pairs.cool.clear()
	pairs._start("dragon_ring", a, b, 1.0)
	var p = pairs.active[-1]
	var seen := play(pairs, [a, b], p, 90.0)
	check(not p in pairs.active, "the ring ends (%.1f s)" % seen.t)
	for c in ["twin-liftA", "twin-ring", "twin-bite"]:
		check(c in seen.a, "the walker plays %s (%s)" % [c, seen.a])
	check(seen.a[-1] == "sit" or seen.a[-1] == "walk", "and comes back down to its cloud (%s)" % seen.a[-1])
	check(seen.hidden and not b.critter.unseen, "the other's own picture hides while they circle, and shows after")
	check(paid[0] == 1, "a forced nip pays once (%d)" % paid[0])
	check(seen.has("centre") and signf(seen.centre.x) == signf(b.critter.position.x - a.critter.position.x) and a.centre_off == Vector2.ZERO,
		"the walker's window is set over the ring, towards the other, and back after (%s)" % [seen.get("centre")])
	check(a.critter.face_shown == -b.critter.face_shown, "they faced each other")
	var gap: float = absf(b.critter.position.x - a.critter.position.x)
	var want: float = DragonPairs._ring_sep(a.critter) * a.critter.px()
	check(absf(gap - want) <= a.critter.cycle_px / 3.0, "a ring's width apart, within a hop (%.0f px, %.0f wanted)" % [gap, want])
	check(a.critter.other == null and a.critter.self_off == Vector2.ZERO, "the walker draws only itself again")

	print("DRAGON PAIRS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails > 0 else 0)
