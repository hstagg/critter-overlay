extends SceneTree
## The drawings, pictures and sounds of homemade critters, damaged: each file
## in turn empty, cut off half way, not a picture at all, gone, or a folder.
## The critter is still drawn without a script error, as it was if the picture
## made from its drawing before is still there, and the others still load.
##
## Godot 4.7.2 crashes on an SVG cut off inside a tag: with a drawing half
## written, as a power cut can leave it, the game ended without a word when
## that critter came or Settings pictured it (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_drawings_test.gd

const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const KitData := preload("res://critters/kit/kit_data.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Writer := preload("res://studio/shape_svg.gd")
const STORE := "user://damaged_drawings_test"

var fails := 0
var checks := 0
var world: World
var errors := Errors.new()


class World extends Node:
	# What critter.gd reads from host.gd's World.
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


class Errors extends Logger:
	# Our own errors only: Godot says so too when a picture can't be read.
	var seen := []
	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT:
			seen.append("%s:%d %s" % [file.get_file(), line, why if why != "" else code])


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func files(path: String) -> Array:
	var out := Array(DirAccess.get_files_at(path)).map(func(f): return path.path_join(f))
	for d in DirAccess.get_directories_at(path):
		out.append_array(files(path.path_join(d)))
	return out


func put(path: String, bytes: PackedByteArray) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer(bytes)
	f.close()


func use(id: String) -> void:
	# What the game does with it: its picture, its sound, a walk.
	Customs.thumb(id)
	Customs.sound_stream(id)
	var c = Species.row(id)["script"].new()
	c.species = id
	c.idles = Species.row(id)["idles"]
	world.add_child(c)
	c.setup(world, 600.0, -1, "walk")
	c.wear(["wizard_hat"])
	for i in 3:
		c.tick(0.1)
	c.free()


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
	var moved: Image = img.duplicate()
	moved.fill_rect(Rect2i(12, 12, 9, 9), Color.BLUE)
	var picture := Customs.add("Picture", [img])
	var moving := Customs.add("Moving", [img, moved])
	Fixtures.blob_kit(STORE.path_join("slime"), "slime")
	Fixtures.kitten_kit(STORE.path_join("kitten"))
	Fixtures.pixel_cat(STORE.path_join("cat"), true, true)
	put(STORE.path_join("slime/sound.wav"), "RIFF____WAVE".to_utf8_buffer())
	Customs.load_all()
	OS.add_logger(errors)

	# A layer of the Studio's with a marking and only strokes: nothing to clip it to.
	put(STORE.path_join("kitten/parts/tail.svg"), Writer.write({"plan": "side", "layers": {"tail": [
		{"t": "stroke", "pts": [[226, 196], [262, 150]], "width": 12}, {"t": "ellipse", "x": 262, "y": 150, "w": 30, "h": 30, "inside": true}]}}).tail.to_utf8_buffer())
	for part in ["body", "eyes", "tail"]:   # svg_clean.gd takes nothing from a good drawing
		var text := FileAccess.get_file_as_string(STORE.path_join("kitten/parts/%s.svg" % part))
		var plain := Image.new()
		plain.load_svg_from_string(text, KitData.PART_SCALE)
		plain.convert(Image.FORMAT_RGBA8)
		check(plain.get_data() == KitData.image(STORE.path_join("kitten"), part).get_data(), "a good drawing (%s) looks as it did" % part)

	for id in [picture, moving, "custom:slime", "custom:kitten", "custom:cat"]:
		use(id)   # makes its cache
		var folder := STORE.path_join(id.trim_prefix("custom:"))
		for path in files(folder).filter(func(p): return not p.ends_with(".json")):
			if id == "custom:kitten" and not path.get_file().begins_with("body"):
				continue   # one part of a rig with legs is enough: each takes a while
			var good := FileAccess.get_file_as_bytes(path)
			var part: String = path.get_file().get_basename() if path.contains("/parts/") else ""
			var before: Image = KitData.image(folder, part) if part != "" else null
			for how in ["empty", "cut", "not a picture", "gone", "a folder"]:
				var case: String = "%s of %s is %s" % [path.trim_prefix(folder + "/"), id, how]
				DirAccess.remove_absolute(path)
				match how:
					"empty": put(path, PackedByteArray())
					"cut": put(path, good.slice(0, good.size() / 2))
					"not a picture": put(path, "not a picture".to_utf8_buffer())
					"a folder": DirAccess.make_dir_absolute(path)
				errors.seen.clear()
				Customs.load_all()
				if Customs.all.has(id):
					use(id)
				check(errors.seen.is_empty() and Customs.all.size() >= 4, "%s: %s" % [case, errors.seen.slice(0, 3)])
				if part != "" and Customs.all.has(id) and how in ["empty", "cut", "not a picture"]:
					check(KitData.image(folder, part).get_data() == before.get_data(), case + ": it looks as it did")
				Customs._forget(id)
				DirAccess.remove_absolute(path)
				put(path, good)

	# With no picture from before either, that part is left out.
	Customs._remove_tree(STORE.path_join("kitten/cache"))
	put(STORE.path_join("kitten/parts/body.svg"), "<svg viewBox=\"0 0 300 280\"><path d=\"M70 2".to_utf8_buffer())
	put(STORE.path_join("kitten/parts/ear-r.svg"), PackedByteArray())
	Customs.load_all()
	errors.seen.clear()
	use("custom:kitten")
	check(errors.seen.is_empty(), "a cut drawing and no picture from before: %s" % [errors.seen.slice(0, 3)])
	var rig: Dictionary = KitData.build(STORE.path_join("kitten"), Customs.all["custom:kitten"]["_kit"])
	check(rig.auto.has("ear-r"), "a part that can be made from another is, if its own drawing can't be read (%s)" % [rig.auto.keys()])

	Customs._forget("custom:kitten")
	Customs._remove_tree(STORE.path_join("kitten/cache"))
	for path in files(STORE.path_join("kitten/parts")):
		put(path, PackedByteArray())
	Customs.load_all()
	errors.seen.clear()
	use("custom:kitten")
	check(errors.seen.is_empty(), "every drawing empty and no picture from before: %s" % [errors.seen.slice(0, 3)])
	rig = KitData.build(STORE.path_join("kitten"), Customs.all["custom:kitten"]["_kit"])
	check(rig.hit_bounds.has_all(["walk", "sit", "loaf", "stand"]), "and it can still be pointed at in every pose (%s)" % [rig.hit_bounds.keys()])
	for path in files(STORE.path_join("cat/clips/walk")):
		put(path, PackedByteArray())
	Customs.load_all()
	errors.seen.clear()
	use("custom:cat")
	check(errors.seen.is_empty(), "every walking picture of an animated critter empty: %s" % [errors.seen.slice(0, 3)])

	OS.remove_logger(errors)
	Customs._remove_tree(STORE)
	print("DAMAGED DRAWINGS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
