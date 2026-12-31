extends "res://critters/critter.gd"
## A critter drawn frame by frame from every side it turns (docs/movement-in-game-plan.md), and the only player for all of
## them: a species file (kitten_drawn.gd) says which folder, how fast it walks, and little else. In the Admin build only,
## until the drawings are approved: nothing outside admin.gd may name this file.
##
## critter.gd still decides what it does (walk, sit, loaf, its moves, their rests). This file shows it: every move, and every
## change from one pose to another, is a clip, and the picture is never cut from one to another. So what it does waits until
## the picture has got there: told to nap while it walks, it finishes the step, stops, sits, lies down and nods off.
##
##   clips.json   what each clip is: how long each picture is held, the poses it starts and ends on, how far it goes, and
##                where the head and the eyes are in each picture (design/studio/kit_export.py writes it, and says the format)
##   x1.5, x2     the pictures, at that many times real size
##
## A clip is played by the clock, not by counting frames drawn, and it moves the critter by its own way along, picture by
## picture, so planted feet stay where they are put. A walk is one clip, played faster or slower for the critter's own pace.
##
## Pictures are numbers with a table of colours (drawn.gdshader), four to a strip, unpacked just before they are wanted. A
## strip stays in the graphics card for strip_for seconds after it was last shown, so a walk is unpacked once however long it
## goes on and however many are walking. A clip's packed file is let go when none has used it for RELEASE_AFTER seconds.
##
## Only a hand cuts it short: picked up, thrown or knocked, it answers at once.
##
## A SPECIES FILE is critters/<species>_drawn.gd, and is all a critter needs here: the Admin page and drawn_test.gd find it by its name.
## What it may say and what it may answer for itself are the constants and the calls under "What a species file says" below, and nothing
## else in this file is to be built on (design/studio/kit.md, "Into the game": version 1, frozen 25 December 2026).

const FORMAT := 1                 # of the files in art/drawn (kit_export.py). Another is not read
static var DIR := "res://art/drawn"      # drawn_whole_test.gd reads damaged ones from a folder of its own
const Shade := preload("res://critters/drawn.gdshader")
const RELEASE_AFTER := 60.0
const PEN := "#6B4A3A"            # the outline, and what the shaded side of a colour is multiplied by (design/studio/kit.py INK, SHADE)
const SHADED := Vector3(0.955, 0.905, 0.895)
const MAINS := {"lucky_charm": "#FFCF5C"}      # what a dye changes, where it is not wear.gd MAINS: here its coin is the gold of its chain
static var strip_for := 5.0      # s an unpacked strip is kept after it was last shown: longer than any rest takes to come round
const HANG_SCALE := [1.0, 16.0, 16.0, 64.0, 1.0, 16.0]      # design/studio/repack.py SCALE
const CLOCK := 1.0 / 30.0         # s a tick lasts: every picture is held for a whole number of them
const RESTS := {"stand": "stand-rest", "sit": "sit-rest", "loaf": "loaf-rest", "nap": "nap", "walk": "walk", "wall": "climb", "held": "held", "air": "air"}
# The ways from one pose to another.
const JOINS := ["walk-start", "walk-stop", "sit-down", "stand-up", "lie-down", "loaf-up", "fall-asleep", "wake", "let-go", "put-down", "land"]
# px at zoom 1 nearer (or further, below 0) than their two halves were drawn for, where a short one and a tall one would miss each other:
# scene, the one that walks over, the one that waits.
const NEARER := {
	"mutual_groom hedgehog rabbit": 14.0, "mutual_groom hedgehog kitten": 10.0, "mutual_groom hedgehog panda": 8.0, "mutual_groom otter rabbit": 12.0,
	"mutual_groom otter hedgehog": 12.0, "mutual_groom panda rabbit": 8.0, "mutual_groom rabbit otter": -7.0, "mutual_groom kitten otter": -5.0,
	"mutual_groom panda otter": -5.0, "play_bow otter panda": 45.0, "play_bow panda panda": 30.0, "play_bow kitten panda": 25.0,
	"play_bow hedgehog panda": 25.0, "play_bow rabbit panda": 25.0, "sit_together hedgehog otter": 14.0, "sit_together otter hedgehog": 14.0,
	"sit_together hedgehog panda": 12.0, "sit_together panda hedgehog": 12.0, "sit_together hedgehog hedgehog": 8.0, "panda_snuggle panda otter": -6.0,
	"sit_together turtle otter": 15.0, "sit_together turtle panda": 15.0, "sit_together turtle rabbit": 12.0, "sit_together turtle kitten": 10.0,
	"sit_together turtle squirrel": 8.0, "sit_together turtle hedgehog": 7.0, "sit_together turtle unicorn": 5.0, "sit_together unicorn duckling": -8.0,
	"sit_together unicorn kitten": -5.0, "sit_together unicorn squirrel": -6.0, "sit_together unicorn turtle": -8.0,
	"sit_together unicorn unicorn": -9.0, "sit_together kitten duckling": -5.0, "sit_together hedgehog turtle": 5.0, "sit_together otter turtle": 8.0,
	"sit_together panda turtle": 5.0, "sit_together hedgehog squirrel": 7.0, "sit_together squirrel hedgehog": 5.0, "panda_snuggle panda duckling": 6.0,
	"mutual_groom duckling kitten": 8.0, "mutual_groom duckling rabbit": 14.0, "mutual_groom duckling panda": 7.0, "mutual_groom squirrel kitten": 6.0,
	"mutual_groom squirrel rabbit": 12.0, "mutual_groom squirrel panda": 7.0, "mutual_groom turtle kitten": 11.0, "mutual_groom turtle rabbit": 15.0,
	"mutual_groom turtle panda": 6.0, "mutual_groom unicorn rabbit": 8.0, "mutual_groom otter turtle": 7.0, "mutual_groom kitten duckling": -5.0,
	"mutual_groom kitten squirrel": -7.0, "mutual_groom kitten unicorn": -7.0, "mutual_groom rabbit squirrel": -7.0,
	"mutual_groom rabbit unicorn": -6.0, "stare_contest unicorn hedgehog": -5.0,
}
const CLOSE := 14.0               # px at zoom 1: near enough to where it was going; the rest is made up in the next clip
const LOOK := "look_at_cursor"    # not a film: the head turned 7 ways across and 3 up, to pick from
const CLIMB_RATE := 1.5           # it goes up a wall this much quicker than it was drawn, or a tall screen takes most of a minute

static var size := "2" if DirAccess.dir_exists_absolute("res://art/drawn/kitten/x2") else "1.5"      # which folder, times real size: a build has one of them
static var _about := {}           # shape -> clips.json, made ready
static var _index := {}           # "shape/x2" -> index.json
static var _files := {}           # "shape/x2/clip" -> {bytes, colours, strips, at, over, used}
static var stand_in := {}         # shape -> another folder shown in its place (the Admin page: the old heads beside the new)
static var _hangs := {}           # "shape/hang-beanie" -> {at: where it hangs in every picture (hung), used}
static var _whole := {}           # "shape/x2" -> have()
static var _swept := 0.0
static var _strips_at := 0.0
static var unpacked := [0, 0, 0]  # strips, microseconds in all, the longest: the Admin page's line

var shape := ""                   # its folder
var info := {}
var pace := "walk"                # the clip it walks by, with <pace>-start and <pace>-stop if it has them
var quick := 1.0                   # how many times its walking speed that is
var arrive := "stand-rest"        # the rest it waits in where it was sent (pair_setup: some halves start sitting)
var act_for := 0.0                # s to go round and round in a move that does
var cur := "sit-rest"             # the clip on the screen
var cur_t := 0.0                  # s into it
var face_shown := 1               # the way its picture faces: the turn clip brings it round to facing
var from_x := 0.0                 # where it was when the clip began
var left_at := 0.0                # and where this file last left it: moved since then, by hand or by the game, it starts from there
var from_lift := 0.0              # and how high
var stretch := 1.0                # how much of its clip's way along it takes, to stop just where it is going
var slip := 0.0                   # px made up over this clip
var standing := false             # resting on its feet, not sitting
var goal := INF                   # where it is walking to (head_for), or INF
var todo := []                    # clips still to play, whatever it wants: a scene's, or a climb's
var counted := false              # this clip came from there: played once through, though it could go round
var asked := 0                    # ticks left before it takes it that nobody is sending it there any more (head_for)
var scene := ""                   # the scene it is playing its half of (pairs.gd), or ""
var partner: Node2D               # the drawn critter it plays it with
var ghost: Pic                    # and that one's picture in this window
var look_at := Vector2i(3, 1)     # which way its head is turned, in LOOK's 7 by 3
var look_len := 0.0
var wall := {}                    # on a side of the screen: {right, up, from, feet, scale}
var mirrored := false             # host.gd draws it mirrored (along the top, or on a wall)
var pic: Pic


# --- What a species file says -------------------------------------------------------
# Constants, all but the first two to be left out where there is nothing to say:
#   (in _define: species, shape if it is not the species' name, speed_range; then super())
#   SHAPES   {"lop": "rabbit_lop"}     versions with a folder of their own: any other version is a colouring in the common one
#   ROW      {"window": 300.0}         what of its row in species.gd is different now
#   SPEEDS   {"trot": 1.8}             a clip in choose_pace() that is not a walk: how many times its walking speed it goes
#   ALWAYS   {"bamboo": ["sprig"]}     things in "wear" that a version is never without ("": every version)
#   TO_DRAW  ["dance", "sniff-a"]      moves and halves of scenes still to be drawn, for drawn_test.gd. Empty before it goes to players
# (a visitor has VARIANTS, set_variant and a kind() of its own, as today's has: golden_kitten_drawn.gd)
# Calls it may answer for itself, with super() for the rest of the time:
#   kind()               its version, or a visitor's colour: what SHAPES and ALWAYS are asked for
#   look_name()          its row of clips.json "looks", if that is not its kind ("common" if it has none)
#   choose_pace()        the clip it sets off by ("walk", "trot", "bound"), asked each time it starts to walk
#   half_name(p)         its half of a pair (pairs.gd), such as "panda_snuggle-a-low", or "" if it has none
#   way_out(b)           the clip that ends a move that goes round and round, if there is a choice of them
#   _go_walk, _next_mode, _end_behaviour, start_behaviour, _aim    critter.gd's and this file's, to do something of its own between.
#                        `todo` is a list of clips to play before anything else

func own(name: String, otherwise):
	return get_script().get_script_constant_map().get(name, otherwise)


func kind() -> String:
	return version


func look_name() -> String:
	return "common" if kind() == "" else kind()


func choose_pace() -> String:
	return "walk"


func _set_off() -> void:
	pace = choose_pace()
	quick = own("SPEEDS", {}).get(pace, 1.0)


func half_name(p) -> String:
	var n: String = "%s-%s" % [p.name, "a" if p.a.critter == self else "b"]
	if p.name.begins_with("dragon_"):
		return n if has_clip(n) else ""      # the dragon has its own way with each (dragon_pairs.gd), unless its part is drawn: one clip, as long as the dragon's
	# Beside a small one, the half drawn for that if there is one: "sniff-a-low", its head down to where a hedgehog's is.
	var other = (p.b if p.a.critter == self else p.a).critter
	var tall: float = other.info.clips["stand-rest"].crown[1] * float(other.info.px) if other.has_method("half_name") else other.head_top_px()
	if tall < 40.0 and (has_clip(n + "-low") or has_clip(n + "-low-in")):
		return n + "-low"
	return n if has_clip(n) or has_clip(n + "-in") else ""


func made_up(_clip: String, t_: float, length: float) -> float:
	# How much of `slip` it has made up by now: evenly over the clip, unless it has to be exactly there before (a dragon to climb on).
	return clampf(t_ / length, 0.0, 1.0)


func carried_size(_t: float, z: float) -> float:
	# How big it is up on a dragon: as the dragon's script has it, unless its own way is drawn otherwise.
	return z


func way_out(b: String) -> String:
	return b + "-out"


# --- The drawings -----------------------------------------------------------------

static func have(shape_id: String) -> bool:
	# Its drawings are there and whole: both lists can be read, and the second has a row for every clip in the first. Looked at once.
	# Nothing else here may be asked of a shape that is not: a player's build does not stop at a script error, it crashes.
	var folder := "%s/x%s" % [shape_id, size]
	if not _whole.has(folder):
		var d := about(shape_id)
		var rows := index(folder)
		_whole[folder] = not d.is_empty() and rows.get("wear") is Dictionary and rows.get("clips") is Dictionary and rows.clips.has_all(d.clips.keys())
	return _whole[folder]


static func can_draw(own_file: Script, sp: String, version: String) -> bool:
	# Whether a critter with this file for its drawings can come (species.gd script_for): not if the ones it would use are not whole, nor in a
	# version that has neither a folder, nor a colouring, nor a thing it is never without.
	var consts := own_file.get_script_constant_map()
	var shapes: Dictionary = consts.get("SHAPES", {})
	if consts.has("VARIANTS") and not shapes.is_empty() and not shapes.has(version):
		return shapes.values().all(have)      # a visitor is told its colour after it is made
	var at: String = shapes.get(version, sp)
	return have(at) and (version == "" or shapes.has(version) or consts.get("ALWAYS", {}).has(version) or version in about(at).looks)


static func folders(own_file: Script, sp: String) -> Array:
	# The folders of drawings a critter with this file has: its own and its versions', or a visitor's by its colours alone.
	var consts := own_file.get_script_constant_map()
	var shapes: Dictionary = consts.get("SHAPES", {})
	return shapes.values() + ([] if consts.has("VARIANTS") and not shapes.is_empty() else [sp])


static func gone(shape_id: String) -> Array:
	# The files its lists tell of that are not there (main.gd asks in the settings tour: a build can be made without them).
	if not have(shape_id):
		return ["clips.json or x%s/index.json" % size]
	var rows := index("%s/x%s" % [shape_id, size])
	var at := func(name): return _kept(shape_id, name).insert(_kept(shape_id, name).find("/"), "/x" + size)
	var files: Array = rows.clips.keys().map(at) + rows.wear.keys().map(func(i): return at.call("wear-" + i)) + about(shape_id).wear.keys().map(func(i): return _kept(shape_id, "hang-" + i))
	return files.filter(func(f): return not FileAccess.file_exists("%s/%s.bin" % [DIR, f]))


static func _list(path: String) -> Dictionary:
	# One of the exporter's lists, or nothing if it is missing or damaged.
	var d = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
	return d if d is Dictionary else {}


static func index(folder: String) -> Dictionary:
	if not _index.has(folder):
		_index[folder] = _list("%s/%s/index.json" % [DIR, folder])
	return _index[folder]


static func about(shape_id: String) -> Dictionary:
	if _about.has(shape_id):
		return _about[shape_id]
	var d := _list("%s/%s/clips.json" % [DIR, shape_id])
	if int(d.get("format", 0)) != FORMAT:
		if not d.is_empty():
			push_error("%s is in another format: export it again" % shape_id)
		_about[shape_id] = {}
		return {}
	for c in d.clips:
		var q: Dictionary = d.clips[c]
		var ends := PackedFloat32Array()
		var n := 0.0
		for k in q.ticks:
			n += float(k)
			ends.append(n * CLOCK)
		q.ends = ends
		# The last picture of a clip that ends is the first of whatever follows, so it is not held twice.
		q.len = (n if q.loop else n - 1.0) * CLOCK
		for k in ["head", "crown", "scruff", "eyes", "path"]:
			q[k] = PackedFloat32Array(q.get(k, []))
		q.way = Vector2(q.way[0], q.way[1]) if q.has("way") else Vector2.ZERO
		q.box = Rect2(q.box[0], -q.box[3], q.box[2] - q.box[0], q.box[3] - q.box[1])
		if q.has("near"):
			q.near = PackedInt32Array(q.near)
	d.rests = RESTS.merged(d.rests, true)
	# Moves that go round and round in a pose of their own, each with a way in and a way out: "dance-in", "dance", "dance-out".
	d.rounds = d.clips.keys().filter(func(b): return d.clips[b].loop and d.clips.has(b + "-in") and d.clips.has(b + "-out"))
	# From every pose to every other: the first join of the shortest way.
	d.steps = {}
	var joins: Array = JOINS + d.joins + d.rounds.map(func(b): return b + "-in") + d.rounds.map(func(b): return b + "-out")
	var poses: Array = d.rests.keys()
	for c in d.clips.values():
		for e in [c.start, c.end]:
			if e != null and not poses.has(ends_on(e)):
				poses.append(ends_on(e))
	for from in poses:
		var first := {from: ""}
		var line := [from]
		while not line.is_empty():
			var p: String = line.pop_front()
			for j in joins:
				if d.clips.has(j) and d.clips[j].start == p and not first.has(d.clips[j].end):
					first[d.clips[j].end] = first[p] if first[p] != "" else j
					line.append(d.clips[j].end)
		d.steps[from] = first
	_about[shape_id] = d
	return d


static func ends_on(e: String) -> String:
	# "back" is standing, but facing the other way; "back:bound" is bounding, the other way.
	return "stand" if e == "back" else e.trim_prefix("back:")


static func now_s() -> float:
	return Time.get_ticks_msec() / 1000.0


static func file(shape_id: String, name: String) -> Dictionary:
	# A clip's packed pictures (or a thing worn: "wear-beanie"), read when first wanted.
	var at := _kept(shape_id, name)
	var folder := "%s/x%s" % [at.get_slice("/", 0), size]
	name = at.get_slice("/", 1)
	var key := folder + "/" + name
	if _files.has(key):
		_files[key].used = now_s()
		return _files[key]
	var row: Dictionary = index(folder).wear.get(name.trim_prefix("wear-"), {}) if name.begins_with("wear-") else index(folder).clips.get(name, {})
	if row.is_empty():
		return {}
	var f := {"bytes": FileAccess.get_file_as_bytes("%s/%s.bin" % [DIR, key]), "strips": PackedInt32Array(row.strips), "used": now_s(), "up": {}}
	if name.begins_with("wear-"):
		f.at = PackedFloat32Array(row.at)
	else:
		f.at = PackedInt32Array(row.at)
		f.over = PackedInt32Array(row.get("over", []))
	var first: int = f.strips[0]        # what comes before the first strip is the table of colours
	f.colours = ImageTexture.create_from_image(Image.create_from_data(256, first / 1024, false, Image.FORMAT_RGBA8, f.bytes.slice(0, first)))
	_files[key] = f
	return f


static func _kept(shape_id: String, name: String) -> String:
	# "shape/name" of the file: another critter's, or another thing's, where the two are the same (design/studio/repack.py).
	return about(shape_id).get("same", {}).get(name, shape_id + "/" + name)


static func hang(shape_id: String, item: String) -> PackedByteArray:
	# Where a thing worn hangs in every picture: ask hung() for the numbers. Nothing if the file is missing or damaged.
	var key := _kept(shape_id, "hang-" + item)
	if not _hangs.has(key):
		var z := FileAccess.get_file_as_bytes("%s/%s.bin" % [DIR, key])
		var packed := not z.is_empty() and z[0] == 50      # "2": repack.py's. Else as kit_export.py leaves it, floats
		var at := z.slice(int(packed)).decompress_dynamic(-1, FileAccess.COMPRESSION_DEFLATE)
		_hangs[key] = {"at": at, "packed": packed}
	_hangs[key].used = now_s()
	return _hangs[key].at


static func hung(shape_id: String, item: String, pieces: int, piece: int, f: int) -> PackedFloat32Array:
	# Where one piece of it hangs in picture f: which of its pictures, x, y, lean, layer x 2 + cut, floor (kit_export.py).
	var at := hang(shape_id, item)
	if not _hangs[_kept(shape_id, "hang-" + item)].packed:
		var from := piece * at.size() / pieces + f * 24
		return at.slice(from, from + 24).to_float32_array()
	var n := at.size() / 12 / pieces                      # pictures; a column each of the six
	var out := PackedFloat32Array()
	for k in 6:
		out.append(at.decode_s16(((piece * 6 + k) * n + f) * 2) / HANG_SCALE[k])
	return out


static func colours(f: Dictionary, sp: String, item: String, dye: String) -> ImageTexture:
	# A thing worn's table of colours, in a dye's colour if it has one. Kept with its pictures.
	if dye == "" or not Wear.DYES.has(dye) or not Wear.dyeable(item):
		return f.colours
	if not f.has("dyed"):
		f.dyed = {}
	if not f.dyed.has(dye):
		f.dyed[dye] = ImageTexture.create_from_image(Image.create_from_data(256, 1, false, Image.FORMAT_RGBA8, dyed(f.bytes.slice(0, 1024), Wear.svg(item, sp), Color(MAINS.get(item, Wear.MAINS[item])), Color(Wear.DYES[dye][1]))))
	return f.dyed[dye]


static func dyed(table: PackedByteArray, svg: String, main: Color, dye: Color) -> PackedByteArray:
	# The table with the thing's main colour changed to the dye's, as wear.gd _dyed() does in its drawing. Its pictures are shaded and
	# their edges are blended, so each colour in the table is taken for a blend of two of the drawing's own (or one of them and the outline's),
	# in the light or in the shade, whichever two come nearest. Of those with the main colour in them, that part is changed.
	var from: Array[Vector3] = [_rgb(main), _rgb(Color(PEN))]
	for m in RegEx.create_from_string("#[0-9A-Fa-f]{6}").search_all(svg):
		var c := _rgb(Color(m.get_string()))
		if not c in from and not (c == Vector3.ONE and c.distance_to(from[0]) < 0.08):       # the shine on a pearl is its own colour, as near as can be told
			from.append(c)
	var a := PackedVector3Array()          # a blend: from this one
	var way := PackedVector3Array()        # to that one
	var per := PackedFloat32Array()        # one over how far that is, squared
	var mine := PackedVector3Array()       # what its main colour becomes less what it was, or nothing if it has none in it
	for shade in [Vector3.ONE, SHADED.lerp(Vector3.ONE, 0.5), SHADED]:
		for i in from.size():
			for j in range(i + 1, from.size()):
				var p: Vector3 = from[i] * (shade if i != 1 else Vector3.ONE)
				var q: Vector3 = from[j] * (shade if j != 1 else Vector3.ONE)
				a.append(p)
				way.append(q - p)
				per.append(1.0 / (q - p).length_squared())
				mine.append((_rgb(dye) - _rgb(main)) * shade if i == 0 else Vector3.ZERO)
	var out := table.duplicate()
	for n in 256:
		if table[n * 4 + 3] == 0:
			continue
		var c := Vector3(table[n * 4], table[n * 4 + 1], table[n * 4 + 2]) / 255.0
		var near := INF
		var best := 0
		var along := 0.0
		for i in a.size():
			var d := c - a[i]
			var t := clampf(d.dot(way[i]) * per[i], 0.0, 1.0)
			var off := (d - way[i] * t).length_squared()
			if off < near:
				near = off
				best = i
				along = t
				if off < 0.00005:       # as near as two parts in 255
					break
		if mine[best] != Vector3.ZERO:
			var to := a[best] + way[best] * along + mine[best] * (1.0 - along)
			for k in 3:
				out[n * 4 + k] = clampi(roundi(to[k] * 255.0), 0, 255)
	return out


static func _rgb(c: Color) -> Vector3:
	return Vector3(c.r, c.g, c.b)


static func strip(f: Dictionary, n: int) -> ImageTexture:
	if f.up.has(n):
		f.up[n][1] = now_s()
		return f.up[n][0]
	var t0 := Time.get_ticks_usec()
	var s: PackedInt32Array = f.strips
	var w := s[n * 4 + 2]
	var h := s[n * 4 + 3]
	var raw: PackedByteArray = f.bytes.slice(s[n * 4], s[n * 4] + s[n * 4 + 1]).decompress(w * h, FileAccess.COMPRESSION_DEFLATE)
	var im := Image.create_from_data(w, h, false, Image.FORMAT_R8, raw)
	var t := ImageTexture.create_from_image(im)
	f.up[n] = [t, now_s()]
	var took := Time.get_ticks_usec() - t0
	unpacked[0] += 1
	unpacked[1] += took
	unpacked[2] = maxi(unpacked[2], took)
	return t


static func sweep(now: float) -> void:
	# Lets go of what none has used for a while.
	if absf(now - _strips_at) >= 1.0:
		_strips_at = now
		for f in _files.values():
			for n in f.up.keys():
				if now - f.up[n][1] >= strip_for:
					f.up.erase(n)
	if absf(now - _swept) < 5.0:
		return
	_swept = now
	for held in [_files, _hangs]:
		for key in held.keys():
			if now - held[key].used >= RELEASE_AFTER:
				held.erase(key)


class Pic extends Node2D:
	## The picture: the critter and what it wears, in layers. A thing worn is on one of them, and may change to another.
	enum {UNDER, ON, HAT, TOP}
	var layers := []              # UNDER the critter; ON it, then its glasses; its HAT; over that its own paw or tail; and on TOP of everything
	var body := Sprite2D.new()
	var face := Glasses.new()
	var over := Sprite2D.new()

	func _init() -> void:
		for i in 4:
			layers.append(Node2D.new())
		for s in [layers[UNDER], body, layers[ON], face, layers[HAT], over, layers[TOP]]:
			if s is Sprite2D:
				ready_sprite(s)
			s.visible = not s in [face, over]
			add_child(s)

	static func ready_sprite(s: Sprite2D) -> void:
		s.centered = false
		s.region_enabled = true
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	static func _same(a: Sprite2D, b: Sprite2D) -> void:
		a.visible = b.visible
		if not b.visible:
			return
		a.transform = b.transform
		a.texture = b.texture
		a.region_rect = b.region_rect
		a.offset = b.offset
		a.material = b.material

	func copy(p: Pic) -> void:
		_same(body, p.body)
		_same(over, p.over)
		face.visible = p.face.visible
		if face.visible:
			face.eyes = p.face.eyes
			face.queue_redraw()
		for i in 4:
			while layers[i].get_child_count() < p.layers[i].get_child_count():
				var s := Sprite2D.new()
				ready_sprite(s)
				layers[i].add_child(s)
			for j in layers[i].get_child_count():
				if j < p.layers[i].get_child_count():
					_same(layers[i].get_child(j), p.layers[i].get_child(j))
				else:
					layers[i].get_child(j).visible = false


class Glasses extends Node2D:
	## Round glasses: each lens on its own eye, as narrow as that eye looks from here, and gone when the eye has gone.
	const INK := Color("#5B3A8C")
	var eyes := []                # [[place, half width, half height, tilt]]: the left one first

	func _draw() -> void:
		var inner := []
		for e in eyes:
			var pts := PackedVector2Array()
			for i in 33:
				pts.append(e[0] + (Vector2.from_angle(TAU * i / 32.0) * Vector2(e[1], e[2])).rotated(e[3]))
			draw_colored_polygon(pts.slice(0, 32), Color(1, 1, 1, 0.18))
			draw_polyline(pts, INK, e[2] * 0.168, true)
			inner.append(e[0] + Vector2(e[1] * (1.0 if inner.is_empty() else -1.0), 0).rotated(e[3]))
		if inner.size() == 2 and inner[1].x > inner[0].x:
			draw_polyline(PackedVector2Array([inner[0], (inner[0] + inner[1]) / 2.0 - Vector2(0, eyes[0][2] * 0.16), inner[1]]), INK, eyes[0][2] * 0.168, true)


# --- Set up ---------------------------------------------------------------------------

func _define() -> void:
	var usual: String = species if shape == "" else shape
	shape = own("SHAPES", {}).get(kind(), usual)
	if not have(shape):
		shape = usual
	shape = stand_in.get(shape, shape)
	info = about(shape)


func has_clip(c: String) -> bool:
	return info.clips.has(c)


func unit() -> float:
	# Its drawings' units -> screen pixels.
	return float(info.px) * zoom


func px() -> float:
	return float(info.px)


func _load_textures() -> void:
	pass


func _build() -> void:
	pic = Pic.new()
	add_child(pic)
	var m := ShaderMaterial.new()
	m.shader = Shade
	pic.body.material = m
	pic.over.material = m
	wear([])
	head = Node2D.new()       # what aura.gd hangs the crown from
	add_child(head)


func setup(world_ref: Node, x: float, face: int, start_mode: String) -> void:
	super(world_ref, x, face, start_mode)
	face_shown = facing
	want_facing = facing
	if mode == "walk":
		_set_off()
	_start(pace if mode == "walk" else "sit-rest" if mode != "loaf" else "loaf-rest" if has_clip("loaf-rest") else "nap", 0.0)
	cur_t = rng.randf() * 0.9 * _len()      # a group that arrives together is not in step
	from_x = position.x
	left_at = position.x
	var h = _ring()
	if h != null and _corner(h, 1).is_empty():
		_mind_the_wall(h)          # put on a wall: climbing it from the start
		_start(_next(), 0.0)
	_show()


func wear(items: Array, dyes: Dictionary = {}) -> void:
	# Only what is drawn for it from every side (clips.json "wear"); the rest of its clothes stay in the drawer for now.
	worn = Wear.ordered(items)
	perk_moves = Wear.perk_behaviours(worn)
	for w in _things:
		if w.node != null:
			w.node.queue_free()
	_things = []
	var kept: Dictionary = own("ALWAYS", {})
	for id in worn + kept.get("", []) + (kept.get(kind(), []) if kind() != "" else []):
		var at := hang(shape, id) if info.wear.has(id) else PackedByteArray()
		if at.is_empty():        # not drawn for it, or the list of where it hangs is damaged
			continue
		for piece in int(info.wear[id].pieces):
			var w := {"id": id, "piece": piece, "node": null, "dye": dyes.get(id, "")}
			if info.wear[id].kind != "face":
				w.node = Sprite2D.new()
				Pic.ready_sprite(w.node)
				w.node.material = ShaderMaterial.new()
				w.node.material.shader = Shade
				pic.layers[Pic.ON].add_child(w.node)
			_things.append(w)
	_sprites.assign([pic.body] + _things.filter(func(w): return w.node != null).map(func(w): return w.node))
	_strips = {}
	_shown = []
	if head != null:         # it is out already: dressed there and then, as a still picture (the Shop's tiles) never ticks
		_show()


var _things := []             # what it wears, piece by piece: {id, piece: which, node: its sprite, or null for glasses, dye}


# --- What it does (critter.gd decides; this is how it differs) ------------------------------

func _set_pose(p: String) -> void:
	pose = p


func _kick_squash(_v: float) -> void:
	pass                      # its squash and stretch are drawn


func can_do(b: String) -> bool:
	return super(b) and (b == "nap" or (has_clip(b) and _room_for(b)))


func _goes_round(b: String) -> bool:
	return b in info.rounds


func can_start_behaviour() -> bool:
	return super() and wall.is_empty() and scene == ""


func clip_length(b: String) -> float:
	return _length(b) if has_clip(b) else 1.0


func start_behaviour(b: String, duration: float) -> void:
	if scene != "":
		return                # its half of the scene says it all
	if b == "nap":
		_go_loaf(duration)
	elif has_clip(b):
		_begin(b, duration)


func _begin(b: String, duration: float) -> void:
	# It lasts as long as it is drawn, counted from when the picture gets to it. One that goes round does so for as long as it was given.
	act = b
	act_paired = paired
	act_t = 0.0
	act_len = maxf(_length(b), duration) if info.clips[b].loop else _length(b)
	act_for = duration
	mode = "act"
	goal = INF
	look_len = rng.randf_range(1.5, 2.5)


func _end_behaviour() -> void:
	_out = way_out(act) if _goes_round(act) else ""
	var on_feet: bool = act != LOOK and info.clips[act if _out == "" else _out].end != "sit"
	var finished := act
	act = ""
	if not act_paired:
		behaviour_done.emit(finished)      # a page of the Behaviour Book (book.gd)
	act_paired = false
	if on_feet and rng.randf() < 0.6:
		_go_walk()
	else:
		_go_sit()
		standing = on_feet


var _out := ""                # the way out of a move that has just gone round for the last time


func _go_walk() -> void:
	super()
	goal = INF
	arrive = "stand-rest"
	if cur != pace:
		_set_off()


func _go_sit() -> void:
	super()
	standing = false
	goal = INF
	arrive = "stand-rest"


func _go_loaf(duration: float) -> void:
	super(duration)
	goal = INF


func _next_mode() -> void:
	var walking := mode == "walk"
	super()
	if walking and mode == "sit" and act == "" and rng.randf() < 0.35:
		standing = true       # only stops to look about
		mode_left = rng.randf_range(1.5, 4.0)


func stand_by() -> void:
	# Waits on its feet.
	_go_sit()
	standing = true
	mode_left = INF


func poke() -> void:
	# Walked into (pairs.gd _bumps), or woken.
	if held or not wall.is_empty() or scene != "":
		return
	if mode == "loaf":
		_go_sit()
	elif cur == pace and has_clip("bump-a"):
		act = ""
		_start("bump-a" if facing > 0 else "bump-b", 0.0)
	elif act == "":
		start_behaviour("hello", 0.0)
		act_paired = true     # its own idea, not something you did: the Behaviour Book does not hear of it


func flung() -> bool:
	# Sliding or flying off after a throw: host.gd holds it meanwhile, too.
	var h = _host()
	return h != null and h.state in ["sliding", "thrown"]


func _host():
	return world.get("host") if world != null else null


func _update_mode(delta: float) -> void:
	# The time it means to spend at something starts once the picture is there.
	if held or act != "" or scene != "" or not wall.is_empty() or cur != _aim():
		return
	if mode == "loaf" and not dozing:
		doze_in -= delta
		dozing = doze_in <= 0.0
	mode_left -= delta
	if mode_left <= 0.0:
		_next_mode()


func tick(delta: float) -> void:
	t += delta
	for b in cooldowns.keys():
		cooldowns[b] = maxf(0.0, cooldowns[b] - delta)
	from_x += position.x - left_at
	asked -= 1
	if goal != INF and asked == 0:
		goal = INF                # called back on its way there: it walks on, and lives as usual
		mode_left = rng.randf_range(1.0, 3.0)
	_update_mode(delta)
	if held:
		_in_hand(delta)
	else:
		_play(delta)
	position.y = world.floor_y - lift
	left_at = position.x
	_show()
	if partner != null or ghost != null:
		_show_partner.call_deferred()        # once that one has moved as well
	sweep(now_s())


# --- Which clip --------------------------------------------------------------------------

func sit_still() -> void:
	# For a picture that is drawn once and kept: awake, not in the middle of a blink.
	cur_t = 0.0
	_show()


func _length(c: String) -> float:
	return info.clips[c].len


func _way(c: String) -> float:
	# How far along a clip takes it, units; one that it does not have, not at all.
	return info.clips[c].way.x if has_clip(c) else 0.0


func _len() -> float:
	return info.clips[cur].len


func _start_of(c: String) -> String:
	# The pose a clip starts on. A few have none of their own: a walk, a turn of the head, a bump.
	var s = info.clips[c].start
	return s if s != null else "sit" if c == LOOK else "walk"


func _pose_now() -> String:
	var e = info.clips[cur].end
	if e == null:
		return "sit" if cur == LOOK else "walk"
	return "held" if cur == "pickup" else ends_on(e)


func _aim() -> String:
	# The clip for what it is doing.
	if act != "":
		return act
	match mode:
		"walk":
			if goal == INF:
				return pace
			if cur in [pace, pace + "-start"]:
				return pace if _strides_left() > 0 else arrive
			return arrive if absf(goal - position.x) <= CLOSE * zoom else pace
		"loaf":
			return "nap" if dozing or not has_clip("loaf-rest") else "loaf-rest"
	return "stand-rest" if standing else "sit-rest"


func _next() -> String:
	_mind_the_ends()
	if cur != pace or _pose_now() == "stand":
		facing = want_facing
	var to: String = todo[0] if not todo.is_empty() else _aim()
	var from := _pose_now()
	var start := _start_of(to)
	if face_shown != facing and wall.is_empty():
		if not has_clip("turn"):
			face_shown = facing
		elif from == "stand":
			return "turn"
		else:
			start = "stand"
	elif cur == pace and want_facing != facing:
		start = "stand"
	if from == start:
		return to
	if _out != "" and has_clip(_out) and _start_of(_out) == from:
		return _out
	return info.steps[from].get(start, to)


func _start(c: String, t0: float) -> void:
	counted = not todo.is_empty() and todo[0] == c
	if counted:
		todo.pop_front()
	_out = ""
	cur = c
	cur_t = t0
	from_x = position.x
	left_at = position.x
	stretch = 1.0
	if goal != INF and c in [pace + "-start", pace, pace + "-stop"]:
		var left := (goal - position.x) * face_shown / unit()
		var stop := _way(pace + "-stop")
		var stride := _way(pace)
		match c.trim_prefix(pace):
			"-start":
				stretch = left / (_way(c) + stop + maxi(0, roundi((left - _way(c) - stop) / stride)) * stride)
			"":
				stretch = left / (stop + maxi(1, _strides_left()) * stride)
			"-stop":
				stretch = left / maxf(1.0, stop)
		stretch = clampf(stretch, 0.6, 1.5)
	if c == LOOK:
		look_at = Vector2i(3, 1)
	if not wall.is_empty():
		wall.from = wall.feet


func _strides_left() -> int:
	# Whole strides before it should stop, to stop at its goal.
	var left := (goal - position.x) * face_shown / unit()
	return roundi((left - _way(pace + "-stop")) / _way(pace))


func _wanted_elsewhere() -> bool:
	return not todo.is_empty() or cur != _aim() or face_shown != want_facing


func _can_leave() -> bool:
	if cur == LOOK:
		return not _looking() and look_at == Vector2i(3, 1)
	if cur_t >= _len():
		return true
	if cur in ["held", "air", "pickup"]:
		return true
	# A rest may be left as soon as it is as good as where it began: nearly always.
	return info.clips[cur].loop and not counted and cur != pace and cur != act and _wanted_elsewhere() \
		and info.clips[cur].near.has(_frame())


func _play(dt: float) -> void:
	var c: Dictionary = info.clips[cur]
	var rate := 1.0
	if cur == pace:
		rate = cruise * quick * c.len / (c.way.x * unit() * stretch)
	elif cur in ["climb", "climb-down"]:
		rate = CLIMB_RATE
	cur_t += dt * rate
	if cur == act:
		act_t += dt
	if scene != "" and not paired:
		todo = todo.filter(func(q): return not info.clips[q].loop)    # it ended early: straight to the way out
	if cur == LOOK:
		_look(dt)
	for i in 8:
		_along(1.0 if cur_t >= _len() and cur != LOOK else -1.0)
		if not _can_leave():
			break
		var over := maxf(0.0, cur_t - _len()) if cur != LOOK else 0.0
		_finish()
		_start(_next(), over)
	vx = face_shown * cruise * quick * (1.0 if cur == pace else 0.5 if cur in [pace + "-start", pace + "-stop"] else 0.0)


func _finish() -> void:
	# The clip on the screen is done with: where it leaves the critter.
	if cur_t < _len() and cur != LOOK:
		return
	slip = 0.0
	if wall.is_empty() and not info.clips[cur].loop:
		from_lift += info.clips[cur].way.y * unit()      # it may end up in the air: a take-off, before a flight
	lift = from_lift
	var e = info.clips[cur].end
	if e != null and e.begins_with("back"):
		face_shown = -face_shown
		if cur != "turn":     # it went the other way of its own accord
			facing = face_shown
			want_facing = facing
	if cur == act:
		if (act == "tickle" and act_len > act_t + 0.3) or (info.clips[act].loop and act_t < act_for - 0.1):
			return            # still being rubbed: again
		_end_behaviour()
	if counted and todo.is_empty():
		if not wall.is_empty():
			_off_wall()
		elif scene != "":
			_end_scene()


func _along(to_end: float) -> void:
	# Where the clip has taken it by the picture it shows (or by its end).
	var c: Dictionary = info.clips[cur]
	var at := Vector2.ZERO
	if to_end > 0.0:
		at = c.way
	elif not c.path.is_empty():
		var f := _frame()
		at = Vector2(c.path[f * 2], c.path[f * 2 + 1])
	if not wall.is_empty():
		_along_wall(at, c)
		return
	if c.loop and cur == act:
		return                # a walk shown as a move, on the Admin page: on the spot
	position.x = from_x + (at.x * unit() * stretch) * face_shown + slip * made_up(cur, cur_t, c.len)
	lift = from_lift + at.y * unit()


func _frame() -> int:
	if cur == LOOK:
		return look_at.y * 7 + look_at.x
	var ends: PackedFloat32Array = info.clips[cur].ends
	var f := mini(ends.bsearch(cur_t + 0.0001, false), ends.size() - 1)
	return ends.size() - 1 - f if cur == "climb" and not wall.is_empty() and not wall.up else f      # down a wall is up it, backwards, if it has no clip for it


func _looking() -> bool:
	return act == LOOK and act_t < look_len      # told to do something else: the head comes back at once


func _look(dt: float) -> void:
	# The head turns to the pointer a step at a time, and back to the front before the clip ends.
	_look_wait -= dt
	if _look_wait > 0.0:
		return
	_look_wait = 2.0 * CLOCK
	var to := Vector2i(3, 1)
	if _looking():
		var d: Vector2 = (world.mouse_local() - position + Vector2(0, head_height * zoom)) / (200.0 * zoom)
		to = Vector2i(roundi(clampf(d.x * face_shown, -1.0, 1.0) * 3.0) + 3, roundi(clampf(d.y, -1.0, 1.0)) + 1)
	look_at += (to - look_at).sign()


var _look_wait := 0.0


# --- Where it may go -----------------------------------------------------------------------

func _ahead(way: int) -> float:
	# px free in front of it, that way.
	var h = _ring()
	if h != null:
		var c := _corner(h, way)
		return -INF if c.is_empty() else float(c.px) - (float(info.paws) + 40.0) * unit()
	return world.right_x - position.x if way > 0 else position.x - world.left_x


func _room_for(b: String) -> bool:
	var way: float = info.clips[b].way.x * unit()
	return way <= 0.0 or _ahead(facing) >= way


func _mind_the_ends() -> void:
	# The end of its track is near: stops there and turns round, or goes up the wall.
	if act != "" and info.clips[act].way.x > 0.0 and cur != act and not _room_for(act) and _pose_now() == _start_of(act):
		act = ""                 # no room left for it by the time it got to it
		_go_sit()
		standing = _pose_now() == "stand"
	if mode != "walk" or act != "" or not todo.is_empty() or entering:
		if entering and position.x > world.left_x and position.x < world.right_x:
			entering = false
		return
	var h = _ring()
	if h != null:
		_mind_the_wall(h)
	elif goal == INF:
		var turn := _way(pace + "-stop") + _way(pace)
		if _ahead(want_facing) < turn * unit() and _ahead(-want_facing) > _ahead(want_facing):
			want_facing = -want_facing


func head_for(x: float, face: int) -> bool:
	# Walks to x and stops there, facing that way; true once it is there. Called every frame until then.
	if mode != "walk" and cur != pace:
		_set_off()
	mode = "walk"
	mode_left = INF
	act = ""
	goal = x
	asked = 5
	if cur in ["stand-rest", arrive] and absf(x - position.x) <= CLOSE * zoom:
		want_facing = face
		return cur == arrive and face_shown == face
	# Walking away from it, it is told at once, not when it has stopped: the rabbit's hop goes from standing to standing,
	# so it was off again the same way before it could be told, and hopped off the screen and on for ever.
	var behind := cur == pace and (x - position.x) * face_shown < 0.0
	if (behind or not cur in [pace, pace + "-start"]) and absf(x - position.x) > CLOSE * zoom:
		want_facing = 1 if x > position.x else -1
	elif cur == pace + "-stop" or cur == pace and _strides_left() <= 0:
		want_facing = face        # it turns round before it sits down, not up again to do it
	return false


# --- In the hand -------------------------------------------------------------------------------

func _in_hand(dt: float) -> void:
	# Picked up it hangs from its scruff; let go hard, or knocked, it is in the air.
	var to := "air" if flung() else "held"
	var way: Array = ["pickup", "held"] if to == "held" else ["let-go", "air"]
	vx = 0.0
	from_lift = 0.0
	lift = 0.0
	if not cur in way:
		if mirrored:
			face_shown = -face_shown
			mirrored = false
		facing = face_shown
		want_facing = facing
		wall = {}
		climbing = false
		todo.clear()
		_end_scene()
		act = ""
		if mode == "act" or mode == "loaf":
			_go_sit()
		goal = INF
		if mode == "walk" and mode_left == INF:
			mode_left = rng.randf_range(1.0, 3.0)      # it was on its way somewhere
		slip = 0.0
		var sat := _pose_now() == _start_of("pickup")
		_start(way[0] if to == "held" or cur in ["held", "pickup"] else way[1], 0.0 if sat or to == "air" else 0.2)
		return
	cur_t += dt
	while cur_t >= _len():
		_start(way[1], cur_t - _len())


func held_from() -> Vector2:
	# Its feet from the hand that has it by the scruff, screen px (host.gd).
	var f := _frame()
	var s: PackedFloat32Array = info.clips[cur].scruff
	return Vector2(-s[f * 2] * face_shown, s[f * 2 + 1]) * unit()


# --- With another (pairs.gd) ------------------------------------------------------------------------

func _first(n: String) -> String:
	return n if has_clip(n) else n + "-in"


func pair_setup(p) -> void:
	# How far apart they stand, and how long it takes, come from its clips.
	var n := half_name(p)
	if n == "":
		return
	if p.name.begins_with("dragon_"):
		arrive = info.rests[_start_of(n)]
		if carries_itself(p):
			p.gap = float(info.clips[n].reach) * unit()      # it is drawn from there
		return
	if not p.has_meta("gap"):
		p.set_meta("gap", p.gap)
		p.length = 0.0
	p.gap += float(info.clips[_first(n)].reach) * unit() - float(p.get_meta("gap")) * 0.5
	if not has_clip(n):
		if not p.has_meta("laps"):
			p.set_meta("laps", rng.randi_range(2, 3))
		p.length = maxf(p.length, _length(n + "-in") + p.get_meta("laps") * _length(n + "-loop") + _length(n + "-out"))
	else:
		p.length = maxf(p.length, _length(n))
	if p.name == "near_miss" and p.a.critter == self:
		p.set_meta("bolt", 2.45)       # s: it springs at 2.52, and lands where the rabbit was
	if p.a.critter == self:
		if p.b.critter.has_method("pair_act") and not n.ends_with("-low"):      # a low half is drawn for just this, reach and all
			p.gap -= NEARER.get("%s %s %s" % [p.name, species, p.b.critter.species], 0.0) * zoom
		arrive = info.rests[_start_of(_first(n))]
	elif _start_of(_first(n)) == "stand":
		stand_by()


func pair_ready(p) -> bool:
	var n := half_name(p)
	return n == "" or (cur == info.rests[_start_of(_first(n))] and face_shown == want_facing)


func pair_act(p) -> void:
	var n := half_name(p)
	if n == "":
		return
	if p.name.begins_with("dragon_") and not p.has_meta("t"):
		# It watches till the dragon has settled and starts (pairs.gd _step): the two parts are drawn to one clock. The script's moves for today's critter are not played.
		act = ""
		todo = []
		stand_by()
		standing = _start_of(n) == "stand"
		for i in p.get_meta("script").get("do", []).size():
			p.get_meta("done")["do%d" % i] = true
		return
	scene = p.name
	act = ""
	mode = "act"
	mode_left = INF
	goal = INF
	todo = [n]
	if not has_clip(n):
		todo = [n + "-in"]
		for i in p.get_meta("laps"):
			todo.append(n + "-loop")
		todo.append(n + "-out")
	var other = p.b if p.a.critter == self else p.a
	partner = other.critter if other.critter.has_method("pair_act") and other.critter.half_name(p) != "" else null
	_start(_next(), 0.0)
	if p.a.critter == self:
		slip = p.b.critter.position.x + p.side * p.gap - position.x


func carries_itself(p) -> bool:
	# Up on a dragon (dragon_pairs.gd _take): is its way over it in its pictures, tilts and somersaults and all (the duckling's surf, the
	# turtle's ride)? Where the dragon's script turns its rider about its feet, the script has it (the unicorn on the northern lights).
	var s: Dictionary = p.get_meta("script", {})
	return s.has("guest") and s.get("hinge", "") != "feet"


func carry(p, was: Vector2) -> void:
	# After the dragon's script has put it somewhere: back to where its own pictures have it. Only its size is still the script's.
	if half_name(p) == "" or not carries_itself(p):
		return
	position.x = was.x
	p.a.y = lerpf(was.y, p.b.y + float(p.get_meta("dy")), 0.1)      # it came to within a few px of the floor there
	if not p.has_meta("holder"):
		return
	var z := carried_size(p.get_meta("t"), p.get_meta("size", 1.0))
	var feet := Vector2(0, p.a.foot_drop - lift)                    # however high they are in its pictures
	p.get_meta("holder").transform = Transform2D(0.0, Vector2(position.x - p.b.critter.position.x, p.a.y - p.b.y) + feet) * Transform2D.IDENTITY.scaled(Vector2(z, z)) * Transform2D(0.0, -feet)


func afterwards(b: String, way: int) -> bool:
	# One more thing once a scene is over (pairs.gd AFTER), turning that way for it (0: as it stands). False: not yet.
	if scene != "" or held or flung() or paired or not wall.is_empty() or climbing or goal != INF or act != "" or not mode in ["sit", "walk"]:
		return false
	if way != 0:
		want_facing = way
	start_behaviour(b, 0.0)
	if b == LOOK:
		look_len = 3.0            # after the one it was with (pairs.gd _watch)
	act_paired = true             # still that scene, not a page of its own (book.gd)
	return true


func _end_scene() -> void:
	scene = ""
	partner = null
	if mode == "act":
		_go_sit()
		standing = _pose_now() == "stand"


func _show_partner() -> void:
	# Two windows, and Windows decides which is in front. So each draws both critters, the one that walked over in front, and
	# where the windows meet they show the same.
	var h = _host()
	if partner == null or not is_instance_valid(partner) or partner.scene == "" or h == null or h.win == null or partner._host() == null or partner._host().win == null:
		if ghost != null:
			ghost.queue_free()
			ghost = null
		partner = null
		return
	var o = partner._host()
	if ghost == null:
		ghost = Pic.new()
		h.win.add_child(ghost)
		if cur.contains("-a"):
			h.win.move_child(ghost, 0)
	ghost.transform = Transform2D(0.0, Vector2(o.at - h.at)) * partner.pic.get_global_transform()
	ghost.modulate = o.spin.modulate
	ghost.visible = minf(h.spin.modulate.a, o.spin.modulate.a) > 0.99      # see-through ones drawn twice would be darker where the windows meet
	ghost.copy(partner.pic)


func _notification(what: int) -> void:
	super(what)
	if what == NOTIFICATION_PREDELETE and ghost != null and is_instance_valid(ghost):
		ghost.queue_free()


# --- The sides of the screen ------------------------------------------------------------------------
# host.gd gives an edge walker one track round the screen: along the bottom to the right, up the right side, along a ledge near
# the top to the left, and down the left. It turns today's critters on their sides for the walls; these are drawn climbing. It
# stops at the wall, gets on, climbs a little above the ledge, lets go, and lands on it facing the wall. Down is the same
# climb backwards, tail first as a cat does it, then a drop to the floor.

func _ring():
	var h = _host()
	return h if h != null and h.kind == "perimeter" and h.edges.size() == 4 and h.state == "live" else null


func _corner(h, way: int) -> Dictionary:
	# The next wall that way: {px to it along the track, right: the right-hand one, up: to be climbed up}, or {} if it is on one.
	var e: PackedFloat32Array = h.edges
	var d := fposmod(position.x, e[0] + e[1] + e[2] + e[3])
	if d <= e[0]:
		return {"px": e[0] - d if way > 0 else d, "right": way > 0, "up": true}
	d -= e[0] + e[1]
	if d >= 0.0 and d <= e[2]:
		return {"px": e[2] - d if way > 0 else d, "right": way < 0, "up": false}
	return {}


func _mind_the_wall(h) -> void:
	var c := _corner(h, want_facing)
	if c.is_empty():
		# Set down on a wall: up or down it from there.
		var e: PackedFloat32Array = h.edges
		var d := fposmod(position.x, e[0] + e[1] + e[2] + e[3])
		var right := d < e[0] + e[1]
		wall = {"right": right, "up": right == (facing > 0), "feet": h._edge_pose(position.x)[0], "scale": 1.0}
		wall.feet.x -= float(info.paws) * unit() * (1.0 if right else -1.0)
		climbing = true
		cur = _climb()
		cur_t = _length(cur)
		face_shown = facing
		_plan_climb(h)
		return
	var stop: float = (float(info.paws) + info.clips["wall-on"].way.x) * unit()
	if asked <= 0:
		goal = INF                # it may have turned round since
	if c.px - stop > 4.0 * _way(pace) * unit():
		return
	goal = position.x + want_facing * (c.px - stop)
	if _pose_now() != "stand" or absf(c.px - stop) > CLOSE * zoom or face_shown != facing or want_facing != facing:
		return
	wall = {"right": c.right, "up": c.up, "feet": h._edge_pose(position.x)[0], "scale": 1.0}
	climbing = true
	todo = ["wall-on"]
	_plan_climb(h)
	slip = c.px - stop


func _climb() -> String:
	return "climb-down" if not wall.up and has_clip("climb-down") else "climb"


func _plan_climb(h) -> void:
	# A whole number of rounds of the climb, each stretched a little to end where it should let go.
	var r: Rect2 = h.main.area
	var drop: float = -info.clips["wall-off"].way.y * unit()
	var top: float = r.position.y + h.edges_ledge
	var rise: float = info.clips["wall-on"].way.y * unit() if "wall-on" in todo else 0.0      # it may spring up it as it gets on
	var left: float = absf(wall.feet.y - rise - ((top if wall.up else r.end.y) - drop))
	var lap: float = absf(info.clips[_climb()].way.y) * unit()
	var n := maxi(1, roundi(left / lap))
	wall.scale = left / (n * lap)
	for i in n:
		todo.append(_climb())
	todo.append("wall-off")
	todo.append("land")


func _along_wall(at: Vector2, c: Dictionary) -> void:
	var out := 1.0 if wall.right else -1.0
	if cur == "climb":
		at.y = (at.y if wall.up else -at.y if cur_t >= c.len else at.y - c.way.y) * wall.scale
	elif cur == "climb-down":
		at.y *= wall.scale
	elif cur == "wall-on":
		at.x += slip / unit() * clampf(cur_t / c.len, 0.0, 1.0)
	wall.feet = wall.get("from", wall.feet) + Vector2(at.x * out, -at.y) * unit()
	# Its place on the track goes with it.
	var h = _ring()
	if h != null and cur in ["climb", "climb-down"]:
		var r: Rect2 = h.main.area
		_on_track(h, h.edges[0] + (r.end.y - wall.feet.y) if wall.right else h.edges[0] + h.edges[1] + h.edges[2] + (wall.feet.y - r.position.y - h.edges_ledge))


func _on_track(h, d: float) -> void:
	# At d along the track, on the lap it is on.
	var total: float = h.edges[0] + h.edges[1] + h.edges[2] + h.edges[3]
	position.x = d + roundf((position.x - d) / total) * total


func _off_wall() -> void:
	# On the ledge or the floor, facing the wall it came off: it turns, and walks on the way it was going round.
	var h = _ring()
	if h != null:
		var r: Rect2 = h.main.area
		var e: PackedFloat32Array = h.edges
		_on_track(h, e[0] + e[1] + (r.end.x - wall.feet.x) if wall.up else wall.feet.x - r.position.x)
		face_shown = (1 if wall.right else -1) * (-1 if wall.up else 1)
	wall = {}
	climbing = false
	goal = INF


func edge_place(p: Array) -> Array:
	# host.gd's place for an edge walker, [feet, turn, mirrored]: never turned, and on a wall it faces it.
	mirrored = p[2] if wall.is_empty() else (face_shown > 0) != wall.right
	return [p[0] if wall.is_empty() else wall.feet, 0.0, mirrored]


# --- On the screen --------------------------------------------------------------------------------------

var _shown := []              # what the sprites show: [clip, picture, way, size, zoom]
var _strips := {}             # sprite -> [file, strip number]
var _soon := []               # [file, strip number, texture or null]: the next one, unpacked on a quiet frame


func _left() -> bool:
	# Its picture is mirrored, on the screen.
	return (face_shown < 0) != mirrored


func look_row() -> int:
	# Its version's row in the table of colours. A coat with a patch on one side has a row for each side, since the picture is
	# mirrored to face left.
	var name := look_name()
	if not name in info.looks:
		name = "common"       # a version with a folder of its own is the common look in it
	var i: int = info.looks.find(name + "-other") if _left() else -1
	if i < 0:
		i = info.looks.find(name)
	return maxi(i, 0)


func _put(s: Sprite2D, f: Dictionary, row: PackedInt32Array, i: int, item := "", dye := "") -> bool:
	# Picture i of `row` (strip, x, width, height, left, top) on a sprite. Of a thing worn: which, and its dye.
	if row[i + 2] == 0:
		s.visible = false
		return false
	var n := row[i]
	var was: Array = _strips.get(s, [null, -1])
	if not is_same(was[0], f) or was[1] != n:
		if not _soon.is_empty() and is_same(_soon[0], f) and _soon[1] == n and _soon[2] != null:
			s.texture = _soon[2]
		else:
			s.texture = strip(f, n)
		_strips[s] = [f, n]
		s.material.set_shader_parameter("colours", colours(f, species, item, dye))
		if s == pic.body and (n + 1) * 4 < f.strips.size():
			_soon = [f, n + 1, null]
	elif s == pic.body and not _soon.is_empty() and _soon[2] == null:
		_soon[2] = strip(_soon[0], _soon[1])
	s.region_rect = Rect2(row[i + 1], 0, row[i + 2], row[i + 3])
	s.visible = true
	return true


func _show() -> void:
	var f := _frame()
	scale = Vector2(face_shown, 1.0)
	var c: Dictionary = info.clips[cur]
	var k := float(size)
	var now := [cur, f, look_row(), k, zoom, _left()]
	if now == _shown:
		if not _soon.is_empty() and _soon[2] == null:
			_soon[2] = strip(_soon[0], _soon[1])
		return
	var new_look: bool = _shown.is_empty() or _shown[2] != now[2] or _shown[3] != k or _shown[4] != zoom
	_shown = now
	var d := file(shape, cur)
	pic.scale = Vector2.ONE * zoom / k
	if _put(pic.body, d, d.at, f * 6):
		pic.body.position = Vector2(d.at[f * 6 + 4], d.at[f * 6 + 5])
	if new_look:
		pic.body.material.set_shader_parameter("look", now[2])
		pic.body.material.set_shader_parameter("taps", 2 if zoom / k < 0.74 else 1)
	head.position = Vector2(c.head[f * 7], -c.head[f * 7 + 1]) * unit()
	head_height = c.head[f * 7 + 1] * float(info.px)
	pic.over.visible = false
	pic.face.visible = false
	if _things.is_empty():
		return
	for w in _things:
		_dress(w, c, f)
	if not d.over.is_empty() and _put(pic.over, d, d.over, f * 6):
		pic.over.position = Vector2(d.over[f * 6 + 4], d.over[f * 6 + 5])


func _dress(w: Dictionary, c: Dictionary, f: int) -> void:
	# A thing worn, or one piece of it, where the exporter says it hangs in this picture.
	var it: Dictionary = info.wear[w.id]
	var turned: bool = it.has("left") and _left()         # not the same left and right: mirrored back
	var at := hung(shape, w.id, int(it.pieces), w.piece, int((it.left if turned else it.at)[cur]) + f)
	var u := float(info.px) * float(size)                 # its units -> the pictures' pixels
	var h: PackedFloat32Array = c.head.slice(f * 7, f * 7 + 7)
	if w.node == null:
		if at[0] >= 0.0:
			_glasses(it, c.eyes.slice(f * 6, f * 6 + 6), h, u)
		return
	var s: Sprite2D = w.node
	var d := file(shape, "wear-" + w.id)
	var n := int(at[0])
	if n < 0 or d.is_empty():
		s.visible = false
		return
	var way := -1.0 if turned else 1.0
	s.transform = Transform2D(deg_to_rad(at[3] * way), Vector2(way, 1.0), 0.0, Vector2(at[1] * way, -at[2]) * u)
	s.offset = Vector2(d.at[n * 6 + 4], d.at[n * 6 + 5])
	var flags := int(at[4])
	if s.get_parent() != pic.layers[flags >> 1]:
		s.reparent(pic.layers[flags >> 1], false)
		var under := 0        # it keeps its place among the things on that layer: the piece behind stays behind
		for q in _things.slice(0, _things.find(w)):
			under += int(q.node != null and q.node.get_parent() == s.get_parent())
		s.get_parent().move_child(s, under)
	if not _put(s, d, PackedInt32Array([int(d.at[n * 6]), int(d.at[n * 6 + 1]), int(d.at[n * 6 + 2]), int(d.at[n * 6 + 3])]), 0, w.id, w.dye):
		return
	s.material.set_shader_parameter("taps", 2 if zoom / float(size) < 0.74 else 1)
	s.material.set_shader_parameter("cut", flags & 1 == 1)
	var floor_y: float = -at[5] * u                 # down the picture
	s.material.set_shader_parameter("ground", Vector3(s.transform.x.y, s.transform.y.y, s.position.y - floor_y) if at[5] > -2000.0 else Vector3(0, 0, -999))
	s.material.set_shader_parameter("pen", 3.2 * u)
	if flags & 1:
		# The head hangs over it: its outline is an oval, a little bigger than the head for the line round it.
		var oval := Transform2D(deg_to_rad(h[6]), Vector2(h[3] + 3.5, h[3] * float(it.tall) + 3.5) * u, 0.0, Vector2(h[0], -h[1]) * u)
		var into: Transform2D = oval.affine_inverse() * s.transform
		s.material.set_shader_parameter("into", Basis(Vector3(into.x.x, into.x.y, 0), Vector3(into.y.x, into.y.y, 0), Vector3(into.origin.x, into.origin.y, 1)))


func _glasses(it: Dictionary, e: PackedFloat32Array, h: PackedFloat32Array, u: float) -> void:
	var r: float = h[3] * float(it.lens) * u
	pic.face.eyes = []
	for i in [0, 3]:
		if e[i + 2] > (float(it.least) if e[5 - i] > 0.0 else 0.0):      # the far one goes before its eye does; the only one stays
			pic.face.eyes.append([Vector2(e[i], -e[i + 1]) * u, r * (0.25 + 0.75 * minf(1.0, e[i + 2])), r, deg_to_rad(h[6])])
	pic.face.visible = not pic.face.eyes.is_empty()
	pic.face.queue_redraw()


# --- What the rest of the game asks -----------------------------------------------------------------------

func head_top_px() -> float:
	return info.clips[cur].crown[_frame() * 2 + 1] * float(info.px)


func hit_rect() -> Rect2:
	# One box a clip, not a picture, so the hole host.gd cuts for clicks does not flicker.
	var b: Rect2 = info.clips[cur].box
	var x := b.position.x if face_shown > 0 else -b.end.x
	return Rect2(position + Vector2(x, b.position.y) * unit(), b.size * unit())


func region_rect() -> Rect2:
	var r := hit_rect()
	for s in _sprites:
		if s.is_visible_in_tree():
			r = r.merge(s.get_global_transform() * s.get_rect())
	return r.grow(REGION_SLACK)


func drawn_span() -> Vector2:
	var r := hit_rect()
	return Vector2(r.position.y, r.end.y)


static func times() -> String:
	# The Admin page's line.
	var n: int = maxi(1, unpacked[0])
	var card := 0
	for f in _files.values():
		for s in f.up:
			card += f.strips[s * 4 + 2] * f.strips[s * 4 + 3]
	return "%d strips unpacked, %.2f ms each, the longest %.2f ms; %d clips in memory, %.1f MB, and %.1f MB in the graphics card" % [unpacked[0], unpacked[1] / 1000.0 / n,
		unpacked[2] / 1000.0, _files.size(), _files.values().reduce(func(a, f): return a + f.bytes.size(), 0) / 1e6, card / 1e6]
