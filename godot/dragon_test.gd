extends SceneTree
## Headless checks for the dragon (critters/dragon.gd, docs/split-build-plan.md
## step 7): it is a full-only Legendary visitor in four secret colours; every
## clip clips.json promises has a sheet in every colour with its frames inside
## it; it never cuts from one pose to another (each change plays its join:
## land, rise, coil, turn) and what it is doing waits for the picture; its
## walk keeps pace with its clouds and stops only where a join can start; its
## sheets load when drawn and are let go a minute after; a preview draws the
## colour it is asked for; and on a wall it stays upright (the host turns and
## mirrors its spin node; the dragon undoes the turn) and comes down its
## spiral backwards.
## Run: godot --headless --path godot --script res://dragon_test.gd

const Species := preload("res://species.gd")
const Dragon := preload("res://critters/dragon.gd")
const CritterView := preload("res://gui/critter_view.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	var look_at := Vector2.INF
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func upright(c: Node2D) -> bool:
	# No turn left on the screen, and not upside down (a mirror is allowed).
	# Multiplied out here: during _init nothing is in the tree yet, so cached global transforms go stale.
	var g := Transform2D.IDENTITY
	var n: Node = c
	while n is Node2D:
		g = (n as Node2D).transform * g
		n = n.get_parent()
	return absf(g.x.y) < 1e-3 and absf(g.y.x) < 1e-3 and g.y.y > 0.0


func run(d, seconds: float, step := 1.0 / 30.0) -> Array:
	# Ticks it; the clips it showed, in order, each once per run of frames.
	var seen := []
	var t := 0.0
	while t < seconds:
		d.tick(step)
		if seen.is_empty() or seen[-1] != d.cur:
			seen.append(d.cur)
		t += step
	return seen


func until(d, clip: String, limit := 30.0, arrived := false) -> Array:
	# Ticks until it shows clip (and has left whatever join got it there).
	var seen := []
	var t := 0.0
	while t < limit:
		d.tick(1.0 / 30.0)
		if seen.is_empty() or seen[-1] != d.cur:
			seen.append(d.cur)
		if d.cur == clip and (d.route.is_empty() or arrived):
			break
		t += 1.0 / 30.0
	return seen


func _init() -> void:
	# The species table.
	var row: Dictionary = Species.row("dragon")
	check(Species.has("dragon") and row.rarity_max == "legendary" and Species.is_special("dragon"), "the dragon is a Legendary visitor")
	check(Species.full_only("dragon"), "and only the full edition meets it")
	check(Species.meetable(["kitten", "dragon"], false) == ["kitten"] and Species.meetable(["kitten", "dragon"], true) == ["kitten", "dragon"],
		"free never meets it, full does")
	check(Species.variants("dragon") == ["jade", "azure", "midnight", "imperial"], "four colours, commonest first: %s" % [Species.variants("dragon")])

	# Every clip in every colour: its sheet, and every frame inside it.
	var info := Dragon.info()
	for c in ["walk", "climb", "sit", "nap", "held", "thrown", "land", "rise", "coil"]:
		check(info.clips.has(c), "clips.json has a %s clip" % c)
	var a := Dragon.atlas_for()
	for colour in Species.variants("dragon"):
		var ok := true
		var missing := []
		for c in info.clips:
			var names: Array = [c] if not info.clips[c].has("layers") else info.clips[c].layers.map(func(l): return c + "-" + l)
			for nm in names:
				var t: Texture2D = Dragon.tex(colour, nm)
				if t == null:
					missing.append(nm)
					continue
				var whole := Rect2(Vector2.ZERO, t.get_size())
				for r in a.regions[c]:
					ok = ok and whole.encloses(r)
		check(missing.is_empty(), "%s: a sheet for every clip (missing %s)" % [colour, missing])
		check(ok, "%s: every frame of every clip is inside its sheet" % colour)
	Dragon.sweep(1e12)
	check(Dragon.loaded().is_empty(), "sheets none draws are let go")

	var world := World.new()
	get_root().add_child(world)
	var spin := Node2D.new()
	var track := Node2D.new()
	world.add_child(spin)
	spin.add_child(track)
	var d = Dragon.new()
	d.species = "dragon"
	d.idles = row.idles
	d.set_variant("midnight")
	track.add_child(d)
	d.setup(world, 600.0, 1, "walk")
	d.mode_left = 1e9
	check(d.variant == "midnight" and d.art_key() == "dragon/midnight" and d.sheet.texture == Dragon.tex("midnight", "walk"),
		"it arrives in the colour it is given, walking")

	# The built game carries every sheet: they are read as files, not imported.
	var presets := FileAccess.get_file_as_string("res://export_presets.cfg")
	var filters := Array(presets.split("\n")).filter(func(l): return l.begins_with("include_filter="))
	check(filters.size() >= 2 and filters.all(func(l): return "art/dragon/*/*.png" in l),
		"both export presets carry art/dragon/*/*.png (%d)" % filters.size())

	# The walk keeps pace with its clouds.
	var frames := {}
	var went := 0.0
	for i in 150:
		var x0: float = d.position.x
		d.tick(1.0 / 30.0)
		went += absf(d.position.x - x0)
		frames[d.sheet.region_rect] = true
	check(frames.size() > 24, "it walks through its walk frames (%d)" % frames.size())
	check(absf(d.cycle_px - float(info.clips.walk.stride) * d.px()) < 0.5,
		"a walk cycle carries it as far as its clouds move (%.1f vs %.1f)" % [d.cycle_px, float(info.clips.walk.stride) * d.px()])
	check(went > 40.0, "and it gets somewhere (%.0f px, either way: it may turn round)" % went)

	# Stopping: it carries on to a stop, lands, then rests.
	d._go_sit()
	var seen := until(d, "sit")
	check(seen.slice(-2) == ["land", "sit"], "walking to resting lands first: %s" % [seen])
	check(d.vx == 0.0, "and stands still on its cloud")
	var stop_frames: Array = info.clips.walk.stops.map(func(f): return int(f))
	# Resting to napping coils, napping to resting uncoils.
	d._go_loaf(30.0)
	seen = until(d, "nap")
	check(seen.slice(-2) == ["coil", "nap"], "resting to napping coils up: %s" % [seen])
	d._wake()
	d.mode_left = 1e9
	seen = until(d, "sit")
	check(seen.slice(-2) == ["coil", "sit"] and d.cur_back == false, "and waking uncoils (the coil backwards): %s" % [seen])
	# Getting up: rise, then the walk carries on from where rise leaves it.
	var xr: float = d.position.x
	d._go_walk()
	d.mode_left = 1e9
	d.want_facing = d.facing
	seen = until(d, "walk")
	check(seen.slice(-2) == ["rise", "walk"], "resting to walking rises first: %s" % [seen])
	var mv: Array = info.clips.rise.moves
	check(absf((d.position.x - xr) - float(mv[0]) * d.px() * d.zoom * d.face_shown) < 1.0,
		"rise leaves it where its walk carries on (%.1f px)" % (d.position.x - xr))
	check(int(d.gait * d._n("walk")) == int(info.clips.rise.walk_from), "on the walk's frame rise ends on")

	# Turning round, if it has a turn: the picture turns only when the clip has played.
	if info.clips.has("turn"):
		var f0: int = d.face_shown
		d.want_facing = -d.facing
		seen = until(d, "turn", 30.0, true)
		check(d.cur == "turn" and d.face_shown == f0, "the picture faces the old way while it turns")
		var turned_at := int(d.gait * d._n("walk"))
		seen = until(d, "walk")
		check(d.face_shown == -f0 and d.facing == -f0, "and the new way after (%d)" % d.face_shown)
		check(turned_at in stop_frames, "it turned at one of its stops (%d)" % turned_at)

	# A move of its own, asked for while walking: it lands first, and the
	# move's time starts with its clip.
	if info.clips.has("act-fire"):
		var len: float = d.clip_length("clip:fire")
		d.start_behaviour("clip:fire", len)
		seen = until(d, "act-fire")
		check(seen.slice(-2) == ["land", "act-fire"], "a move from walking lands first: %s" % [seen])
		check(d.act == "clip:fire" and d.act_t < 0.1, "and its time starts with its clip (%.2f)" % d.act_t)
		seen = run(d, len + 0.5)
		check(d.act == "" and seen.has("sit"), "it plays the move through and rests: %s" % [seen])

	# Picked up and thrown: sudden.
	d.held = true
	d.tick(0.05)
	check(d.cur == "held", "held plays held at once")
	d.held = false
	d._go_walk()
	d.airborne = true
	d.air_y = 80.0
	d.air_vy = -200.0
	d.tick(0.01)
	check(d.cur == "thrown", "thrown plays thrown at once")
	d.airborne = false
	d.air_y = 0.0
	d.tick(0.01)
	check(upright(d) and d.rotation == 0.0, "on the floor it is upright")

	# Up the right wall: the host turns the spin node a quarter left.
	spin.rotation = -PI * 0.5
	d.climbing = true
	d.tick(0.01)
	check(d.cur == "climb", "climbing plays its spiral")
	check(upright(d), "and the dragon stays upright on the wall (rotation %.2f)" % d.rotation)
	var regions: Array = Dragon.atlas_for().regions.climb
	var r0: Rect2 = d.sheet.region_rect
	d.tick(0.06)
	var up_step: int = regions.find(d.sheet.region_rect) - regions.find(r0)
	# Down the left wall, mirrored by the host.
	spin.rotation = PI * 0.5
	spin.scale = Vector2(-1, 1)
	d.tick(0.01)
	check(upright(d), "upright going down the left wall too (rotation %.2f)" % d.rotation)
	r0 = d.sheet.region_rect
	d.tick(0.06)
	var down_step: int = regions.find(d.sheet.region_rect) - regions.find(r0)
	check(up_step > 0 and down_step < 0, "it spirals up the coil and comes down it backwards (%d, %d)" % [up_step, down_step])
	check(d.draw_off.x != 0.0, "set off the wall onto the screen")
	spin.rotation = 0.0
	spin.scale = Vector2.ONE
	d.climbing = false
	d.tick(0.01)
	check(upright(d) and d.rotation == 0.0 and d.draw_off == Vector2.ZERO, "and back on the floor, as it was")

	# Sheets: kept while drawn, let go a minute after the last drew them.
	var now := Dragon.now_s()
	Dragon.sweep(now + 30.0)
	check(Dragon.loaded().has("midnight/" + d.cur), "a sheet drawn half a minute ago is kept")
	Dragon.sweep(now + 61.0)
	check(not Dragon.loaded().has("midnight/" + d.cur), "and let go a minute after")
	d.tick(0.01)
	check(Dragon.loaded().has("midnight/" + d.cur) and d.sheet.texture != null, "and loaded again when it is next drawn")

	# A preview draws the colour it is asked for.
	var v = CritterView.make("dragon", 104, 96, 0.9, "sit", false, -1, [], false, {}, "imperial")
	get_root().add_child(v)
	check(v.critter.variant == "imperial" and v.critter.sheet.texture == Dragon.tex("imperial", "sit"), "a preview draws the colour asked for, resting")

	print("DRAGON TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
