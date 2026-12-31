extends SceneTree
## Headless checks for gui/book_stage.gd: every scene and move the Behaviour
## Book has a page for plays to its end inside a page, by the real critters,
## driven by the game's own pairs.gd, and stays on its stage. The drawing
## needs a graphics card; what the critters do does not.
## Run: godot --headless --path godot --script res://book_stage_test.gd [-- drawn: with the critters drawn anew]

const Stage := preload("res://gui/book_stage.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Pairs := preload("res://pairs.gd")
const Behaviours := preload("res://behaviours.gd")
const Species := preload("res://species.gd")
const Critter := preload("res://critters/critter.gd")
const Book := preload("res://book.gd")

const DT := 1.0 / 24.0

var fails := 0
var checks := 0
var anew := false      # with the critters drawn anew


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
	var out := {"ended": false, "acted": false, "t": 0.0, "inside": true, "left": 0.0, "told": []}   # told: the scenes pairs.gd said were seen
	st.ended.connect(func(): out.ended = true, CONNECT_ONE_SHOT)
	var told := func(n, _a, _b, _p): out.told.append(n)
	st.pairs.seen.connect(told)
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
	st.pairs.seen.disconnect(told)
	out.t = t
	return out


func draw_anew() -> void:
	# Every kind with new drawings in this checkout (art/drawn), as the Admin page's switch puts them in (admin.gd _drawn_swap).
	var Drawn = load("res://critters/drawn.gd")
	for shape in DirAccess.get_directories_at("res://art/drawn"):
		var sp: String = Drawn.about(shape).species
		var own: Script = load("res://critters/%s_drawn.gd" % sp)
		Species.swapped[sp] = Species.DATA[sp].merged({"script": own, "undrawn": []}, true).merged(own.get_script_constant_map().get("ROW", {}), true)
	print("drawn anew: ", Species.swapped.keys())


func _initialize() -> void:
	if "drawn" in OS.get_cmdline_user_args():
		draw_anew()
		anew = true
		await shadow_checks()
	# Every pair the game has (pairs.gd PAIRS), with the first kinds it names.
	for name in Pairs.PAIRS:
		if str(name).begins_with("dragon"):
			continue   # the dragon's are checked where its art is (dragon_pairs_test.gd)
		var st = Stage.make(name, cast_for(name), 560, 240)
		root.add_child(st)
		var d: Array = Pairs.PAIRS[name]
		var alone := []   # moves the scene ticks as pages of their own: none
		for s in st.stands:
			s.critter.behaviour_done.connect(func(done): alone.append(done))
		var most := 30.0 if anew else 8.0 + float(d[1][1]) + 4.0   # a panda drawn anew takes 23 s over its hug
		var r := run(st, most)
		for s in st.stands:
			if s.critter.act != "":   # the staring match's ear flick, still going
				s.critter._end_behaviour()
		check(alone.is_empty(), "%s: is one page, not two (%s)" % [name, alone])
		check(r.acted, "%s: reaches its act on the stage" % name)
		check(r.ended, "%s: plays to its end (%.1f s)" % [name, r.t])
		check(r.inside, "%s: both stay on the stage" % name)
		check(r.told == [name], "%s: pairs.gd says it was seen, once: it is how its page is ticked (%s)" % [name, r.told])
		# And again: a page plays it each time it is asked.
		var r2 := run(st, most)
		check(r2.ended and r2.acted, "%s: plays again" % name)
		st.queue_free()
		await process_frame

	# The bump: two walking straight at each other.
	var bump = Stage.make("bump", [["kitten", "", ""], ["panda", "", ""]], 560, 240)
	root.add_child(bump)
	var rb := run(bump, 10.0)
	check(rb.ended, "bump: they meet and bump (%.1f s)" % rb.t)
	check(rb.inside, "bump: both stay on the stage")
	check(rb.told == ["bump"], "bump: pairs.gd says it was seen, once (%s)" % [rb.told])
	bump.queue_free()
	await process_frame

	# Every move, by the first kind that does it.
	for b in Behaviours.REGISTRY:
		var who := ""
		for sp in Species.DATA:
			if b in Species.row(sp)["idles"]:
				who = sp
				break
		if who == "" and not Book.has("move:" + b):
			continue         # nobody in the cast does it yet
		if who == "":
			who = "kitten"   # clothes, bond, a throw, a rub: anyone
		var st = Stage.make(b, [[who, "", ""]], 300, 220, false)
		root.add_child(st)
		var done := []
		st.stands[0].critter.behaviour_done.connect(func(x): done.append(x))
		var r := run(st, float(Behaviours.REGISTRY[b]["dur"][1]) + 10.0)
		check(done.any(func(x): return Book.page_for_move(x) == "move:" + b), "%s: the critter says it has done it: it is how its page is ticked (%s)" % [b, done])
		check(r.ended, "%s: a %s plays it to its end (%.1f s)" % [b, who, r.t])
		check(r.inside, "%s: stays on the stage" % b)
		st.queue_free()
		await process_frame

	# Cut short, or put to sleep because nobody is there, it says nothing.
	var quiet = Stage.make("groom", [["kitten", "", ""]], 300, 220, false)
	root.add_child(quiet)
	var cut := []
	var kit = quiet.stands[0].critter
	kit.behaviour_done.connect(func(x): cut.append(x))
	quiet.play()
	for i in 12:
		quiet.step(DT)
	check(kit.act == "groom", "it is washing")
	kit.held = true          # picked up: host.gd leaves what it was doing, and a throw ends it
	kit.act = ""
	kit.held = false
	kit.go_to_sleep()
	for i in 24:
		quiet.step(DT)
	kit.hold_nap = true
	kit.mode_left = 0.0
	quiet.step(DT)
	check(cut.is_empty(), "a move cut short and a sleep it was put to are not told of (%s)" % [cut])
	quiet.queue_free()
	await process_frame

	if Species.has("dragon"):   # full of its own ways (critters/dragon.gd, dragon_pairs.gd)
		await dragon_checks()

	# A page not seen: a scene stood still part-way, alone and for two.
	for f in [["hunt", [["kitten", "", ""]], false], ["near_miss", [["kitten", "", ""], ["rabbit", "", ""]], true]]:
		var fs = Stage.make(f[0], f[1], 482, 316, f[2])
		root.add_child(fs)
		fs.freeze(0.85)
		check(fs.frozen and not fs.playing and absf(fs._progress() - 0.85) < 0.06, "%s: stands still at 0.85 (%.2f)" % [f[0], fs._progress()])
		var x: float = fs.stands[0].critter.position.x
		fs._process(0.5)
		check(fs.stands[0].critter.position.x == x, "%s: and goes on standing" % f[0])
		fs.play()
		check(fs.playing, "%s: until it is played" % f[0])
		fs.queue_free()
		await process_frame

	# Nobody is cut off by the stage's sides, tails and leaps included, and
	# once a scene is over they stay to be looked at.
	for q in [["bump", ["otter", "rabbit"]], ["near_miss", ["golden_kitten", "rabbit"]], ["panda_snuggle", ["panda", "otter"]], ["stretch", ["otter"]], ["hunt", ["golden_kitten"]]]:
		var t = Stage.make(q[0], q[1].map(func(sp): return [sp, "", ""]), 478, 256, q[1].size() > 1)
		root.add_child(t)
		t.set_process(false)
		t.play()
		var out := 0.0
		var after := 0.0
		while after < 8.0 and t.plays < 2:
			t.step(DT)
			after += DT if not t.playing else 0.0
			for st in t.stands:
				var r: Rect2 = CritterView.drawn_rect(st.critter)
				out = maxf(out, maxf(-r.position.x, r.end.x - 478.0))
		check(out < 1.0, "%s stays on the stage (%.0f px over)" % [q[0], out])
		check(t.stands.all(func(st): return st.critter.mode != "walk"), "%s: they stay when it is over" % q[0])
		if t.stands.size() > 1:
			var apart: float = absf(t.stands[0].critter.position.x - t.stands[1].critter.position.x) / Critter.zoom
			check(apart > 0.8 * t._gap(), "%s: neither hides the other (%.0f apart)" % [q[0], apart])
		t.queue_free()

	# Each plays its own part, as on the desk, and the scene always happens.
	for q in [["play_bow", "rabbit", "kitten", "stretch", "stretch"], ["mutual_groom", "kitten", "rabbit", "groom", "groom"], ["splash_play", "otter", "duckling", "groom", "groom"],
			["hedgehog_defence", "hedgehog", "kitten", "ball_up", "listen"], ["sniff", "rabbit", "otter", "nose_twitch", "look_at_cursor"], ["bump", "rabbit", "kitten", "", ""]]:
		var t = Stage.make(q[0], [[q[1], "", ""], [q[2], "", ""]], 478, 238)
		root.add_child(t)
		t.set_process(false)
		var met := 0
		var longest := 0.0
		for i in 12:
			t.play()
			var acts := {}
			var took := 0.0
			while t.playing and took < 30.0:
				t.step(DT)
				took += DT
				if q[0] == "bump":
					acts["" if t._progress() > 0.0 else "-"] = true
				elif not t.pairs.active.is_empty() and t.pairs.active[0].stage == "act":
					acts[t.stands[0].critter.scene + "/" + t.stands[1].critter.scene if anew else t.stands[0].critter.act + "/" + t.stands[1].critter.act] = true
			met += 1 if acts.has(q[0] + "/" + q[0] if anew and q[3] != "" else q[3] + ("/" + q[4] if q[3] != "" else "")) else 0   # drawn, each half is a clip of the scene's own
			longest = maxf(longest, took)
		check(met == 12, "%s: its own acts, every time (%d of 12)" % [q[0], met])
		check(longest < 13.0, "%s: over in good time (%.1f s)" % [q[0], longest])
		var from := Time.get_ticks_msec()
		t.freeze(0.5)
		check(t._progress() > 0.0 or q[0] == "bump", "%s: its shadow is of the scene (%d ms)" % [q[0], Time.get_ticks_msec() - from])
		print("  %s: longest %.1f s, frozen in %d ms" % [q[0], longest, Time.get_ticks_msec() - from])
		t.queue_free()

	# Watch again, pressed whenever: the scene starts as it did the first time.
	var again = Stage.make("near_miss", [["kitten", "", ""], ["rabbit", "", ""]], 482, 256)
	root.add_child(again)
	var pace: float = again.stands[1].critter.cruise
	for i in 3:
		run(again, 20.0)
	again.play()
	check(again.stands[1].critter.cruise == pace, "the rabbit runs off no faster each time (%.0f, was %.0f)" % [again.stands[1].critter.cruise, pace])
	again.queue_free()
	var nap = Stage.make("nap", [["kitten", "", ""]], 482, 256, false)
	root.add_child(nap)
	for pause in [0.0, 0.3, 1.0]:
		var rn := run(nap, 20.0)
		for i in int(pause / DT):
			nap.step(DT)
		nap.play()
		check(nap.stands[0].critter.mode == "loaf" and nap.playing, "a nap again %.1f s after waking is a nap (%.1f s)" % [pause, rn.t])
		nap.step(DT)
		check(nap.playing, "and goes on")
	nap.queue_free()
	await process_frame

	# What the desk draws round a critter is drawn here: confetti, stars.
	for f in [["celebrate", "_bits"], ["dizzy", "_stars"]]:
		var xs = Stage.make(f[0], [["kitten", "", ""]], 482, 256, false)
		root.add_child(xs)
		xs.play()
		var most := 0
		for i in 60:
			xs.step(DT)
			most = maxi(most, xs.get(f[1]).size())
		check(most >= 3, "%s: has its %s (%d)" % [f[0], f[1], most])
		xs.play()
		check(xs.get(f[1]).size() < 3 or f[0] == "celebrate", "%s: cleared when played again" % f[0])
		xs.queue_free()
		await process_frame

	# A tickle after a pair is the player's doing, not the pair's: it ticks
	# its page.
	var ts = Stage.make("ear_flick", [["kitten", "", ""]], 482, 256, false)
	root.add_child(ts)
	var tk = ts.stands[0].critter
	tk.paired = true
	tk._begin("ear_flick", 1.0)
	check(tk.act_paired, "a move begun by a pair is the pair's")
	tk.paired = false
	tk._begin("tickle", 1.0)
	check(not tk.act_paired, "a tickle after it is not")
	ts.queue_free()
	await process_frame

	# A scene with its own end (two dragons' ring) is whole once it says so.
	for how in ["", "ended"]:
		var ps := Pairs.new()
		ps.logs = false
		var told := []
		ps.seen.connect(func(n, _a, _b, _p): told.append(n))
		var es = Stage.make("sniff", [["kitten", "", ""], ["rabbit", "", ""]], 482, 256)
		root.add_child(es)
		var ep := Pairs.Pair.new()
		ep.name = "sniff"
		ep.a = es.stands[0]
		ep.b = es.stands[1]
		ep.stage = "act"
		ep.length = 600.0
		ep.t = 12.0
		ep.set_meta("over", 0.4)
		if how != "":
			ep.set_meta(how, true)
		ps.active.append(ep)
		ps._finish(ep)
		check(told.size() == (1 if how == "ended" else 0), "a long scene %s" % ("that has ended is seen" if how != "" else "cut short is not"))
		es.queue_free()
		await process_frame

	if not anew:   # drawn anew, they let go of their own (critters/drawn.gd)
		await art_checks()

	# An unseen page's shadow: gone to a little each frame, the same moment.
	var soon = Stage.make("near_miss", [["kitten", "", ""], ["rabbit", "", ""]], 482, 256)
	root.add_child(soon)
	soon.freeze_soon(0.5)
	check(not soon.frozen and not soon.holder.visible, "nothing shows on the way to a shadow's moment")
	var longest := 0
	for i in 600:
		if soon.frozen:
			break
		var from := Time.get_ticks_usec()
		soon._go_on(1199)
		longest = maxi(longest, Time.get_ticks_usec() - from)
	check(soon.frozen and soon.holder.visible and soon._progress() >= 0.5, "it gets there (%.2f)" % soon._progress())
	check(longest < 200000, "no frame waits long for it (%d ms)" % (longest / 1000))
	soon.play()
	check(soon.playing and not soon.frozen, "and it can still be played")
	soon.queue_free()
	await process_frame

	print("%d checks, %d failed" % [checks, fails])
	preload("res://critters/dragon.gd").finish_reading()   # none may outlive the scripts
	quit(1 if fails > 0 else 0)


func art_checks() -> void:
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
	# While the pages turn the last few sets stay, so a page turned back to
	# does not draw its critters again; all go with the book.
	var turned := []
	var was = null
	for v in [["kitten", "snow"], ["rabbit", "lop"], ["kitten", "calico"], ["panda", ""], ["otter", ""], ["squirrel", ""], ["hedgehog", ""], ["turtle", ""], ["duckling", ""]]:
		if not Critter._textures.has(v[0] if v[1] == "" else "/".join(v)):
			turned.append(v[0] if v[1] == "" else "/".join(v))
		var next = Stage.make("groom", [[v[0], v[1], ""]], 300, 220, false)
		root.add_child(next)
		if was != null:
			was.queue_free()
		was = next
		for i in 3:
			await process_frame
	var left := turned.filter(func(k): return Critter._textures.has(k))
	check(turned.size() > Stage.KEEP and left == turned.slice(-Stage.KEEP), "the last %d sets stay while the pages turn: %s of %s" % [Stage.KEEP, left, turned])
	was.queue_free()
	for i in 3:
		await process_frame
	check(not turned.any(func(k): return Critter._textures.has(k)), "and go when the book is left")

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


func shadow_checks() -> void:
	# A critter drawn anew is one picture: in shadow it is told where its eyes are, and whether they are open.
	for q in [["tail_swish", "kitten", 0.15, 1.0], ["sit_and_look", "otter", 0.5, 1.0], ["yawn", "rabbit", 0.5, -1.0], ["tickle", "otter", 0.5, -1.0], ["nap", "panda", 0.5, -1.0]]:
		var st = Stage.make(q[0], [[q[1], "", ""]], 482, 240, false)
		root.add_child(st)
		st.shade(Color("#5a4a8a"))
		st.freeze(q[2])
		var m: ShaderMaterial = st.stands[0].critter.pic.body.material
		var eyes := ["eye_a", "eye_b"].map(func(k): return signf(m.get_shader_parameter(k).w))
		check(m.get_shader_parameter("shade") == Color("#5a4a8a") and eyes == [q[3], q[3]], "%s: a %s's shadow, its eyes %s (%s)" % [q[0], q[1], "open" if q[3] > 0.0 else "shut", eyes])
		st.queue_free()
		await process_frame


func drawn(n: Node, at: Transform2D) -> Rect2:
	# What is drawn under n, props and all: each picture's opaque part.
	var r := Rect2()
	for c in n.get_children():
		if not c is Node2D or not c.visible or c.modulate.a < 0.05:
			continue
		var here: Transform2D = at * c.transform
		var mine := drawn(c, here)
		if c is Sprite2D and c.texture != null:
			var own: Rect2 = c.get_rect()
			if c.texture.has_meta("ink"):
				var ink: Rect2 = c.texture.get_meta("ink")
				own = Rect2(own.position + ink.position, ink.size)
			if own.size.x > 1.0:
				mine = here * own if mine.size == Vector2.ZERO else mine.merge(here * own)
		if mine.size != Vector2.ZERO:
			r = mine if r.size == Vector2.ZERO else r.merge(mine)
	return r


func coloured(n: Node, in_shadow: bool, st, out: Array) -> void:
	# The pictures under n that a shadow does not cover, but for the eyes.
	for c in n.get_children():
		if not c is CanvasItem or not c.visible or st.stands.any(func(s): return c in [s.critter.eyes, s.critter.get("eye_side")]):
			continue
		var dark: bool = c.material is ShaderMaterial or (in_shadow and c.use_parent_material)
		if c is Sprite2D and c.texture != null and not dark:
			out.append(str(c.get_path()).get_slice("/", c.get_path().get_name_count() - 1))
		coloured(c, dark, st, out)


func dragon_checks() -> void:
	# The moves it shares with others it does by clips of its own.
	var jade := ["dragon", "", "jade"]
	for b in ["stretch", "chase_tail", "sneeze"]:
		var st = Stage.make(b, [jade], 482, 240, false)
		root.add_child(st)
		st.play()
		var did := false
		var t := 0.0
		while st.playing and t < 20.0:
			st.step(DT)
			t += DT
			did = did or str(st.stands[0].critter.cur).begins_with("act-")
		check(did and not st.playing, "%s: the dragon does it, and it ends (%.1f s)" % [b, t])
		st.queue_free()
		await process_frame
	# Each of its scenes has a stage its own size (book_stage.gd ROOM): all of
	# it is on the stage, and the stage is no larger than it needs to be.
	var nip := false
	for name in ["clip:fire", "clip:smokerings", "stretch", "chase_tail", "sneeze", "nap"] + Pairs.PAIRS.keys().filter(func(n): return str(n).begins_with("dragon")) + ["dragon_ring"]:
		var two: bool = Pairs.PAIRS.has(name)
		var st = Stage.make(name, [[Pairs.PAIRS[name][3][0], "", ""], jade] if two else [jade], 482, 240, two)
		root.add_child(st)
		st.promised = "nip" if name == "dragon_ring" and not nip else ""   # the ring with its nip, then as it may come
		nip = nip or name == "dragon_ring"
		var told := []
		st.pairs.seen.connect(func(n, _a, _b, _p): told.append(n))
		st.play()
		check(not two or st.area.has_point(st.stands[1].critter.position), "%s: the dragon is on the stage" % name)
		if two:   # the other one waits on the ground below the cloud, not up beside it
			var a = st.stands[0]
			var up: float = st.stands[1].y + float(st.pairs.active[0].get_meta("dy", 0.0)) - a.y
			check(absf(up) < 1.0, "%s: the one that comes over starts on the floor (%.0f px above it)" % [name, up])
			check(absf(a.spin.position.x - a.critter.position.x) < 1.0, "%s: and is drawn where it starts" % name)
		var all := Rect2()
		var t := 0.0
		while st.playing and t < 90.0:
			st.step(DT)
			t += DT
			if not two or (not st.pairs.active.is_empty() and st.pairs.active[0].stage == "act"):
				var now := drawn(st.holder, st.holder.transform)
				all = now if all.size == Vector2.ZERO else all.merge(now)
		check(not st.playing, "%s: plays to its end (%.1f s)" % [name, t])
		check(told == ([name] if two else []), "%s: and is told of as seen (%s)" % [name, told])
		check(Rect2(0, 0, 482, 240).encloses(all), "%s: all of it is on the stage (%s)" % [name, all])
		check(st.holder.scale.x >= Stage.ROOM_MAX or all.size.x > 482 * 0.85 or all.size.y > 240 * 0.85, "%s: it fills the stage (%s)" % [name, all])
		st.queue_free()
		await process_frame
	# Pressed again part way through, it is played from its start: the dragon's picture goes back to its rest too.
	for name in ["clip:fire", "dragon_roll"]:
		var two: bool = Pairs.PAIRS.has(name)
		var st = Stage.make(name, [["hedgehog", "", ""], jade] if two else [jade], 482, 240, two)
		root.add_child(st)
		var d = st.stands[-1].critter
		st.play()
		var t := 0.0
		while not (str(d.cur).begins_with("act-") and d.cur_t > 1.0) and t < 30.0:
			st.step(DT)
			t += DT
		check(d.cur_t > 1.0, "%s: the dragon is in the middle of it" % name)
		st.play()
		st.step(DT)
		check(not str(d.cur).begins_with("act-") or d.cur_t < 0.2, "%s: played again, it starts again (%s, %.1f s in)" % [name, d.cur, d.cur_t])
		t = 0.0
		var did := false
		while st.playing and t < 60.0:
			st.step(DT)
			t += DT
			did = did or str(d.cur).begins_with("act-")
		check(did and not st.playing, "%s: and plays to its end (%.1f s)" % [name, t])
		st.queue_free()
		await process_frame
	# Unseen, all a scene brings is a shadow, and not only its critters.
	for name in ["dragon_campfire", "dragon_ring"]:
		var st = Stage.make(name, [[Pairs.PAIRS[name][3][0], "", ""], jade], 482, 240)
		root.add_child(st)
		st.shade(Color("#7B5FC0"))
		st.freeze(0.5)
		var bright := []
		coloured(st.holder, false, st, bright)
		check(bright.is_empty(), "%s: nothing shows its own colours unseen (%s)" % [name, bright])
		st.queue_free()
		await process_frame
	# Two of them: stood still half-way they are up, and the nip's page has its nip.
	var ring = Stage.make("dragon_ring", [jade, ["dragon", "", "azure"]], 482, 240)
	root.add_child(ring)
	ring.freeze(0.5)
	check(str(ring.stands[0].critter.cur).begins_with("twin"), "dragon_ring: its shadow is of the ring (%s)" % ring.stands[0].critter.cur)
	ring.promised = "nip"
	for i in 3:
		ring.play()
		var bit := false
		var t := 0.0
		while ring.playing and t < 90.0:
			ring.step(DT)
			t += DT
			bit = bit or ring.stands[0].critter.cur == "twin-bite"
		check(bit and not ring.playing, "the nip: shown every time (%d, %.1f s)" % [i, t])
	# A shadow of a flight: no frame does it all, or waits for a sheet.
	var sky = Stage.make("dragon_aurora", [[Pairs.PAIRS["dragon_aurora"][3][0], "", ""], jade], 482, 240)
	root.add_child(sky)
	sky.shade(Color.PURPLE)
	sky.freeze_soon(0.5)
	var frames := 0
	while not sky.frozen and frames < 4000:
		frames += 1
		sky._go_on(1199)
		await process_frame
	check(sky.frozen and frames > 1, "the aurora's shadow comes in %d frames" % frames)
	sky.queue_free()
	# Another page's leaving takes nothing the open one has asked for and not come to yet.
	var Dragon = preload("res://critters/dragon.gd")
	var next = Stage.make("stretch", [jade], 482, 240, false)
	root.add_child(next)
	await process_frame
	Dragon.ask("jade", "twin-upb")
	await _by_the_clock(2.7)
	Stage._sweep(Dragon)
	check(Dragon._asked.has("jade/twin-upb-far") or Dragon._tex.has("jade/twin-upb-far"), "what the open page will come to stays")
	next.queue_free()
	await process_frame
	# Its sheets are big: page after page, they do not pile up.
	var held: int = ring.stands[0].critter.loaded().size()
	ring.queue_free()
	await _by_the_clock(2.2)
	for i in 2:
		var st = Stage.make("stretch", [jade], 482, 240, false)
		root.add_child(st)
		await process_frame
		if i == 1:
			var now: int = st.stands[0].critter.loaded().size()
			check(now < held and now <= 3, "its sheets go as the pages turn (%d, then %d)" % [held, now])
		st.queue_free()
		await _by_the_clock(2.2 if i == 0 else 0.1)
	# The last one leaving with sheets still being read does not wait for them.
	var last = Stage.make("stretch", [jade], 482, 240, false)
	root.add_child(last)
	await process_frame
	Dragon.finish_reading()
	for v in ["jade", "azure"]:
		for c in ["twin-ring", "twin-bite", "twin-upb"]:
			Dragon.ask(v, c)
	last.queue_free()
	await process_frame
	await process_frame
	check(Dragon._about == 0 and not Dragon._asked.is_empty(), "leaving the last dragon's page waits for no sheet")
	# Nor does one that goes with what it stands in, as on the book's front.
	var box := Node2D.new()
	root.add_child(box)
	box.add_child(Dragon.new())
	box.queue_free()
	await process_frame
	await process_frame
	check(Dragon._about == 0 and not Dragon._asked.is_empty(), "nor does leaving the front with a dragon on it")


func _by_the_clock(s: float) -> void:
	# Real seconds: after a long frame a timer's come at once.
	var from := Time.get_ticks_msec()
	while Time.get_ticks_msec() - from < s * 1000.0:
		await process_frame
