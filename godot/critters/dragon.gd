extends "res://critters/kit/frames.gd"
## The dragon: a special visitor, Legendary only, and the first kind only the
## full edition meets (docs/split-build-plan.md, step 7). Its look comes from
## studio rounds 1-7 (design/studio/dragon_r*.py). It is worked out in 3D and
## drawn as a solid thing (dragon3d.py); its moves are dragon_moves.py,
## dragon_wall.py, dragon_together.py and the older studies, and
## dragon_set.py lists every clip. dragon_export.py draws them, one sheet per
## clip and a palette for each colour (art/dragon/sheets/);
## art/dragon/clips.json says how each plays and where it sits.
##
## A frame critter (frames.gd), with some things of its own.
##
## Its sheets are many, so each is loaded just before it plays (off the main
## thread: ask()) and let go when none has drawn it for RELEASE_AFTER seconds
## (main.gd calls sweep(), as it does for homemade critters). Only the colours
## and clips on the screen take memory.
##
## It never cuts from one pose to another (the developer, 2026-12-21). What it
## is doing (critter.gd's modes, behaviours, pairs) picks the clip it wants;
## the picture gets there through joins, each drawn to start on the last
## frame of one clip and end on the first of the next:
##
##   walking -> resting   land      resting -> walking   rise
##   resting -> napping   coil      napping -> resting   wake
##   turning round        turn      (resting: rise, walk to a stop, turn, land)
##   picked up            pickup    flung                 fling
##   thrown -> resting    dizzy     let go -> resting    drop
##   walking -> a wall    climbin, climb.., climbout (divein, descend.., diveout)
##
## The rest loop and its moves all start and end on the rest's first frame,
## so it changes between them only there; it lands or turns only where its
## walk comes round to the pose those joins start from (clips.json "stops").
## While the picture catches up, what it is doing waits (_update_mode): a
## behaviour's time starts when its clip does.
##
## A join that goes somewhere says how far, frame by frame (clips.json
## "path"), and the dragon's place moves with it, so its window goes along
## with the picture and nothing jumps when the join ends.
##
## It hops at its own pace, with no easing: it floats from cloud to cloud, and
## wanting to stop or turn it carries on to the next stop.
##
## Some clips go round something (a partner, another dragon): they have a far
## and a near layer, and what they go round is drawn between, in this window:
## a partner's critter, lent to this window while it lasts (dragon_pairs.gd),
## at the depth GUEST_Z, between the layers; a second dragon from its own
## sheets, while its own window shows nothing.
##
## On a side of the screen (walking its edges) it is not turned on its side
## like the others. It springs at the edge as if it were a wall, runs up it
## and spirals to the top, or down head first (_wall_tick, edge_place). Its
## colour is a secret tier within Legendary, picked on arrival by VARIANTS'
## weights, commonest first.

const DIR := "res://art/dragon"
const VARIANTS := [["jade", 35.0], ["azure", 28.0], ["midnight", 20.0], ["imperial", 14.0]]
const GROUND := 262.0           # the frame's ground line, where frames.gd puts the feet
const HURRY := 2.6             # how much faster it finishes a breath when it is wanted
const RELEASE_AFTER := 60.0     # s none has drawn a sheet before it is let go

static var _info := {}
static var _atlas := {}
static var _tex := {}           # "colour/sheet" -> Texture2D
static var _asked := {}         # "colour/sheet" -> [task id, [Image]]: being read off the main thread
static var _about := 0          # how many there are
static var _drawn := {}         # "colour/sheet" -> s when one last drew it

var variant := "jade"
var cur := "walk"               # the clip on the screen
var cur_t := 0.0                # s into it
var route := []                 # clips still to play to get where it is going
var face_shown := -1            # the way its picture faces: the turn clip brings it round to facing
var draw_off := Vector2.ZERO    # frame units its picture is set off its feet (between two frames of the walk)
var path_from := Vector2.ZERO   # where it was when a clip that goes somewhere began
var giddy := false              # thrown hard enough to be dizzy when it stops
var wall := ""                  # on a side of the screen: "in", "loop" or "out"
var wall_up := true             # going up it
var wall_right := true          # the right-hand one
var wall_t := 0.0               # s into that stage
var wall_feet := Vector2.ZERO   # screen px of its feet, on the wall
var wall_from := Vector2.ZERO   # and where the stage began
var wall_turns := 0             # turns of the spiral to go
var wall_turn_px := 0.0         # how far each carries it
var wall_scale := Vector2.ONE   # how much a way in or out is stretched to fit where it is
var lapped := false             # its loop came round this tick
var path_scale := Vector2.ONE   # how much of a clip's path it takes (a flight kept on the screen: dragon_pairs.gd)
var pace := 1.0                 # how much further each step takes it, to meet the wall in step
var rate := 1.0                 # how fast the rest loop plays (two dragons breathe in step)
var twin := ""                  # a two-dragon clip it is made to play (dragon_pairs.gd), or ""
var unseen := false             # its own picture not drawn (another dragon draws it)
var near: Sprite2D              # the near layer of a clip that goes round something
static var pearl_at := []
var pair_draw := {}             # the other dragon's layers and the pearl, drawn here: name -> Sprite2D
var other: Node2D               # that dragon
var other_off := Vector2.ZERO   # frame units its picture is moved (where it really is, fading out)
var self_off := Vector2.ZERO    # and this one's
var glow := 1.0                 # how bright its rarity glow should be (dimmed beside a partner, out in the sky: dragon_pairs.gd)
var snore: Snore                # the Zs over it asleep


static func pick_variant() -> String:
	var total := 0.0
	for v in VARIANTS:
		total += v[1]
	var r := randf() * total
	for v in VARIANTS:
		r -= v[1]
		if r <= 0.0:
			return v[0]
	return VARIANTS[0][0]


static func info() -> Dictionary:
	if _info.is_empty():
		_info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "/clips.json"))
	return _info


static func now_s() -> float:
	return Time.get_ticks_msec() / 1000.0


static func _read(key: String) -> Image:
	# A sheet as it is in one colour ("colour/clip"; "props/name" for a prop).
	# The four colours are one drawing, a PNG of numbers, and a palette each:
	# this one's goes in the palette's place before it is read. Read as the
	# file itself, not an imported texture (its .import says "keep", and the
	# export carries it as it does the SVG art), so it loads the same in the
	# tests, from source and in the installed game.
	var colour := key.get_slice("/", 0)
	var stem := DIR + ("/props/" if colour == "props" else "/sheets/") + key.get_slice("/", 1)
	if not FileAccess.file_exists(stem + ".png"):
		return null
	var data := FileAccess.get_file_as_bytes(stem + ".png")
	if colour != "props":
		var pal = JSON.parse_string(FileAccess.get_file_as_string(stem + ".pal.json"))
		if typeof(pal) != TYPE_DICTIONARY or not pal.has(colour):
			return null
		var at := int(info().pal_at)
		data = data.slice(0, at) + Marshalls.base64_to_raw(pal[colour]) + data.slice(at + int(info().pal_bytes))
	var img := Image.new()
	if img.load_png_from_buffer(data) != OK:
		return null
	img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	return img


static func ask(colour: String, clip_name: String) -> void:
	# Starts reading a clip's sheets, off the main thread, so they are there when it plays.
	var ci: Dictionary = info().clips.get(clip_name, {})
	if ci.is_empty():
		return
	for nm in ([clip_name] if not ci.has("layers") else [clip_name + "-far", clip_name + "-near"]):
		var key: String = colour + "/" + nm
		if _tex.has(key) or _asked.has(key):
			_drawn[key] = now_s()
			continue
		_wait_at_the_end()
		var box := [null]
		_drawn[key] = now_s()
		_asked[key] = [WorkerThreadPool.add_task(func(): box[0] = _read(key)), box]


static func reading() -> bool:
	# Whether a sheet asked for is still on its way: to draw it now would wait for it.
	return _asked.values().any(func(a): return not WorkerThreadPool.is_task_completed(a[0]))


static func tex(colour: String, sheet_name: String) -> Texture2D:
	# A clip's sheet in a colour: ready if it was asked for, else read now.
	var key := colour + "/" + sheet_name
	_drawn[key] = now_s()
	if _tex.has(key):
		return _tex[key]
	var img: Image
	if _asked.has(key):
		WorkerThreadPool.wait_for_task_completion(_asked[key][0])
		img = _asked[key][1][0]
		_asked.erase(key)
	else:
		img = _read(key)
	if img == null:
		return null
	_tex[key] = ImageTexture.create_from_image(img)
	return _tex[key]


static func sweep(now: float) -> Array:
	# Lets go of the sheets none has drawn for RELEASE_AFTER seconds; returns their keys.
	var gone := []
	for key in _tex.keys():
		if now - float(_drawn.get(key, 0.0)) >= RELEASE_AFTER:
			_tex.erase(key)
			_drawn.erase(key)
			gone.append(key)
	for key in _asked.keys():        # asked for and never drawn
		if now - float(_drawn.get(key, 0.0)) >= RELEASE_AFTER and WorkerThreadPool.is_task_completed(_asked[key][0]):   # one still being read goes next time: to wait for it would hold up the app
			WorkerThreadPool.wait_for_task_completion(_asked[key][0])
			_asked.erase(key)
			_drawn.erase(key)
	return gone


static func _wait_at_the_end() -> bool:
	# A dragon may have left before the app does, with a sheet still on its way:
	# waited for as the app closes. False if that is not yet, or already past.
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or not tree.root.is_inside_tree():
		return false
	if not tree.root.tree_exiting.is_connected(finish_reading):
		tree.root.tree_exiting.connect(finish_reading)
	return true


static func finish_reading() -> void:
	# Waits for every sheet still being read: a reader left running as the
	# app closes crashes it (the scripts it runs in are gone).
	for key in _asked:
		WorkerThreadPool.wait_for_task_completion(_asked[key][0])
	_asked.clear()


func _init() -> void:
	_about += 1


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		_about -= 1
		if _about <= 0 and not _asked.is_empty() and not _wait_at_the_end():   # while the app runs the reads end by themselves (sweep)
			finish_reading()


static func loaded() -> Array:
	return _tex.keys()


static func places(rects: Array) -> Array:
	# clips.json's six numbers a frame -> [region on the sheet, where it goes in the clip's box (sheet pixels)].
	var out := []
	for i in range(0, rects.size(), 6):
		out.append([Rect2(rects[i], rects[i + 1], rects[i + 2], rects[i + 3]), Vector2(rects[i + 4], rects[i + 5])])
	return out


static func atlas_for(_colour: String = "") -> Dictionary:
	# frame_data.gd's shape, the same for every colour (their sheets match):
	# regions, bounds (in the 300 x 280 frame, for the hit area), fps, loop,
	# loops; and box, all a clip draws in frame units from its feet, and at,
	# per sheet, each frame's region and its place in that box.
	if not _atlas.is_empty():
		return _atlas
	var d := info()
	var a := {"texture": null, "regions": {}, "bounds": {}, "box": {}, "at": {}, "fps": {}, "loop": {}, "loops": {}}
	for c in d.clips:
		var ci: Dictionary = d.clips[c]
		for ly in ci.rects:
			a.at[c if ly == "all" else c + "-" + ly] = places(ci.rects[ly])
		a.regions[c] = a.at[c if ci.rects.has("all") else c + "-far"].map(func(q): return q[0])
		var b: Array = ci.box
		a.box[c] = Rect2(b[0], b[1], b[2], b[3])
		a.bounds[c] = Rect2(b[0] + 150.0, b[1] + GROUND, b[2], b[3])
		a.fps[c] = float(ci.fps)
		a.loop[c] = bool(ci.loop)
		a.loops[c] = 1
	_atlas = a
	return a


func has_clip(c: String) -> bool:
	return atlas.regions.has(c)


func clip_info(c: String) -> Dictionary:
	return clips.clips.get(c, {})


func _define() -> void:
	species = "dragon"
	beds = false      # it sleeps on its own cloud, wherever it is
	tumbles = false   # thrown, it flies upright with its body waving (its thrown clip); a long body turning over left its window
	if not has_meta("variant_set"):
		variant = pick_variant()
		set_meta("variant_set", true)
	if not VARIANTS.any(func(v): return v[0] == variant):
		variant = VARIANTS[0][0]
	clips = info()
	atlas = atlas_for()
	faces_right = true
	base_pt = Vector2(150, GROUND)
	ground_y = GROUND
	pivots = {}
	walk_legs = []
	head_at = {}
	tail_at = {}
	ear_parts = []
	sit_parts = []
	critter_scale = 0.62
	# A walk cycle (critter.gd's 4 x leg_len x sin(stride_deg)) is the walk
	# clip's whole loop, three hops: as far as its clouds go by.
	stride_deg = 18.0
	leg_len = float(clip_info("walk").get("stride", clips.stride_px)) / (4.0 * sin(deg_to_rad(stride_deg)))
	speed_range = Vector2(40.0, 60.0)
	var walk: Rect2 = atlas.box.walk
	head_height = -walk.position.y * 0.75 * PART_SCALE * critter_scale
	var hb := {}
	for pose_name in ["walk", "sit", "loaf", "stand"]:
		var src: String = {"walk": "walk", "sit": "sit", "loaf": "nap", "stand": "sit"}[pose_name]
		hb[pose_name] = (atlas.bounds[src] as Rect2).grow(4.0)
	hit_bounds = hb


func setup(world_ref: Node, x: float, face: int, start_mode: String) -> void:
	super(world_ref, x, face, start_mode)
	face_shown = facing
	route.clear()
	wall = ""
	cur = which_clip()
	cur_t = 0.0
	ask(variant, cur)
	for c in SOON.get(cur, []):
		ask(variant, c)
	if cur == "walk":
		gait = _stops()[0] / float(_n("walk")) + 0.001 + rng.randf() * 0.5


func set_variant(v: String) -> void:
	variant = v
	set_meta("variant_set", true)
	if sheet != null and atlas.has("regions") and VARIANTS.any(func(x): return x[0] == v):
		_show(cur, _frame())


func art_key() -> String:
	return "dragon/" + variant


func _set_pose(p: String) -> void:
	pose = p   # no squash: every change of pose is a clip of its own


func _go_sit() -> void:
	super()
	# Sit for whole turns of the rest loop, so it gets up as the loop comes round.
	if has_clip("sit"):
		var loop: float = _n("sit") / atlas.fps.sit
		mode_left = loop * rng.randi_range(1, 2) - 0.05


# --- The picture catching up ------------------------------------------------

func _n(c: String) -> int:
	return atlas.regions[c].size()


func _stops() -> Array:
	# Whole numbers: JSON's are floats, and 12 is not "in" [12.0].
	return clip_info("walk").get("stops", [0]).map(func(f): return int(f))


func _at_stop() -> bool:
	return int(gait * _n("walk")) % _n("walk") in _stops()


func _settled() -> bool:
	# critter.gd stops a walk, or starts a behaviour, only here.
	return cur != "walk" or _at_stop()


func flung() -> bool:
	# Sliding or flying off after a throw (host.gd holds it meanwhile, too).
	var h = world.get("host") if world != null else null
	return h != null and h.state in ["sliding", "thrown"]


func which_clip() -> String:
	if flung():
		return "thrown"
	if held:
		return "held"
	if twin != "":
		return twin
	if act.begins_with("clip:"):
		return "act-" + act.trim_prefix("clip:") if has_clip("act-" + act.trim_prefix("clip:")) else "sit"
	return {"walk": "walk", "loaf": "nap"}.get(pose, "sit")


func start_behaviour(b: String, duration: float) -> void:
	# Dizzy after a throw is a clip of its own, played on the way back to its rest.
	if b == "dizzy":
		giddy = true
		return
	if b.begins_with("clip:"):
		ask(variant, "act-" + b.trim_prefix("clip:"))
	super(b, duration)


func _launch(_vy: float) -> void:
	# Bumped, or greeting: the others hop. It has none drawn, and its own
	# _update_motion never lands one: once up it stayed "airborne" for the rest
	# of its visit, and started nothing more.
	pass


func catching_up() -> bool:
	# The picture is still on its way to what it is doing.
	return not route.is_empty() or cur != which_clip() or face_shown != facing


func _update_mode(delta: float) -> void:
	# What it is doing waits while the picture gets there, so a behaviour's
	# time starts with its clip.
	# A move with no clip of its own (a tickle, a wave) shows as its rest, and
	# runs at once: a tickle answers the pointer now.
	var own_clip := act == "" or act.begins_with("clip:")
	if wall != "" or (own_clip and not held and catching_up()):
		return
	super(delta)


func _update_motion(delta: float) -> void:
	if held:
		vx = 0.0
		return
	if wall != "":
		return
	lift = 0.0
	if cur != "walk":
		vx = 0.0
		return
	var going := route.is_empty() and which_clip() == "walk" and want_facing == facing \
		and face_shown == facing and act_pending == ""
	var step := cruise * delta
	pace = 1.0
	if entering:
		if position.x > world.left_x and position.x < world.right_x:
			entering = false
	elif going and _edges() != null:
		_meet_wall()
		if wall != "":
			return
	elif going and ((position.x <= world.left_x and facing < 0) or (position.x >= world.right_x and facing > 0)):
		want_facing = -facing
		going = false
	if not going and _at_stop():
		vx = 0.0
		facing = want_facing   # turns round here, if it wants to (the turn clip)
		return
	vx = face_shown * cruise
	var n := float(_n("walk"))
	var g0 := gait
	gait = fmod(gait + step / cycle_px, 1.0)
	if not going:
		# Stopping: no further than the next stop.
		for s in _stops():
			var gs: float = s / n
			if g0 < gs and (gait >= gs or gait < g0):
				step = (gs - g0) * cycle_px
				gait = gs + 0.0001
				break
	position.x += face_shown * step * pace


func _can_leave() -> bool:
	match cur:
		"walk":
			return vx == 0.0 and _at_stop()
		"held", "pickup", "pickup-walk", "fling":
			return true        # let go: at once
		"sit", "nap", "thrown", "twin-ring":
			return lapped or cur_t * atlas.fps[cur] < 1.0
	return int(cur_t * atlas.fps[cur]) >= _n(cur)


func _family(c: String) -> String:
	if c in ["held", "thrown", "pickup", "pickup-walk", "fling"]:
		return "air"
	if c in ["walk", "nap"]:
		return c
	return "rest"   # sitting, and every move made from the rest


func _route_to(want: String) -> Array:
	# The joins from what is showing to want, and want.
	var from := _family(cur)
	var to := _family(want)
	var turn := face_shown != facing
	if turn and not has_clip("turn"):
		face_shown = facing   # no turn drawn: it just turns
		turn = false
	var r := []
	if from == "air":
		face_shown = facing
		turn = false
		r.append("dizzy" if giddy and cur in ["thrown", "fling"] else "drop")
		from = "rest"
	if from == "nap" and (to != "nap" or turn):
		r.append("wake")
		from = "rest"
	if from == "rest" and (to == "walk" or turn):
		r.append("rise")
		r.append("walk")
		from = "walk"
	if from == "walk":
		if turn:
			r.append("turn")
		if to in ["rest", "nap"]:
			r.append("land")
			from = "rest"
	if from == "rest" and to == "nap":
		r.append("coil")
	if not (r.size() > 0 and r[-1] == want):
		r.append(want)
	return r.filter(func(j): return has_clip(j))


func _start(c: String) -> void:
	# Leaving a join: where it leaves the dragon.
	match cur:
		"turn":
			face_shown = -face_shown
		"rise":
			gait = float(clip_info("rise").get("walk_from", 0)) / _n("walk") + 0.0001
		"dizzy", "drop":
			giddy = false
	if not clip_info(cur).get("path", []).is_empty():
		path_scale = Vector2.ONE   # its way is flown: the next takes all of its own
	if c in ["dizzy", "drop"]:
		path_scale.x = _room_ahead(c)
	cur = c
	cur_t = 0.0
	var h = world.get("host")
	path_from = Vector2(position.x, h.y if h != null else 0.0)
	for nx in SOON.get(c, []):
		ask(variant, nx)


func _room_ahead(c: String) -> float:
	# How much of its crawl there is room for before the side of the screen it faces: short of room, it pulls the
	# cloud back under itself instead of going out to it.
	var h = world.get("host")
	var way: Array = clip_info(c).get("path", [])
	if h == null or h.get("main") == null or way.is_empty():
		return 1.0
	var r: Rect2 = h.main.area
	var at := position.x
	var far := float(way[-1][0]) * px() * zoom
	var rest: Rect2 = atlas.box.sit
	var room := (r.end.x - at if face_shown > 0 else at - r.position.x) - rest.end.x * px() * zoom
	return clampf(room / maxf(1.0, far), 0.0, 1.0)


func _along(k: float) -> void:
	# A clip that goes somewhere: its place, at the frame it shows.
	var p: Array = clip_info(cur).get("path", [])
	if p.is_empty():
		return
	var q: Array = p[mini(_frame(), p.size() - 1)]
	position.x = path_from.x + float(q[0]) * k * face_shown * path_scale.x
	var h = world.get("host")
	if h != null and h.kind == "roam" and absf(float(p[-1][1])) + absf(float(p[p.size() / 2][1])) > 0.0:
		h.y = path_from.y + float(q[1]) * k * path_scale.y      # a flight: up and round and down again


func _play_on(dt: float) -> void:
	var want := which_clip()
	if want in ["held", "thrown"]:
		# Picked up, or flung: at once, whatever it was doing, by a quick join.
		# Thrown, it goes on facing the way it does, tail first or not: turned to go head first, the whole dragon was
		# its mirror image from one frame to the next, and again at each bounce off a side of the screen.
		wall = ""
		climbing = false
		var on_it: bool = cur in (["held", "pickup", "pickup-walk"] if want == "held" else ["thrown", "fling"])
		if not on_it:
			route.clear()
			if want == "thrown":
				cur = "fling"
			else:
				cur = "held" if _family(cur) == "air" else "pickup-walk" if cur == "walk" else "pickup"
			cur_t = 0.0
			face_shown = facing
			for nx in [want] + SOON.get(want, []):
				ask(variant, nx)
			return
		cur_t += dt
		if cur != want and cur_t * atlas.fps[cur] >= _n(cur):
			cur = want
			cur_t = 0.0
		return
	if wall != "":
		_wall_tick(dt)
		return
	var laps: float = cur_t * atlas.fps[cur] / _n(cur)
	# Wanted elsewhere, it finishes the breath it is on, a little quicker: a
	# rest loop is over four seconds, and all it does starts from its first frame.
	var hurry := HURRY if cur in ["sit", "nap"] and (want != cur or not route.is_empty() or face_shown != facing) else 1.0
	cur_t += dt * (rate if cur == "sit" else 1.0) * hurry
	lapped = floorf(cur_t * atlas.fps[cur] / _n(cur)) > floorf(laps)   # its loop has just come round, however few frames are drawn
	_along(px() * zoom)
	if route.is_empty() and want == cur and face_shown == facing:
		return
	if route.is_empty() and cur != want:
		ask(variant, want)
	if not _can_leave():
		return
	if route.is_empty():
		route = _route_to(want)
		for j in route:
			ask(variant, j)
	if route.is_empty():
		return
	_start(route.pop_front())


# The clips likely to come after each, read while it plays.
const SOON := {"walk": ["land", "turn", "sit", "pickup-walk"], "land": ["sit"], "sit": ["rise", "walk", "pickup"], "held": ["fling", "thrown", "drop", "dizzy", "sit"],
	"thrown": ["dizzy", "sit"], "coil": ["nap"], "nap": ["wake"], "wake": ["sit"], "climbin": ["climb", "climbout"], "divein": ["descend", "diveout"],
	"twin-up": ["twin-ring", "twin-end"], "twin-upb": ["twin-endb"], "twin-ring": ["twin-end"], "rise": ["walk"], "turn": ["walk"]}


# --- The sides of the screen --------------------------------------------------
# host.gd gives an edge walker one track round the screen: along the bottom to
# the right, up the right side, along the top to the left, down the left. The
# others are turned on their side to walk the walls; the dragon springs at the
# edge, spirals up or down it, and swings off at the other end (dragon_wall.py),
# always upright. Its clips are drawn for the right-hand side and mirrored for
# the left.
#
# So that nothing jumps: the last steps before the corner are made a little
# longer or shorter, so its walk comes round to the frame it springs from just
# as it is the right way off; the spiral takes a whole number of turns, each
# stretched by a few hundredths to fit the height of this screen.

func _edges():
	# The host, if it walks this critter round the screen's edges.
	var h = world.get("host") if world != null else null
	return h if h != null and h.kind == "perimeter" and h.edges.size() == 4 else null


func _corner(h) -> Array:
	# [px along the track to the next corner with a wall, that corner's place on the track, up it, on the right] the way it faces; or [] on a wall.
	var e: PackedFloat32Array = h.edges
	var total: float = e[0] + e[1] + e[2] + e[3]
	var d := fposmod(position.x, total)
	var lap := position.x - d
	if d < e[0]:
		return [e[0] - d, lap + e[0], true, true] if facing > 0 else [d, lap, true, false]
	if d >= e[0] + e[1] and d < e[0] + e[1] + e[2]:
		var a := e[0] + e[1]
		return [a + e[2] - d, lap + a + e[2], false, false] if facing > 0 else [d - a, lap + a, false, true]
	return []


func _meet_wall() -> void:
	var h = _edges()
	var c := _corner(h)
	if c.is_empty():
		# Put down on a wall: on with the spiral from here.
		_on_wall(h)
		return
	var reach: float = float(clips.wall.reach) * px() * zoom
	var go: float = (float(c[0]) - reach) / cycle_px       # turns of its walk to where it springs
	if go <= 0.02 and _at_stop():
		wall = "in"
		wall_up = c[2]
		wall_right = c[3]
		wall_t = 0.0
		wall_from = h._edge_pose(position.x)[0]
		wall_scale = Vector2(float(c[0]) / reach, 1.0)
		climbing = true
		vx = 0.0
		cur = "climbin" if wall_up else "divein"
		cur_t = 0.0
		for nx in SOON[cur]:
			ask(variant, nx)
		return
	if go < 2.4:
		ask(variant, "climbin" if c[2] else "divein")
		# The stop nearest to that spot, and the pace that gets it there on that frame.
		var best := INF
		for st in _stops():
			var first := fposmod(float(st) / _n("walk") + 0.002 - gait, 1.0)
			for lap in 4:
				if first + lap > 0.05 and absf(first + lap - go) < absf(best - go):
					best = first + lap
		pace = clampf(go / best, 0.7, 1.4) if best < INF else 1.0


func _wall_px(h) -> float:
	return h.edges[1]


func _plan_turns(h, gone: float) -> void:
	# How many turns of the spiral, and how far each takes it, from `gone` px along the wall to where it swings off.
	var out: Array = clip_info("climbout" if wall_up else "diveout").path[-1]
	var k := px() * zoom
	var left: float = _wall_px(h) - gone - absf(float(out[1])) * k
	var turn: float = absf(float(clip_info("climb" if wall_up else "descend").rise)) * k
	wall_turns = maxi(0, roundi(left / turn))
	wall_turn_px = left / wall_turns if wall_turns > 0 else turn


func _on_wall(h) -> void:
	var e: PackedFloat32Array = h.edges
	var d := fposmod(position.x, e[0] + e[1] + e[2] + e[3])
	wall_right = d < e[0] + e[1]
	wall_up = wall_right == (facing > 0)
	var along: float = d - e[0] if wall_right else d - e[0] - e[1] - e[2]
	climbing = true
	wall = "loop"
	wall_t = 0.0
	vx = 0.0
	wall_from = h._edge_pose(position.x)[0]
	_plan_turns(h, along if facing > 0 else _wall_px(h) - along)
	cur = "climb" if wall_up else "descend"
	cur_t = 0.0
	ask(variant, "climbout" if wall_up else "diveout")


func _wall_tick(dt: float) -> void:
	var h = _edges()
	if h == null:
		wall = ""
		climbing = false
		return
	wall_t += dt
	cur_t = wall_t
	var k := px() * zoom
	var away := 1.0 if wall_right else -1.0                 # the clips are drawn for the right-hand side
	var n := _n(cur)
	var f := int(wall_t * atlas.fps[cur])
	var gone: float = absf(wall_from.y - _wall_start(h).y)
	match wall:
		"in", "out":
			var p: Array = clip_info(cur).path
			var q: Array = p[mini(f, n - 1)]
			wall_feet = wall_from + Vector2(float(q[0]) * away * wall_scale.x, float(q[1]) * wall_scale.y) * k
			if f >= n:
				var over: float = wall_t - n / float(atlas.fps[cur])
				if wall == "in":
					wall_from = Vector2(_wall_start(h).x, wall_feet.y)
					gone = absf(wall_from.y - _wall_start(h).y)
					position.x = _track_at(h, gone)
					_plan_turns(h, gone)
					wall = "loop"
					cur = "climb" if wall_up else "descend"
					wall_t = over
					if wall_turns == 0:
						_swing_off(h)
					_wall_tick(0.0)
				else:
					# Off onto the ledge or the floor, walking on the way it was going round.
					wall = ""
					climbing = false
					var e: PackedFloat32Array = h.edges
					var corner := _track_at(h, _wall_px(h))
					position.x = corner + signf(facing) * absf(wall_feet.x - _wall_start(h).x)
					cur = "walk"
					cur_t = 0.0
					gait = float(_stops()[0]) / _n("walk") + 0.002
		"loop":
			var turns: float = float(f) / n
			var sg := -1.0 if wall_up else 1.0
			if f >= n * wall_turns:
				wall_from.y += sg * wall_turn_px * wall_turns
				var over: float = wall_t - wall_turns * n / float(atlas.fps[cur])
				_swing_off(h)
				wall_t = over
				_wall_tick(0.0)
				return
			wall_feet = wall_from + Vector2(0, sg * wall_turn_px * turns)
			position.x = _track_at(h, gone + wall_turn_px * turns)


func _swing_off(h) -> void:
	wall = "out"
	wall_t = 0.0
	cur = "climbout" if wall_up else "diveout"
	var left: float = _wall_px(h) - absf(wall_from.y - _wall_start(h).y)
	wall_scale = Vector2(1.0, left / maxf(1.0, absf(float(clip_info(cur).path[-1][1])) * px() * zoom))


func _wall_start(h) -> Vector2:
	# The end of the wall it comes on at (screen px): the bottom going up, the ledge going down.
	var r: Rect2 = h.main.area
	return Vector2(r.end.x if wall_right else r.position.x, r.end.y if wall_up else r.position.y + h.edges_ledge)


func _track_at(h, gone: float) -> float:
	# The host's track, gone px along the wall from where it came on.
	var e: PackedFloat32Array = h.edges
	var total: float = e[0] + e[1] + e[2] + e[3]
	var a: float = e[0] if wall_right else e[0] + e[1] + e[2]
	var at: float = a + gone if (wall_right == wall_up) else a + e[1] - gone
	return at + roundf((position.x - at) / total) * total      # on the lap it is on


func edge_place(p: Array) -> Array:
	# host.gd's place for an edge walker [feet, turn, mirrored], as the dragon does it: never turned, and on a wall
	# facing it.
	if wall == "":
		return [p[0], 0.0, p[2]]
	return [wall_feet, 0.0, (face_shown > 0) != wall_right]


func _frame() -> int:
	var n := _n(cur)
	if cur == "walk":
		return int(gait * n) % n
	var f := int(cur_t * atlas.fps[cur])
	f = f % n if atlas.loop[cur] else mini(f, n - 1)
	return f


func clip_length(b: String) -> float:
	var c := "act-" + b.trim_prefix("clip:")
	if not has_clip(c):
		return 1.0
	return _n(c) / atlas.fps[c]


func _apply(p: Dictionary) -> void:
	# The picture first: a turn that ends on this frame changes which way it
	# faces, and the two must change together (for one frame at the end of
	# every turn it flashed its mirror image). Its clips are drawn whole, so
	# none of critter.gd's tilts and bobs are wanted.
	_play_on(last_dt)
	position.y = world.floor_y - air_y - lift - p.get("float", 0.0) * zoom
	var flip := (1.0 if face_shown < 0 else -1.0) * (-1.0 if faces_right else 1.0)
	scale = Vector2(critter_scale * zoom * flip, critter_scale * zoom)
	torso.position = Vector2.ZERO
	torso_in.position = Vector2.ZERO
	torso.rotation = 0.0
	clip = cur
	clip_t = cur_t
	_between_frames()
	_show(cur, _frame())
	_ease_glow(last_dt)
	_snore(last_dt)


func _ease_glow(dt: float) -> void:
	# Its aura (its window's: host.gd) comes and goes, never on or off at once.
	var h = world.get("host") if world != null else null
	var au = h.get("aura") if h != null else null
	if au == null or not is_instance_valid(au) or au.modulate.a == glow:
		return
	au.modulate.a = move_toward(au.modulate.a, glow, dt * 1.6)
	au.front.modulate.a = au.modulate.a


func _snore(dt: float) -> void:
	# Drawn here and not in the clip, which is mirrored when it faces left: the Zs came out back to front.
	var on := cur == "nap" and not unseen and sheet != null and sheet.visible
	if snore == null:
		if not on:
			return
		snore = Snore.new()
		snore.z_index = NEAR_Z + 1
		body.add_child(snore)
	snore.modulate.a = move_toward(snore.modulate.a, 1.0 if on else 0.0, dt * 2.0)
	snore.visible = snore.modulate.a > 0.0
	if on:
		var hd: Array = clip_info("nap").head[_frame()]    # [x, y, size, ..] of its head
		snore.position = Vector2(float(hd[0]) + float(hd[2]) * 0.9, float(hd[1]) - float(hd[2]) * 1.5) * PART_SCALE
		snore.scale.x = float(face_shown)
		snore.t += dt


class Snore extends Node2D:
	## Three Zs, one after another, rising and growing as they fade.
	const EVERY := 3.6              # s one takes: a breath of the nap
	var t := 0.0

	func _init() -> void:
		modulate.a = 0.0

	func _process(_d: float) -> void:
		if visible:
			queue_redraw()

	func _draw() -> void:
		for i in 3:
			if t < EVERY * i / 3.0:
				continue                # the first comes, then the next: not all at once
			var u := fposmod(t / EVERY - i / 3.0, 1.0)
			var s := 9.0 + 9.0 * u
			var at := Vector2(16.0 * u + 4.0 * sin(TAU * u), -58.0 * u)
			var z := PackedVector2Array([at + Vector2(-s, -s) / 2, at + Vector2(s, -s) / 2, at + Vector2(-s, s) / 2, at + Vector2(s, s) / 2])
			var a := minf(1.0, minf(5.0 * u, 3.0 * (1.0 - u)))
			for w in [[Color("#5B3A29"), 7.0], [Color("#CBB6FA"), 3.4]]:
				draw_polyline(z, Color(w[0], a), w[1], true)
				for q in z:
					draw_circle(q, float(w[1]) / 2.0, Color(w[0], a))


func _between_frames() -> void:
	# Its clouds stand still in the world, so between two frames of the walk the picture stays where the last one was.
	draw_off = Vector2.ZERO
	if cur == "walk" and wall == "":
		var n := _n("walk")
		draw_off.x = -(gait * n - floorf(gait * n)) / n * cycle_px * pace / (px() * zoom)


func layered(c: String) -> bool:
	return clip_info(c).has("layers")


func _show(c: String, i: int) -> void:
	if not has_clip(c):
		return
	var two := layered(c)
	var nm := c + "-far" if two else c
	var t := tex(variant, nm)
	if t == null:
		return
	i = clampi(i, 0, _n(c) - 1)
	if sheet.texture != t:
		sheet.texture = t
	var own := self_off if c.begins_with("twin") else Vector2.ZERO
	var fr: Array = atlas.at[nm][i]
	sheet.region_rect = fr[0]
	sheet.position = ((atlas.box[c] as Rect2).position + draw_off + own) * PART_SCALE + fr[1]
	sheet.visible = not unseen
	if wear_pivot != null:
		wear_pivot.visible = false
	if two and not unseen:
		if near == null:
			near = _layer_sprite()
		_set_layer(near, variant, c + "-near", c, i, own)
	elif near != null:
		_let_go(near)
	_show_other(c, i)
	_order()


func set_unseen(on: bool) -> void:
	unseen = on
	if sheet != null:
		sheet.visible = not on
	if near != null and on:
		_let_go(near)


func stops_within() -> float:
	# It stops only between hops, three to its walk: within half of one of any mark, and a little over. Asked for the
	# others' 6 px it floated back and forth in front of the mark for as long as nobody was there.
	return cycle_px / 3.0 * 0.55


func clickable() -> bool:
	# Not in the two-dragon clips: both still stand where they set off from, and neither is drawn there.
	return twin == "" and not unseen


func _let_go(s: Sprite2D) -> void:
	# Its sheet too: a hidden layer that keeps its sheet keeps it in memory, whatever sweep() lets go.
	s.visible = false
	s.texture = null


func _layer_sprite() -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.region_enabled = true
	s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	body.add_child(s)
	return s


func _set_layer(s: Sprite2D, colour: String, sheet_name: String, c: String, i: int, off: Vector2) -> void:
	var t := tex(colour, sheet_name)
	s.visible = t != null
	if t == null:
		return
	s.texture = t
	var fr: Array = atlas.at[sheet_name][clampi(i, 0, _n(c) - 1)]
	s.region_rect = fr[0]
	s.position = ((atlas.box[c] as Rect2).position + off) * PART_SCALE + fr[1]


func _show_other(c: String, i: int) -> void:
	# The other dragon in a two-dragon clip, and the pearl they wind round, drawn here.
	var ci := clip_info(c)
	var oc := str(ci.get("other", ""))
	var on := other != null and is_instance_valid(other) and oc != ""
	if other != null and is_instance_valid(other):
		other.set_unseen(on)       # on this very frame: never drawn by both, nor by neither
	for k in pair_draw:
		pair_draw[k].visible = false
	if not on:
		for k in pair_draw:
			_let_go(pair_draw[k])
		return
	for k in ["far", "pearl", "near"]:
		if not pair_draw.has(k):
			pair_draw[k] = _layer_sprite()
	var oi := (i + int(float(ci.get("offset", 0.0)) * _n(c))) % _n(c) if c == "twin-ring" else i
	_set_layer(pair_draw.far, other.variant, oc + "-far", oc, oi, other_off)
	_set_layer(pair_draw.near, other.variant, oc + "-near", oc, oi, other_off)
	# [x, y, size, glow]
	var q: Array = [clips.ring_at[0], clips.ring_at[1], 1.0, 1.0]
	if ci.has("pearl"):
		q = ci.pearl[mini(i, ci.pearl.size() - 1)]
	var pr: Dictionary = clips.props.pearl
	var t := tex("props", "pearl")
	if t == null or float(q[2]) <= 0.01:
		return
	if pearl_at.is_empty():
		pearl_at = places(pr.rects.all)
	var fr: Array = pearl_at[int(now_s() * float(pr.fps)) % pearl_at.size()]
	var sp: Sprite2D = pair_draw.pearl
	sp.visible = true
	sp.texture = t
	sp.region_rect = fr[0]
	sp.scale = Vector2.ONE * float(q[2])
	sp.position = (Vector2(q[0], q[1]) + self_off) * PART_SCALE + (Vector2(pr.box[0], pr.box[1]) * PART_SCALE + fr[1]) * float(q[2])
	sp.modulate = Color(1, 1, 1).lerp(Color(1.6, 1.35, 1.1), clampf(float(q[3]) - 1.0, 0.0, 1.0))


const GUEST_Z := 2               # a partner drawn in this window (dragon_pairs.gd) sits at this depth
const NEAR_Z := 4               # and the near layers in front of it


func _order() -> void:
	# Back to front: its far layer (the sheet), the other dragon's far, the
	# pearl, then (by depth) a partner drawn here, then the near layers.
	if near != null:
		near.z_index = NEAR_Z
	if pair_draw.has("near"):
		pair_draw.near.z_index = NEAR_Z + 1
