extends SceneTree
## Headless checks for gui/critter_view.gd's drawn_rect and fit, which the
## Collection's cards and the Settings previews are sized by. The views are
## built outside the tree, as every real caller builds them, and only then
## added to the root.
## Run: godot --headless --path godot --script res://critter_view_test.gd

const Customs := preload("res://customs.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")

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
		var ink: Rect2 = s.texture.get_meta("ink")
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
