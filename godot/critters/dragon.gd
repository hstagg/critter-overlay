extends "res://critters/kit/frames.gd"
## The dragon: a special visitor, Legendary only, and the first kind only the
## full edition meets (docs/split-build-plan.md, step 7). Designed in studio
## rounds 1-7 (design/studio/dragon_r*.py) and moved in the motion studies
## (dragon_motion.py, dragon_spiral.py, dragon_clips.py); dragon_export.py
## packs their frames into art/dragon/<colour>/atlas.png, one per colour, and
## art/dragon/clips.json says where each clip is and how it plays.
##
## A frame critter (frames.gd) on its own atlas instead of a homemade one. It
## walks on clouds it calls up as it goes. On a wall it does not turn on its
## side like the others: it stays upright and spirals up its clouds (the climb
## clip), set off the wall so the coil is on the screen, and comes down the
## same coil backwards. Its colour is a secret tier within Legendary, picked
## on arrival by VARIANTS' weights, commonest first.

const DIR := "res://art/dragon"
const VARIANTS := [["jade", 35.0], ["azure", 28.0], ["midnight", 20.0], ["imperial", 14.0]]
const WALL_GAP := 95.0          # frame units the climbing coil sits off the wall

static var _info := {}
static var _atlases := {}       # colour -> atlas, as frame_data.gd builds them

var variant := "jade"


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


static func atlas_for(colour: String) -> Dictionary:
	# frame_data.gd's shape: texture, regions, bounds (frame units), fps, loop, loops.
	if _atlases.has(colour):
		return _atlases[colour]
	var d := info()
	var cell := Vector2(d.cell[0], d.cell[1])
	var cols := int(d.cols)
	# Read as the file itself, not an imported texture (its .import says
	# "keep", and the export carries it as it does the SVG art), so it loads
	# the same in the tests, from source and in the installed game.
	var img := Image.new()
	img.load_png_from_buffer(FileAccess.get_file_as_bytes("%s/%s/atlas.png" % [DIR, colour]))
	img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	var a := {"texture": ImageTexture.create_from_image(img), "regions": {}, "bounds": {},
		"fps": {}, "loop": {}, "loops": {}, "cell": Vector2i(cell)}
	var i := 0
	for c in d.clips:
		var ci: Dictionary = d.clips[c]
		var regions := []
		for k in int(ci.frames):
			regions.append(Rect2(Vector2(i % cols, i / cols) * cell, cell))
			i += 1
		a.regions[c] = regions
		var b: Array = ci.bounds
		a.bounds[c] = Rect2(b[0], b[1], b[2], b[3])
		a.fps[c] = float(ci.fps)
		a.loop[c] = bool(ci.loop)
		a.loops[c] = 1
	_atlases[colour] = a
	return a


func _define() -> void:
	species = "dragon"
	if not has_meta("variant_set"):
		variant = pick_variant()
		set_meta("variant_set", true)
	if not VARIANTS.any(func(v): return v[0] == variant):
		variant = VARIANTS[0][0]
	clips = info()
	atlas = atlas_for(variant)
	faces_right = true
	var ground := float(clips.ground)
	base_pt = Vector2(150, ground)
	ground_y = ground
	pivots = {}
	walk_legs = []
	head_at = {}
	tail_at = {}
	ear_parts = []
	sit_parts = []
	var walk: Rect2 = atlas.bounds.walk
	critter_scale = 0.62
	stride_deg = 18.0
	leg_len = float(clips.stride_px) / (4.0 * sin(deg_to_rad(stride_deg)))
	speed_range = Vector2(40.0, 60.0)
	head_height = (ground - walk.position.y) * 0.75 * PART_SCALE * critter_scale
	var hb := {}
	for pose_name in ["walk", "sit", "loaf", "stand"]:
		var src: String = {"walk": "walk", "sit": "sit", "loaf": "nap", "stand": "sit"}[pose_name]
		hb[pose_name] = (atlas.bounds[src] as Rect2).grow(4.0)
	hit_bounds = hb


func set_variant(v: String) -> void:
	variant = v
	set_meta("variant_set", true)
	if atlas.has("texture") and VARIANTS.any(func(x): return x[0] == v):
		atlas = atlas_for(v)
		if sheet != null:
			sheet.texture = atlas.texture


func art_key() -> String:
	return "dragon/" + variant


func _apply(p: Dictionary) -> void:
	super(p)
	# The host turns a climber onto the wall (its spin node, the track's
	# parent) and mirrors one going down. Undo the turn so it stays upright,
	# set the coil off the wall onto the screen, and play the coil backwards
	# going down.
	var spin := get_parent().get_parent() as Node2D if get_parent() != null else null
	if not climbing or spin == null:
		rotation = 0.0
		sheet.position = -base_pt * PART_SCALE
		return
	var mirrored := spin.scale.x < 0.0
	rotation = -spin.rotation * (-1.0 if mirrored else 1.0)
	var inward := 1.0 if spin.rotation > 0.0 else -1.0       # the left wall's screen is to the right
	var flip := signf(scale.x) * (-1.0 if mirrored else 1.0)
	sheet.position = (-base_pt + Vector2(inward * WALL_GAP * flip, 0)) * PART_SCALE
	if clip == "climb" and mirrored:
		var n: int = atlas.regions.climb.size()
		_show("climb", n - 1 - int(clip_t * atlas.fps.climb) % n)
