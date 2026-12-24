extends SceneTree
## Headless checks for the critters drawn anew (critters/drawn.gd, docs/movement-in-game-plan.md step 1): every clip in
## art/drawn/<shape> unpacks and has a place for each picture, inside the critter's window; there is a clip for everything the
## species does and for its half of each scene; no change of pose is a cut (each clip starts on the pose the last one ended on)
## and nothing jumps, at 30, 60 and 10 frames a second; it keeps to its track, stops where it is sent, turns round in the turn
## clip, climbs up on to the ledge and down again; it hangs from its scruff in a hand and lands on its feet; two of them stand
## as far apart as their scene was drawn; what it wears goes with its head; and it asks no more of a frame than a puppet.
##
## The drawings are not in git until they are approved. Without them it checks nothing, and says so.
## Run: godot --headless --path godot --script res://drawn_test.gd

const Species := preload("res://species.gd")
const Pairs := preload("res://pairs.gd")

const SCRIPTS := {"kitten": "res://critters/kitten_drawn.gd"}
const SCENES := {"kitten": ["sniff-a", "sniff-b", "stare_contest-a", "stare_contest-b", "play_bow-a", "play_bow-b", "mutual_groom-a",
	"mutual_groom-b", "sit_together-a", "sit_together-b", "kitten_tussle-a", "kitten_tussle-b", "near_miss-a", "hedgehog_defence-b", "bump-a", "bump-b"]}
# Moves its perk clothes promise that have still to be drawn. They must be before it goes to players.
const TO_DRAW := {"kitten": []}
const PERKS := ["dance", "fly", "celebrate"]
const DT := 1.0 / 30.0

var fails := 0
var checks := 0
var Drawn                       # loaded, not preloaded: only the Admin build has it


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


func host(sp: String, x: float, face := 1, mode := "sit", script = null) -> Host:
	var h := Host.new()
	h.species = sp
	h.world = World.new()
	h.world.host = h
	get_root().add_child(h)
	h.add_child(h.world)
	var row: Dictionary = Species.row(sp)
	var k = (script if script != null else row.script).new()
	k.species = sp
	k.idles = row.get("idles", [])
	h.add_child(k)
	h.critter = k
	k.setup(h.world, x, face, mode)
	return h


func new_one(sp: String, x: float, face := 1, mode := "sit") -> Host:
	return host(sp, x, face, mode, load(SCRIPTS[sp]))


func _initialize() -> void:
	await process_frame
	if not FileAccess.file_exists("res://art/drawn/kitten/clips.json"):
		print("drawn_test: NOTHING CHECKED. The new drawings (art/drawn) are not here: they are not in git until they are approved. 0 checks")
		quit(0)
		return
	Drawn = load("res://critters/drawn.gd")
	for shape in DirAccess.get_directories_at("res://art/drawn"):
		for size in ["1.5", "2"]:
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
		clothes(shape)
		cost(shape)
	print("drawn_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)


# --- The files -----------------------------------------------------------------------

func pictures(shape: String, size: String) -> void:
	Drawn.size = size
	var d: Dictionary = Drawn.about(shape)
	var k := float(d.px) * float(size)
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
			var t: ImageTexture = Drawn.strip(f, i)
			bad += int(t == null or t.get_width() != f.strips[i * 4 + 2] or t.get_height() != f.strips[i * 4 + 3])
		check(bad == 0, "%s x%s %s: every strip unpacks (%d do not)" % [shape, size, c, bad])
		var out := 0
		var seen := Rect2()
		for row in [f.at, f.over]:
			for i in range(0, row.size(), 6):
				if row[i + 2] == 0:
					out += int(row == f.at)
					continue
				var s: int = row[i] * 4
				out += int(s >= f.strips.size() or row[i + 1] + row[i + 2] > f.strips[s + 2] or row[i + 3] > f.strips[s + 3])
				seen = seen.merge(Rect2(row[i + 4], row[i + 5], row[i + 2], row[i + 3])) if seen.has_area() else Rect2(row[i + 4], row[i + 5], row[i + 2], row[i + 3])
		check(out == 0, "%s x%s %s: every picture is on its strip" % [shape, size, c])
		# host.gd: the window is 240 px, the feet 50 below its middle.
		var room := Rect2(-120, -170, 240, 240)
		var px := Rect2(seen.position / float(size), seen.size / float(size))
		check(room.encloses(px), "%s x%s %s: stays inside its window (%s)" % [shape, size, c, px])
		for key in [["head", 7], ["crown", 2], ["neck", 7], ["scruff", 2], ["eyes", 6]]:
			check(q[key[0]].size() == n * key[1], "%s %s: where its %s is in each picture" % [shape, c, key[0]])
		check(q.path.is_empty() or q.path.size() == n * 2, "%s %s: its way along, picture by picture" % [shape, c])
		if q.loop:
			check(q.near.has(0), "%s %s: a rest can be left" % [shape, c])
	check(Drawn.unpacked[2] < 20000, "%s x%s: the longest strip took %.2f ms to unpack" % [shape, size, Drawn.unpacked[2] / 1000.0])
	print("  %s x%s: %s" % [shape, size, Drawn.times()])


func moves(shape: String) -> void:
	var d: Dictionary = Drawn.about(shape)
	for p in Drawn.RESTS:
		check(d.clips.has(Drawn.RESTS[p]), "%s: a clip for being at %s" % [shape, p])
	for from in ["stand", "sit", "loaf", "nap", "walk", "held", "air"]:
		for to in ["stand", "sit", "loaf", "nap", "walk"]:
			check(from == to or d.steps[from].has(to), "%s: a way from %s to %s" % [shape, from, to])
	for j in Drawn.JOINS + ["turn", "pickup", "wall-on", "wall-off"]:
		check(d.clips.has(j), "%s: the join %s" % [shape, j])
	var ends := {}
	for c in d.clips:
		ends[d.clips[c].start] = true
	for c in d.clips:
		var e = d.clips[c].end
		check(e == null or e == "back" or ends.has(e), "%s %s: ends on a pose another clip starts on (%s)" % [shape, c, e])
	var k = new_one(shape, 900.0).critter
	for b in Species.row(shape).idles + ["hello", "dizzy", "tickle"]:
		check(b == "nap" or d.clips.has(b), "%s: %s is drawn" % [shape, b])
		check(k.can_do(b), "%s: it can %s" % [shape, b])
	for s in SCENES[shape]:
		check(d.clips.has(s) or ["-in", "-loop", "-out"].all(func(e): return d.clips.has(s + e)), "%s: its half of a scene, %s" % [shape, s])
	for b in TO_DRAW[shape]:
		check(not d.clips.has(b), "%s: %s is drawn now, so take it off TO_DRAW" % [shape, b])
	k.perk_moves = PERKS + ["juggle"]
	for b in PERKS:
		check(k.can_do(b) == not (b in TO_DRAW[shape]), "%s: its hat brings %s, if it is drawn" % [shape, b])
	check(not k.can_do("juggle"), "%s: does not try a move that is not drawn" % shape)
	if not TO_DRAW[shape].is_empty():
		print("  %s STILL TO DRAW before players get it: %s" % [shape, ", ".join(TO_DRAW[shape])])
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
			var pa: String = "walk" if a == null and was.cur != "look_at_cursor" else "sit" if a == null else "stand" if a == "back" else a
			var pb: String = "walk" if b == null and k.cur != "look_at_cursor" else "sit" if b == null else b
			if pa != pb and not seen.cuts.has(was.cur + " > " + k.cur):
				seen.cuts[was.cur + " > " + k.cur] = what
			seen.joins[k.cur] = true
			# The two pictures meet: the head is where it was, within what a frame of either moves it.
			var gap: float = head_at(k).distance_to(was.head)
			if gap > 9.0 * ticks:
				seen.jumps["%s > %s: head %.1f px" % [was.cur, k.cur, gap]] = what
		var went: float = absf(k.position.x - was.x)
		if went > 16.0 * ticks:
			seen.jumps["%s: %.1f px in a frame" % [k.cur, went]] = what
	was.merge({"cur": k.cur, "x": k.position.x, "head": head_at(k)}, true)


func say(shape: String, seen: Dictionary, what: String) -> void:
	check(seen.cuts.is_empty(), "%s: %s, no change of pose is a cut (%s)" % [shape, what, seen.cuts])
	check(seen.jumps.is_empty(), "%s: %s, nothing jumps (%s)" % [shape, what, seen.jumps])


func life(shape: String) -> void:
	# An hour of its ordinary life, busier than on a desk: every move, sent off again as soon as it is done.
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
	for b in Species.row(shape).idles + PERKS.filter(func(q): return not (q in TO_DRAW[shape])):
		check(acts.has(b), "%s: did %s in that time" % [shape, b])
	for j in ["turn", "walk-start", "walk-stop", "sit-down", "stand-up", "lie-down", "loaf-up", "fall-asleep", "wake"]:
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
	# Asleep when told to, and up again.
	var s := new_one(shape, 900.0, 1, "walk")
	s.critter.go_to_sleep()
	for i in 450:
		s.critter.tick(DT)
	check(s.critter.cur == "nap" and s.critter.is_napping(), "%s: told to sleep, it naps (%s)" % [shape, s.critter.cur])
	s.critter.wake_up()
	for i in 200:
		s.critter.tick(DT)
	check(s.critter.cur != "nap" and not s.critter.is_napping(), "%s: and wakes" % shape)
	# A coat with a patch on one side keeps it there.
	if s.critter.info.looks.has("calico-other"):
		s.critter.version = "calico"
		s.critter.face_shown = 1
		var a: int = s.critter.look_row()
		s.critter.face_shown = -1
		check(a != s.critter.look_row(), "%s: the calico is drawn from its other side when it faces left" % shape)
	s.free()


func new_mind(shape: String) -> void:
	# Told to do something else part-way through a move, it finishes that move and does the new one. It never sticks.
	for b in new_one(shape, 900.0).critter.idles + PERKS + ["tickle"]:
		if b == "nap":
			continue
		for then in ["groom", "nap", "walk"]:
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
			var want: String = "lie-down" if then == "nap" else then
			var most: float = k.info.clips[b].len + 5.0
			t = 0.0
			while k.cur != want and t < most:
				k.tick(DT)
				t += DT
			check(k.cur == want, "%s: %s in the middle of %s comes after it (%.1f s on: %s)" % [shape, then, b, t, k.cur])
			h.free()


func perks(shape: String) -> void:
	# What its hat brings. It takes off, stays up as long as it flies, and comes down to where it stood; a dance is a few rounds.
	for b in PERKS.filter(func(q): return not (q in TO_DRAW[shape])):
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
			if b in Drawn.ROUNDS:
				check(on >= 3.0 and on <= 6.0, "%s: %s goes on for %.1f s" % [shape, b, on])
			if b == "fly":
				check(low >= 40.0 * size and top <= 52.0 * size, "%s: flies %.0f to %.0f px up at %.1f size" % [shape, low, top, size])
			if b == "celebrate":
				check(top >= 50.0 * size, "%s: its biggest jump, %.0f px at %.1f size" % [shape, top, size])
			k.zoom = 1.0          # every critter's: put it back
			h.free()
	if "fly" in TO_DRAW[shape]:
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
				if how == "picked up" and k.cur == b:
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
		check(f.y > 20.0 and f.y < 70.0 and absf(f.x) < 20.0, "%s: by its scruff, feet below the hand (%s)" % [shape, f])
		h.state = "sliding"
		for i in 25:
			k.tick(DT)
		check(k.cur == "air", "%s: thrown, it is in the air (%s)" % [shape, k.cur])
		h.state = "live"
		k.held = false
		k.start_behaviour("dizzy", 3.0)
		var went := []
		for i in 240:
			k.tick(DT)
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
		var low := -INF
		var turned := false
		for i in 30 * 260:
			k.mode_left = INF
			k.tick(DT)
			var p: Array = k.edge_place(h._edge_pose(k.position.x))
			saw[k.cur + (" up" if not k.wall.is_empty() and k.wall.up else " down" if not k.wall.is_empty() else "")] = true
			turned = turned or absf(p[1]) > 0.0
			if last != Vector2.INF and p[0].distance_to(last) > jump:
				jump = p[0].distance_to(last)
				where = "%s at %s" % [k.cur, p[0]]
			last = p[0]
			low = maxf(low, p[0].y)
		check(jump < 9.0, "%s round the screen, %d: never jumps (%.1f px, %s)" % [shape, way, jump, where])
		check(saw.has("climb up") and saw.has("climb down") and saw.has("land up") and saw.has("land down") and saw.has("turn"), "%s: up one side and down the other (%s)" % [shape, saw.keys()])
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
		var k = load(SCRIPTS[shape]).new()
		h.critter = k
		h.add_child(k)
		k.setup(h.world, x, 1, "walk")
		check(k.cur == "climb" and k.climbing, "%s: put on a wall, it climbs from the start (%s)" % [shape, k.cur])
		h.free()


# --- Two together ---------------------------------------------------------------------------

func scenes(shape: String) -> void:
	for s in SCENES[shape]:
		var n: String = s.trim_suffix("-a").trim_suffix("-b")
		if n == "bump" or (s.ends_with("-b") and SCENES[shape].has(n + "-a")):
			continue
		var both: bool = SCENES[shape].has(n + "-a") and SCENES[shape].has(n + "-b")
		for side in [-1, 1]:
			seed(5)
			var pairs := Pairs.new()
			var other: String = {"near_miss": "rabbit", "hedgehog_defence": "hedgehog"}.get(n, shape)
			var a := new_one(shape, 1000.0 + side * 260.0) if both or n == "near_miss" else host(other, 1000.0 + side * 260.0)
			var b := new_one(shape, 1000.0) if both or n == "hedgehog_defence" else host(other, 1000.0)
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
						apart = absf(a.critter.position.x + (a.critter.slip if both or n == "near_miss" else 0.0) - b.critter.position.x)
			check(pages == [n], "%s %s: the book hears of the scene once (%s)" % [shape, n, pages])
			check(acted > 1.0, "%s %s, side %d: they get to it (%.1f s, %s)" % [shape, n, side, t, p.stage])
			if both:
				var u: float = a.critter.unit()
				var d: Dictionary = a.critter.info.clips
				var ought: float = (d[a.critter._first(n + "-a")].reach + d[a.critter._first(n + "-b")].reach) * u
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


# --- What it wears, what it costs ------------------------------------------------------------------

func clothes(shape: String) -> void:
	var h := new_one(shape, 900.0)
	var k = h.critter
	k.wear(["beanie", "scarf", "glasses", "wings"])
	var bare := {}
	var hats := {}
	for c in k.info.clips:
		k._start(c, 0.0)
		for i in k.info.clips[c].ticks.size():
			k.cur_t = k.info.clips[c].ends[i] - 0.01
			k._show()
			if c == "look_at_cursor":
				continue
			if not (k.pic.hat.visible and k.pic.neck.visible):
				bare[c] = true
			hats[k.pic.hat.region_rect] = true
			var crown: Vector2 = Vector2(k.info.clips[c].crown[i * 2], -k.info.clips[c].crown[i * 2 + 1]) * k.unit()
			if (k.pic.hat.position * k.pic.scale).distance_to(crown) > 0.5:
				bare[c + " hat off its crown"] = true
	check(bare.is_empty(), "%s: the beanie and scarf are drawn from every side it turns (%s)" % [shape, bare.keys()])
	check(hats.size() > 8, "%s: and look different from each" % shape)
	k.wear([])
	k._show()
	check(not k.pic.hat.visible and not k.pic.neck.visible and not k.pic.face.visible, "%s: and come off" % shape)
	h.free()


func cost(shape: String) -> void:
	# Ten of each at the same moment on the same machine, living as on a desk: the script's own time a tick.
	var took := []
	for which in 4:
		var hs := []
		for i in 10:
			hs.append(new_one(shape, 200.0 + 150.0 * i, 1, "walk") if which % 2 else host(shape, 200.0 + 150.0 * i, 1, "walk"))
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
					h.critter.start_behaviour("groom", 3.4)
		took.append((Time.get_ticks_usec() - t0) / 9000.0)
		for h in hs:
			h.free()
	var old: float = minf(took[0], took[2])
	var new: float = minf(took[1], took[3])
	print("  %s: a tick is %.0f microseconds, today's %.0f" % [shape, new, old])
	check(new < old * 1.25, "%s: no dearer a tick than today's (%.0f against %.0f microseconds)" % [shape, new, old])
	Drawn.sweep(Drawn.now_s() + 120.0)
	check(Drawn._files.is_empty(), "%s: a minute unused, its files are let go" % shape)
