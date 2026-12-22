extends "res://critters/kit/frames.gd"
## The dragon: a special visitor, Legendary only, and the first kind only the
## full edition meets (docs/split-build-plan.md, step 7). Designed in studio
## rounds 1-7 (design/studio/dragon_r*.py) and moved in the motion studies
## (dragon_motion.py the walk, dragon_spiral.py the climb, dragon_clips.py the
## rest and its joins, dragon_turn.py turning round, dragon_acts.py its own
## moves, dragon_pairclips.py and dragon_carry.py its side of the pairs,
## dragon_twin.py two dragons). dragon_export.py draws every clip in each
## colour, one sheet per clip (art/dragon/<colour>/<clip>.png), and
## art/dragon/clips.json says how each plays and where it sits.
##
## A frame critter (frames.gd), with two things of its own.
##
## Its sheets are many, so each is loaded the first time it plays and let go
## when none has drawn it for RELEASE_AFTER seconds (main.gd calls sweep(), as
## it does for homemade critters). Only the colours and clips on the screen
## take memory.
##
## It never cuts from one pose to another (the developer, 2026-12-21). What it
## is doing (critter.gd's modes, behaviours, pairs) picks the clip it wants;
## the picture gets there through joins, each drawn to start on the last
## frame of one clip and end on the first of the next:
##
##   walking -> resting   land      resting -> walking   rise
##   resting -> napping   coil      napping -> resting   coil, backwards
##   turning round        turn      (resting: rise, walk to a stop, turn, land)
##
## The rest loop and its moves all start and end on the rest's first frame,
## so it changes between them only there; it lands or turns only where its
## walk comes round to the pose those joins start from (clips.json "stops").
## While the picture catches up, what it is doing waits (_update_mode): a
## behaviour's time starts when its clip does. Picked up or thrown is sudden
## whatever it was doing, so those cut.
##
## It hops at its own pace, with no easing: it floats from cloud to cloud, and
## wanting to stop or turn it carries on to the next stop.
##
## Some clips go round something (guarding the golden kitten, two dragons
## round their pearl): they have a far and a near layer, and what they go
## round is drawn between, in this window: a partner's critter, lent to this
## window while it lasts (dragon_pairs.gd), at the depth GUEST_Z, between the
## layers; a second dragon from its own sheets, while its own window shows
## nothing.
##
## On a wall (walking the screen's edges) it does not turn on its side like
## the others: it stays upright and spirals up its clouds, set off the wall
## so the coil is on the screen, and comes down the same coil backwards. Its
## colour is a secret tier within Legendary, picked on arrival by VARIANTS'
## weights, commonest first.

const DIR := "res://art/dragon"
const VARIANTS := [["jade", 35.0], ["azure", 28.0], ["midnight", 20.0], ["imperial", 14.0]]
const WALL_GAP := 95.0          # frame units the climbing coil sits off the wall
const GROUND := 262.0           # the frame's ground line, where frames.gd puts the feet
const RELEASE_AFTER := 60.0     # s none has drawn a sheet before it is let go

static var _info := {}
static var _atlas := {}
static var _tex := {}           # "colour/sheet" -> Texture2D
static var _drawn := {}         # "colour/sheet" -> s when one last drew it

var variant := "jade"
var cur := "walk"               # the clip on the screen
var cur_t := 0.0                # s into it
var cur_back := false           # played backwards (the coil, waking)
var route := []                 # [clip, backwards] still to play to get where it is going
var face_shown := -1            # the way its picture faces: the turn clip brings it round to facing
var draw_off := Vector2.ZERO    # frame units its picture is set off its feet (the climb, off the wall)
var rate := 1.0                 # how fast the rest loop plays (two dragons breathe in step)
var twin := ""                  # a two-dragon clip it is made to play (dragon_pairs.gd), or ""
var twin_back := false          # played backwards (settling back down)
var unseen := false             # its own picture not drawn (another dragon draws it)
var near: Sprite2D              # the near layer of a clip that goes round something
var pair_draw := {}             # the other dragon's layers and the pearl, drawn here: name -> Sprite2D
var other: Node2D               # that dragon
var other_off := Vector2.ZERO   # frame units its picture is moved (where it really is, fading out)
var self_off := Vector2.ZERO    # and this one's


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


static func tex(colour: String, sheet_name: String) -> Texture2D:
	# A clip's sheet in a colour, loaded on first use. Read as the file
	# itself, not an imported texture (its .import says "keep", and the export
	# carries it as it does the SVG art), so it loads the same in the tests,
	# from source and in the installed game.
	var key := colour + "/" + sheet_name
	_drawn[key] = now_s()
	if _tex.has(key):
		return _tex[key]
	var path := "%s/%s.png" % [DIR, key]
	if not FileAccess.file_exists(path):
		return null
	var img := Image.new()
	if img.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
		return null
	img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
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
	return gone


static func loaded() -> Array:
	return _tex.keys()


static func atlas_for(_colour: String = "") -> Dictionary:
	# frame_data.gd's shape, the same for every colour (their sheets match):
	# regions, bounds (in the 300 x 280 frame, for the hit area), fps, loop,
	# loops; and box, each clip's cell in frame units from its feet.
	if not _atlas.is_empty():
		return _atlas
	var d := info()
	var a := {"texture": null, "regions": {}, "bounds": {}, "box": {}, "fps": {}, "loop": {}, "loops": {}}
	for c in d.clips:
		var ci: Dictionary = d.clips[c]
		var cell := Vector2(ci.cell[0], ci.cell[1])
		var cols := int(ci.cols)
		var regions := []
		for k in int(ci.frames):
			regions.append(Rect2(Vector2(k % cols, k / cols) * cell, cell))
		a.regions[c] = regions
		var b: Array = ci.box
		a.box[c] = Rect2(b[0], b[1], b[2], b[3])
		var bb: Array = ci.bounds
		a.bounds[c] = Rect2(bb[0] + 150.0, bb[1] + GROUND, bb[2], bb[3])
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
	cur = which_clip()
	cur_t = 0.0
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


func which_clip() -> String:
	if twin != "" and not held and not airborne:
		return twin
	return super()


func catching_up() -> bool:
	# The picture is still on its way to what it is doing.
	return not route.is_empty() or cur != which_clip() or face_shown != facing


func _update_mode(delta: float) -> void:
	# What it is doing waits while the picture gets there, so a behaviour's
	# time starts with its clip.
	# A move with no clip of its own (a tickle, a wave) shows as its rest, and
	# runs at once: a tickle answers the pointer now.
	var own_clip := act == "" or act.begins_with("clip:")
	if own_clip and not held and catching_up() and not cur in ["held", "thrown", "climb"] and not climbing:
		return
	super(delta)


func _update_motion(delta: float) -> void:
	if held or airborne or climbing or cur in ["held", "thrown", "climb"]:
		super(delta)
		return
	lift = 0.0
	if cur != "walk":
		vx = 0.0
		return
	var going := route.is_empty() and which_clip() == "walk" and want_facing == facing \
		and face_shown == facing and act_pending == ""
	if entering:
		if position.x > world.left_x and position.x < world.right_x:
			entering = false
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
	var step := cruise * delta
	gait = fmod(gait + step / cycle_px, 1.0)
	if not going:
		# Stopping: no further than the next stop.
		for s in _stops():
			var gs: float = s / n
			if g0 < gs and (gait >= gs or gait < g0):
				step = (gs - g0) * cycle_px
				gait = gs + 0.0001
				break
	position.x += face_shown * step


func _can_leave() -> bool:
	match cur:
		"walk":
			return vx == 0.0 and _at_stop()
		"sit", "nap", "twin-ring":
			return int(cur_t * atlas.fps[cur]) % _n(cur) == 0
	return int(cur_t * atlas.fps[cur]) >= _n(cur)


func _family(c: String) -> String:
	if c in ["walk", "nap", "climb", "held", "thrown"]:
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
	if from == "nap" and (to != "nap" or turn):
		r.append(["coil", true])
		from = "rest"
	if from == "rest" and (to == "walk" or turn):
		r.append(["rise", false])
		r.append(["walk", false])
		from = "walk"
	if from == "walk":
		if turn:
			r.append(["turn", false])
		if to in ["rest", "nap"]:
			r.append(["land", false])
			from = "rest"
	if from == "rest" and to == "nap":
		r.append(["coil", false])
	if not (r.size() > 0 and r[-1][0] == want):
		r.append([want, twin_back and want == twin])
	return r.filter(func(j): return has_clip(j[0]))


func _start(c: String, back: bool) -> void:
	# Leaving a join: where it leaves the dragon.
	match cur:
		"turn":
			face_shown = -face_shown
		"rise":
			var mv: Array = clip_info("rise").get("moves", [0, 0])
			position.x += float(mv[0]) * px() * zoom * face_shown
			gait = float(clip_info("rise").get("walk_from", 0)) / _n("walk") + 0.0001
	cur = c
	cur_t = 0.0
	cur_back = back


func _play_on(dt: float) -> void:
	var want := which_clip()
	if want in ["held", "thrown", "climb"] or cur in ["held", "thrown", "climb"]:
		# Picked up, flung, or on a wall: sudden whatever it was doing.
		if want != cur:
			route.clear()
			cur = want
			cur_t = 0.0
			cur_back = false
			face_shown = facing
		else:
			cur_t += dt
		return
	cur_t += dt * (rate if cur == "sit" else 1.0)
	if route.is_empty() and want == cur and face_shown == facing:
		return
	if not _can_leave():
		return
	if route.is_empty():
		route = _route_to(want)
	if route.is_empty():
		return
	var j: Array = route.pop_front()
	_start(j[0], j[1])


func _frame() -> int:
	var n := _n(cur)
	if cur == "walk":
		return int(gait * n) % n
	var f := int(cur_t * atlas.fps[cur])
	f = f % n if atlas.loop[cur] else mini(f, n - 1)
	return n - 1 - f if cur_back else f


func clip_length(b: String) -> float:
	var c := "act-" + b.trim_prefix("clip:")
	if not has_clip(c):
		return 1.0
	return _n(c) / atlas.fps[c]


func _apply(p: Dictionary) -> void:
	position.y = world.floor_y - air_y - lift - p.get("float", 0.0) * zoom
	var sq := squash
	var flip := (1.0 if face_shown < 0 else -1.0) * (-1.0 if faces_right else 1.0)
	scale = Vector2(critter_scale * zoom * (1.0 + (1.0 - sq) * 0.6) * flip, critter_scale * zoom * sq)
	var pivot: Vector2 = p.torso_pivot
	torso.position = (pivot - base_pt + Vector2(0, p.torso_dy)) * PART_SCALE
	torso_in.position = -(pivot - base_pt) * PART_SCALE
	torso.rotation = deg_to_rad(p.torso_rot)
	_play_on(last_dt)
	clip = cur
	clip_t = cur_t
	_wall()
	_show(cur, _frame())


func _wall() -> void:
	# The host turns a climber onto the wall (its spin node, the track's
	# parent) and mirrors one going down. Undo the turn so it stays upright,
	# set the coil off the wall onto the screen, and play the coil backwards
	# going down.
	var spin := get_parent().get_parent() as Node2D if get_parent() != null else null
	draw_off = Vector2.ZERO
	if cur == "climb":
		cur_back = false
	if not climbing or spin == null:
		rotation = 0.0
		return
	var mirrored := spin.scale.x < 0.0
	rotation = -spin.rotation * (-1.0 if mirrored else 1.0)
	var inward := 1.0 if spin.rotation > 0.0 else -1.0       # the left wall's screen is to the right
	var flip := signf(scale.x) * (-1.0 if mirrored else 1.0)
	draw_off = Vector2(inward * WALL_GAP * flip, 0)
	cur_back = cur == "climb" and mirrored


func layered(c: String) -> bool:
	return clip_info(c).has("layers")


func _show(c: String, i: int) -> void:
	if not has_clip(c):
		return
	var two := layered(c)
	var t := tex(variant, c + "-far" if two else c)
	if t == null:
		return
	i = clampi(i, 0, _n(c) - 1)
	if sheet.texture != t:
		sheet.texture = t
	sheet.region_rect = atlas.regions[c][i]
	var own := self_off if OTHER_CLIP.has(c) else Vector2.ZERO
	if c in ["held", "thrown"]:
		# Dangling or flying, its tail may hang no lower than its window has room for.
		var room: float = BELOW / (PART_SCALE * critter_scale)
		own.y = minf(0.0, room - (atlas.box[c] as Rect2).end.y)
	sheet.position = ((atlas.box[c] as Rect2).position + draw_off + own) * PART_SCALE
	sheet.visible = not unseen
	if wear_pivot != null:
		wear_pivot.visible = false
	if two and not unseen:
		if near == null:
			near = _layer_sprite()
		_set_layer(near, variant, c + "-near", c, i, own)
	elif near != null:
		near.visible = false
	_show_other(c, i)
	_order()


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
	s.region_rect = atlas.regions[c][clampi(i, 0, _n(c) - 1)]
	s.position = ((atlas.box[c] as Rect2).position + off) * PART_SCALE


const OTHER_CLIP := {"twin-liftA": "twin-liftB", "twin-ring": "twin-ring", "twin-bite": "twin-bitten"}


func _show_other(c: String, i: int) -> void:
	# The other dragon in a two-dragon clip, and their pearl, drawn here.
	var on := other != null and is_instance_valid(other) and OTHER_CLIP.has(c)
	for k in pair_draw:
		pair_draw[k].visible = false
	if not on:
		return
	for k in ["far", "pearl", "near"]:
		if not pair_draw.has(k):
			pair_draw[k] = _layer_sprite()
	var oc: String = OTHER_CLIP[c]
	var oi := i
	if c == "twin-ring":
		oi = (i + int(clip_info(c).get("partner_offset", 0))) % _n(c)
	_set_layer(pair_draw.far, other.variant, oc + "-far", oc, oi, other_off)
	_set_layer(pair_draw.near, other.variant, oc + "-near", oc, oi, other_off)
	# The pearl glows between them, fading in as they lift.
	var lift := 1.0
	if c == "twin-liftA":
		lift = clampf(float(i) / (_n(c) - 1), 0.0, 1.0)
	var pk := int(Time.get_ticks_msec() / 1000.0 * atlas.fps.get("pearl", 12.0)) % _n("pearl") if has_clip("pearl") else 0
	if has_clip("pearl"):
		_set_layer(pair_draw.pearl, variant, "pearl", "pearl", pk, self_off)
		pair_draw.pearl.modulate.a = lift * lift


const BELOW := 66.0              # px at zoom 1 under its feet that its window has (host.gd: 70), less a little
const GUEST_Z := 2               # a partner drawn in this window (dragon_pairs.gd) sits at this depth
const NEAR_Z := 4               # and the near layers in front of it


func _order() -> void:
	# Back to front: its far layer (the sheet), the other dragon's far, the
	# pearl, then (by depth) a partner drawn here, then the near layers.
	if near != null:
		near.z_index = NEAR_Z
	if pair_draw.has("near"):
		pair_draw.near.z_index = NEAR_Z + 1
