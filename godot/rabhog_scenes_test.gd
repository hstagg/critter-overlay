extends "res://drawn_test.gd"
## The two scenes the rabbit and the hedgehog have with a kitten, both halves drawn (near_miss, hedgehog_defence): played through
## pairs.gd and drawn.gd by the clock, both ways round, checked for what the story needs. The rabbit is gone before the kitten comes down,
## and never under it; the kitten's paw has a ball to pat, and does not go through it; each then goes its own way.
##
## And the flop (rabbit_drawn.gd): down on its side by its own way, asleep there, and up again, however it is woken; the other naps as they were.
##
## Needs the kitten's folder in art/drawn as well as theirs: without all of them it checks nothing, and says so.
## Run: godot --headless --path godot --script res://rabhog_scenes_test.gd [-- a file to write every tick's pictures and places to]

const SCENES := [["near_miss", "kitten", "kitten", "rabbit", "rabbit"], ["near_miss", "kitten", "kitten", "rabbit_lop", "rabbit"],
	["hedgehog_defence", "hedgehog", "hedgehog", "kitten", "kitten"]]      # scene, whose folder and kind walks over, whose waits
const SPRUNG := 2.52              # s: the kitten's leap (kitten_scenes.py), where it is highest, and where it is down
const DOWN := 3.10
const PAT := [2.24, 2.62]         # s: its paw on the ball

var log_to := {}


func _initialize() -> void:
	await process_frame
	Drawn = load("res://critters/drawn.gd")
	for s in ["kitten", "rabbit", "rabbit_lop", "hedgehog"]:
		if not Drawn.have(s):
			print("rabhog_scenes_test: NOTHING CHECKED. No drawings of the %s here. 0 checks" % s)
			quit(0)
			return
	for s in ["rabbit", "rabbit_lop"]:
		for poked in [false, true]:
			flop(s, poked)
	for d in SCENES:
		for side in [1, -1]:
			play(d, side)
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		var f := FileAccess.open(args[0], FileAccess.WRITE)
		f.store_string(JSON.stringify(log_to))
		f.close()
	print("rabhog_scenes_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)


func one(shape: String, id: String, x: float) -> Host:
	sp = id
	version = "lop" if shape == "rabbit_lop" else ""
	return new_one(shape, x)


func watch(h: Host, dt: float, was: Dictionary, what: String, seen: Dictionary) -> void:
	# A quick rabbit skips a picture now and then, and in a bound two of them are 9.1 px, just over what drawn_test lets a head move
	# at a change of clip. Where its whole body went as far, the head has not jumped.
	var before := was.duplicate()
	super(h, dt, was, what, seen)
	if not before.is_empty() and before.cur != was.cur:
		var gap: float = was.head.distance_to(before.head)
		if gap < 10.0 and gap - absf(was.x - before.x) < 1.0:
			seen.jumps.erase("%s > %s: head %.1f px" % [before.cur, was.cur, gap])


func play(d: Array, side: int) -> void:
	seed(5)
	var pairs := Pairs.new()
	var a := one(d[1], d[2], 900.0 + side * 330.0)
	var b := one(d[3], d[4], 900.0)
	for h in [a, b]:
		h.critter.mode_left = INF
	var what := "%s, %s and %s, side %d" % [d[0], d[1], d[3], side]
	pairs._start(d[0], a, b, 1.0)
	var p = pairs.active[0]
	var was := [{}, {}]
	var seen := {"cuts": {}, "jumps": {}, "joins": {}}
	var rows := []
	var t := 0.0
	var acted := 0.0
	var after := 0.0
	var nearest := INF
	var gap_down := 0.0
	var gap_pat := []
	while t < 40.0 and after < 6.0:
		for i in 2:
			watch([a, b][i], DT, was[i], what, seen)
		pairs._step(p, DT, 1.0) if p in pairs.active else pairs.tick(DT, [], 1.0, true)
		t += DT
		var apart: float = (a.critter.position.x - b.critter.position.x) * side
		if p.stage == "act" and not p.done:
			acted += DT
			nearest = minf(nearest, apart)
			if absf(acted - DOWN) < DT * 0.6:
				gap_down = apart
			if acted > PAT[0] and acted < PAT[1]:
				gap_pat.append(apart)
		if p.done:
			after += DT
		rows.append([a, b].map(func(h): return [h.critter.cur, picture(h.critter), h.critter.position.x, h.critter.lift if "lift" in h.critter else 0.0, h.critter.face_shown]) + [p.stage, acted])
	log_to[what] = rows
	say(d[1], seen, what)
	check(p.done and acted > 3.0, "%s: they get to the end of it (%.1f s)" % [what, acted])
	if d[0] == "near_miss":
		check(gap_down > 90.0, "%s: the rabbit is gone when the kitten comes down (%.0f px on)" % [what, gap_down])
	else:
		check(gap_pat.size() > 5 and gap_pat.max() - gap_pat.min() < 25.0, "%s: the ball is there to be patted (%s px)" % [what, gap_pat.map(func(q): return roundi(q))])
	print("%s: %.1f s, nearest %.0f px, %.0f when it lands, pat %s" % [what, acted, nearest, gap_down, "%.0f to %.0f" % [gap_pat.min(), gap_pat.max()] if not gap_pat.is_empty() else "-"])
	for h in [a, b]:
		check(h.critter.scene == "" and h.critter.partner == null, "%s: over, and it goes its way" % what)
		h.free()


func flop(shape: String, poked: bool) -> void:
	seed(5)
	var h := one(shape, "rabbit", 900.0)
	var k = h.critter
	var what := "%s's flop%s" % [shape, ", poked awake" if poked else ""]
	var way := []
	var was := {}
	var seen := {"cuts": {}, "jumps": {}, "joins": {}}
	check(k.has_clip("flop-rest"), "%s: it is in the drawings" % what)
	if not k.has_clip("flop-rest"):
		h.free()
		return
	k._go_loaf(INF if poked else 9.0)
	k.flopping = true
	var t := 0.0
	while t < 20.0:
		watch(h, DT, was, what, seen)
		t += DT
		if way.is_empty() or way[-1] != k.cur:
			way.append(k.cur)
		if poked and t > 12.0 and k.mode == "loaf":
			k.poke()
	say(shape, seen, what)
	var at := way.find("flop-rest")
	check(at > 0 and way[at - 1] == "flop" and at + 1 < way.size() and way[at + 1] == "flop-up", "%s: it falls, sleeps and gets up by its own clips (%s)" % [what, way])
	check(not "nap" in way.slice(0, at + 2), "%s: and does not lie down first" % what)
	k._go_loaf(14.0)
	k.flopping = false
	way = []
	for i in roundi(14.0 / DT):          # it lies awake for up to five seconds first
		watch(h, DT, was, what, seen)
		way.append(k.cur)
	check("nap" in way and not "flop" in way, "%s: its other naps are as they were" % what)
	var n := 0
	for i in 400:
		k._go_loaf(1.0)
		n += int(k.flopping)
	check(n > 60 and n < 140, "%s: about one nap in four (%d of 400)" % [what, n])
	h.free()


func picture(k) -> int:
	var ends: PackedFloat32Array = k.info.clips[k.cur].ends
	for i in ends.size():
		if k.cur_t < ends[i] - 0.001:
			return i
	return ends.size() - 1
