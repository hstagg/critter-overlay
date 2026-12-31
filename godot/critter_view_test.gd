extends SceneTree
## Headless checks for gui/critter_view.gd's drawn_rect and fit, which the
## Collection's cards and the Settings previews are sized by. The views are
## built outside the tree, as every real caller builds them, and only then
## added to the root.
##
## And for its still pictures (picture(), the Shop's 60 tiles): each cost a
## rig, a viewport and a read back from the graphics card on every build of
## the page, about a second in all on the test VM (2026-12-09), and Settings
## builds its page again on every change. A picture once drawn is now kept.
## The drawing itself needs a graphics card, so this checks the keeping.
## Run: godot --headless --path godot --script res://critter_view_test.gd

const Customs := preload("res://customs.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")

var fails := 0
var checks := 0
var done := false


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func clear_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func engine_rect(c: Node2D) -> Rect2:
	# drawn_rect by the engine's own numbers, for a critter in the tree.
	var r := Rect2()
	var any := false
	for s in c._sprites:
		if not s.is_visible_in_tree():
			continue
		var ink: Rect2 = s.texture.get_meta("ink", Rect2(Vector2.ZERO, s.get_rect().size))   # the dragon's frames are cut to size
		if ink.size == Vector2.ZERO:
			continue
		var g: Rect2 = s.get_global_transform() * Rect2(s.get_rect().position + ink.position, ink.size)
		r = g if not any else r.merge(g)
		any = true
	return r


func card(sp: String, w: int, h: int) -> SubViewportContainer:
	# A Collection card's well, built as collection.gd builds it.
	var view := SubViewportContainer.new()
	view.custom_minimum_size = Vector2(w, h + 2)
	var vp := SubViewport.new()
	vp.size = Vector2i(w, h + 2)
	view.add_child(vp)
	var floor := CritterView.Floor.new()
	floor.floor_y = h - 6
	vp.add_child(floor)
	var critter = Species.row(sp)["script"].new()
	critter.idles = Species.row(sp)["idles"]
	var holder := Node2D.new()
	vp.add_child(holder)
	holder.add_child(critter)
	critter.setup(floor, w * 0.5, -1, "sit")
	critter.mode_left = INF
	critter.tick(1.0 / 30.0)
	CritterView.fit(critter, holder, floor, w, h)
	view.set_meta("critter", critter)
	return view


func _process(_delta: float) -> bool:
	if done:
		return true
	done = true
	var root := "user://critter_view_test"
	clear_dir(root)
	Customs.dir = root.path_join("custom")

	# A homemade critter is one Polygon2D picture beside the cast's Sprite2D parts.
	var img := Image.create(100, 100, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	img.fill_rect(Rect2i(20, 10, 60, 80), Color(0.8, 0.5, 0.3))
	var id := Customs.add("Measured", [img])
	var home = CritterView.make(id, 160, 140)
	var r: Rect2 = CritterView.drawn_rect(home.critter)
	check(r.size.x > 10.0 and r.size.y > 10.0, "a homemade critter's picture is measured outside the tree (got %s)" % r.size)

	var cast = CritterView.make("kitten", 160, 140)
	check(CritterView.drawn_rect(cast.critter).size.x > 10.0, "a kitten's parts are measured outside the tree")

	# Big critters in small previews, each with the box it must fit:
	# [view, critter, w, h, what].
	var cases := []
	for sp in ["panda", "otter", "rabbit"]:
		var v = CritterView.make(sp, 54, 54, 0.6)
		cases.append([v, v.critter, 54, 54, "a %s in a 54px well" % sp])
		check(v.critter.get_parent().scale.x < 0.6, "a %s is shrunk for a 54px well (scale %.2f)" % [sp, v.critter.get_parent().scale.x])
	var bare = CritterView.make("kitten", 54, 54, 0.6)
	var hat = CritterView.make("kitten", 54, 54, 0.6, "sit", false, -1, ["wizard_hat"])
	cases.append([hat, hat.critter, 54, 54, "a kitten in a wizard hat"])
	check(hat.critter.get_parent().scale.x < bare.critter.get_parent().scale.x, "a hat is measured: the kitten wearing it is shrunk more")
	# The dragon's cloud hangs below its feet, and was cut off flat on its page.
	for box in [[220, 208, 1.9], [100, 80, 0.8], [50, 42, 0.37]]:
		for sp in ["dragon", "squirrel"]:
			var v = CritterView.make(sp, box[0], box[1], box[2])
			cases.append([v, v.critter, box[0], box[1], "a %s's page and tiles" % sp])
	var well := card("panda", 244, 110)
	cases.append([well, well.get_meta("critter"), 244, 110, "a panda's Collection card"])

	for cs in cases:
		var c: Node2D = cs[1]
		var outside: Rect2 = CritterView.drawn_rect(c)
		get_root().add_child(cs[0])
		var inside := engine_rect(c)
		check(outside.position.distance_to(inside.position) < 0.5 and outside.size.distance_to(inside.size) < 0.5,
			"%s: measured the same outside the tree as in it (%s vs %s)" % [cs[4], outside, inside])
		var box := Rect2(0, 0, cs[2], cs[3]).grow(0.5)
		check(box.encloses(inside), "%s fits its %dx%d box (drawn %s)" % [cs[4], cs[2], cs[3], inside])

	get_root().add_child(home)
	get_root().add_child(cast)
	r = CritterView.drawn_rect(home.critter)
	check(r.size.x > 10.0 and r.size.y > 10.0, "a homemade critter's picture is measured in the tree (got %s)" % r.size)
	check(CritterView.drawn_rect(cast.critter).size.x > 10.0, "a kitten's parts are measured in the tree")

	_stills(id)
	_close_ups()

	for cs in cases:
		cs[0].queue_free()
	home.queue_free()
	cast.queue_free()
	bare.free()
	Customs.remove(id)
	clear_dir(root)
	print("CRITTER VIEW TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
	return true


func _close_ups() -> void:
	# The Shop's tiles: nearer than the whole critter, with its head in the
	# middle and nothing cut off at the top, whatever it wears. And all of
	# each thing it can wear is in the picture: 37 of 542 were cut, a scarf
	# on the panda by nearly half.
	for sp in Species.DATA:
		if Species.is_special(sp):
			continue
		for item in ["", "wizard_hat", "clover_clip"]:
			var on: Array = [item] if item != "" else []
			var whole = CritterView.make(sp, 120, 84, 0.62, "sit", false, -1, on)
			var nearer: float = 1.0 / whole.critter.get_parent().scale.x
			whole.free()
			var v = CritterView.new()
			v.close = 2.0
			v._build(sp, 120, 84, 0.62, "sit", false, -1, on, {})
			var r: Rect2 = CritterView.drawn_rect(v.critter)
			var s: float = v.critter.get_parent().scale.x
			nearer *= s
			var head: Vector2 = (v.critter.transform * v.critter.head.position) * s
			check(nearer > 1.25 and nearer < 2.01 and absf(head.x - 60.0) < 1.0 and head.y < 80.0 and r.position.y > 0.0 and r.end.y >= 78.0,
				"%s in %s, close to: %.2f times nearer, head at %s, drawn %s" % [sp, item, nearer, head, r])
			v.free()
		var cut := []
		for item in Wear.ITEMS:
			if not Wear.fits(item, sp):
				continue
			var v = CritterView.new()
			v.close = 2.0
			v._build(sp, 120, 84, 0.62, "sit", false, -1, [item], {})
			var r: Rect2 = CritterView.worn_rect(v.critter)
			if r.size.y > 0.0 and not Rect2(0, 0, 120, 84).encloses(r):
				cut.append("%s %s" % [item, r])
			v.free()
		check(cut.is_empty(), "%s: all of what it wears is in the picture %s" % [sp, cut])


func _stills(homemade: String) -> void:
	var first = CritterView.picture("kitten", 120, 84, 0.62, ["wizard_hat"])
	check(first is SubViewportContainer and first.still and first._key != "",
		"a still not drawn before is drawn: a view that knows where to keep its picture")
	var ink := Image.create(120, 84, false, Image.FORMAT_RGBA8)
	ink.fill(Color(0, 0, 0, 0))
	CritterView._keep(first._key, ink)
	check(CritterView._stills.is_empty(), "a frame with nothing drawn on it is not kept")
	ink.fill_rect(Rect2i(40, 20, 40, 60), Color(0.8, 0.5, 0.3))
	var tex := CritterView._keep(first._key, ink)
	var again = CritterView.picture("kitten", 120, 84, 0.62, ["wizard_hat"])
	check(again is TextureRect and again.texture == tex and again.custom_minimum_size == Vector2(120, 84),
		"asked for again, it is the picture already drawn, there at once")
	check(again.mouse_filter == Control.MOUSE_FILTER_IGNORE, "and a click goes through it to its tile")
	for other in [["kitten", 120, 84, ["baseball_cap"]], ["panda", 120, 84, ["wizard_hat"]], ["kitten", 60, 84, ["wizard_hat"]]]:
		var v = CritterView.picture(other[0], other[1], other[2], 0.62, other[3])
		check(v is SubViewportContainer, "another critter, size or hat is another picture: %s" % [other])
		v.free()
	var mine = CritterView.picture(homemade, 120, 84)
	CritterView._keep(mine._key, ink)
	var same = CritterView.picture(homemade, 120, 84)
	check(mine is SubViewportContainer and same is TextureRect, "a homemade critter's picture is kept too")
	same.free()
	Customs.record_visit(homemade)
	same = CritterView.picture(homemade, 120, 84)
	check(same is TextureRect, "and still after a visit, which its record counts")
	same.free()
	for change in ["rev", "size"]:   # what new art bumps (bump_rev()), and its size on My critters
		Customs.all[homemade][change] = Customs.all[homemade].get(change, 0) + 1
		var changed = CritterView.picture(homemade, 120, 84)
		check(changed is SubViewportContainer, "until it changes under the same name: its " + change)
		CritterView._keep(changed._key, ink)
		changed.free()
	for i in CritterView.STILLS_MAX:
		CritterView._keep("k%d" % i, ink)
	check(CritterView._stills.size() <= CritterView.STILLS_MAX, "kept pictures do not pile up without end: %d" % CritterView._stills.size())
	first.free()
	again.free()
	mine.free()
	var stand := Control.new()   # a face in the Behaviour Book's Done by row
	stand.custom_minimum_size = Vector2(36, 34)
	stand.size = Vector2(36, 34)
	root.add_child(stand)
	var before := Control.new()
	stand.add_child(before)
	var drawn = CritterView.make("kitten", 44, 34, 0.3, "sit", false, -1, [], true)
	drawn.position.x = -4
	stand.add_child(drawn)
	stand.add_child(Control.new())
	var pic := CritterView._still_of(tex, Vector2(44, 34))
	drawn._give_place(pic)
	check(pic.position == Vector2(-4, 0) and pic.get_index() == 1 and drawn.is_queued_for_deletion(),
		"a still's picture stands where the still stood: at %s, number %d" % [pic.position, pic.get_index()])
	stand.free()
	var view := FileAccess.get_file_as_string("res://gui/critter_view.gd")
	check(view.contains("var img := _vp.get_texture().get_image()") and view.contains("_keep(_key, img)"), "a still keeps what it drew")
	check(view.contains("pic.modulate = modulate") and view.contains("pic.material = material"), "and its picture keeps what the view was given (a critter not yet met is a shadow: light.gd)")
	check(FileAccess.get_file_as_string("res://gui/settings_pages.gd").contains("CritterView.picture(sp, 120, 84, 0.62, [id]"),
		"the Shop's tiles are kept pictures")
