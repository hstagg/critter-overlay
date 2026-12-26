extends SceneTree
## Headless checks for the full edition's gates (docs/split-build-plan.md,
## step 3): free keeps 3 homemade critters at once and can't open the makers
## or creator mode; full and Founder can. The store's limit is run for real;
## the doors in main.gd and the maker screens are read from their source, as
## boot_test.gd does (main.gd cannot run headless).
## Run: godot --headless --path godot --script res://gates_test.gd

const Customs := preload("res://customs.gd")
const Edition := preload("res://edition.gd")

var fails := 0
var checks := 0
var is_full := false


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func clear_dir(p: String) -> void:
	if not DirAccess.dir_exists_absolute(p):
		return
	for d in DirAccess.get_directories_at(p):
		clear_dir(p.path_join(d))
	for n in DirAccess.get_files_at(p):
		DirAccess.remove_absolute(p.path_join(n))
	DirAccess.remove_absolute(p)


func picture() -> Image:
	# A plain cut-out: a filled circle on clear.
	var img := Image.create(120, 120, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in 120:
		for x in 120:
			if Vector2(x - 60, y - 60).length() < 44:
				img.set_pixel(x, y, Color(0.9, 0.5, 0.3))
	return img


func body(src: String, fn: String) -> String:
	# The text of a function in a script, up to the next top-level func.
	var s := FileAccess.get_file_as_string(src)
	var i := s.find("func " + fn + "(")
	if i < 0:
		return ""
	var j := s.find("\nfunc ", i + 1)
	return s.substr(i, (j if j > 0 else s.length()) - i)


func _init() -> void:
	var root := "user://gates_test"
	clear_dir(root)
	Customs.dir = root.path_join("custom")
	Customs.all.clear()
	Customs.full_fn = func() -> bool: return is_full

	# --- Free keeps 3 at once; a picture still works within them.
	is_full = false
	for i in 3:
		check(Customs.add("Pic %d" % i, [picture()]) != "", "free can keep homemade critter %d of 3" % (i + 1))
	check(Customs.add("Pic 4", [picture()]) == "", "free can't save a 4th")
	check(Customs.refused.contains("Free keeps 3"), "and the page is told why (got \"%s\")" % Customs.refused)
	check(Customs.all.size() == 3, "nothing was added")
	# a critter folder as a shared critter brings one in: a copy of the first
	var kit := root.path_join("shared")
	Customs._copy_tree(str(Customs.all[Customs.all.keys()[0]]["_dir"]), kit)
	check(Customs.add_folder(kit) == "", "free can't bring in a 4th (a shared critter) either")

	# --- Full: no limit; the refusal is cleared.
	is_full = true
	check(Customs.add("Pic 4", [picture()]) != "" and Customs.refused == "", "full can save a 4th")
	check(Customs.add_folder(kit) != "", "and bring in a 5th")
	check(Customs.all.size() == 5, "full has 5")

	# --- Back to free with 5: all 5 are kept, a 6th is refused.
	is_full = false
	Customs.load_all()
	check(Customs.all.size() == 5, "a free player with 5 keeps all 5 (got %d)" % Customs.all.size())
	check(Customs.add("Pic 6", [picture()]) == "", "and can't add a 6th")
	for i in 3:
		Customs.remove(Customs.all.keys()[0])
	check(Customs.add("Pic again", [picture()]) != "" and Customs.all.size() == 3, "down to 2, there is room for one more")

	# --- Deleting never touches the folder the game runs in, which is what ""
	# means: the importer's preview has no folder. Read, not run: a fault here
	# would delete the project.
	check(FileAccess.get_file_as_string("res://customs.gd").contains("if folder == \"\" or not DirAccess.dir_exists_absolute(folder):"), "_remove_tree refuses an empty path")

	# --- With no edition to ask (tests, tools) nothing is limited.
	Customs.full_fn = Callable()
	check(Customs.room(), "no edition: no limit")

	# --- The doors, read from the source.
	var main := "res://main.gd"
	check(body(main, "full").contains("edition == null or edition.is_full()"), "main.full() asks the edition")
	check(body(main, "open_studio").contains("if not studio_allowed()") and body(main, "studio_allowed").contains("return full()"), "free can't open the Studio")
	check(body(main, "creator_on").contains("full()"), "creator mode is the full edition's")
	check(not body(main, "creator_on").contains("has_pack(\"creator\")"), "any full player, not only a creator code (question 7)")
	check(FileAccess.get_file_as_string(main).contains("Customs.full_fn = full"), "main gives the store its edition")
	for scr in ["res://gui/kit_screen.gd", "res://gui/frames_screen.gd"]:
		check(body(scr, "start").contains("my.w.main is Node and not my.w.main.full()"), "free can't open %s" % scr.get_file())
	check(body("res://share.gd", "install").contains("_no_room()"), "a v2.0 shared critter counts too")
	check(body("res://gui/settings_pages.gd", "_system").contains("_creator_section() if _full()"),
		"Settings > App > Creator is the full edition's")
	# The Studio's Edit button and the frames and kit Edit go through these
	# doors; a picture's Edit (importer.gd) stays free.
	var my := FileAccess.get_file_as_string("res://gui/my_critters.gd")
	check(my.contains("w.main.open_studio(j, id)") and my.contains("kit_screen.start(id)") and my.contains("frames_screen.start(id)"),
		"a homemade critter's Edit opens through the gated doors")

	# --- Free, full and Founder from edition.gd.
	var e = Edition.new()
	e.session = "free"
	check(not e.is_full(), "free is not full")
	e.session = "full"
	check(e.is_full(), "full is full")
	e.session = "founder"
	check(e.is_full(), "a Founder is full")

	clear_dir(root)
	print("gates_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
