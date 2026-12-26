extends SceneTree
## Headless checks for the dragon (critters/dragon.gd, docs/split-build-plan.md
## step 7): it is a full-only Legendary visitor in four secret colours; every
## clip clips.json promises has a sheet in every colour with its frames inside
## it; it never cuts from one pose to another (each change plays its join:
## land, rise, coil, wake, turn, dizzy, drop) and what it is doing waits for
## the picture; its walk keeps pace with its clouds and stops only where a
## join can start; clips that go somewhere take it there smoothly; round the
## screen's edges it springs at each wall, spirals up or down it and swings
## off, without a jump; its sheets load when drawn and are let go a minute
## after; and a preview draws the colour it is asked for.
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
	var host = null
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


class Screen:
	var area := Rect2(0, 0, 1920, 1040)


class Host extends Node:
	# What the dragon uses of host.gd: how it is thrown, and the way round the screen's edges.
	const HostScript := preload("res://host.gd")
	var state := "live"
	var kind := "roam"
	var throw_v := Vector2.ZERO
	var y := 300.0
	var main = Screen.new()
	var edges := PackedFloat32Array([1920.0, 920.0, 1920.0, 920.0])
	var edges_ledge := 120.0
	func _edge_pose(s: float) -> Array:
		var r: Rect2 = main.area
		var d := fposmod(s, 2.0 * (1920.0 + 920.0))
		if d < 1920.0:
			return [Vector2(d, r.end.y), 0.0, false]
		d -= 1920.0
		if d < 920.0:
			return [Vector2(r.end.x, r.end.y - d), -PI * 0.5, false]
		d -= 920.0
		if d < 1920.0:
			return [Vector2(r.end.x - d, 120.0), 0.0, true]
		return [Vector2(0.0, 120.0 + d - 1920.0), PI * 0.5, false]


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
	for c in ["walk", "turn", "land", "rise", "sit", "coil", "nap", "wake", "pickup", "pickup-walk", "held", "fling", "thrown", "dizzy", "drop", "climbin", "climb", "climbout", "divein", "descend", "diveout"]:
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
				for r in a.at[nm]:
					ok = ok and whole.encloses(r[0])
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
	var host := Host.new()
	world.host = host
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
	check(frames.size() > 48, "it walks through its walk frames (%d)" % frames.size())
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
	check(seen.slice(-2) == ["wake", "sit"], "and waking draws itself out of the pile: %s" % [seen])
	# Getting up: rise, then the walk carries on from where rise leaves it.
	var xr: float = d.position.x
	d._go_walk()
	d.mode_left = 1e9
	d.want_facing = d.facing
	seen = until(d, "walk")
	check(seen.slice(-2) == ["rise", "walk"], "resting to walking rises first: %s" % [seen])
	var mv: Array = info.clips.rise.path[-1]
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
		# On every frame the picture is flipped the way it faces: the clip and the flip change together.
		var flash := false
		for i in 200:
			d.tick(1.0 / 60.0)
			flash = flash or signf(d.scale.x) != float(d.face_shown)
			if d.cur == "walk":
				break
		check(not flash, "the turn never flashes its mirror image")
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

	# Picked up and flung: sudden, head first. When it stops it is dizzy, hauls itself onto a cloud and rests.
	d.held = true
	d.tick(0.05)
	check(d.cur == "pickup", "picked up, it is lifted off its cloud (%s)" % d.cur)
	seen = until(d, "held", 2.0)
	check(d.cur == "held", "and hangs: %s" % [seen])
	host.state = "sliding"
	# Whichever way it goes, and at each bounce off a side of the screen: it never turns into its mirror image.
	var was: int = d.face_shown
	var turned := false
	for v in [-900.0 * was, 700.0 * was, -500.0 * was]:
		host.throw_v = Vector2(v, 0)
		d.tick(0.01)
		if v == -900.0 * was:
			check(d.cur == "fling", "thrown, it is flung (%s)" % d.cur)
		for i in 12:
			d.tick(1.0 / 30.0)
			turned = turned or d.face_shown != was or d.facing != was
	check(not turned, "thrown and bouncing, it goes on facing the way it was")
	check(d.cur == "thrown", "and flies")
	host.state = "live"
	host.throw_v = Vector2.ZERO
	d.held = false
	d.start_behaviour("dizzy", 3.0)
	d._go_sit()
	d.mode_left = 1e9
	check(d.act == "", "being dizzy is a clip, not a move that ends before it is over it")
	var xd: float = d.position.x
	seen = until(d, "sit")
	check(seen.slice(-2) == ["dizzy", "sit"], "it comes round dizzy, crawls onto its cloud and rests: %s" % [seen])
	var on: Array = info.clips.dizzy.path[-1]
	check(absf((d.position.x - xd) - float(on[0]) * d.face_shown * d.px() * d.zoom) < 1.0, "on the cloud that came up ahead of it (%.0f px)" % (d.position.x - xd))
	d.held = true
	d.tick(0.05)
	d.held = false
	seen = until(d, "sit")
	check(seen.slice(-2) == ["drop", "sit"], "let go gently, it isn't dizzy: %s" % [seen])

	# Let go close to the side of the screen it faces, it stays on the screen.
	var x0: float = d.position.x
	for way in [1, -1]:
		d.facing = way
		d.want_facing = way
		d.face_shown = way
		d.position.x = 1920.0 - 104.0 if way > 0 else 104.0
		d.held = true
		d.tick(0.05)
		d.held = false
		until(d, "sit")
		var edge: float = d.position.x + way * (d.atlas.box.sit as Rect2).end.x * d.px()
		check(edge <= 1922.0 and edge >= -2.0, "let go by the side of the screen, it stays on it (facing %d: to %.0f)" % [way, edge])
		check(d.path_scale == Vector2.ONE, "and goes its own way again after")
	d.position.x = x0

	# Its place never jumps in a clip that goes somewhere: each step is as small as the picture's.
	for c in info.clips:
		var way: Array = info.clips[c].get("path", [])
		var most := 0.0
		for i in range(1, way.size()):
			most = maxf(most, Vector2(way[i][0], way[i][1]).distance_to(Vector2(way[i - 1][0], way[i - 1][1])))
		check(most * d.px() <= 24.0, "%s goes smoothly (%.1f px in a frame)" % [c, most * d.px()])

	# Its head never swaps sides: from one frame to the next it turns a little at a time (turning round, it flipped to
	# its mirror image between two frames, its body still going the old way).
	for c in info.clips:
		var heads: Array = info.clips[c].head
		var worst := 0.0
		var where := 0
		for i in range(1, heads.size()):
			var turn := absf(wrapf(float(heads[i][4]) - float(heads[i - 1][4]), -180.0, 180.0))
			# Straight up or down its snout has no side: there a turn is only a roll.
			if turn > worst and absf(cos(deg_to_rad(float(heads[i][3])))) > 0.5:
				worst = turn
				where = i
		check(worst <= 50.0, "%s: its head turns smoothly (%.0f degrees at frame %d)" % [c, worst, where])

	# Asleep, its Zs are drawn the right way round whichever way it faces, and go when it wakes.
	for way in [1, -1]:
		d.cur = "nap"
		d.face_shown = way
		d.snore = null
		for i in 30:
			d._snore(1.0 / 30.0)
		d._apply({})
		check(d.snore != null and d.snore.visible and d.snore.scale.x * d.scale.x * d.body.scale.x > 0.0, "its Zs read the right way round (facing %d)" % way)
	d.cur = "wake"
	for i in 30:
		d._snore(1.0 / 30.0)
	check(not d.snore.visible, "and are gone when it wakes")

	# Every picture is the one its list of frames was made with: from another run of the exporter, frames come out shifted.
	var pictures := {}
	for n in info.props:
		pictures["props/" + n] = info.props[n].rects.all
	for c in info.clips:
		for layer in info.clips[c].rects:
			pictures["jade/" + c + ("" if layer == "all" else "-" + layer)] = info.clips[c].rects[layer]
	for key in pictures:
		var spots: Array = pictures[key]
		var far := Vector2.ZERO
		for i in range(0, spots.size(), 6):
			far = far.max(Vector2(spots[i] + spots[i + 2], spots[i + 1] + spots[i + 3]))
		var pic: Image = Dragon._read(key)
		check(pic != null and Vector2(pic.get_size()) == far + Vector2.ONE, "%s: its frames are where its list says (%s, listed %s)" % [key, pic.get_size() if pic != null else "no picture", far + Vector2.ONE])

	# A partner goes back to its own window, behind the dragon's, only when the dragon's head is clear of it: else the
	# head jumps in front of its face.
	for c in info.clips:
		for n in info.clips[c].get("scripts", {}):
			var guest: Dictionary = info.clips[c].scripts[n].get("guest", {})
			if guest.has("to"):
				var head_x := float(info.clips[c].head[int(float(guest.to) * float(info.clips[c].fps))][0])
				check(absf(head_x - float(guest.at[-1][0])) > 100.0, "%s: the dragon's head is clear of its partner when it is put back (%.0f)" % [n, absf(head_x - float(guest.at[-1][0]))])

	# Nothing it draws is cut off by its window (host.gd: its feet stand 50 px below the middle).
	var half: float = float(row.window) * 0.5
	for c in info.clips:
		if c.begins_with("twin"):
			continue   # those are about the ring's middle: dragon_pairs.gd sets the window over it
		var b: Array = info.clips[c].box
		var r := Rect2(b[0], b[1], b[2], b[3])
		var px1: float = d.px()
		check(r.position.x * px1 >= -half and r.end.x * px1 <= half and r.position.y * px1 >= -half - 50.0 and r.end.y * px1 <= half - 50.0,
			"%s fits in its window (%.0f to %.0f across, %.0f to %.0f down)" % [c, r.position.x * px1, r.end.x * px1, r.position.y * px1, r.end.y * px1])

	# Round the screen's edges, both ways: it springs at each corner, spirals the wall in whole turns, and swings
	# off onto the ledge or the floor, always upright and never jumping.
	for way in [1, -1]:
		host.kind = "perimeter"
		d.wall = ""
		d.climbing = false
		d.position.x = 1300.0 if way > 0 else 600.0
		d.facing = way
		d.want_facing = way
		d.face_shown = way
		d.route.clear()
		d.cur = "walk"
		d.gait = 0.0
		d._go_walk()
		d.cruise = 60.0
		var order := []
		var jump := 0.0
		var off := 0.0
		var at := Vector2.INF
		var t := 0.0
		while t < 400.0 and order.size() < 9:
			d.mode_left = 1e9
			d.want_facing = d.facing
			d.tick(1.0 / 30.0)
			var q: Array = d.edge_place(host._edge_pose(d.position.x))
			if at != Vector2.INF:
				jump = maxf(jump, (q[0] as Vector2).distance_to(at))
			at = q[0]
			off = maxf(off, absf(q[1]))
			if order.is_empty() or order[-1] != d.cur:
				order.append(d.cur)
			t += 1.0 / 30.0
		var want := ["walk", "climbin", "climb", "climbout", "walk", "divein", "descend", "diveout", "walk"]
		check(order == want, "going %s it walks, springs at the wall, spirals up, swings off, and the same going down: %s" % ["right" if way > 0 else "left", order])
		check(jump <= 14.0, "and never jumps (%.1f px in a frame)" % jump)
		check(off == 0.0, "nor is it ever turned on its side")
		check(d.facing == way, "still going round the same way")
	host.kind = "roam"
	d.climbing = false
	d.position.x = 700.0
	d._go_sit()
	d.mode_left = 1e9
	until(d, "sit")
	check(upright(d), "and back on the floor, as it was")

	# A bump and a hello make the others hop. It has no hop, so it never leaves the ground: it did, and never landed,
	# and for the rest of its visit it started nothing more and counted as busy, which held the others back too.
	for way in ["bump", "hello"]:
		d._go_sit()
		d.mode_left = 1e9
		until(d, "sit")
		check(d.can_start_behaviour(), "at rest it can be given a move")
		if way == "bump":
			d.poke()
		else:
			d.start_behaviour("hello", 1.2)
		run(d, 5.0)
		check(not d.airborne and d.can_start_behaviour(), "and can again after a %s" % way)

	# Sheets: kept while drawn, let go a minute after the last drew them.
	var now := Dragon.now_s()
	Dragon.sweep(now + 30.0)
	check(Dragon.loaded().has("midnight/" + d.cur), "a sheet drawn half a minute ago is kept")
	Dragon.sweep(now + 61.0)
	check(not Dragon.loaded().has("midnight/" + d.cur), "and let go a minute after")
	d.tick(0.01)
	check(Dragon.loaded().has("midnight/" + d.cur) and d.sheet.texture != null, "and loaded again when it is next drawn")

	# A clip that goes round something has a near layer, and it lets go of its sheet when it is over: a hidden layer that
	# kept it held up to 32 MB for the rest of the visit, where loaded() could not see it.
	d._show("act-hoard", 0)
	var hoard: WeakRef = weakref(d.near.texture)
	check(hoard.get_ref() != null, "the hoard has a near layer")
	d._show("sit", 0)
	Dragon.sweep(Dragon.now_s() + 61.0)
	check(hoard.get_ref() == null, "and its sheet goes a minute after the hoard is over")
	d._show("sit", 0)

	# A preview draws the colour it is asked for.
	var v = CritterView.make("dragon", 104, 96, 0.9, "sit", false, -1, [], false, {}, "imperial")
	get_root().add_child(v)
	check(v.critter.variant == "imperial" and v.critter.sheet.texture == Dragon.tex("imperial", "sit"), "a preview draws the colour asked for, resting")

	print("DRAGON TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
