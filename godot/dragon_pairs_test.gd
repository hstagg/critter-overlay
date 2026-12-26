extends SceneTree
## Headless checks for the dragon's pairs (dragon_pairs.gd, pairs.gd): the
## dragon does its own pairs only, one with each kind; each has a script
## (clips.json) that asks only for moves its partner has and props that are
## drawn. In each, the partner walks round to the side it stands on, the
## dragon lands and never turns, its clip plays through, the props come,
## fit in the window they are drawn in, and fade, the partner never jumps, a
## partner lent to its window is given back, the dragon ends where it began,
## and both are let go. Two dragons: one walks over and turns to face the
## other, they go up into their ring, the other's own picture hides
## meanwhile, a forced nip pays once, the pearl bursts, and both are
## themselves again after.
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
	var host = null
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


class Screen:
	var area := Rect2(0, 0, 3000, 1400)


class Glow extends Node2D:
	var front := Node2D.new()


class Host extends Node:
	# What pairs.gd and dragon_pairs.gd use of host.gd.
	var critter: Node2D
	var species := ""
	var world: Node
	var spin := Node2D.new()
	var track := Node2D.new()
	var y := 900.0
	var zoom := 1.0
	var state := "live"
	var leaving := false
	var kind := "roam"
	var centre_off := Vector2.ZERO
	var size := 344
	var foot_drop := 50.0
	var aura: Node2D = null
	var throw_v := Vector2.ZERO
	var edges := PackedFloat32Array()
	var main = Screen.new()
	func feet_on_screen() -> Vector2:
		return Vector2(critter.position.x, y)


func host(sp: String, x: float, face: int, script = null) -> Host:
	var h := Host.new()
	h.species = sp
	h.world = World.new()
	h.world.host = h
	get_root().add_child(h)
	h.add_child(h.world)
	h.add_child(h.spin)
	h.spin.add_child(h.track)
	var row: Dictionary = Species.row(sp)
	var k = (script if script != null else row.script).new()
	k.species = sp
	k.idles = row.get("idles", [])
	if sp == "dragon":
		k.set_variant("jade")
	h.track.add_child(k)
	k.setup(h.world, x, face, "sit")
	k.mode_left = 1e9
	h.critter = k
	return h


func play(pairs: Pairs, hosts: Array, p, limit: float, nip := false) -> Dictionary:
	# Runs the pair to its end; what each showed, and what it saw on the way.
	var seen := {"a": [], "b": [], "lent": false, "props": 0, "hidden": false, "faces": {}, "jump": 0.0, "burst": false, "drift": 0.0, "did": []}
	var sc := DragonPairs.script_of(p.name)
	var t := 0.0
	var last := Vector2.INF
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
			if p.b.critter.cur != DragonPairs.CLIPS.get(p.name, "") and p in pairs.active:
				seen.lent_early = "%s at %.2f s" % [p.b.critter.cur, t]
			if sc.get("hinge", "") == "feet":
				# A rider is turned about its feet: they are where the clip has them, however far over it is.
				var feet: Vector2 = p.get_meta("holder").transform * Vector2(0, p.a.foot_drop)
				var ought := Vector2(p.a.critter.position.x - p.b.critter.position.x, p.a.y - p.b.y + p.a.foot_drop)
				seen.off_seat = maxf(seen.get("off_seat", 0.0), feet.distance_to(ought))
				seen.over = maxf(seen.get("over", 0.0), absf(float(p.get_meta("turn", 0.0))))
		if p.a.centre_off.length() > absf(seen.get("centre", Vector2.ZERO).x):
			seen.centre = p.a.centre_off
		seen.props = maxi(seen.props, p.get_meta("props", []).size())
		if p.b.critter.get("unseen"):
			seen.hidden = true
		if p.name == "dragon_ring" and p in pairs.active:
			if p.has_meta("nip"):
				p.set_meta("nip", nip)
			if p.a.critter.cur in ["twin-ring", "twin-bite", "twin-end"] and p.a.aura != null:
				seen.left_glow = maxf(p.a.aura.modulate.a, p.b.aura.front.modulate.a)
			# Drawn once on every frame: by its own window or by the other's.
			var both: bool = p.a.critter.pair_draw.has("far") and p.a.critter.pair_draw.far.visible
			if both == p.b.critter.sheet.visible:
				seen.twice = "%s at %.2f s" % [p.a.critter.cur, t]
		if p.a.critter.get("body") != null and p.a.critter.body.get_children().any(func(n): return n is DragonPairs.Fireworks):
			seen.burst = true
		if p.stage == "act" and p in pairs.active:
			seen.faces[p.b.critter.face_shown] = true
			var at := Vector2(p.a.critter.position.x, p.a.y)
			if not seen.has("side"):
				seen.side = signf(at.x - p.b.critter.position.x)
				seen.a_at = at
				seen.b_at = Vector2(p.b.critter.position.x, p.b.y)
			if last != Vector2.INF:
				seen.jump = maxf(seen.jump, at.distance_to(last))
			last = at
			if not sc.has("guest") and p.name != "dragon_mouse":     # the kitten pounces
				seen.drift = maxf(seen.drift, at.distance_to(seen.a_at))
			for pr in p.get_meta("props", []):
				# What it makes is inside the window it is drawn in (host.gd: the feet stand 50 px below the middle).
				if pr.gone or not is_instance_valid(pr.node):
					continue
				var by = pr.by
				var box: Array = Dragon.info().props[pr.name].box
				var k: float = p.b.critter.PART_SCALE * p.b.critter.critter_scale
				var z: float = pr.node.scale.y / p.b.critter.critter_scale * k
				var o: Vector2 = pr.node.position - Vector2(by.critter.position.x, by.world.floor_y)
				var r := Rect2(o + Vector2(float(box[0]) if pr.node.scale.x > 0 else -float(box[0]) - float(box[2]), float(box[1])) * z, Vector2(box[2], box[3]) * z)
				var half: float = float(Species.row(by.species).get("window", 240.0)) * 0.5
				if r.position.x < -half or r.end.x > half or r.end.y > half - 50.0 or r.position.y < -half - 50.0:
					seen.cut = "%s %s" % [pr.name, r]
		t += dt
	seen.t = t
	seen.b_end = Vector2(p.b.critter.position.x, p.b.y)
	return seen


func drawn_halves(pairs: Pairs) -> void:
	# The critters drawn anew with a half of their own (DragonPairs.DRAWN): it waits in its pose, plays every clip in order and by the dragon's
	# clock, never leaves its place (the panda shuffles 26 px up to the fire), turns as often as the half says, and the dragon does all it does with today's. Their drawings are not in git.
	for n in DragonPairs.DRAWN:
		var d: Array = DragonPairs.DRAWN[n]
		var folder := "res://art/drawn/%s/clips.json" % d[0]
		var there: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder)).clips if FileAccess.file_exists(folder) else {}
		if not d[2].all(func(c): return there.has(c)):
			print("  %s: the %s's own half is not checked, its drawings are not here" % [n, d[0]])
			continue
		var sc := DragonPairs.script_of(n)
		for face in [1, -1]:
			for from in [-220.0, 220.0]:
				var a := host(d[0], 1300.0 + from, 1, load("res://critters/%s_drawn.gd" % d[0]))
				var b := host("dragon", 1300.0, face)
				for i in 30:
					a.critter.tick(dt)
					b.critter.tick(dt)
				pairs.cool.clear()
				pairs._start(n, a, b, 1.0)
				var p = pairs.active[-1]
				var seen := play(pairs, [a, b], p, 90.0)
				var how := "%s (drawn, facing %d, from %d)" % [n, face, from]
				check(not p in pairs.active and p.stage == "act", "%s: they get together and it ends (%s, %.1f s)" % [how, p.stage, seen.t])
				var own: Array = seen.a.slice(maxi(0, seen.a.find(d[2][0]))).filter(func(c): return c in d[2])      # it may turn on its way there
				check(own == d[2], "%s: it plays its half in order (%s)" % [how, own])
				check(d[1] + "-rest" == seen.a[seen.a.find(d[2][0]) - 1], "%s: from the pose it waits in (%s)" % [how, seen.a.slice(0, seen.a.find(d[2][0]) + 1)])
				check(DragonPairs.CLIPS[n] in seen.b and seen.faces.size() == 1, "%s: the dragon does its own" % how)
				check(seen.drift <= 30.0 and seen.jump <= 45.0, "%s: it keeps its place (%.0f px) and never jumps (%.0f px)" % [how, seen.drift, seen.jump])
				check(seen.props == sc.get("props", []).size(), "%s: the props come (%d)" % [how, seen.props])
				for i in 90:                                      # the panda finishes getting up from the fire
					a.critter.tick(dt)
				check(not a.critter.paired and not b.critter.paired and a.critter.scene == "" and a.track.get_parent() == a.spin, "%s: both let go (%s)" % [how, a.critter.scene])
				a.queue_free()
				b.queue_free()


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
		check(not pick.is_empty() and pick[0] == "dragon_mouse", "a kitten and a dragon only ever do theirs (%s)" % [pick])
		if fails > 0:
			break
	check(pairs._pick("dragon", "dragon")[0] == "dragon_ring", "two dragons do their ring")
	check(pairs._pick("custom:x", "dragon").is_empty(), "a homemade critter and the dragon do nothing")

	# Each script says only what can be done: moves its partner has, props that are drawn, frames that are there.
	for n in DragonPairs.CLIPS:
		var sc := DragonPairs.script_of(n)
		check(not sc.is_empty(), "%s has a script" % n)
		check(Pairs.PAIRS[n][3] == [sc.partner], "%s: the script's partner is the pair's (%s)" % [n, sc.partner])
		var k = host(sc.partner, 100.0, 1)
		for d in sc.get("do", []):
			check(d[1].any(func(b): return b in ["doze", "wake", "face", "trot"] or k.critter.can_do(b)), "%s: the %s can do one of %s" % [n, sc.partner, d[1]])
		for d in sc.get("props", []):
			check(Dragon.info().props.has(d.name), "%s: there is a %s" % [n, d.name])
			for sh in d.show:
				check(int(sh[2]) < int(Dragon.info().props[d.name].frames), "%s: the %s has frame %d" % [n, d.name, sh[2]])
		k.queue_free()

	# Each pair, played through.
	for n in DragonPairs.CLIPS:
		var sc := DragonPairs.script_of(n)
		var who := str(sc.partner)
		for face in [1, -1]:
			var a := host(who, 1080.0, 1)
			var b := host("dragon", 1300.0, face)
			# Settle them first: the dragon rests on its cloud.
			for i in 30:
				a.critter.tick(dt)
				b.critter.tick(dt)
			pairs.cool.clear()
			pairs._start(n, a, b, 1.0)
			var p = pairs.active[-1]
			var seen := play(pairs, [a, b], p, 70.0)
			var kd = b.critter
			var clip: String = DragonPairs.CLIPS[n]
			if p.stage != "act" or seen.t >= 69.0:
				print("  %s face %d: stage %s, t %.1f, a.x %.0f a.y %.0f, dragon x %.0f y %.0f, gap %.0f, dy %.0f, a %s, b %s" % [n, face, p.stage, seen.t, a.critter.position.x, a.y, kd.position.x, b.y, p.gap, p.get_meta("dy", 0.0), seen.a, seen.b])
			check(not p in pairs.active, "%s (facing %d) ends (%.1f s)" % [n, face, seen.t])
			check(p.stage == "act", "%s: they got together (%s)" % [n, p.stage])
			check(clip in seen.b, "%s: the dragon plays %s (%s)" % [n, clip, seen.b])
			check(seen.faces.size() == 1 and seen.faces.has(face), "%s: the dragon never turns while they act (%s)" % [n, seen.faces.keys()])
			check(seen.get("side", 0.0) == float(face * int(sc.side)), "%s: the %s stood %s it" % [n, who, "in front of" if int(sc.side) > 0 else "behind"])
			if sc.get("lent", false):
				check(seen.lent, "%s: the %s is lent to the dragon's window" % [n, who])
				check(a.track.get_parent() == a.spin, "%s: and given back" % n)
				check(not seen.has("lent_early"), "%s: only while the clip plays, or it jumps in front of the dragon (%s)" % [n, seen.get("lent_early", "")])
			if sc.get("hinge", "") == "feet":
				check(seen.get("off_seat", 99.0) < 1.5 and seen.get("over", 0.0) > 150.0, "%s: the %s stays on the dragon's back right over the top (%.1f px off, %.0f degrees)" % [n, who, seen.get("off_seat", 99.0), seen.get("over", 0.0)])
			check(seen.props == sc.get("props", []).size(), "%s: its props come (%d of %d)" % [n, seen.props, sc.get("props", []).size()])
			check(not seen.has("cut"), "%s: nothing it makes is cut off by its window (%s)" % [n, seen.get("cut", "")])
			check(seen.drift <= 12.0, "%s: the %s holds its spot while they act (%.0f px)" % [n, who, seen.drift])
			check(seen.jump <= 45.0, "%s: the %s goes smoothly, never jumping (%.0f px in a frame)" % [n, who, seen.jump])
			check(seen.b_end.distance_to(seen.get("b_at", seen.b_end)) <= 2.0, "%s: the dragon ends where it began (%.0f px off)" % [n, seen.b_end.distance_to(seen.get("b_at", seen.b_end))])
			check(kd.path_scale == Vector2.ONE, "%s: and flies its own way again" % n)
			check(not a.critter.paired and not kd.paired, "%s: both let go" % n)
			a.queue_free()
			b.queue_free()
	drawn_halves(pairs)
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
	pairs.nipped.connect(func(_p): paid[0] += 1)
	for h in [a, b]:
		h.aura = Glow.new()
		h.add_child(h.aura)
		h.add_child(h.aura.front)
	# Without a nip they go once round the pearl; the time round with one is the nip's own.
	pairs.cool.clear()
	pairs._start("dragon_ring", a, b, 1.0)
	var p = pairs.active[-1]
	var seen := play(pairs, [a, b], p, 90.0)
	check(not p in pairs.active and paid[0] == 0, "the ring ends (%.1f s), and with no nip nothing is paid" % seen.t)
	check(seen.a.filter(func(c): return c.begins_with("twin")) == ["twin-up", "twin-ring", "twin-end"], "up, once round, and home (%s)" % [seen.a])
	for i in 60:
		a.critter.tick(dt)
		b.critter.tick(dt)
	DragonPairs.force_nip = true
	pairs.cool.clear()
	pairs._start("dragon_ring", a, b, 1.0)
	p = pairs.active[-1]
	seen = play(pairs, [a, b], p, 90.0, true)
	check(not p in pairs.active, "the ring ends (%.1f s)" % seen.t)
	for i in 60:
		a.critter.tick(dt)
		b.critter.tick(dt)
	for c in ["twin-up", "twin-bite", "twin-end"]:
		check(c in seen.a, "the walker plays %s (%s)" % [c, seen.a])
	check(seen.a[-1] == "sit" or seen.a[-1] == "walk", "and comes back down to its cloud (%s)" % seen.a[-1])
	check(seen.hidden and not b.critter.unseen, "the other's own picture hides while they circle, and shows after")
	check(not seen.has("twice"), "the other is drawn exactly once on every frame (%s)" % seen.get("twice", ""))
	check(seen.get("left_glow", 1.0) < 0.01 and a.aura.modulate.a == 1.0 and b.aura.front.modulate.a == 1.0,
		"no glow is left on the ground while they are up, and both are back after (%s)" % seen.get("left_glow"))
	check(seen.burst, "the pearl bursts into fireworks")
	check(paid[0] == 1, "a forced nip pays once (%d)" % paid[0])
	check(seen.has("centre") and signf(seen.centre.x) == signf(b.critter.position.x - a.critter.position.x) and a.centre_off == Vector2.ZERO,
		"the walker's window is set over the ring, towards the other, and back after (%s)" % [seen.get("centre")])
	check(a.critter.face_shown == -b.critter.face_shown, "they faced each other")
	var gap: float = absf(b.critter.position.x - a.critter.position.x)
	var want: float = DragonPairs._ring_sep(a.critter) * a.critter.px()
	check(absf(gap - want) <= a.critter.cycle_px / 3.0, "a ring's width apart, within a hop (%.0f px, %.0f wanted)" % [gap, want])
	check(a.critter.other == null and a.critter.self_off == Vector2.ZERO, "the walker draws only itself again")

	# The slowest dragon, from as far as they notice each other, on either side and facing either way, still gets there.
	for from in [-1, 1]:
		for face in [-1, 1]:
			var c := host("dragon", 1300.0 + from * Pairs.NEAR, face)
			var e := host("dragon", 1300.0, -face)
			c.critter.cruise = c.critter.speed_range.x
			for i in 30:
				c.critter.tick(dt)
				e.critter.tick(dt)
			pairs.cool.clear()
			pairs._start("dragon_ring", c, e, 1.0)
			var q = pairs.active[-1]
			var t := 0.0
			while t < 60.0 and q in pairs.active and q.stage == "approach":
				c.critter.tick(dt)
				e.critter.tick(dt)
				pairs._step(q, dt, 1.0)
				t += dt
			check(q.stage == "act", "the slowest dragon gets to the other (from %d, facing %d: %s after %.1f s)" % [from, face, q.stage, t])
			pairs._finish(q)
			c.queue_free()
			e.queue_free()

	print("DRAGON PAIRS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails > 0 else 0)
