extends SceneTree
## Headless checks for the critters drawn anew (critters/drawn.gd, docs/movement-in-game-plan.md step 1): every clip in
## art/drawn/<shape> unpacks and has a place for each picture, inside the critter's window; there is a clip for everything the
## species does and for its half of each scene; no change of pose is a cut (each clip starts on the pose the last one ended on)
## and nothing jumps, at 30, 60 and 10 frames a second; it keeps to its track, stops where it is sent, turns round in the turn
## clip, climbs up on to the ledge and down again; it hangs from its scruff in a hand and lands on its feet; two of them stand
## as far apart as their scene was drawn; what it wears goes with its head; and it asks no more of a frame than a puppet.
##
## It takes every folder there is in art/drawn, and finds the critter's own file by its species: nothing is listed here. What a critter
## must have is what the game asks of its species (species.gd, pairs.gd, its perk clothes), less its file's own TO_DRAW.
##
## The drawings are not in git until they are approved. Without them it checks nothing, and says so.
## Run: godot --headless --path godot --script res://drawn_test.gd [-- kitten rabbit_lop ...: only these]

const Species := preload("res://species.gd")
const Pairs := preload("res://pairs.gd")
const Wear := preload("res://wear.gd")

const PERKS := ["dance", "fly", "celebrate"]
const DT := 1.0 / 30.0

var fails := 0
var checks := 0
var Drawn                       # loaded, not preloaded: only the Admin build has it
var sp := ""                    # whose drawings are being looked at
var version := ""
var clips := {}


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 0.0
	var left_x := 100.0
	var right_x := 1800.0
	var look_at := Vector2.INF
	var host = null
	func mouse_local() -> Vector2:
		return look_at if look_at != Vector2.INF else Vector2(400, -200)


class Screen:
	var area := Rect2(0, 0, 1920, 1040)


class Host extends Node:
	# What a drawn critter and pairs.gd use of host.gd.
	var critter: Node2D
	var species := "kitten"
	var world: Node
	var spin: Node2D
	var track: Node2D
	var foot_drop := 50.0
	var size := 240
	var win = null
	var y := 900.0
	var zoom := 1.0
	var state := "live"
	var leaving := false
	var kind := "roam"
	var main = Screen.new()
	var edges := PackedFloat32Array([1920.0, 920.0, 1920.0, 920.0])
	var edges_ledge := 120.0
	func _edge_pose(s: float) -> Array:
		var d := fposmod(s, 5680.0)
		if d < 1920.0:
			return [Vector2(d, 1040), 0.0, false]
		d -= 1920.0
		if d < 920.0:
			return [Vector2(1920, 1040 - d), -PI * 0.5, false]
		d -= 920.0
		if d < 1920.0:
			return [Vector2(1920 - d, 120), 0.0, true]
		return [Vector2(0, 120 + d - 1920.0), PI * 0.5, false]
	func feet_on_screen() -> Vector2:
		return Vector2(critter.position.x, y)


func as_drawn(k) -> void:
	# In the version, or a visitor's colour, whose folder is being looked at.
	if k.has_method("set_variant"):
		k.set_variant(version)
	else:
		k.version = version


func host(id: String, x: float, face := 1, mode := "sit", script = null) -> Host:
	var h := Host.new()
	h.species = id
	h.world = World.new()
	h.world.host = h
	get_root().add_child(h)
	h.add_child(h.world)
	var row: Dictionary = Species.row(id)
	h.size = int(float(row.get("window", 240.0)) * h.zoom)
	var k = (script if script != null else row.script).new()
	k.species = id
	if script != null:
		as_drawn(k)
	k.idles = row.get("idles", [])
	h.spin = Node2D.new()
	h.track = Node2D.new()
	h.add_child(h.spin)
	h.spin.add_child(h.track)
	h.track.add_child(k)
	h.critter = k
	k.setup(h.world, x, face, mode)
	return h


func script_of(id: String):
	return load("res://critters/%s_drawn.gd" % id)


func new_one(_shape: String, x: float, face := 1, mode := "sit") -> Host:
	return host(sp, x, face, mode, script_of(sp))


func to_draw() -> Array:
	return script_of(sp).get_script_constant_map().get("TO_DRAW", [])


func halves() -> Array:
	# The halves of scenes the game may ask of it (pairs.gd): "sniff-a". The dragon's have scripts of their own.
	var out := ["bump-a", "bump-b"]
	for n in Pairs.PAIRS:
		var d: Array = Pairs.PAIRS[n]
		if "dragon" in d[3] or "dragon" in d[4]:
			continue
		for i in 2:
			if d[3 + i].is_empty() or sp in d[3 + i]:
				out.append(n + ["-a", "-b"][i])
	return out


func has_half(s: String) -> bool:
	return clips.has(s) or ["-in", "-loop", "-out"].all(func(e): return clips.has(s + e))


func _initialize() -> void:
	await process_frame
	var only := OS.get_cmdline_user_args()
	if not DirAccess.dir_exists_absolute("res://art/drawn") or DirAccess.get_directories_at("res://art/drawn").is_empty():
		print("drawn_test: NOTHING CHECKED. The new drawings (art/drawn) are not here: they are not in git until they are approved. 0 checks")
		quit(0)
		return
	Drawn = load("res://critters/drawn.gd")
	for shape in DirAccess.get_directories_at("res://art/drawn"):
		if shape.ends_with("_old_heads") or (not only.is_empty() and not shape in only):      # the first is a copy to compare with (admin.gd)
			continue
		clips = Drawn.about(shape).clips
		sp = Drawn.about(shape).species
		if not ResourceLoader.exists("res://critters/%s_drawn.gd" % sp):
			check(false, "%s: there is a critters/%s_drawn.gd" % [shape, sp])
			continue
		version = ""
		var shapes: Dictionary = script_of(sp).get_script_constant_map().get("SHAPES", {})
		for v in shapes:
			if shapes[v] == shape:
				version = v
		var sizes := ["1.5", "2"].filter(func(z): return DirAccess.dir_exists_absolute("%s/%s/x%s" % [Drawn.DIR, shape, z]))      # a build may carry one
		check(not sizes.is_empty(), "%s: there are pictures of it" % shape)
		for size in sizes:
			pictures(shape, size)
		moves(shape)
		life(shape)
		places(shape)
		new_mind(shape)
		perks(shape)
		book(shape)
		hand(shape)
		round_the_screen(shape)
		scenes(shape)
		beside_a_small_one(shape)
		endings(shape)
		with_the_dragon(shape)
		broken_off(shape)
		clothes(shape)
		kept(shape)
		cost(shape)
	undrawn()
	print("drawn_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)


# --- The files -----------------------------------------------------------------------

func undrawn() -> void:
	# A version with no new drawings yet comes as it is today, not looking like the common one.
	var was = Species.swapped.duplicate()
	var new_script = script_of("kitten")
	Species.swapped["kitten"] = Species.DATA.kitten.merged({"script": new_script, "undrawn": ["snow"]}, true)
	check(Species.script_for("kitten", "snow") == Species.DATA.kitten.script, "a version that is not drawn yet is today's")
	check(Species.script_for("kitten", "calico") == new_script and Species.script_for("kitten", "") == new_script, "a version that is drawn is the new one")
	Species.swapped = was


func room() -> Rect2:
	# host.gd: the window is 240 px, or what its row says, the feet 50 below its middle.
	var wide: float = script_of(sp).get_script_constant_map().get("ROW", {}).get("window", 240.0)
	return Rect2(-wide / 2.0, -wide / 2.0 - 50.0, wide, wide)


func up_at(d: Dictionary, c: String, i: int) -> float:
	# How far off the ground picture i of a clip is, px: its own way up, and what it took to get there. On a wall the window goes with it.
	var q: Dictionary = d.clips[c]
	if "wall" in [q.start, q.end]:
		return 0.0
	var b: String = c.trim_suffix("-loop").trim_suffix("-out")
	var before: float = d.clips[b + "-in"].way.y if not c.ends_with("-in") and d.clips.has(b + "-in") else 0.0
	return (before + (q.path[i * 2 + 1] if not q.path.is_empty() else 0.0)) * float(d.px)


func pictures(shape: String, size: String) -> void:
	Drawn.size = size
	var d: Dictionary = Drawn.about(shape)
	var k := float(d.px) * float(size)
	# Each pack is as long as its index says. A folder mixed from two exports is not, and it draws scraps.
	var folder := "%s/%s/x%s" % [Drawn.DIR, shape, size]
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder + "/index.json"))
	var mixed := []
	for part in [["", index.clips], ["wear-", index.wear]]:
		for n in part[1]:
			var ends := 0
			for i in range(0, part[1][n].strips.size(), 4):
				ends = maxi(ends, int(part[1][n].strips[i] + part[1][n].strips[i + 1]))
			var at: String = Drawn._kept(shape, part[0] + n)      # with another critter's, if theirs is the same
			var pack := FileAccess.open("%s/%s/x%s/%s.bin" % [Drawn.DIR, at.get_slice("/", 0), size, at.get_slice("/", 1)], FileAccess.READ)
			if pack == null or pack.get_length() != ends:
				mixed.append(part[0] + n)
	check(mixed.is_empty(), "%s x%s: every pack is the one its index was written for (not %s)" % [shape, size, ", ".join(mixed)])
	Drawn.unpacked = [0, 0, 0]
	var slow := 0
	for c in d.clips:
		var q: Dictionary = d.clips[c]
		var f: Dictionary = Drawn.file(shape, c)
		var n: int = q.ticks.size()
		check(not f.is_empty() and f.at.size() == n * 6, "%s x%s %s: a place for each of its %d pictures" % [shape, size, c, n])
		if f.is_empty():
			continue
		check(f.strips[0] == d.looks.size() * 1024, "%s x%s %s: a table of colours for each look" % [shape, size, c])
		var bad := 0
		for i in f.strips.size() / 4:
			var t: ImageTexture
			var took := 1 << 40
			for go in 3:                           # this PC may be busy with something else: the best of three
				var was: int = Drawn.unpacked[1]
				t = Drawn.strip(f, i)
				took = mini(took, Drawn.unpacked[1] - was)
				if took < 20000:
					break
				f.up.erase(i)
			slow = maxi(slow, took)
			bad += int(t == null or t.get_width() != f.strips[i * 4 + 2] or t.get_height() != f.strips[i * 4 + 3])
		check(bad == 0, "%s x%s %s: every strip unpacks (%d do not)" % [shape, size, c, bad])
		var out := 0
		var seen := Rect2()
		for row in [f.at, f.over]:
			for i in range(0, row.size(), 6):
				if row[i + 2] == 0:
					out += int(row == f.at and c != "dive")      # the otter is under water for some of it
					continue
				var s: int = row[i] * 4
				out += int(s >= f.strips.size() or row[i + 1] + row[i + 2] > f.strips[s + 2] or row[i + 3] > f.strips[s + 3])
				var there := Rect2(row[i + 4], row[i + 5] - up_at(d, c, i / 6) * float(size), row[i + 2], row[i + 3])
				seen = seen.merge(there) if seen.has_area() else there
		check(out == 0, "%s x%s %s: every picture is on its strip" % [shape, size, c])
		var px := Rect2(seen.position / float(size), seen.size / float(size))
		check(room().encloses(px), "%s x%s %s: stays inside its window (%s)" % [shape, size, c, px])
		for key in [["head", 7], ["crown", 2], ["scruff", 2], ["eyes", 6]]:
			check(q[key[0]].size() == n * key[1], "%s %s: where its %s is in each picture" % [shape, c, key[0]])
		check(q.path.is_empty() or q.path.size() == n * 2, "%s %s: its way along, picture by picture" % [shape, c])
	check(slow < 20000, "%s x%s: the longest strip took %.2f ms to unpack" % [shape, size, slow / 1000.0])
	print("  %s x%s: %s" % [shape, size, Drawn.times()])


func moves(shape: String) -> void:
	var d: Dictionary = Drawn.about(shape)
	check(int(d.format) == Drawn.FORMAT, "%s: in format %d" % [shape, Drawn.FORMAT])
	for g in script_of(sp).get_script_constant_map().get("SPEEDS", {}):      # another way of walking: it can be got into, and out of
		check(d.clips.has(g) and d.steps.stand.has(d.clips[g].start) and d.steps[Drawn.ends_on(d.clips[g].end)].has("stand"), "%s: a way into %s and out of it" % [shape, g])
	var poses: Array = ["stand", "sit", "nap"] + (["loaf"] if d.clips.has("loaf-rest") else []) + (["walk"] if d.clips.walk.start == null else [])
	for p in poses + ["wall", "held", "air"]:
		check(d.clips.has(d.rests[p]), "%s: a clip for being at %s" % [shape, p])
	for from in poses + ["held", "air"]:
		for to in poses:
			check(from == to or d.steps[from].has(to), "%s: a way from %s to %s" % [shape, from, to])
	for j in d.joins + ["let-go", "land", "turn", "pickup", "wall-on", "wall-off", "look_at_cursor"]:
		check(d.clips.has(j), "%s: the join %s" % [shape, j])
	for s in halves().filter(func(q): return has_half(q) and not q.begins_with("bump")):
		var from = d.clips[s if d.clips.has(s) else s + "-in"].start
		check(d.rests.has(from) and d.clips.has(d.rests[from]), "%s %s: there is a rest to wait in before it (%s)" % [shape, s, from])
	var ends := {}
	for c in d.clips:
		ends[d.clips[c].start] = true
	for c in d.clips:
		var e = d.clips[c].end
		check(e == null or ends.has(Drawn.ends_on(e)), "%s %s: ends on a pose another clip starts on (%s)" % [shape, c, e])
	var k = new_one(shape, 900.0).critter
	for b in Species.row(sp).idles + ["hello", "dizzy", "tickle"]:
		check((b == "nap" or d.clips.has(b)) != (b in to_draw()), "%s: %s is drawn, or on TO_DRAW" % [shape, b])
		check(k.can_do(b) != (b in to_draw()), "%s: it can %s" % [shape, b])
	for s in halves():
		check(has_half(s) != (s in to_draw()), "%s: its half of a scene, %s, is drawn, or on TO_DRAW" % [shape, s])
	k.perk_moves = PERKS + ["juggle"]
	for b in PERKS:
		check(k.can_do(b) == not (b in to_draw()), "%s: its hat brings %s, if it is drawn" % [shape, b])
	check(not k.can_do("juggle"), "%s: does not try a move that is not drawn" % shape)
	if not to_draw().is_empty():
		print("  %s STILL TO DRAW before players get it: %s" % [shape, ", ".join(to_draw())])
	k.get_parent().free()


# --- Living ------------------------------------------------------------------------------

func head_at(k) -> Vector2:
	# Its head on the screen, px.
	return k.position + Vector2(k.head.position.x * k.scale.x, k.head.position.y)


func watch(h: Host, dt: float, was: Dictionary, what: String, seen: Dictionary) -> void:
	# One tick; no cut from one clip to another, and no jump.
	var k = h.critter
	k.tick(dt)
	var d: Dictionary = k.info
	var ticks := maxf(1.0, dt * 30.0)
	if not was.is_empty():
		if was.cur != k.cur and dt <= DT + 0.001:
			var a = d.clips[was.cur].end
			var b = d.clips[k.cur].start
			var pa: String = "walk" if a == null and was.cur != "look_at_cursor" else "sit" if a == null else Drawn.ends_on(a)
			var pb: String = "walk" if b == null and k.cur != "look_at_cursor" else "sit" if b == null else b
			if pa != pb and not seen.cuts.has(was.cur + " > " + k.cur):
				seen.cuts[was.cur + " > " + k.cur] = what
			seen.joins[k.cur] = true
			# The two pictures meet: the head is where it was, within what a frame of either moves it.
			var gap: float = head_at(k).distance_to(was.head)
			if gap > 9.5 * ticks:      # the quickest walker, breaking off a bound, steps 9.1
				seen.jumps["%s > %s: head %.1f px" % [was.cur, k.cur, gap]] = what
		var went: float = absf(k.position.x - was.x)
		if went > 16.0 * ticks:
			seen.jumps["%s: %.1f px in a frame" % [k.cur, went]] = what
	was.merge({"cur": k.cur, "x": k.position.x, "head": head_at(k)}, true)


func say(shape: String, seen: Dictionary, what: String) -> void:
	check(seen.cuts.is_empty(), "%s: %s, no change of pose is a cut (%s)" % [shape, what, seen.cuts])
	check(seen.jumps.is_empty(), "%s: %s, nothing jumps (%s)" % [shape, what, seen.jumps])


func life(shape: String) -> void:
	# Half an hour of its ordinary life, busier than on a desk: every move, sent off again as soon as it is done.
	var seen := {"cuts": {}, "jumps": {}, "joins": {}}
	var acts := {}
	for rate in [30.0, 60.0, 10.0]:
		var h := new_one(shape, 900.0, 1, "walk")
		var k = h.critter
		k.perk_moves = PERKS
		k.rng.seed = 7
		seed(7)
		var was := {}
		var idle := 0.0
		var low := INF
		var high := -INF
		for i in int(rate * (1200 if rate == 30.0 else 300)):
			watch(h, 1.0 / rate, was, "%d a second" % rate, seen)
			low = minf(low, k.position.x)
			high = maxf(high, k.position.x)
			idle += 1.0 / rate
			if idle > 6.0 and k.can_start_behaviour():
				idle = 0.0
				var can: Array = (k.idles + PERKS + ["hello", "dizzy", "tickle"]).filter(func(b): return k.can_do(b))
				var b: String = can.pick_random()
				k.start_behaviour(b, 5.0)
				acts[b] = true
			if k.act != "" and k.cur == k.act:
				idle = 0.0
		check(low > 40.0 and high < 1860.0, "%s at %d a second: keeps to its track (%.0f to %.0f)" % [shape, rate, low, high])
		h.free()
	say(shape, seen, "living")
	for b in Species.row(sp).idles.filter(func(q): return not (q in to_draw())) + PERKS.filter(func(q): return not (q in to_draw())):
		check(acts.has(b), "%s: did %s in that time" % [shape, b])
	for j in ["turn", "walk-start", "walk-stop", "sit-down", "stand-up", "lie-down", "loaf-up", "fall-asleep", "wake"].filter(func(q): return clips.has(q) and (q != "loaf-up" or clips.wake.end == "loaf")):      # one that wakes on its feet seldom gets up from a loaf
		check(seen.joins.has(j), "%s: played %s on the way" % [shape, j])


func places(shape: String) -> void:
	# Sent somewhere it stops there, facing the way it is asked to.
	seed(3)
	for to in [300.0, 860.0, 925.0, 1000.0, 1500.0]:
		for face in [1, -1]:
			var h := new_one(shape, 900.0)
			var k = h.critter
			var t := 0.0
			while not k.head_for(to, face) and t < 40.0:
				k.tick(DT)
				t += DT
			check(t < 40.0 and absf(k.position.x - to) <= k.CLOSE and k.face_shown == face and k.cur == "stand-rest",
				"%s: sent to %d facing %d, is at %.1f facing %d after %.1f s" % [shape, to, face, k.position.x, k.face_shown, t])
			h.free()
	# Wanted sitting, and facing back the way it came: it turns round and then sits down, once.
	for to in [600.0, 1200.0]:
		var h := new_one(shape, 900.0)
		var k = h.critter
		k.arrive = "sit-rest"
		var face := 1 if to < 900.0 else -1
		var played := []
		var t := 0.0
		while not k.head_for(to, face) and t < 40.0:
			k.tick(DT)
			t += DT
			if played.is_empty() or played[-1] != k.cur:
				played.append(k.cur)
		check(t < 40.0 and played.count("sit-down") == 1 and k.cur == "sit-rest" and k.face_shown == face,
			"%s: sent to sit at %d facing back, it sits down once (%s)" % [shape, to, played])
		h.free()
	# Already on its way when it is sent the other way.
	for face in [1, -1]:
		var a := new_one(shape, 900.0, 1, "walk")
		var on := 0.0
		while a.critter.position.x < 1000.0 and on < 20.0:
			a.critter.tick(DT)
			on += DT
		var from: float = a.critter.position.x
		var far := from
		var took := 0.0
		while not a.critter.head_for(400.0, face) and took < 60.0:
			a.critter.tick(DT)
			far = maxf(far, a.critter.position.x)
			took += DT
		check(took < 60.0 and absf(a.critter.position.x - 400.0) <= a.critter.CLOSE and a.critter.face_shown == face and far < from + 200.0,
			"%s: walking away, sent back to 400 facing %d, is at %.0f facing %d after %.1f s, %.0f px further on first" % [shape, face, a.critter.position.x, a.critter.face_shown, took, far - from])
		a.free()
	# Asleep when told to, and up again.
	var s := new_one(shape, 900.0, 1, "walk")
	s.critter.go_to_sleep()
	for i in 450:
		s.critter.tick(DT)
	var slept: String = s.critter.cur
	check(asleep(s.critter) and s.critter.is_napping(), "%s: told to sleep, it naps (%s)" % [shape, s.critter.cur])
	s.critter.wake_up()
	for i in 200:
		s.critter.tick(DT)
	check(s.critter.cur != slept and not s.critter.is_napping(), "%s: and wakes" % shape)
	# A coat with a patch on one side keeps it there.
	for l in s.critter.info.looks.filter(func(q): return q.ends_with("-other")):
		s.critter.version = l.trim_suffix("-other")
		s.critter.face_shown = 1
		var a: int = s.critter.look_row()
		s.critter.face_shown = -1
		check(a != s.critter.look_row(), "%s: the %s is drawn from its other side when it faces left" % [shape, s.critter.version])
	s.free()


func asleep(k) -> bool:
	# In its nap, or in some way of its own to sleep (the rabbit's flop), or the duckling's dream in it; lying down awake is neither.
	return k.dozing and k.cur != "loaf-rest" and (k.cur in k.info.rests.values() or k.cur == "nap_dream")


func new_mind(shape: String) -> void:
	# Told to do something else part-way through a move, it finishes that move and does the new one. It never sticks.
	for b in new_one(shape, 900.0).critter.idles + PERKS + ["tickle"]:
		if b == "nap":
			continue
		for then in ["sit_and_look", "nap", "walk"]:
			var h := new_one(shape, 900.0)
			var k = h.critter
			k.perk_moves = PERKS
			if not k.has_clip(b) or not k.can_do(b):
				h.free()
				continue
			k.start_behaviour(b, 1.0)
			var t := 0.0
			while k.cur != b and t < 4.0:
				k.tick(DT)
				t += DT
			for i in 10:
				k.tick(DT)
			k.act = ""
			if then == "walk":
				k._go_walk()
				k.mode_left = INF
			else:
				k.start_behaviour(then, 8.0)
			var want: String = k.pace if then == "walk" else then
			var most: float = k.info.clips[b].len + 16.0      # a turtle puts its head out again, turns round and lies down first
			t = 0.0
			var there := func(): return asleep(k) if then == "nap" else k.cur == want
			while not there.call() and t < most:
				k.tick(DT)
				t += DT
			check(there.call(), "%s: %s in the middle of %s comes after it (%.1f s on: %s)" % [shape, then, b, t, k.cur])
			h.free()


func perks(shape: String) -> void:
	# What its hat brings. It takes off, stays up as long as it flies, and comes down to where it stood; a dance is a few rounds.
	for b in PERKS.filter(func(q): return not (q in to_draw())):
		for size in [1.0, 0.6]:
			var h := new_one(shape, 900.0)
			var k = h.critter
			k.zoom = size
			k.start_behaviour(b, 4.0)
			var t := 0.0
			var on := 0.0
			var top := 0.0
			var low := INF
			while (k.act != "" or k.cur != "sit-rest" and k.cur != "stand-rest" and k.cur != "walk") and t < 20.0:
				k.tick(DT)
				t += DT
				top = maxf(top, k.lift)
				if k.cur == b:
					on += DT
					low = minf(low, k.lift)
			check(t < 20.0 and absf(k.lift) < 0.01, "%s: %s ends on the ground (%.1f px up after %.1f s)" % [shape, b, k.lift, t])
			if k._goes_round(b):
				check(on >= 3.9 and on <= 6.1, "%s: %s goes on for %.1f s" % [shape, b, on])
			if b == "fly":
				check(low >= 40.0 * size and top <= 52.0 * size, "%s: flies %.0f to %.0f px up at %.1f size" % [shape, low, top, size])
			if b == "celebrate":
				check(top >= 36.0 * size, "%s: its biggest jump, %.0f px at %.1f size" % [shape, top, size])
			k.zoom = 1.0          # every critter's: put it back
			h.free()
	if "fly" in to_draw():
		return
	# Caught out of the air, it is back on the ground when it is put down.
	var c := new_one(shape, 900.0)
	c.critter.start_behaviour("fly", 4.0)
	for i in 300:
		c.critter.tick(DT)
		if c.critter.cur == "fly":
			break
	var up: float = c.critter.lift
	c.critter.held = true
	for i in 30:
		c.critter.tick(DT)
	c.critter.held = false
	for i in 90:
		c.critter.tick(DT)
	check(up > 40.0 and absf(c.critter.lift) < 0.01, "%s: caught at %.0f px up and put down, it is at %.1f" % [shape, up, c.critter.lift])
	c.free()


func book(shape: String) -> void:
	# The Behaviour Book hears of a move played to its end (book_watch.gd): once, and not one cut short or inside a scene.
	for b in new_one(shape, 900.0).critter.idles:
		for how in ["played", "picked up", "in a scene"]:
			var h := new_one(shape, 900.0)
			var k = h.critter
			if not k.can_do(b):
				h.free()
				continue
			var heard := []
			k.behaviour_done.connect(func(m): heard.append(m))
			k.paired = how == "in a scene"
			k.start_behaviour(b, 6.0)
			var t := 0.0
			while (k.act != "" or k.mode == "loaf" or t < 1.0) and t < 40.0 and heard.is_empty():
				k.tick(DT)
				t += DT
				if how == "picked up" and (asleep(k) if b == "nap" else k.cur == b):
					h.state = "held"
					k.held = true
			check(heard == ([b] if how == "played" else []), "%s: %s, %s: the book hears %s" % [shape, b, how, heard])
			h.free()


func hand(shape: String) -> void:
	for from in ["sit", "walk", "loaf"]:
		var h := new_one(shape, 900.0, 1, from)
		var k = h.critter
		for i in 20:
			k.tick(DT)
		h.state = "held"
		k.held = true
		k.tick(DT)
		check(k.cur == "pickup", "%s: picked up from %s at once (%s)" % [shape, from, k.cur])
		for i in 60:
			k.tick(DT)
		check(k.cur == "held", "%s: then hangs (%s)" % [shape, k.cur])
		var f: Vector2 = k.held_from()
		check(f.y > 12.0 and f.y < 80.0 and absf(f.x) < 25.0, "%s: by its scruff, feet below the hand (%s)" % [shape, f])
		h.state = "sliding"
		for i in 25:
			k.tick(DT)
		check(k.cur == "air", "%s: thrown, it is in the air (%s)" % [shape, k.cur])
		h.state = "live"
		k.held = false
		k.position.x = 1400.0                    # put down somewhere else
		k.start_behaviour("dizzy", 3.0)
		var went := []
		for i in 240:
			k.tick(DT)
			if i == 60:
				check(absf(k.position.x - 1400.0) < 40.0, "%s: stays where it is put down (%.0f)" % [shape, k.position.x])
			if went.is_empty() or went[-1] != k.cur:
				went.append(k.cur)
		check(went.find("land") >= 0 and went.find("dizzy") > went.find("land"), "%s: lands, then is dizzy (%s)" % [shape, went])
		h.free()


func round_the_screen(shape: String) -> void:
	for way in [1, -1]:
		var h := new_one(shape, 960.0)
		h.kind = "perimeter"
		h.world.left_x = -INF
		h.world.right_x = INF
		var k = h.critter
		k._go_walk()
		k.facing = way
		k.want_facing = way
		k.face_shown = way
		var last := Vector2.INF
		var jump := 0.0
		var where := ""
		var saw := {}
		var seen := {"cuts": {}, "jumps": {}, "joins": {}}
		var was := {}
		var low := -INF
		var turned := false
		for i in 30 * 260:
			k.mode_left = INF
			watch(h, DT, was, "round the screen", seen)
			var p: Array = k.edge_place(h._edge_pose(k.position.x))
			saw[k.cur + (" up" if not k.wall.is_empty() and k.wall.up else " down" if not k.wall.is_empty() else "")] = true
			turned = turned or absf(p[1]) > 0.0
			if last != Vector2.INF and p[0].distance_to(last) > jump:
				jump = p[0].distance_to(last)
				where = "%s at %s" % [k.cur, p[0]]
			last = p[0]
			low = maxf(low, p[0].y)
		check(seen.cuts.is_empty(), "%s: round the screen, no change of pose is a cut (%s)" % [shape, seen.cuts])
		check(jump < 12.0, "%s round the screen, %d: never jumps (%.1f px, %s)" % [shape, way, jump, where])
		check(saw.has("climb up") and (saw.has("climb down") or saw.has("climb-down down")) and saw.has("land up") and saw.has("land down") and saw.has("turn"), "%s: up one side and down the other (%s)" % [shape, saw.keys()])
		check(absf(low - 1040.0) < 1.0 and not turned, "%s: feet on the floor and the ledge, never on its side" % shape)
		h.free()
	for x in [2300.0, 5000.0]:
		var h := Host.new()
		h.kind = "perimeter"
		h.world = World.new()
		h.world.host = h
		h.world.left_x = -INF
		h.world.right_x = INF
		get_root().add_child(h)
		h.add_child(h.world)
		var k = script_of(sp).new()
		as_drawn(k)
		h.critter = k
		h.add_child(k)
		k.setup(h.world, x, 1, "walk")
		check(k.cur in ["climb", "climb-down"] and k.climbing, "%s: put on a wall, it climbs from the start (%s)" % [shape, k.cur])
		h.free()


# --- Two together ---------------------------------------------------------------------------

func broken_off(shape: String) -> void:
	# A scene that ends in the middle, for whatever reason: both go on with their lives, by the way out they have.
	for n in Pairs.PAIRS:
		if not (has_half(n + "-a") and has_half(n + "-b")):
			continue
		for at in [0.3, 1.0, 2.0]:
			seed(5)
			var pairs := Pairs.new()
			var hs := [new_one(shape, 1200.0), new_one(shape, 1000.0)]
			pairs._start(n, hs[0], hs[1], 1.0)
			var p = pairs.active[0]
			var seen := {"cuts": {}, "jumps": {}, "joins": {}}
			var was := [{}, {}]
			var t := 0.0
			var acted := 0.0
			while acted < at and t < 40.0:
				for i in 2:
					watch(hs[i], DT, was[i], n, seen)
				pairs._step(p, DT, 1.0)
				t += DT
				acted += DT if p.stage == "act" else 0.0
			pairs._finish(p)
			for i in 400:
				for j in 2:
					watch(hs[j], DT, was[j], n + ", broken off", seen)
			say(shape, seen, "%s broken off after %.1f s" % [n, at])
			for h in hs:
				check(h.critter.scene == "" and h.critter.has_clip(h.critter.cur), "%s: %s broken off after %.1f s, it goes on (%s)" % [shape, n, at, h.critter.cur])
				h.free()


func scenes(shape: String) -> void:
	for s in halves():
		var n: String = s.trim_suffix("-a").trim_suffix("-b")
		var both := has_half(n + "-a") and has_half(n + "-b")
		if n == "bump" or not has_half(s) or (s.ends_with("-b") and both):
			continue
		var mine_a: bool = s.ends_with("-a")          # its half is A's: the one that walks over
		var others: Array = Pairs.PAIRS[n][4 if mine_a else 3]
		var other: String = sp if both else others[0] if not others.is_empty() else "kitten" if sp != "kitten" else "rabbit"
		for side in [-1, 1]:
			seed(5)
			var pairs := Pairs.new()
			var a := new_one(shape, 1000.0 + side * 260.0) if both or mine_a else host(other, 1000.0 + side * 260.0)
			var b := new_one(shape, 1000.0) if both or not mine_a else host(other, 1000.0)
			for h in [a, b]:
				h.critter.mode_left = INF
			var pages := []
			pairs.seen.connect(func(page, _a, _b, _p): pages.append(page))
			pairs._start(n, a, b, 1.0)
			var p = pairs.active[0]
			var seen := {"cuts": {}, "jumps": {}, "joins": {}}
			var was := [{}, {}]
			var apart := 0.0
			var t := 0.0
			var acted := 0.0
			while p in pairs.active and t < 60.0:
				for i in 2:
					var h: Host = [a, b][i]
					if h.critter.has_method("pair_act"):
						watch(h, DT, was[i], n, seen)
					else:
						h.critter.tick(DT)
				pairs._step(p, DT, 1.0)
				t += DT
				if p.stage == "act" and p in pairs.active:
					acted += DT
					if acted < DT * 1.5:
						apart = absf(a.critter.position.x + (a.critter.slip if both or mine_a else 0.0) - b.critter.position.x)
			check(pages == [n], "%s %s: the book hears of the scene once (%s)" % [shape, n, pages])
			check(acted > 1.0, "%s %s, side %d: they get to it (%.1f s, %s)" % [shape, n, side, t, p.stage])
			if both:
				var u: float = a.critter.unit()
				var d: Dictionary = a.critter.info.clips
				var ought: float = (d[a.critter._first(a.critter.half_name(p))].reach + d[b.critter._first(b.critter.half_name(p))].reach) * u - Drawn.NEARER.get("%s %s %s" % [n, sp, sp], 0.0)
				check(absf(apart - ought) < 0.6, "%s %s: %.1f px apart, drawn for %.1f" % [shape, n, apart, ought])
			for i in 90:
				for j in 2:
					if [a, b][j].critter.has_method("pair_act"):
						watch([a, b][j], DT, was[j], n + ", after", seen)
			say(shape, seen, n)
			for h in [a, b]:
				if h.critter.has_method("pair_act"):
					check(h.critter.scene == "" and h.critter.partner == null, "%s %s: over, and it goes its way" % [shape, n])
				h.free()


func beside_a_small_one(shape: String) -> void:
	# A half drawn for the hedgehog, "sniff-a-low", is played with it and with nobody else.
	if not Drawn.have("hedgehog") or not has_half("sniff-a"):
		return
	for small in ["hedgehog", "kitten"]:
		if not Drawn.have(small):
			continue
		var a := new_one(shape, 1260.0)
		var b := host(small, 1000.0, 1, "sit", script_of(small))
		var had: bool = clips.has("sniff-a-low")
		var file := "%s/x%s/sniff-a-low" % [a.critter.shape, Drawn.size]
		if not had:                                # a stand-in: its ordinary half under that name
			a.critter.info.clips["sniff-a-low"] = a.critter.info.clips["sniff-a"]
			Drawn._files[file] = Drawn.file(a.critter.shape, "sniff-a")
		var pairs := Pairs.new()
		pairs.logs = false
		pairs._start("sniff", a, b, 1.0)
		var want: String = "sniff-a-low" if small == "hedgehog" else "sniff-a"
		var played := {}
		var t := 0.0
		while not pairs.active.is_empty() and t < 60.0:
			for h in [a, b]:
				h.critter.tick(DT)
			pairs.tick(DT, [], 1.0, true)
			played[a.critter.cur] = true
			t += DT
		check(played.has(want) and played.keys().filter(func(q): return q.begins_with("sniff")) == [want], "%s: with a %s it plays %s (%s)" % [shape, small, want, played.keys()])
		if not had:
			a.critter.info.clips.erase("sniff-a-low")
			Drawn._files.erase(file)
		a.free()
		b.free()


func endings(shape: String) -> void:
	# What each does once a scene is over (pairs.gd AFTER), and the chase after a play bow.
	for n in Pairs.AFTER:
		var kinds := [Pairs.PAIRS[n][3][0], Pairs.PAIRS[n][4][0]]
		if not sp in kinds or not kinds.all(func(q): return Drawn.have(q)):
			continue
		var pairs := Pairs.new()
		pairs.logs = false
		var hs := []
		for i in 2:
			hs.append(new_one(shape, 1260.0 - i * 260.0) if kinds[i] == sp else host(kinds[i], 1260.0 - i * 260.0, 1, "sit", script_of(kinds[i])))
			hs[i].critter.mode_left = INF
		seed(5)
		pairs._start(n, hs[0], hs[1], 1.0)
		var t := 0.0
		var over := 0.0
		var did := [{}, {}]
		while over < 12.0 and t < 60.0:
			for h in hs:
				h.critter.tick(DT)
			pairs.tick(DT, [], 1.0, true)
			t += DT
			if pairs.active.is_empty():
				over += DT
				for i in 2:
					var k = hs[i].critter
					if not did[i].has(k.cur):
						did[i][k.cur] = k.face_shown == signi(int(hs[1 - i].critter.position.x - k.position.x))
		for m in Pairs.AFTER[n]:
			var i := 0 if m[0] == "a" else 1
			check(did[i].has(m[2]), "%s %s: afterwards the %s has its %s (%s)" % [shape, n, kinds[i], m[2], did[i].keys()])
			check(not m[3] or did[i].get(m[2], false), "%s %s: and looks at the other" % [shape, n])
		check(pairs.afters.is_empty(), "%s %s: nothing left to do" % [shape, n])
		for h in hs:
			h.free()
	if not has_half("play_bow-a") or not has_half("play_bow-b"):
		return
	var pairs := Pairs.new()
	pairs.logs = false
	var a := new_one(shape, 1260.0)
	var b := new_one(shape, 1000.0)
	pairs._start("play_bow", a, b, 1.0)
	var seeds := range(50).filter(func(q): pairs.rng.seed = q; return pairs.rng.randf() < Pairs.CHASE[2])
	var t := 0.0
	var near := INF
	var from := INF
	var nosed := false
	var close := 50.0
	while t < 40.0 and not nosed:
		a.critter.tick(DT)
		b.critter.tick(DT)
		var bowing: bool = pairs.active.any(func(q): return q.name == "play_bow")
		if bowing and pairs.active[0].t >= pairs.active[0].length - DT * 1.5:
			pairs.rng.seed = seeds[0]        # one that ends in a chase
		pairs.tick(DT, [], 1.0, true)
		t += DT
		if not bowing:
			from = minf(from, a.critter.position.x)
			near = minf(near, a.critter.position.x - b.critter.position.x)
			for q in pairs.active.filter(func(o): return o.name == "sniff"):
				close = minf(close, q.gap - a.critter.CLOSE - 2.0)      # as near as it may stop to sniff the other
				nosed = q.stage == "act"
	check(nosed, "%s: a chase after the bow ends nose to nose" % shape)
	check(a.critter.position.x > from + 20.0 and near > close, "%s: it was a chase, and it never ran into the other (%.0f to %.0f, %.0f px)" % [shape, from, a.critter.position.x, near])
	a.free()
	b.free()


func with_the_dragon(shape: String) -> void:
	# A part drawn for one of the dragon's scenes lasts as long as the scene; and the kitten comes down on the smoke mouse as it goes up.
	for c in clips.keys().filter(func(q): return q.begins_with("dragon_")):
		var n: String = c.trim_suffix("-a")
		var room: float = Pairs.DragonPairs.clip_seconds(n) + float(Pairs.DragonPairs.script_of(n).after)
		check(clips[c].len <= room + 0.02 and clips[c].len > room - 0.5, "%s %s: %.1f s, and the dragon's scene is %.1f" % [shape, c, clips[c].len, room])
		beside_the_dragon(shape, n, Pairs.DragonPairs.script_of(n).get("guest", {}))
	if not clips.has("dragon_mouse-a"):
		return
	var sc: Dictionary = Pairs.DragonPairs.script_of("dragon_mouse")
	var hunt: Array = sc.do.filter(func(d): return d[1][0] == "hunt")[0]
	var lands: float = hunt[0] + hunt[2]
	var c: Dictionary = clips["dragon_mouse-a"]
	var f: int = c.ends.bsearch(lands + 0.001, false)
	var mouse: Array = sc.props[0].path[int((lands - float(sc.props[0].from)) * 20.0)]
	var d = Pairs.DragonPairs.Dragon.new()
	d.setup(World.new(), 900.0, 1, "sit")
	var gap: float = (float(sc.stand[0]) - float(mouse[0])) * d.px()
	d.free()
	var paws: float = (c.path[f * 2] + 90.0) * float(Drawn.about(shape).px)
	check(absf(gap - paws) < 14.0, "%s: its paws come down %.0f px from where it stood, on a mouse %.0f px away" % [shape, paws, gap])
	# And they start together, though the dragon takes its time to settle first.
	for side in [-1, 1]:
		var dragon := host("dragon", 1500.0, side, "sit")
		dragon.critter.set_variant("jade")
		var kitten := new_one(shape, 1500.0 + side * 300.0, -side)
		kitten.critter.mode_left = INF
		var pairs := Pairs.new()
		pairs.logs = false
		pairs._start("dragon_mouse", kitten, dragon, 1.0)
		var apart := INF
		var seen := {"cuts": {}, "jumps": {}, "joins": {}}
		var was := {}
		for i in 900:
			dragon.critter.tick(DT)
			watch(kitten, DT, was, "dragon_mouse", seen)
			pairs._step(pairs.active[0], DT, 1.0) if not pairs.active.is_empty() else null
			if kitten.critter.cur == "dragon_mouse-a" and dragon.critter.cur == "act-mouse":
				apart = absf(kitten.critter.cur_t - dragon.critter.cur_t) if apart == INF else maxf(apart, absf(kitten.critter.cur_t - dragon.critter.cur_t))
		check(apart < 0.05, "%s: its part and the dragon's keep one clock (%.2f s apart)" % [shape, apart])
		check(pairs.active.is_empty() and kitten.critter.scene == "", "%s: the mouse is over, and it goes its way" % shape)
		say(shape, seen, "dragon_mouse")
		kitten.free()
		dragon.free()


func beside_the_dragon(shape: String, n: String, g: Dictionary) -> void:
	# It waits in the pose its part starts from, keeps the dragon's clock, never jumps, and is on its own feet after. And where the dragon
	# carries it (g, the script's guest), its feet are where the script has them for as long as it is up, whoever moves it there (drawn.gd carries_itself).
	var clip := n + "-a"
	var fps := float(Pairs.DragonPairs.Dragon.info().clips[Pairs.DragonPairs.CLIPS[n]].fps)
	var up: Array = {"dragon_surf": [2.75, 7.0], "dragon_ride": [2.75, 6.6]}.get(n, [g.get("from", INF) + 0.1, g.get("to", INF) - 0.1])
	for side in [-1, 1]:
		for from in [-300.0, 300.0]:
			var how := "%s %s, the dragon facing %d, from %d" % [shape, n, side, from]
			var dragon := host("dragon", 1500.0, side, "sit")
			var guest := new_one(shape, 1500.0 + from, 1 if from < 0.0 else -1)
			guest.critter.mode_left = INF
			var pairs := Pairs.new()
			pairs.logs = false
			pairs._start(n, guest, dragon, 1.0)
			var p = pairs.active[0]
			var ka = guest.critter
			var kd = dragon.critter
			var k: float = kd.px() * kd.zoom
			var off := 0.0
			var jump := 0.0
			var apart := 0.0
			var turn := 0.0
			var lent := 0
			var waits := ""
			var before := ""
			var last := Vector2.INF
			for i in int(60.0 / DT):
				kd.tick(DT)
				ka.tick(DT)
				pairs._step(p, DT, 1.0)
				if not p in pairs.active:
					break
				if ka.cur != clip:
					before = ka.cur
					last = Vector2.INF
					continue
				waits = before
				if kd.cur == Pairs.DragonPairs.CLIPS[n]:
					apart = maxf(apart, absf(ka.cur_t - kd.cur_t))
				var feet := Vector2(ka.position.x - kd.position.x, guest.y - dragon.y - ka.lift + guest.foot_drop)
				if p.has_meta("holder"):
					lent += 1
					var to: Transform2D = p.get_meta("holder").transform
					feet = to * Vector2(0, guest.foot_drop - ka.lift)
					turn = maxf(turn, absf(rad_to_deg(to.get_rotation())))
					if kd.cur_t > up[0] and kd.cur_t < up[1]:
						var q: Array = g.at[clampi(int((kd.cur_t - float(g.from)) * fps + 0.001), 0, g.at.size() - 1)]
						off = maxf(off, feet.distance_to(Vector2(float(q[0]) * k * kd.face_shown, float(q[1]) * k + guest.foot_drop)))
				if last != Vector2.INF:
					jump = maxf(jump, feet.distance_to(last))
				last = feet
			print("  %s: waits in %s, %.1f px off the dragon, %.1f px a frame, turned %.0f, %.2f s apart" % [how, waits, off, jump, turn, apart])
			check(not p in pairs.active and p.stage == "act" and (lent > 100) == not g.is_empty(), "%s: it comes, is carried if it should be, and it ends" % how)
			check(waits == Drawn.about(shape).rests[ka._start_of(clip)], "%s: it waits as its part starts (%s)" % [how, waits])
			check(off <= 14.0, "%s: its feet are on the dragon (%.1f px off)" % [how, off])
			check(jump <= 30.0, "%s: it never jumps (%.0f px)" % [how, jump])
			check(apart < 0.05, "%s: one clock (%.2f s apart)" % [how, apart])
			check((turn < 0.1) == (g.is_empty() or ka.carries_itself(p)), "%s: the script turns it only where its pictures do not (%.0f)" % [how, turn])
			for i in int(1.0 / DT):
				ka.tick(DT)
			check(ka.scene == "" and ka.lift == 0.0 and guest.track.get_parent() == guest.spin, "%s: back on its own feet" % how)
			guest.free()
			dragon.free()


# --- What it wears, what it costs ------------------------------------------------------------------

func clothes(shape: String) -> void:
	# What it wears hangs where the exporter says, in every picture, facing both ways.
	var h := new_one(shape, 900.0)
	var k = h.critter
	var ids: Array = k.info.wear.keys()
	check(ids.all(func(i): return not k.info.wear[i].kind in ["head", "neck"] or not Drawn.hang(shape, i).is_empty()), "%s: where each thing hangs" % shape)
	# Dressed there and then, with no tick: the Shop's pictures of it never have one (critter_view.gd). Its puddle and its sprig are not for sale.
	var bare := {}
	for id in ids.filter(func(i): return Wear.ITEMS.has(i)):
		k.wear([id])
		if not (k.pic.face.visible if k.info.wear[id].kind == "face" else k._things.any(func(w): return w.id == id and w.node.visible and w.node.region_rect.has_area())):
			bare[id] = true
	# A dye that has been paid for shows, and goes again. (A thing drawn in some other colour than today's has nothing in it to dye.)
	var plain := {}
	for id in ids.filter(func(i): return Wear.dyeable(i) and k.info.wear[i].kind != "face"):
		var own = Drawn.file(shape, "wear-" + id).colours
		k.wear([id], {id: "midnight" if Wear.MAINS[id] != Wear.DYES.midnight[1] else "sky"})
		var on: Array = k._things.filter(func(w): return w.id == id and w.node.visible)
		var told := on.map(func(w): return w.node.material.get_shader_parameter("colours"))
		var changed := 0
		if not told.is_empty():
			var was: Image = own.get_image()
			var im: Image = told[0].get_image()
			changed = range(256).filter(func(n): return absf(was.get_pixel(n, 0).r - im.get_pixel(n, 0).r) + absf(was.get_pixel(n, 0).g - im.get_pixel(n, 0).g) + absf(was.get_pixel(n, 0).b - im.get_pixel(n, 0).b) > 0.24).size()
		if told.any(func(c): return c != told[0]) or changed < 6:       # the turtle's jester hat has a third of itself to dye, in 10 colours at 1.5 times real size
			plain[id] = "%d of its colours" % changed
		k.wear([id])
		if k._things.any(func(w): return w.id == id and w.node.visible and w.node.material.get_shader_parameter("colours") != own):
			plain[id] = "not off again"
	check(plain.is_empty(), "%s: what is dyed is in its dye's colour (not %s)" % [shape, plain])
	check(bare.is_empty(), "%s: a thing is on it as soon as it is put on (not %s)" % [shape, bare.keys()])
	k.wear(ids + ["wings"])
	var bad := {}
	var sides := {}
	var shown := {}
	var outside := {}
	var always: Array = k.own("ALWAYS", {}).values().reduce(func(all, l): return all + l, [])      # its rig may keep these back: no nest in a nap that is not in one
	for w in k._things:
		check(Drawn.hang(shape, w.id).size() == int(k.info.wear[w.id].pieces) * k.info.clips.values().reduce(func(n, c): return n + c.ticks.size(), 0) * (12 if Drawn._hangs[Drawn._kept(shape, "hang-" + w.id)].packed else 24) * (2 if k.info.wear[w.id].has("left") else 1),
			"%s %s: a place in every picture" % [shape, w.id])
	for c in k.info.clips:
		for way in [1, -1]:
			k._start(c, 0.0)
			k.face_shown = way
			for i in k.info.clips[c].ticks.size():
				k.cur_t = k.info.clips[c].ends[i] - 0.01
				k._show()
				if c == "look_at_cursor":
					continue
				for w in k._things:
					var it: Dictionary = k.info.wear[w.id]
					var hangs: PackedFloat32Array = Drawn.hung(shape, w.id, int(it.pieces), w.piece, int((it.left if it.has("left") and way < 0 else it.at)[c]) + i)
					var on: bool = hangs[0] >= 0.0
					if w.node == null:
						shown[w.id] = shown.get(w.id, false) or k.pic.face.visible
						continue
					shown[w.id] = shown.get(w.id, false) or w.node.visible
					sides[w.node.region_rect] = true
					var place: Vector2 = Vector2(hangs[1] * way * (way if it.has("left") else 1), -hangs[2]) * k.unit()
					var back: bool = w.id in always and on and not w.node.visible
					if (on != w.node.visible and not back) or (w.node.visible and (k.pic.transform * w.node.position * Vector2(way, 1)).distance_to(place) > 0.5):
						bad["%s in %s" % [w.id, c]] = i
					if w.node.visible:
						var px: Rect2 = k.pic.transform * w.node.transform * Rect2(w.node.offset, w.node.region_rect.size)
						var top: float = px.position.y - up_at(k.info, c, i)
						if top < room().position.y:
							outside["%s in %s" % [w.id, c]] = mini(outside.get("%s in %s" % [w.id, c], 0), floori(top))
	check(bad.is_empty(), "%s: each hangs where it was drawn to (%s)" % [shape, bad])
	check(outside.is_empty(), "%s: what it wears stays inside its window, %.0f px up (%s)" % [shape, -room().position.y, outside])
	check(shown.keys().all(func(id): return shown[id] or id == "spray"), "%s: each is seen (%s)" % [shape, shown])      # the otter only shakes water off when it is wet: otter_water_test.gd sees it
	check(ids.is_empty() or sides.size() > 8, "%s: and they look different from each side" % shape)
	k.wear([])
	k._show()
	check(k._things.all(func(w): return k.own("ALWAYS", {}).values().any(func(l): return w.id in l)) and not k.pic.face.visible, "%s: and come off" % shape)
	h.free()


func kept(shape: String) -> void:
	# The Shop draws it once for each of its things, and keeps that: never in a blink.
	var was = Species.swapped.duplicate()
	Species.swapped[sp] = Species.DATA[sp].merged({"script": script_of(sp)}, true)
	var shut := 0
	for i in 12:
		var v = load("res://gui/critter_view.gd").make(sp, 120, 84, 0.9, "sit", false, -1, [], true, {}, "", version)
		shut += int(v.critter.cur != "sit-rest" or v.critter._frame() != 0)
		v.free()
	Species.swapped = was
	check(shut == 0, "%s: a picture of it that is kept has it awake (%d of 12 anywhere in its rest)" % [shape, shut])


func cost(shape: String) -> void:
	# Ten of each at the same moment on the same machine, living as on a desk: the script's own time a tick. The measure is today's
	# critter of its kind, or today's kitten if that is dearer: a visitor's rig does little, and there is one of it.
	# 30 more is a thousandth of a second a second: a panda's pictures are half as big again to unpack. That is on a quiet PC,
	# where today's takes 33; on one that is slow just now both take longer, and what is allowed grows with today's.
	var took := []
	for which in 6:
		var hs := []
		for i in 10:
			hs.append(new_one(shape, 200.0 + 150.0 * i, 1, "walk") if which % 3 == 1 else host(sp if which % 3 == 0 else "kitten", 200.0 + 150.0 * i, 1, "walk"))
		for i in 60:
			for h in hs:
				h.critter.tick(DT)
		var t0 := Time.get_ticks_usec()
		for i in 900:
			if i % 150 == 0:
				Drawn.sweep(Drawn.now_s() + 6.0)      # these thirty seconds take one: what would have been let go is
			for h in hs:
				h.critter.tick(DT)
				if i % 200 == 7 and h.critter.can_start_behaviour():
					h.critter.start_behaviour("sit_and_look", 3.4)
		took.append((Time.get_ticks_usec() - t0) / 9000.0)
		for h in hs:
			h.free()
	var old: float = maxf(minf(took[0], took[3]), minf(took[2], took[5]))
	var new: float = minf(took[1], took[4])
	print("  %s: a tick is %.0f microseconds, today's %.0f (its own kind's %.0f)" % [shape, new, old, minf(took[0], took[3])])
	check(new < old * 1.25 + maxf(30.0, old), "%s: no dearer a tick than today's (%.0f against %.0f microseconds)" % [shape, new, old])
	Drawn.sweep(Drawn.now_s() + 120.0)
	check(Drawn._files.is_empty() and Drawn._hangs.is_empty(), "%s: a minute unused, its files, textures and where its things hang are let go" % shape)
