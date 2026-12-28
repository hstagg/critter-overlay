extends SceneTree
## Headless checks for new drawings that are missing or damaged (critters/drawn.gd have() and can_draw(), species.gd script_for()). A player's
## build crashes where this one only prints a script error, so what is checked is that such a critter is never asked for: it comes as
## it is today. And that what a thing worn hangs by is let go a minute after it was last used.
##
## The drawings are made up here, two pictures long, so that it checks as much where the real ones are not (they are not in git yet).
## Run: godot --headless --path godot --script res://drawn_whole_test.gd

const Species := preload("res://species.gd")
const STORE := "user://drawn_whole_test"
const CLIP := {"ticks": [4, 4], "loop": true, "start": "sit", "end": "sit", "box": [-10, 0, 10, 20], "head": [0, 10, 0, 5, 0, 0, 0, 0, 10, 0, 5, 0, 0, 0]}

var fails := 0
var checks := 0
var Drawn


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func put(path: String, bytes: PackedByteArray) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer(bytes)
	f.close()


func lists(shape: String, about := {}, index := {}) -> void:
	# A whole critter's two lists, but for what is given.
	put("%s/%s/clips.json" % [STORE, shape], JSON.stringify({"format": Drawn.FORMAT, "species": shape, "px": 0.5, "rests": {}, "joins": [], "looks": ["common"],
		"clips": {"sit-rest": CLIP}, "wear": {}}.merged(about, true)).to_utf8_buffer())
	put("%s/%s/x2/index.json" % [STORE, shape], JSON.stringify({"clips": {"sit-rest": {"strips": [], "at": []}}, "wear": {}}.merged(index, true)).to_utf8_buffer())
	forget()


func forget() -> void:
	for held in [Drawn._about, Drawn._index, Drawn._whole, Drawn._hangs, Drawn._files]:
		held.clear()


func swap(sp: String):
	var new = load("res://critters/%s_drawn.gd" % sp)
	Species.swapped[sp] = Species.DATA[sp].merged({"script": new, "undrawn": []}, true)
	return new


func _initialize() -> void:
	Drawn = load("res://critters/drawn.gd")
	Drawn.DIR = STORE
	Drawn.size = "2"
	damaged()
	versions()
	let_go()
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)


func damaged() -> void:
	var today = Species.DATA.kitten.script
	var new = swap("kitten")
	lists("kitten")
	check(Species.script_for("kitten", "") == new, "whole: the new one comes")
	for name in ["clips.json", "x2/index.json"]:
		var path := "%s/kitten/%s" % [STORE, name]
		var good := FileAccess.get_file_as_bytes(path)
		var torn := good.duplicate()
		for i in range(torn.size() / 3, torn.size() / 2):
			torn[i] = 7
		for bad in [["empty", PackedByteArray()], ["cut off", good.slice(0, good.size() / 2)], ["wrong in the middle", torn], ["a list of another kind", "[1, 2]".to_utf8_buffer()], ["noughts", good.slice(0, 0) + _noughts(good.size())]]:
			put(path, bad[1])
			forget()
			check(not Drawn.have("kitten") and Species.script_for("kitten", "") == today, "%s %s: today's comes" % [name, bad[0]])
		DirAccess.remove_absolute(path)
		forget()
		check(not Drawn.have("kitten") and Species.script_for("kitten", "") == today, "%s gone: today's comes" % name)
		put(path, good)
		forget()
		check(Drawn.have("kitten") and Species.script_for("kitten", "") == new, "%s put right: the new one again" % name)
	lists("kitten", {"format": Drawn.FORMAT + 1})
	check(Species.script_for("kitten", "") == today, "another format: today's comes")
	lists("kitten", {}, {"clips": {}})
	check(Species.script_for("kitten", "") == today, "a clip with no row in the index: today's comes")
	lists("kitten")
	Drawn.size = "1.5"
	check(Species.script_for("kitten", "") == today, "nothing at that size: today's comes")
	Drawn.size = "2"


func _noughts(n: int) -> PackedByteArray:
	var b := PackedByteArray()
	b.resize(n)
	return b


func versions() -> void:
	# A version with a folder of its own goes by that one, and never comes looking like the common one.
	var new = swap("rabbit")
	lists("rabbit")
	check(Species.script_for("rabbit", "") == new, "the lop's folder is missing: the rabbit is the new one")
	check(Species.script_for("rabbit", "lop") == Species.DATA.rabbit.script, "and the lop today's")
	lists("rabbit_lop")
	check(Species.script_for("rabbit", "lop") == new, "with it, the lop is the new one")
	# A visitor is told its colour after it is made, so it needs them all unless the colour is asked for.
	new = swap("golden_kitten")
	lists("golden_glitter")
	lists("golden_lynx")
	check(Species.script_for("golden_kitten", "") == Species.DATA.golden_kitten.script, "one of the golden kitten's three is missing: today's comes")
	lists("golden_royal")
	check(Species.script_for("golden_kitten", "") == new, "all three: the new one")
	# A homemade critter's row is its own, whatever is swapped.
	check(Species.script_for("nobody", "") == Species.row("nobody").script, "one that is not in the table is left alone")
	Species.swapped = {}
	check(Species.script_for("kitten", "") == Species.DATA.kitten.script, "nothing swapped: today's")


func let_go() -> void:
	var six := PackedFloat32Array([0, 1, 2, 3, 0, -10000])
	put(STORE + "/kitten/hang-beanie.bin", six.to_byte_array().compress(FileAccess.COMPRESSION_DEFLATE))
	forget()
	check(Drawn.hang("kitten", "beanie") == six, "where a thing hangs is read")
	var now: float = Drawn.now_s()
	Drawn._swept = now
	Drawn.sweep(now + 50.0)
	check(Drawn._hangs.size() == 1, "50 s after it was used: kept")
	Drawn.sweep(now + 70.0)
	check(Drawn._hangs.is_empty(), "a minute after: let go")
	check(Drawn.hang("kitten", "beanie") == six, "and read again when it is wanted")
	put(STORE + "/kitten/hang-beanie.bin", _noughts(20))
	forget()
	check(Drawn.hang("kitten", "beanie").is_empty(), "a damaged one is nothing at all, so the thing is not worn (wear)")
