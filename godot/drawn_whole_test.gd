extends SceneTree
## Headless checks for new drawings that are missing or damaged (critters/drawn.gd have() and can_draw(), species.gd script_for()). A player's
## build crashes where this one only prints a script error, so what is checked is that such a critter is never asked for: it comes as
## it is today. That what a thing worn hangs by is let go a minute after it was last used. And that a dye changes a thing's main colour,
## in the light, in the shade and where it is blended into its outline, and nothing else about it.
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


func clear(path: String) -> void:
	for d in DirAccess.get_directories_at(path):
		clear(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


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
	Species.swapped[sp] = Species.DATA[sp].merged({"script": new}, true)
	return new


func _initialize() -> void:
	Species.redraw(false)      # those of this test only
	Drawn = load("res://critters/drawn.gd")
	clear(STORE)      # what a run before this one left
	Drawn.DIR = STORE
	Drawn.size = "2"
	damaged()
	versions()
	none_here()
	let_go()
	dyes()
	asked()
	files()
	picked()
	clear(STORE)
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


func none_here() -> void:
	# A copy without the drawings, as from the public repository, has the scripts still: every row is today's, whoever asks and however.
	clear(STORE)
	forget()
	Species.redraw(true)
	check(Species.swapped.is_empty(), "no drawings at all: every critter's row is today's, not %s" % [Species.swapped.keys()])
	lists("kitten")
	lists("rabbit_lop")
	Species.redraw(true)
	check(Species.swapped.keys() == ["kitten", "rabbit"] or Species.swapped.keys() == ["rabbit", "kitten"], "those with a folder are new, by a version's alone too: %s" % [Species.swapped.keys()])
	Species.redraw(false)


func let_go() -> void:
	var six := PackedFloat32Array([0, 1, 2, 3, 0, -10000])
	var hung := func(): return Drawn.hung("kitten", "beanie", 1, 0, 0) if not Drawn.hang("kitten", "beanie").is_empty() else null
	put(STORE + "/kitten/hang-beanie.bin", six.to_byte_array().compress(FileAccess.COMPRESSION_DEFLATE))
	forget()
	check(hung.call() == six, "where a thing hangs is read")
	var now: float = Drawn.now_s()
	Drawn._swept = now
	Drawn.sweep(now + 50.0)
	check(Drawn._hangs.size() == 1, "50 s after it was used: kept")
	Drawn.sweep(now + 70.0)
	check(Drawn._hangs.is_empty(), "a minute after: let go")
	check(hung.call() == six, "and read again when it is wanted")
	put(STORE + "/kitten/hang-beanie.bin", _noughts(20))
	forget()
	check(Drawn.hang("kitten", "beanie").is_empty(), "a damaged one is nothing at all, so the thing is not worn (wear)")
	# As design/studio/repack.py leaves it: two pieces, three pictures, a column for each number, and kept with another critter's.
	var ints := PackedByteArray()
	ints.resize(72)
	for i in 36:
		ints.encode_s16(i * 2, -32768 if i / 3 % 6 == 5 else i * 8)
	put(STORE + "/otter/hang-scarf.bin", PackedByteArray([50]) + ints.compress(FileAccess.COMPRESSION_DEFLATE))
	lists("kitten", {"same": {"hang-beanie": "otter/hang-scarf"}})
	check(Drawn.hang("kitten", "beanie").size() == 72, "one that is kept with another's is found there")
	# Piece 1, picture 2: numbers 20, 23, 26 .. of the 36.
	check(Drawn.hung("kitten", "beanie", 2, 1, 2) == PackedFloat32Array([160.0, 184 / 16.0, 208 / 16.0, 232 / 64.0, 256.0, -2048.0]), "and each number is where it should be (%s)" % [Drawn.hung("kitten", "beanie", 2, 1, 2)])
	check(Drawn._hangs.keys() == ["otter/hang-scarf"], "held once, under the one name")
	forget()


func dyes() -> void:
	# A blue hat with a gold band and a white dot, to be dyed yellow.
	var main := Color("#5B8FD6")
	var yellow := Color("#FFCF5C")
	var pen := Color(Drawn.PEN)
	var gold := Color("#D9961A")
	var shade := Color(Drawn.SHADED.x, Drawn.SHADED.y, Drawn.SHADED.z)
	var svg := '<path fill="#5B8FD6" stroke="#6B4A3A"/><path fill="#D9961A"/><circle fill="#FFFFFF"/>'
	var cases := [
		["the main colour", main, yellow], ["in the shade", main * shade, yellow * shade], ["blended into its outline", main.lerp(pen, 0.4), yellow.lerp(pen, 0.4)],
		["blended into the dot", main.lerp(Color.WHITE, 0.3), yellow.lerp(Color.WHITE, 0.3)],
		["the outline", pen, pen], ["the band", gold, gold], ["the band in the shade", gold * shade, gold * shade], ["the dot", Color.WHITE, Color.WHITE], ["the band's edge", gold.lerp(pen, 0.5), gold.lerp(pen, 0.5)]]
	var table := _noughts(1024)
	for i in cases.size():
		var c: Color = cases[i][1]
		for k in 3:
			table[(i + 1) * 4 + k] = roundi(c[k] * 255.0)
		table[(i + 1) * 4 + 3] = 100 + i
	var out: PackedByteArray = Drawn.dyed(table, svg, main, yellow)
	for i in cases.size():
		var want: Color = cases[i][2]
		var off := 0
		for k in 3:
			off = maxi(off, absi(out[(i + 1) * 4 + k] - roundi(want[k] * 255.0)))
		check(off <= 4 and out[(i + 1) * 4 + 3] == 100 + i, "dyed: %s (%d of 255 out)" % [cases[i][0], off])
	check(out.slice(0, 4) == _noughts(4) and out.size() == 1024, "dyed: what is nothing stays nothing")
	var f := {"bytes": table, "colours": ImageTexture.new()}
	check(Drawn.colours(f, "kitten", "bandana", "") == f.colours and Drawn.colours(f, "kitten", "bandana", "nosuch") == f.colours and Drawn.colours(f, "kitten", "glasses", "sky") == f.colours, "no dye, a dye nobody knows, or a thing that takes none: its own colours")
	var sky = Drawn.colours(f, "kitten", "bandana", "sky")
	check(sky != f.colours and Drawn.colours(f, "kitten", "bandana", "sky") == sky and Drawn.colours(f, "kitten", "bandana", "rose") != sky, "a dye: one table for each, made once")


func asked() -> void:
	# Whoever makes a critter asks script_for() what draws it: one that takes the row's own script would crash on a damaged one.
	var past := []
	for dir in ["res://", "res://gui/", "res://critters/", "res://studio/"]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".gd") and not f.ends_with("_test.gd") and RegEx.create_from_string('row\\(\\w+\\)\\["script"\\].new').search(FileAccess.get_file_as_string(dir + f)) != null:
				past.append(dir + f)
	check(past.is_empty(), "nobody makes a critter without asking script_for() (%s)" % ", ".join(past))


func files() -> void:
	# What the settings tour asks of a build: every file the lists tell of is there, a shared one where it is kept.
	check(Drawn.folders(load("res://critters/golden_kitten_drawn.gd"), "golden_kitten") == ["golden_glitter", "golden_lynx", "golden_royal"], "the golden kitten's folders are its colours' alone")
	check(Drawn.folders(load("res://critters/rabbit_drawn.gd"), "rabbit") == ["rabbit_lop", "rabbit"], "the rabbit's are the lop's and its own")
	clear(STORE)
	forget()
	check(Drawn.gone("kitten").size() == 1, "no folder at all: said once")
	lists("kitten", {"wear": {"beanie": {}, "scarf": {}}, "same": {"wear-scarf": "otter/wear-scarf"}}, {"wear": {"beanie": {}, "scarf": {}}})
	for f in ["kitten/x2/wear-beanie", "otter/x2/wear-scarf", "kitten/hang-beanie", "kitten/hang-scarf"]:
		put("%s/%s.bin" % [STORE, f], _noughts(4))
	check(Drawn.gone("kitten") == ["kitten/x2/sit-rest"], "a move's pictures are missing (%s)" % [Drawn.gone("kitten")])
	put(STORE + "/kitten/x2/sit-rest.bin", _noughts(4))
	check(Drawn.gone("kitten").is_empty(), "with them, nothing is")
	DirAccess.remove_absolute(STORE + "/otter/x2/wear-scarf.bin")
	check(Drawn.gone("kitten") == ["otter/x2/wear-scarf"], "a file kept with another critter's is missing (%s)" % [Drawn.gone("kitten")])
	forget()


func picked() -> void:
	# The Admin page's choice from an earlier run, in a copy with the pictures at one size alone.
	if not ResourceLoader.exists("res://admin.gd"):
		return
	clear(STORE)
	lists("kitten")
	Species.redraw(true)
	var a = load("res://admin.gd").new(null)
	check(a.drawn_on and a.drawn_sizes() == ["2"], "new critters, at the one size there is (%s)" % [a.drawn_sizes()])
	a.take_picked({"on": false, "size": "1.5", "species": "kitten"}, false)
	check(a.drawn_on and Drawn.size == "2" and Species.swapped.has("kitten"), "a copy from before kept \"on\" and a size not here: still the new ones, at %s" % Drawn.size)
	a.take_picked({"new_critters": false}, false)
	check(not a.drawn_on and Species.swapped.is_empty(), "the old ones, if they were picked")
	a.take_picked({"new_critters": true}, true)
	check(not a.drawn_on and Species.swapped.is_empty(), "--old-critters wins over the choice")
	a.take_picked({"new_critters": true}, false)
	check(a.drawn_on and Species.swapped.has("kitten"), "the new ones, if they were picked")
	a.free()
	Species.redraw(false)
