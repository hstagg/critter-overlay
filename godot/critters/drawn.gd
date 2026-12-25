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
## strip stays in the graphics card for STRIP_FOR seconds after it was last shown, so a walk is unpacked once however long it
## goes on and however many are walking. A clip's packed file is let go when none has used it for RELEASE_AFTER seconds.
##
## Only a hand cuts it short: picked up, thrown or knocked, it answers at once.

const DIR := "res://art/drawn"
const Shade := preload("res://critters/drawn.gdshader")
const RELEASE_AFTER := 60.0
const STRIP_FOR := 5.0           # longer than any rest takes to come round
const CLOCK := 1.0 / 30.0         # s a tick lasts: every picture is held for a whole number of them
const RESTS := {"stand": "stand-rest", "sit": "sit-rest", "loaf": "loaf-rest", "nap": "nap", "walk": "walk", "wall": "climb", "held": "held", "air": "air"}
# The ways from one pose to another.
const JOINS := ["walk-start", "walk-stop", "sit-down", "stand-up", "lie-down", "loaf-up", "fall-asleep", "wake", "let-go", "land"]
# Moves that go round and round in a pose of their own, each with a way in and a way out: "dance-in", "dance", "dance-out".
const ROUNDS := ["dance", "fly", "lucky_wave"]
const CLOSE := 14.0               # px at zoom 1: near enough to where it was going; the rest is made up in the next clip
const LOOK := "look_at_cursor"    # not a film: the head turned 7 ways across and 3 up, to pick from
const CLIMB_RATE := 1.5           # it goes up a wall this much quicker than it was drawn, or a tall screen takes most of a minute

static var size := "2"            # which folder: "1.5" or "2" times real size
static var _about := {}           # shape -> clips.json, made ready
static var _index := {}           # "shape/x2" -> index.json
static var _files := {}           # "shape/x2/clip" -> {bytes, colours, strips, at, over, used}
static var _swept := 0.0
static var _strips_at := 0.0
static var unpacked := [0, 0, 0]  # strips, microseconds in all, the longest: the Admin page's line

var shape := ""                   # its folder
var info := {}
var cur := "sit-rest"             # the clip on the screen
var cur_t := 0.0                  # s into it
var face_shown := 1               # the way its picture faces: the turn clip brings it round to facing
var from_x := 0.0                 # where it was when the clip began
var from_lift := 0.0              # and how high
var stretch := 1.0                # how much of its clip's way along it takes, to stop just where it is going
var slip := 0.0                   # px made up over this clip
var standing := false             # resting on its feet, not sitting
var goal := INF                   # where it is walking to (head_for), or INF
var todo := []                    # clips still to play, whatever it wants: a scene's, or a climb's
var counted := false              # this clip came from there: played once through, though it could go round
var scene := ""                   # the scene it is playing its half of (pairs.gd), or ""
var partner: Node2D               # the drawn critter it plays it with
var ghost: Pic                    # and that one's picture in this window
var look_at := Vector2i(3, 1)     # which way its head is turned, in LOOK's 7 by 3
var look_len := 0.0
var wall := {}                    # on a side of the screen: {right, up, from, feet, scale}
var mirrored := false             # host.gd draws it mirrored (along the top, or on a wall)
var pic: Pic


# --- The drawings -----------------------------------------------------------------

static func have(shape_id: String) -> bool:
	return FileAccess.file_exists("%s/%s/clips.json" % [DIR, shape_id])


static func about(shape_id: String) -> Dictionary:
	if _about.has(shape_id):
		return _about[shape_id]
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/%s/clips.json" % [DIR, shape_id]))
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
		for k in ["head", "crown", "neck", "scruff", "eyes", "path"]:
			q[k] = PackedFloat32Array(q.get(k, []))
		q.way = Vector2(q.way[0], q.way[1]) if q.has("way") else Vector2.ZERO
		q.box = Rect2(q.box[0], -q.box[3], q.box[2] - q.box[0], q.box[3] - q.box[1])
		if q.has("near"):
			q.near = PackedInt32Array(q.near)
	# From every pose to every other: the first join of the shortest way.
	d.steps = {}
	var rounds: Array = ROUNDS.filter(func(b): return d.clips.has(b))
	var joins: Array = JOINS + rounds.map(func(b): return b + "-in") + rounds.map(func(b): return b + "-out")
	for from in RESTS.keys() + rounds.map(func(b): return d.clips[b].start):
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


static func now_s() -> float:
	return Time.get_ticks_msec() / 1000.0


static func file(shape_id: String, name: String) -> Dictionary:
	# A clip's packed pictures (or a thing worn: "wear-beanie"), read when first wanted.
	var folder := "%s/x%s" % [shape_id, size]
	var key := folder + "/" + name
	if _files.has(key):
		_files[key].used = now_s()
		return _files[key]
	if not _index.has(folder):
		_index[folder] = JSON.parse_string(FileAccess.get_file_as_string("%s/%s/index.json" % [DIR, folder]))
	var row: Dictionary = _index[folder].wear.get(name.trim_prefix("wear-"), {}) if name.begins_with("wear-") else _index[folder].clips.get(name, {})
	if row.is_empty():
		return {}
	var f := {"bytes": FileAccess.get_file_as_bytes("%s/%s.bin" % [DIR, key]), "strips": PackedInt32Array(row.strips), "used": now_s(), "up": {}}
	if row.at is Array:
		f.at = PackedInt32Array(row.at)
		f.over = PackedInt32Array(row.get("over", []))
	else:
		f.at = row.at
	var first: int = f.strips[0]        # what comes before the first strip is the table of colours
	f.colours = ImageTexture.create_from_image(Image.create_from_data(256, first / 1024, false, Image.FORMAT_RGBA8, f.bytes.slice(0, first)))
	_files[key] = f
	return f


static func strip(f: Dictionary, n: int) -> ImageTexture:
	if f.up.has(n):
		f.up[n][1] = now_s()
		return f.up[n][0]
	var t0 := Time.get_ticks_usec()
	var s: PackedInt32Array = f.strips
	var w := s[n * 4 + 2]
	var h := s[n * 4 + 3]
	var raw: PackedByteArray = f.bytes.slice(s[n * 4], s[n * 4] + s[n * 4 + 1]).decompress(w * h, FileAccess.COMPRESSION_DEFLATE)
	var t := ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_R8, raw))
	f.up[n] = [t, now_s()]
	var took := Time.get_ticks_usec() - t0
	unpacked[0] += 1
	unpacked[1] += took
	unpacked[2] = maxi(unpacked[2], took)
	return t


static func sweep(now: float) -> void:
	# Lets go of what none has used for a while.
	if now - _strips_at >= 1.0:
		_strips_at = now
		for f in _files.values():
			for n in f.up.keys():
				if now - f.up[n][1] >= STRIP_FOR:
					f.up.erase(n)
	if now - _swept < 5.0:
		return
	_swept = now
	for key in _files.keys():
		if now - _files[key].used >= RELEASE_AFTER:
			_files.erase(key)


class Pic extends Node2D:
	## The picture: the critter, then what it wears, then the paw or tail that goes over that.
	var body := Sprite2D.new()
	var neck := Sprite2D.new()
	var face := Glasses.new()
	var hat := Sprite2D.new()
	var over := Sprite2D.new()

	func _init() -> void:
		for s in [body, neck, face, hat, over]:
			if s is Sprite2D:
				s.centered = false
				s.region_enabled = true
				s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			s.visible = s == body
			add_child(s)

	func copy(p: Pic) -> void:
		for i in get_child_count():
			var a = get_child(i)
			var b = p.get_child(i)
			a.visible = b.visible
			if not b.visible:
				continue
			a.transform = b.transform
			if a is Sprite2D:
				a.texture = b.texture
				a.region_rect = b.region_rect
				a.offset = b.offset
				a.material = b.material
			else:
				a.eyes = b.eyes
				a.queue_redraw()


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
	head = Node2D.new()       # what aura.gd hangs the crown from
	add_child(head)
	_sprites = [pic.body, pic.neck, pic.hat]


func setup(world_ref: Node, x: float, face: int, start_mode: String) -> void:
	super(world_ref, x, face, start_mode)
	face_shown = facing
	want_facing = facing
	_start("walk" if mode == "walk" else "loaf-rest" if mode == "loaf" else "sit-rest", 0.0)
	cur_t = rng.randf() * 0.9 * _len()      # a group that arrives together is not in step
	from_x = position.x
	var h = _ring()
	if h != null and _corner(h, 1).is_empty():
		_mind_the_wall(h)          # put on a wall: climbing it from the start
		_start(_next(), 0.0)
	_show()


func wear(items: Array, _dyes: Dictionary = {}) -> void:
	# Only what is drawn for it from every side (clips.json "wear"); the rest of its clothes stay in the drawer for now.
	worn = Wear.ordered(items)
	perk_moves = Wear.perk_behaviours(worn)
	_wear = {}
	for id in worn:
		if info.wear.has(id):
			_wear[info.wear[id].kind] = id
	for s in [pic.neck, pic.hat]:
		if s.material == null:
			s.material = ShaderMaterial.new()
			s.material.shader = Shade
	_shown = []


var _wear := {}               # head, neck or face -> the thing worn there


# --- What it does (critter.gd decides; this is how it differs) ------------------------------

func _set_pose(p: String) -> void:
	pose = p


func _kick_squash(_v: float) -> void:
	pass                      # its squash and stretch are drawn


func can_do(b: String) -> bool:
	return super(b) and (b == "nap" or (has_clip(b) and _room_for(b)))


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


func _begin(b: String, _duration: float) -> void:
	# It lasts as long as it is drawn, counted from when the picture gets to it.
	act = b
	act_paired = paired
	act_t = 0.0
	act_len = _length(b)
	mode = "act"
	goal = INF
	look_len = rng.randf_range(1.5, 2.5)


func _end_behaviour() -> void:
	var on_feet: bool = info.clips[act + "-out" if act in ROUNDS else act].end != "sit"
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


func _go_walk() -> void:
	super()
	goal = INF


func _go_sit() -> void:
	super()
	standing = false
	goal = INF


func _go_loaf(duration: float) -> void:
	super(duration)
	goal = INF


func _next_mode() -> void:
	var walking := mode == "walk"
	super()
	if walking and mode == "sit" and rng.randf() < 0.35:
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
	elif cur == "walk" and has_clip("bump-a"):
		act = ""
		_start("bump-a" if facing > 0 else "bump-b", 0.0)
	elif act == "":
		start_behaviour("hello", 0.0)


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
	_update_mode(delta)
	if held:
		_in_hand(delta)
	else:
		_play(delta)
	position.y = world.floor_y - lift
	_show()
	if partner != null or ghost != null:
		_show_partner.call_deferred()        # once that one has moved as well
	sweep(now_s())


# --- Which clip --------------------------------------------------------------------------

func _length(c: String) -> float:
	return info.clips[c].len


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
	return "held" if cur == "pickup" else "stand" if e == "back" else e


func _aim() -> String:
	# The clip for what it is doing.
	if act != "":
		return act
	match mode:
		"walk":
			if goal == INF:
				return "walk"
			if _pose_now() == "walk":
				return "walk" if _strides_left() > 0 else "stand-rest"
			return "stand-rest" if absf(goal - position.x) <= CLOSE * zoom else "walk"
		"loaf":
			return "nap" if dozing else "loaf-rest"
	return "stand-rest" if standing else "sit-rest"


func _next() -> String:
	_mind_the_ends()
	if cur != "walk":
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
	elif cur == "walk" and want_facing != facing:
		start = "stand"
	if from == start:
		return to
	return info.steps[from].get(start, to)


func _start(c: String, t0: float) -> void:
	counted = not todo.is_empty() and todo[0] == c
	if counted:
		todo.pop_front()
	cur = c
	cur_t = t0
	from_x = position.x
	stretch = 1.0
	if goal != INF and c in ["walk-start", "walk", "walk-stop"]:
		var left := (goal - position.x) * face_shown / unit()
		var n := _strides_left()
		var stop: float = info.clips["walk-stop"].way.x
		var stride: float = info.clips["walk"].way.x
		match c:
			"walk-start":
				var go: float = info.clips[c].way.x
				stretch = left / (go + stop + maxi(0, roundi((left - go - stop) / stride)) * stride)
			"walk":
				stretch = left / (stop + maxi(1, n) * stride)
			"walk-stop":
				stretch = left / stop
		stretch = clampf(stretch, 0.6, 1.5)
	if c == LOOK:
		look_at = Vector2i(3, 1)
	if not wall.is_empty():
		wall.from = wall.feet


func _strides_left() -> int:
	# Whole strides before it should stop, to stop at its goal.
	var left := (goal - position.x) * face_shown / unit()
	return roundi((left - info.clips["walk-stop"].way.x) / info.clips["walk"].way.x)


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
	return info.clips[cur].loop and not counted and cur != "walk" and cur != act and _wanted_elsewhere() \
		and info.clips[cur].near.has(_frame())


func _play(dt: float) -> void:
	var c: Dictionary = info.clips[cur]
	var rate := 1.0
	if cur == "walk":
		rate = cruise * c.len / (c.way.x * unit() * stretch)
	elif cur == "climb":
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
	vx = face_shown * cruise * (1.0 if cur == "walk" else 0.5 if cur in ["walk-start", "walk-stop"] else 0.0)


func _finish() -> void:
	# The clip on the screen is done with: where it leaves the critter.
	if cur_t < _len() and cur != LOOK:
		return
	slip = 0.0
	if wall.is_empty() and not info.clips[cur].loop:
		from_lift += info.clips[cur].way.y * unit()      # it may end up in the air: a take-off, before a flight
	lift = from_lift
	if info.clips[cur].end == "back":
		face_shown = -face_shown
	if cur == act:
		if (act == "tickle" and act_len > act_t + 0.3) or (info.clips[act].loop and act_t < 3.0):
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
	position.x = from_x + (at.x * unit() * stretch) * face_shown + slip * clampf(cur_t / c.len, 0.0, 1.0)
	lift = from_lift + at.y * unit()


func _frame() -> int:
	if cur == LOOK:
		return look_at.y * 7 + look_at.x
	var ends: PackedFloat32Array = info.clips[cur].ends
	var f := mini(ends.bsearch(cur_t + 0.0001, false), ends.size() - 1)
	return ends.size() - 1 - f if cur == "climb" and not wall.is_empty() and not wall.up else f      # down a wall is up it, backwards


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
		var turn: float = info.clips["walk-stop"].way.x + info.clips["walk"].way.x
		if _ahead(want_facing) < turn * unit() and _ahead(-want_facing) > _ahead(want_facing):
			want_facing = -want_facing


func head_for(x: float, face: int) -> bool:
	# Walks to x and stops there, facing that way; true once it is there. Called every frame until then.
	mode = "walk"
	mode_left = INF
	act = ""
	goal = x
	if cur == "stand-rest" and absf(x - position.x) <= CLOSE * zoom:
		want_facing = face
		return face_shown == face
	if cur != "walk" and cur != "walk-start" and absf(x - position.x) > CLOSE * zoom:
		want_facing = 1 if x > position.x else -1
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
		slip = 0.0
		var sat := _pose_now() == "sit"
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

func _half(p) -> String:
	# Its half of the pair, as its clips are named: "sniff-a", or "" if it has none.
	var n: String = "%s-%s" % [p.name, "a" if p.a.critter == self else "b"]
	return n if has_clip(n) or has_clip(n + "-in") else ""


func _first(n: String) -> String:
	return n if has_clip(n) else n + "-in"


func pair_setup(p) -> void:
	# How far apart they stand, and how long it takes, come from its clips.
	var n := _half(p)
	if n == "":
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
	if p.name == "near_miss":
		p.set_meta("bolt", 2.45)       # s: it springs at 2.52, and lands where the rabbit was
	if p.b.critter == self and _start_of(_first(n)) == "stand":
		stand_by()


func pair_ready(p) -> bool:
	var n := _half(p)
	return n == "" or (cur == RESTS[_start_of(_first(n))] and face_shown == want_facing)


func pair_act(p) -> void:
	var n := _half(p)
	if n == "":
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
	partner = other.critter if other.critter.has_method("pair_act") and other.critter._half(p) != "" else null
	_start(_next(), 0.0)
	if p.a.critter == self:
		slip = p.b.critter.position.x + p.side * p.gap - position.x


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
	var c := _corner(h, facing)
	if c.is_empty():
		# Set down on a wall: up or down it from there.
		var e: PackedFloat32Array = h.edges
		var d := fposmod(position.x, e[0] + e[1] + e[2] + e[3])
		var right := d < e[0] + e[1]
		wall = {"right": right, "up": right == (facing > 0), "feet": h._edge_pose(position.x)[0], "scale": 1.0}
		wall.feet.x -= float(info.paws) * unit() * (1.0 if right else -1.0)
		climbing = true
		cur = "climb"
		cur_t = _length("climb")
		face_shown = facing
		_plan_climb(h)
		return
	var stop: float = (float(info.paws) + info.clips["wall-on"].way.x) * unit()
	if c.px - stop > 4.0 * info.clips["walk"].way.x * unit():
		return
	goal = position.x + facing * (c.px - stop)
	if _pose_now() != "stand" or absf(c.px - stop) > CLOSE * zoom or face_shown != facing or want_facing != facing:
		return
	wall = {"right": c.right, "up": c.up, "feet": h._edge_pose(position.x)[0], "scale": 1.0}
	climbing = true
	todo = ["wall-on"]
	_plan_climb(h)
	slip = c.px - stop


func _plan_climb(h) -> void:
	# A whole number of rounds of the climb, each stretched a little to end where it should let go.
	var r: Rect2 = h.main.area
	var drop: float = -info.clips["wall-off"].way.y * unit()
	var top: float = r.position.y + h.edges_ledge
	var left: float = absf(wall.feet.y - ((top if wall.up else r.end.y) - drop))
	var lap: float = info.clips["climb"].way.y * unit()
	var n := maxi(1, roundi(left / lap))
	wall.scale = left / (n * lap)
	for i in n:
		todo.append("climb")
	todo.append("wall-off")
	todo.append("land")


func _along_wall(at: Vector2, c: Dictionary) -> void:
	var out := 1.0 if wall.right else -1.0
	if cur == "climb":
		at.y = (at.y if wall.up else -at.y if cur_t >= c.len else at.y - c.way.y) * wall.scale
	elif cur == "wall-on":
		at.x += slip / unit() * clampf(cur_t / c.len, 0.0, 1.0)
	wall.feet = wall.get("from", wall.feet) + Vector2(at.x * out, -at.y) * unit()
	# Its place on the track goes with it.
	var h = _ring()
	if h != null and cur == "climb":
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


func look_row() -> int:
	# Its version's row in the table of colours. A coat with a patch on one side has a row for each side, since the picture is
	# mirrored to face left.
	var name := "common" if version == "" else version
	var i: int = info.looks.find(name + "-other") if (face_shown < 0) != mirrored else -1
	if i < 0:
		i = info.looks.find(name)
	return maxi(i, 0)


func _put(s: Sprite2D, f: Dictionary, row: PackedInt32Array, i: int) -> bool:
	# Picture i of `row` (strip, x, width, height, left, top) on a sprite.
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
		s.material.set_shader_parameter("colours", f.colours)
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
	var now := [cur, f, look_row(), k, zoom]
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
	for s in [pic.neck, pic.face, pic.hat]:
		s.visible = false
	if _wear.is_empty():
		return
	_dress(c, f)
	if not d.over.is_empty() and _put(pic.over, d, d.over, f * 6):
		pic.over.position = Vector2(d.over[f * 6 + 4], d.over[f * 6 + 5])


func _dress(c: Dictionary, f: int) -> void:
	var u := float(info.px) * float(size)                 # its units -> the pictures' pixels
	var h: PackedFloat32Array = c.head.slice(f * 7, f * 7 + 7)
	if _wear.has("head"):
		_hang(pic.hat, _wear.head, Vector2(c.crown[f * 2], -c.crown[f * 2 + 1]) * u, h[4], h[5], h[6])
	if _wear.has("neck"):
		var n: PackedFloat32Array = c.neck.slice(f * 7, f * 7 + 7)
		if _hang(pic.neck, _wear.neck, Vector2(n[0], -n[1]) * u, n[4], n[5], n[6]):
			# The head hangs over it, unless it is the further one: its outline is an oval, a little bigger than the head for the line round it.
			var oval := Transform2D(deg_to_rad(h[6]), Vector2(h[3] + 3.5, h[3] * float(info.wear[_wear.neck].tall) + 3.5) * u, 0.0, Vector2(h[0], -h[1]) * u)
			var into: Transform2D = oval.affine_inverse() * pic.neck.transform
			pic.neck.material.set_shader_parameter("cut", h[2] > n[2])
			pic.neck.material.set_shader_parameter("into", Basis(Vector3(into.x.x, into.x.y, 0), Vector3(into.y.x, into.y.y, 0), Vector3(into.origin.x, into.origin.y, 1)))
	if _wear.has("face"):
		var e: PackedFloat32Array = c.eyes.slice(f * 6, f * 6 + 6)
		var r := 25.0 * h[3] / 90.0 * u
		pic.face.eyes = []
		for i in [0, 3]:
			if e[i + 2] > 0.0:
				pic.face.eyes.append([Vector2(e[i], -e[i + 1]) * u, r * (0.25 + 0.75 * minf(1.0, e[i + 2])), r, deg_to_rad(h[6])])
		pic.face.visible = not pic.face.eyes.is_empty()
		pic.face.queue_redraw()


func _hang(s: Sprite2D, id: String, at: Vector2, yaw: float, pitch: float, lean: float) -> bool:
	# A thing worn, as it looks from the side the head shows, hung at a place and leaning with it.
	var d := file(shape, "wear-" + id)
	var step: float = info.wear[id].step
	var side := "%d,%d" % [roundi(yaw / step) * int(step), roundi(pitch / step) * int(step)]
	if d.is_empty() or not d.at.has(side):
		s.visible = false
		return false
	var q: Array = d.at[side]
	s.position = at
	s.rotation = deg_to_rad(lean)
	s.offset = Vector2(q[4], q[5])
	s.material.set_shader_parameter("taps", 2 if zoom / float(size) < 0.74 else 1)
	return _put(s, d, PackedInt32Array(q.slice(0, 4)), 0)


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
