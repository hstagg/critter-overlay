extends SceneTree
## The clothes textures are let go when nothing draws them (critter.gd
## trim_wear, asked for by gui/settings_window.gd after each page it builds).
##
## The Shop draws every item on the critter being dressed: about 70 textures
## and 24 MB for each critter looked at. They were kept in a table until the
## app quit, so an evening of dressing every critter held a quarter of a
## gigabyte (found by reading, 2026-12-06).
##
## Run: godot --headless --path godot --script res://wear_cache_test.gd

const Critter := preload("res://critters/critter.gd")
const CritterView := preload("res://gui/critter_view.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func view(species: String, item: String) -> Control:
	# As a Shop tile makes one: still, wearing the item.
	var v = CritterView.make(species, 120, 84, 0.62, "sit", false, -1, [item], true)
	root.add_child(v)
	return v


func _initialize() -> void:
	load("res://species.gd").redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	await process_frame
	Critter._wear_textures.clear()
	var a := view("kitten", "glasses")
	var b := view("kitten", "glasses")
	var c := view("kitten", "bow")
	var d := view("otter", "glasses")
	await process_frame
	var keys := Critter._wear_textures.keys()
	keys.sort()
	check(keys == ["wear:bow:kitten:", "wear:glasses:kitten:", "wear:glasses:otter:"], "three items drawn, one texture each: %s" % [keys])
	check(Critter.trim_wear() == 0 and Critter._wear_textures.size() == 3, "while something draws them, none is let go")

	# One of two previews of the same item goes: the other still draws it.
	a.free()
	check(Critter.trim_wear() == 0 and Critter._wear_textures.has("wear:glasses:kitten:"), "an item still on one critter stays")
	# The other critter is looked at no more (the Shop moved on).
	d.free()
	check(Critter.trim_wear() == 1 and not Critter._wear_textures.has("wear:glasses:otter:"), "an item nothing draws is let go")
	check(Critter._wear_textures.has("wear:glasses:kitten:") and Critter._wear_textures.has("wear:bow:kitten:"), "and the others are not")

	# Let go, it is drawn again when next worn.
	var again := view("otter", "glasses")
	await process_frame
	check(Critter._wear_textures.has("wear:glasses:otter:"), "worn again, it is drawn again")
	again.free()
	b.free()
	c.free()
	check(Critter.trim_wear() == 3 and Critter._wear_textures.is_empty(), "with every preview gone, all are let go")

	# Settings asks for it after each page it builds, a frame later.
	var src := FileAccess.get_file_as_string("res://gui/settings_window.gd").replace("\r\n", "\n")
	var rebuild := src.get_slice("\nfunc rebuild(keep_scroll := true) -> void:", 1).get_slice("\nfunc ", 0)
	check(rebuild.contains("get_tree().process_frame.connect(_trim_wear, CONNECT_ONE_SHOT)")
			and rebuild.find("process_frame.connect(_trim_wear") > rebuild.find("pages.build(page, _body)"),
		"Settings lets them go a frame after it builds a page, when the page before has gone")
	check(src.get_slice("\nfunc _trim_wear() -> void:", 1).get_slice("\nfunc ", 0).contains("trim_wear()"), "through critter.gd's trim_wear")

	# And for whoever never opens Settings, main.gd does, for the art too.
	var game := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var due := game.get_slice("		if cast_sweep <= 0.0:\n", 1).get_slice("\n		var ", 0)
	check(due.contains("cast_sweep = 600.0") and due.contains("Critter.trim_art()") and due.contains("Critter.trim_wear()"), "main.gd lets go of both every ten minutes")

	print("WEAR CACHE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
