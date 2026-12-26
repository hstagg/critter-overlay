extends SceneTree
## A homemade critter's own files with any one value in them damaged
## (test_data/damage.gd): it still loads if it can, is drawn, visits and is
## counted without an error, and the critter beside it is never touched.
##
## A "pop" (its colours) that was a number kept the game counting up to it at
## the start: it never opened. A wrong size, speed or pin left a critter that
## raised errors on every frame (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_homemade_test.gd

const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const Settings := preload("res://settings.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Damage := preload("res://test_data/damage.gd")
const KitImport := preload("res://kit_import.gd")
const KitScreen := preload("res://gui/kit_screen.gd")
const STORE := "user://damaged_homemade_test"
const HEAD := {"cx": 150.0, "cy": 190.0, "rx": 60.0, "ry": 50.0, "top": 140.0, "chin": 240.0, "side": 0.8}

var fails := 0
var checks := 0
var world: World


class World extends Node:
	# What critter.gd reads from host.gd's World.
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


class Win extends Window:
	# What kit_screen.gd asks of the Settings window.
	var main = null
	func rebuild(_anim := true) -> void:
		pass


class Page extends RefCounted:
	# And of the My critters page it is opened from.
	var w: Win


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func put(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text)
	f.close()
	for ext in [".bak", ".tmp"]:   # nothing to fall back on
		if FileAccess.file_exists(path + ext):
			DirAccess.remove_absolute(path + ext)


func _initialize() -> void:
	world = World.new()
	get_root().add_child(world)
	run.call_deferred()


func run() -> void:
	Customs._remove_tree(STORE)
	Customs.all_ways_on()
	Customs.dir = STORE
	var img := Image.create(60, 50, false, Image.FORMAT_RGBA8)
	img.fill_rect(Rect2i(10, 10, 40, 40), Color.CORAL)
	var beside := Customs.add("Beside it", [img])
	var moved: Image = img.duplicate()
	moved.fill_rect(Rect2i(12, 12, 9, 9), Color.BLUE)
	var pic := Customs.add("Picture", [img, moved], {"size": 1.2, "speed": 1.1, "waddle": 1.0, "squash": 1.0, "faces": "right", "visits": 2,
		"enabled": true, "sound": "otter", "made": 1700000000, "from": "x", "seen": {"first": 1700000000, "count": 3}})
	Fixtures.blob_kit(STORE.path_join("slime"), "slime")
	Fixtures.pixel_cat(STORE.path_join("cat"), true, true)
	# Its joints were dragged and its head measured, as a drawing brought in has it.
	var slime: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STORE.path_join("slime/kit.json")))
	slime.merge({"moved": {"tail": [206, 248], "head": [150, 190]}, "head": HEAD})
	put(STORE.path_join("slime/kit.json"), JSON.stringify(slime))
	Customs.load_all()
	check(Customs.all.size() == 4, "four homemade critters to start with (%s)" % [Customs.all.keys()])

	for job in [[pic, "custom.json"], ["custom:slime", "custom.json"], ["custom:slime", "kit.json"], ["custom:cat", "clips.json"]]:
		var id: String = job[0]
		var path := STORE.path_join(id.trim_prefix("custom:")).path_join(job[1])
		var good := FileAccess.get_file_as_string(path)
		var damage := Damage.new()
		damage.each(JSON.parse_string(good), func(d: Dictionary, top: String, case: String):
			put(path, JSON.stringify(d).replace(":inf", ":1e999"))   # (a number JSON can't write)
			Customs.load_all()
			if not Species.custom.has(beside):
				damage.fault("the one beside it is gone", case)
			if Species.custom.has(id):
				use(id, damage, case)
			elif not (top in ["kind", "plan"] or (top == "pins" and (case.contains("is a table") or case.ends_with("is table") or case.ends_with("missing")))):   # without these it can't be drawn: left on the disk, and said in the log
				damage.fault("it did not load", case)
			Customs._forget(id))
		check(damage.faults.is_empty(), "%s of %s: %s" % [job[1], id, damage.summary()])
		put(path, good)

	# A still has no folder of frames to count.
	var still := STORE.path_join(beside.trim_prefix("custom:")).path_join("custom.json")
	var kept := FileAccess.get_file_as_string(still)
	var counting := Damage.new()
	counting.each({"frames": 0}, func(d: Dictionary, _top: String, case: String):
		put(still, JSON.stringify(JSON.parse_string(kept).merged(d, true)).replace(":inf", ":1e999"))
		Customs.load_all()
		if Customs.frames(beside).size() != 1:
			counting.fault("a still lost its picture", case))
	check(counting.faults.is_empty(), "a still: %s" % counting.summary())
	put(still, kept)

	# The list of its clips can't be read at all: its drawings still can.
	put(STORE.path_join("cat/clips.json"), "{\"clips\":")
	Customs.load_all()
	check("clip:wave" in Species.custom.get("custom:cat", {}).get("idles", []), "a frame critter whose list of clips is cut off keeps its clips")
	Customs._forget("custom:cat")

	Customs._remove_tree(STORE)
	print("DAMAGED HOMEMADE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func use(id: String, damage: RefCounted, case: String) -> void:
	# What the game does with it: the arrival, a walk in a hat, the visit counted.
	Customs.pick(3.0, Settings.VISITS, RandomNumberGenerator.new())
	Customs.thumb(id)
	Customs.sound_stream(id)
	var row := Species.row(id)
	var c = row["script"].new()
	c.species = id
	c.idles = row["idles"]
	world.add_child(c)
	c.setup(world, 600.0, -1, "walk")
	c.wear(["wizard_hat"])
	for i in 3:
		c.tick(0.1)
	if id == "custom:cat" and not "clip:wave" in row["idles"] and case != "clips.act-wave is missing":
		damage.fault("it lost a clip", case)
	if Customs.kind(Customs.all[id]) == "sticker" and Customs.frames(id).size() != 2 and case != "frames is missing":
		damage.fault("it lost its animation", case)
	if Customs.kind(Customs.all[id]) == "kit":
		var win := Win.new()
		var page := Page.new()
		page.w = win
		var screen := KitScreen.new(win, page)
		screen.start(id)   # Bring in a new version
		KitImport.with_moved({"plan": "blob", "pins": {"eyes": [148, 198], "tail": [210, 250]}}, screen.moved)
		KitImport.adjusted_head(HEAD, KitImport.head_adj_between(HEAD, screen.keep_head))
		win.free()
	if not c.position.is_finite() or c.critter_scale < 0.1 or c.critter_scale > 2.0:
		damage.fault("drawn at no size, or nowhere", case)
	c.free()
	Customs.record_visit(id)
	if int(Customs.all[id]["seen"]["count"]) < 1:
		damage.fault("its visit is not counted", case)
