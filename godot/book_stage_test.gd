extends SceneTree
## Headless checks for gui/book_stage.gd: every scene and move the Behaviour
## Book has a page for plays to its end inside a page, by the real critters,
## driven by the game's own pairs.gd, and stays on its stage. The drawing
## needs a graphics card; what the critters do does not.
## Run: godot --headless --path godot --script res://book_stage_test.gd

const Stage := preload("res://gui/book_stage.gd")
const Pairs := preload("res://pairs.gd")
const Behaviours := preload("res://behaviours.gd")
const Species := preload("res://species.gd")
const Critter := preload("res://critters/critter.gd")

const DT := 1.0 / 24.0

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func cast_for(name: String) -> Array:
	var d: Array = Pairs.PAIRS[name]
	var a: String = d[3][0] if not d[3].is_empty() else "kitten"
	var b: String = d[4][0] if not d[4].is_empty() else "rabbit"
	return [[a, "", ""], [b, "", ""]]


func run(st, limit: float) -> Dictionary:
	# Plays the stage's scene; what happened.
	var out := {"ended": false, "acted": false, "t": 0.0, "inside": true, "left": 0.0}
	st.ended.connect(func(): out.ended = true, CONNECT_ONE_SHOT)
	st.play()
	var t := 0.0
	while t < limit and not out.ended:
		st.step(DT)
		t += DT
		if not st.pairs.active.is_empty() and st.pairs.active[0].stage == "act":
			out.acted = true
		for s in st.stands:
			var x: float = s.critter.position.x
			if x < st.area.position.x or x > st.area.end.x:
				out.inside = false
	out.t = t
	return out


func _initialize() -> void:
	# Every pair the game has (pairs.gd PAIRS), with the first kinds it names.
	for name in Pairs.PAIRS:
		if str(name).begins_with("dragon"):
			continue   # the dragon's are checked where its art is (dragon_pairs_test.gd)
		var st = Stage.make(name, cast_for(name), 560, 240)
		root.add_child(st)
		var d: Array = Pairs.PAIRS[name]
		var r := run(st, 8.0 + float(d[1][1]) + 4.0)
		check(r.acted, "%s: reaches its act on the stage" % name)
		check(r.ended, "%s: plays to its end (%.1f s)" % [name, r.t])
		check(r.inside, "%s: both stay on the stage" % name)
		# And again: a page plays it each time it is asked.
		var r2 := run(st, 8.0 + float(d[1][1]) + 4.0)
		check(r2.ended and r2.acted, "%s: plays again" % name)
		st.queue_free()
		await process_frame

	# The bump: two walking straight at each other.
	var bump = Stage.make("bump", [["kitten", "", ""], ["panda", "", ""]], 560, 240)
	root.add_child(bump)
	var rb := run(bump, 10.0)
	check(rb.ended, "bump: they meet and bump (%.1f s)" % rb.t)
	check(rb.inside, "bump: both stay on the stage")
	bump.queue_free()
	await process_frame

	# Every move, by the first kind that does it.
	for b in Behaviours.REGISTRY:
		var who := ""
		for sp in Species.DATA:
			if b in Species.row(sp)["idles"]:
				who = sp
				break
		if who == "":
			who = "kitten"   # clothes, bond, a throw, a rub: anyone
		var st = Stage.make(b, [[who, "", ""]], 300, 220, false)
		root.add_child(st)
		var r := run(st, float(Behaviours.REGISTRY[b]["dur"][1]) + 10.0)
		check(r.ended, "%s: a %s plays it to its end (%.1f s)" % [b, who, r.t])
		check(r.inside, "%s: stays on the stage" % b)
		st.queue_free()
		await process_frame

	# A version nobody else is drawing: its pictures go with the stage.
	Critter._textures.erase("kitten/snow")
	var vs = Stage.make("groom", [["kitten", "snow", ""]], 300, 220, false)
	root.add_child(vs)
	check(Critter._textures.has("kitten/snow"), "a snow kitten's art is loaded for its page")
	vs.queue_free()
	await process_frame
	await process_frame
	await process_frame
	check(not Critter._textures.has("kitten/snow"), "and let go when the page closes")
	# One that is still drawn elsewhere stays.
	var keep = Stage.make("groom", [["rabbit", "lop", ""]], 300, 220, false)
	root.add_child(keep)
	var other = Stage.make("groom", [["rabbit", "lop", ""]], 300, 220, false)
	root.add_child(other)
	keep.queue_free()
	await process_frame
	await process_frame
	await process_frame
	check(Critter._textures.has("rabbit/lop"), "art another critter still draws stays")
	other.queue_free()
	await process_frame

	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
