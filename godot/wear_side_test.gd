extends SceneTree
## Clothes on the side face of the critters that sit facing you and walk
## side-on (hedgehog, turtle, squirrel, otter, unicorn, and homemade ones):
## critter.gd _place_wear_on(). Reported 2026-12-06: "some items like glasses
## dont show when the critter is facing the side even though you can still see
## an eye", and "some hats dont fit correctly in the side profile".
## - Every face item has a side drawing for each of the five; the hoods and
##   headphones have one for the four in profile (the otter's three-quarter
##   face wears the sitting drawing well).
## - wear_draw.gd's side glasses are build.py's: the very text of the shipped
##   files.
## - Sitting, everything is the sitting drawing where it was drawn. Walking
##   and napping: glasses stay on, as the side drawing, on the eye that
##   shows; a hat's crown is at the rig's point for that face, at its size; a
##   cap's peak is turned forward; a hood is its side drawing; neckwear moves
##   as it always has.
## - A homemade critter with a side face has side glasses drawn from its own
##   eye; one with only a front face keeps its glasses on while it walks.
## Run: godot --headless --path godot --script res://wear_side_test.gd

const WearDraw := preload("res://wear_draw.gd")
const Wear := preload("res://wear.gd")
const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Critter := preload("res://critters/critter.gd")

const PS := 0.75
const HEADROOM := Vector2(0, 120)

# design/wear/build.py SIDE, as written there (ints stay ints): the eye that
# shows on each walking face, the other eye of a three-quarter face, where
# the arm of the glasses ends.
const SIDE := {
	"hedgehog": {"eye_x": 88, "eye_y": 180, "eye_rx": 10, "eye_ry": 12.5, "arm": [121, 170]},
	"turtle": {"eye_x": 49.4, "eye_y": 179.8, "eye_rx": 10.4, "eye_ry": 13, "arm": [98, 172]},
	"squirrel": {"eye_x": 65.8, "eye_y": 161.8, "eye_rx": 12.2, "eye_ry": 14, "arm": [112, 150]},
	"otter": {"eye_x": 112.5, "eye_y": 176.3, "eye_rx": 10.5, "eye_ry": 12, "far": [72.5, 177.2, 9.1, 11.4], "arm": [148, 166]},
	"unicorn": {"eye_x": 86, "eye_y": 151.1, "eye_rx": 11, "eye_ry": 11.9, "arm": [126, 142]},
}
# The nap bodies with a face of their own: its eye, and its size beside the walking one.
const NAP_EYE := {"hedgehog": [Vector2(88, 206), 0.78], "squirrel": [Vector2(76, 238), 0.75]}
# build.py SIDE_HATS: where a hat's crown goes, its size, its tip, walking and napping.
const HATS := {
	"hedgehog": {"walk": [Vector2(97, 147), 0.5, -18.0], "loaf": [Vector2(101, 174), 0.5, -18.0]},
	"turtle": {"walk": [Vector2(78, 125), 0.95, 0.0], "loaf": [Vector2(78, 151), 0.95, 0.0]},
	"squirrel": {"walk": [Vector2(82, 118), 0.75, 0.0], "loaf": [Vector2(98, 214), 0.58, 0.0]},
	"otter": {"walk": [Vector2(110, 133), 1.0, 0.0], "loaf": [Vector2(110, 141), 1.0, 0.0]},
	"unicorn": {"walk": [Vector2(106, 100), 0.85, 0.0], "loaf": [Vector2(106, 118), 0.85, 0.0]},
}
# Where hats sit on each sitting face (the rigs' wear_crown).
const CROWN := {"hedgehog": Vector2(150, 84), "turtle": Vector2(162, 136), "squirrel": Vector2(134, 80),
	"otter": Vector2(124, 78), "unicorn": Vector2(150, 74)}
const SIDE_HEAD_ITEMS := ["frog_hood", "dino_hood", "bear_hood", "headphones", "disco_headphones"]

var fails := 0
var checks := 0
var world: Node


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func clear_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func spawn(id: String):
	var c = Species.row(id)["script"].new()
	c.species = id
	c.idles = Species.row(id)["idles"]
	world.add_child(c)
	c.setup(world, 600.0, -1, "sit")
	c._set_pose("sit")
	return c


func lands(c, n: Sprite2D, u: Vector2) -> Vector2:
	# Where a drawing's point u (SVG units) is shown, in the frame the pose's
	# parts are drawn in.
	return (n.position + ((u + HEADROOM) * PS * n.scale).rotated(n.rotation)) / PS + c.head_at[c.pose]


func near(a: Vector2, b: Vector2) -> bool:
	return a.distance_to(b) < 0.05


func drawn_at(tex: Texture2D, u: Vector2) -> bool:
	# Whether the drawing has ink at its point u.
	var img := tex.get_image()
	var p := Vector2i(((u + HEADROOM) * PS).round())
	return Rect2i(Vector2i.ZERO, img.get_size()).has_point(p) and img.get_pixelv(p).a > 0.5


func files() -> void:
	for sp in SIDE:
		for id in Wear.ITEMS:
			var has := Wear.side_svg(id, sp) != ""
			if Wear.slot(id) == "face":
				check(has, "%s has a side drawing for the %s" % [id, sp])
			elif id in SIDE_HEAD_ITEMS:
				check(has == (sp != "otter"), "%s has a side drawing for the %s, in profile: %s" % [id, sp, sp != "otter"])
			else:
				check(not has, "%s has no side drawing for the %s" % [id, sp])
	check(Wear.side_svg("glasses", "kitten") == "", "a critter that walks facing you has no side drawings")
	check(Wear.side_svg("glasses", "turtle", "pink") != Wear.side_svg("glasses", "turtle") or not Wear.dyeable("glasses"),
		"a dye colours the side drawing too")


func parity() -> void:
	var same := 0
	for id in WearDraw.SIDE_IDS:
		check(Wear.slot(id) == "face", "%s is a face item" % id)
		for sp in SIDE:
			var want := FileAccess.get_file_as_string("res://art/wear/%s/%s_side.svg" % [id, sp])
			var got := WearDraw.side(id, SIDE[sp])
			if got == want:
				same += 1
			else:
				check(false, "wear_draw.gd draws %s for the %s's side face as build.py does" % [id, sp])
				if OS.get_environment("WEAR_DIFF") != "":
					print("TEXT: %s/%s\n%s\n%s" % [id, sp, got, want])
	check(same == 25, "25 side glasses are the same text both ways (%d)" % same)
	var faces := Wear.ITEMS.keys().filter(func(i): return Wear.slot(i) == "face")
	check(faces.size() == WearDraw.SIDE_IDS.size(), "wear_draw.gd draws every face item side-on")


func cast() -> void:
	for sp in SIDE:
		var s: Dictionary = SIDE[sp]
		var eye := Vector2(s.eye_x, s.eye_y)
		var rim := Vector2(s.eye_x - s.eye_rx - 8, s.eye_y)   # the front of the round glasses' lens
		var c = spawn(sp)

		# Glasses and a hat.
		c.wear(["glasses", "beanie"])
		check(c._wear_nodes.size() == 2, "the %s wears glasses and a beanie" % sp)
		var g: Sprite2D = c._wear_nodes[0]
		var hat: Sprite2D = c._wear_nodes[1]
		var front: Texture2D = g.texture
		check(g.visible and hat.visible and g.scale == Vector2.ONE and hat.scale == Vector2.ONE,
			"sitting, the %s wears them as drawn" % sp)
		check(near(lands(c, hat, CROWN[sp]), CROWN[sp] + c.head_at["sit"] - c.head_pivot), "sitting, the %s's hat is where it was drawn" % sp)
		for pose in ["walk", "loaf"]:
			c._set_pose(pose)
			var word: String = "walking" if pose == "walk" else "napping"
			check(g.visible, "%s, the %s keeps its glasses on" % [word, sp])
			check(g.texture != front and g.texture != null, "%s, the %s's glasses are the side drawing" % [word, sp])
			check(drawn_at(g.texture, rim) and not drawn_at(g.texture, eye + Vector2(0, -60)),
				"the %s's side glasses are drawn round its eye" % sp)
			if pose == "loaf" and NAP_EYE.has(sp):
				check(near(lands(c, g, eye), NAP_EYE[sp][0]) and is_equal_approx(g.scale.x, NAP_EYE[sp][1]),
					"napping, the %s's glasses are on its nap face's eye, at its size (%s, %s)" % [sp, lands(c, g, eye), g.scale])
			else:
				# The walking head, wherever the pose has put it.
				check(near(lands(c, g, eye), eye + c.head_at[pose] - c.head_at["walk"]) and g.scale == Vector2.ONE,
					"%s, the %s's glasses are on its walking eye (%s)" % [word, sp, lands(c, g, eye)])
			var fit: Array = HATS[sp][pose]
			check(near(lands(c, hat, CROWN[sp]), fit[0]), "%s, the %s's hat sits at %s (%s)" % [word, sp, fit[0], lands(c, hat, CROWN[sp])])
			check(is_equal_approx(hat.scale.x, fit[1]) and is_equal_approx(hat.scale.y, fit[1]) and is_equal_approx(hat.rotation_degrees, fit[2]),
				"%s, the %s's hat is %s its size, tipped %s degrees" % [word, sp, fit[1], fit[2]])
		c._set_pose("sit")
		check(g.texture == front and g.visible and g.scale == Vector2.ONE and near(g.position, g.get_meta("at")),
			"sitting again, the %s's glasses are the sitting drawing" % sp)
		check(hat.scale == Vector2.ONE and hat.rotation == 0.0 and near(hat.position, hat.get_meta("at")), "and its hat is back as drawn")

		# A cap's peak turns to the front; its crown stays on the head.
		c.wear(["baseball_cap"])
		var cap: Sprite2D = c._wear_nodes[0]
		check(cap.scale.x > 0.0, "sitting, the %s's cap is as drawn" % sp)
		c._set_pose("walk")
		check(cap.scale.x < 0.0 and cap.scale.y > 0.0, "walking, the %s's cap is turned to face forward" % sp)
		check(near(lands(c, cap, CROWN[sp]), HATS[sp]["walk"][0]), "and still sits on its head")
		c._set_pose("sit")

		# A hood is its side drawing on a profile, the sitting one on the otter.
		c.wear(["frog_hood"])
		var hood: Sprite2D = c._wear_nodes[0]
		var hood_front: Texture2D = hood.texture
		c._set_pose("walk")
		check(hood.visible and (hood.texture != hood_front) == (sp != "otter"),
			"walking, the %s's hood is %s" % [sp, "its side drawing" if sp != "otter" else "the sitting drawing, moved over"])
		if sp != "otter":
			check(hood.scale == Vector2.ONE and near(lands(c, hood, eye), eye), "drawn on the %s's walking head" % sp)
		c._set_pose("loaf")
		check(hood.visible and (hood.texture != hood_front) == (sp != "otter"), "napping, the %s keeps that hood" % sp)
		if NAP_EYE.has(sp):
			var walk: Array = HATS[sp]["walk"]
			var nap: Array = HATS[sp]["loaf"]
			check(near(lands(c, hood, walk[0]), nap[0]) and is_equal_approx(hood.scale.x, nap[1] / walk[1]),
				"moved to the %s's nap face as a hat is" % sp)
		c._set_pose("sit")
		check(hood.texture == hood_front, "sitting again, the %s's hood is the sitting drawing" % sp)

		# Neckwear is untouched: the rig's shift, a little smaller, about the neck.
		c.wear(["scarf"])
		var scarf: Sprite2D = c._wear_nodes[0]
		var at: Vector2 = scarf.position
		var tex: Texture2D = scarf.texture
		c._set_pose("walk")
		var neck: Vector2 = c.WEAR_NECK if sp == "hedgehog" else c.wear_neck
		var shift: Vector2 = c.WEAR_WALK_SHIFT if sp == "hedgehog" else c.wear_walk_shift
		check(scarf.texture == tex and scarf.scale == Vector2.ONE * 0.8 and scarf.rotation == 0.0
			and near(scarf.position, at + (neck + HEADROOM) * PS * 0.2 + shift * PS),
			"walking, the %s's scarf moves as it always has" % sp)
		c.free()


func kits(src: String) -> void:
	# A homemade critter with a side face (the otter's art as a kit).
	Fixtures.otter_kit(src.path_join("otter_front"))
	var oid := Customs.add_folder(src.path_join("otter_front"))
	check(oid != "", "the otter kit loads")
	if oid == "":
		return
	var c = spawn(oid)
	var f: Dictionary = c.kit.get("side_face", {})
	check(f.has("eye_x") and f.has("far"), "its side face is measured: two eyes (%s)" % [f])
	if f.has("far"):
		check(f.eye_x > f.far[0], "the eye that shows is the one further back")
		check(absf(f.eye_x - (112.5 + Fixtures.OTTER_SHIFT.x)) < 3.0 and absf(f.eye_y - (176.3 + Fixtures.OTTER_SHIFT.y)) < 3.0,
			"measured where the otter's is drawn (%s, %s)" % [f.eye_x, f.eye_y])
		check(f.arm[0] > f.eye_x + f.eye_rx, "the arm of its glasses ends behind the eye")
	c.wear(["glasses", "party_hat"])
	var g: Sprite2D = c._wear_nodes[0]
	var hat: Sprite2D = c._wear_nodes[1]
	var front: Texture2D = g.texture
	var hat_at: Vector2 = hat.position
	c._set_pose("walk")
	check(g.visible and g.texture != front and g.texture != null, "walking, the otter kit's glasses are a side drawing")
	if g.texture != front and f.has("eye_x"):
		var used: Rect2i = g.texture.get_image().get_used_rect()
		var eye_px := Vector2i(((Vector2(f.eye_x, f.eye_y) + HEADROOM) * PS).round())
		check(used.has_point(eye_px) and used.size.x < 110 and used.size.y < 60, "drawn round its own eyes (%s)" % used)
		check(near(lands(c, g, Vector2(f.eye_x, f.eye_y)), Vector2(f.eye_x, f.eye_y)), "and hung on its walking head")
	check(hat.scale == Vector2.ONE * c.wear_side_scale and near(hat.position,
		hat_at + (c.wear_crown + HEADROOM) * PS * (1.0 - c.wear_side_scale) + c.wear_walk_shift * PS),
		"its hat moves by the kit's own measure, as before")
	c.wear(["frog_hood"])
	check(c._wear_nodes[0].texture == c._wear_nodes[0].get_meta("front"), "a hood on it is the sitting drawing")
	c.free()
	var keys := Critter._wear_textures.keys().filter(func(k): return k.contains(":%s:" % oid))
	check(keys.any(func(k): return k.contains(":side:")), "the kit's side glasses are kept with its other clothes")
	Critter.forget(oid)
	check(not Critter._wear_textures.keys().any(func(k): return k.contains(":%s:" % oid)), "forgetting the kit drops them")

	# One face is enough: the front face stays on while it walks, glasses and all.
	Fixtures.otter_kit(src.path_join("one_face"), true)
	var one := Customs.add_folder(src.path_join("one_face"))
	check(one != "", "the one-face kit loads")
	if one == "":
		return
	c = spawn(one)
	c.wear(["glasses"])
	g = c._wear_nodes[0]
	front = g.texture
	c._set_pose("walk")
	check(g.visible and g.texture == front and g.scale == Vector2.ONE, "walking, a one-face kit keeps its glasses on its face")
	c.free()


func small_eye() -> void:
	# An eye much smaller than the cast's: the glasses shrink to it whole.
	var face := {"eye_x": 100.0, "eye_y": 150.0, "eye_rx": 4.0, "eye_ry": 4.0, "arm": [116.0, 147.0]}
	var img := Image.new()
	img.load_svg_from_string(Wear.side_svg_for_kit("glasses", face), 1.0)
	var used := img.get_used_rect()
	check(used.size.x > 8 and used.size.x < 40 and used.size.y < 24, "on a tiny eye the side glasses are tiny (%s)" % used)
	check(used.has_point(Vector2i(100, 150 + 120)), "and round it")
	check(Wear.side_svg_for_kit("frog_hood", face) == "" and Wear.side_svg_for_kit("carrot_clip", face) == "",
		"only the face items are drawn side-on for a homemade critter")


func _init() -> void:
	Species.redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	files()
	parity()
	small_eye()
	check(Wear.faces("baseball_cap") and Wear.faces("visor") and not Wear.faces("beanie"), "the cap and the visor have a front")
	world = World.new()
	get_root().add_child(world)
	cast()
	var root := "user://wear_side_test"
	clear_dir(root)
	Customs.dir = root.path_join("store")
	DirAccess.make_dir_recursive_absolute(Customs.dir)
	Customs.all_ways_on()
	kits(root.path_join("src"))
	Customs.ways.clear()
	clear_dir(root)
	print("WEAR SIDE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
