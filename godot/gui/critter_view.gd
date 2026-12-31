extends SubViewportContainer
## A real critter idling inside a GUI panel: the same rig as on the desktop,
## drawn into its own small viewport and scaled to fit. Used by the Settings
## pages (Home's desk, a critter's page, the Desk tab's explainer, the Shop).

const Species := preload("res://species.gd")


class Floor extends Node:
	## Just enough world for a critter that sits in a panel.
	var floor_y := 0.0
	var left_x := -INF
	var right_x := INF
	func mouse_local() -> Vector2:
		return Vector2(-9999, -9999)


const FPS := 24.0                  # previews redraw the whole window; 24 a second is plenty
const STILLS_MAX := 400            # pictures kept (picture()); past it all are let go
const AT_ONCE := 12                # pictures being drawn at a time (picture()): the Shop's tiles in view

static var _stills := {}           # what a still preview drew, by what was asked for
static var _drawing := 0           # pictures being drawn now, each holding a turn

var critter: Node2D
var _vp: SubViewport
var _step := 0.0
var still := false
var variant := ""             # a Legendary visitor's colour, "" for a random one
var version := ""             # a Rare or Epic version's art folder, "" for the Common look
var close := 1.0              # over 1: its head and what it wears fill the picture, up to so many times nearer (_closer)
var _key := ""                # a still: where its picture is kept (picture()), "" for nowhere
var _later := Callable()      # a picture waiting its turn: builds its critter
var _turn := false            # it has its turn (_drawing)


static func picture(species: String, w: int, h: int, scale := 1.0, wear: Array = [], variant := "", close := 1.0) -> Control:
	# A critter sitting, drawn once and left: the Shop's tiles. Drawing one
	# costs a rig, a viewport and a read back from the graphics card, and its
	# picture only shows three frames later. Settings builds its page again
	# on every change (the Shop for every berry too), so what was drawn is
	# kept: asked for again, the picture is there in the same frame. A
	# homemade critter can change under the same name, so its picture is kept
	# for its art (customs.gd tex_key()) and its size as they stand.
	# They are drawn a few at a time (AT_ONCE), in the page's order: first
	# those at the top, which a page opens on. The Shop asks for about 70.
	# Built and drawn all at once they held every critter still, and the
	# memory each needs while it is drawn was needed for them all together.
	var Customs = load("res://customs.gd")
	var key := str([Customs.tex_key(species), Customs.all.get(species, {}).get("size", 1.0), w, h, scale, wear, variant, Species.swapped.has(species), close])
	if _stills.has(key):
		return _still_of(_stills[key], Vector2(w, h))
	var v = load("res://gui/critter_view.gd").new()
	v.still = true
	v._key = key
	v.variant = variant
	v.close = close
	v._size(w, h)
	v._later = v._build.bind(species, w, h, scale, "sit", false, -1, wear, {})
	return v


static func _keep(key: String, img: Image) -> ImageTexture:
	# The picture a still drew. Kept for picture() unless it has no key or
	# nothing is drawn on it (a frame caught too early would stay all session).
	var tex := ImageTexture.create_from_image(img)
	if key != "" and not img.is_invisible():
		if _stills.size() >= STILLS_MAX:
			_stills.clear()
		_stills[key] = tex
	return tex


static func _still_of(tex: Texture2D, size: Vector2) -> TextureRect:
	var pic := TextureRect.new()
	pic.texture = tex
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pic.stretch_mode = TextureRect.STRETCH_KEEP
	pic.custom_minimum_size = size
	return pic


static func make(species: String, w: int, h: int, scale := 1.0, mode := "sit", asleep := false, face := -1, wear: Array = [], still := false, dyes: Dictionary = {}, variant := "", version := "") -> SubViewportContainer:
	# `still`: drawn once and left (many small previews, like the Shop's).
	# `variant`: a Legendary visitor's colour; "" picks one at random.
	# `version`: a Rare or Epic version (species.gd version_for); "" is the
	# Common look.
	var v = load("res://gui/critter_view.gd").new()
	v.still = still
	v.variant = variant
	v.version = version
	v._build(species, w, h, scale, mode, asleep, face, wear, dyes)
	return v


func _size(w: int, h: int) -> void:
	stretch = not still
	custom_minimum_size = Vector2(w, h)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _build(species: String, w: int, h: int, scale: float, mode: String, asleep: bool, face: int, wear: Array, dyes: Dictionary) -> void:
	_size(w, h)
	_vp = SubViewport.new()
	_vp.transparent_bg = true
	_vp.size = Vector2i(w, h)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_vp)
	if not Species.has(species) and not Species.custom.has(species):
		return
	var shrink := Node2D.new()
	shrink.scale = Vector2(scale, scale)
	_vp.add_child(shrink)
	var floor := Floor.new()
	floor.floor_y = h / scale - 6.0
	_vp.add_child(floor)
	critter = Species.script_for(species, version).new()
	critter.idles = Species.row(species)["idles"]
	critter.species = species   # a homemade critter needs its id; the cast set their own
	critter.version = version
	if variant != "" and critter.has_method("set_variant"):
		critter.set_variant(variant)
	shrink.add_child(critter)
	critter.setup(floor, w * 0.5 / scale, face, "sit" if asleep else mode)
	critter.mode_left = INF
	critter.tick(1.0 / 30.0)   # onto its floor (a still preview never ticks again)
	if still and critter.has_method("sit_still"):
		critter.sit_still()
	if asleep:
		# Curl up and doze before it is first seen.
		critter.go_to_sleep()
		for i in 240:
			critter.tick(1.0 / 30.0)
	if not wear.is_empty():
		critter.wear(wear, dyes)   # before fitting, so a hat is measured too
	fit(critter, shrink, floor, w, h)
	if close > 1.0:
		_closer(shrink, floor, w, h)
	if mode == "walk":
		# Walls 30% in from each side (the importer's preview's rule), so it
		# turns round in view rather than walking out of the panel for good.
		floor.left_x = w * 0.3 / shrink.scale.x
		floor.right_x = w * 0.7 / shrink.scale.x


static func worn_rect(c: Node2D) -> Rect2:
	# What it wears, the same way. A redrawn critter's clothes follow its body in _sprites.
	var on: Array = c._sprites.slice(1) if "info" in c else c._wear_nodes
	return drawn_rect(c, on) if not on.is_empty() else Rect2()


static func drawn_rect(c: Node2D, only: Array = []) -> Rect2:
	# What a critter draws this frame, in its viewport's pixels: each part's
	# opaque pixels (its texture's "ink"), not the whole canvas it is drawn on.
	# Callers measure before the view is in the tree, where
	# is_visible_in_tree() is false and get_global_transform() complains, so
	# this walks each part's visibility and transform up to the viewport itself.
	# An untyped copy: _sprites is Array[Sprite2D], which refuses the Polygon2D.
	var items: Array = []
	items.append_array(c._sprites if only.is_empty() else only)
	if only.is_empty() and c.get("pic") is Polygon2D:
		items.append(c.pic)   # a homemade critter's picture
	var r := Rect2()
	var any := false
	for s in items:
		if not is_instance_valid(s):
			continue
		var local := Rect2()
		if s is Sprite2D:
			local = s.get_rect()
			if s.texture != null and s.texture.has_meta("ink"):
				var ink: Rect2 = s.texture.get_meta("ink")
				local = Rect2(local.position + ink.position, ink.size)
		else:
			var pts: PackedVector2Array = s.polygon
			if pts.is_empty():
				continue
			local = Rect2(pts[0], Vector2.ZERO)
			for q in pts:
				local = local.expand(q)
		if local.size.x <= 0.0 and local.size.y <= 0.0:
			continue   # a part with nothing drawn on it
		var t := Transform2D.IDENTITY
		var n: Node = s
		while n is Node2D and n.visible:
			t = n.transform * t
			n = n.get_parent()
		if n is Node2D:
			continue   # hidden, or under a hidden part
		var g: Rect2 = t * local
		r = g if not any else r.merge(g)
		any = true
	return r


static func fit(c: Node2D, holder: Node2D, floor_node: Node, w: float, h: float) -> void:
	# Shrinks the holder until the whole critter (ears, tail, hat) sits inside
	# w x h with a little room, feet on the floor and centred: a big panda or
	# a tall-eared rabbit is drawn smaller rather than cut off. What hangs
	# below the feet (the dragon's cloud) is lifted into the box too.
	for i in 3:
		var r := drawn_rect(c)
		if r.size.x <= 0.0:
			return
		var k := minf(1.0, minf((w - 6.0) / r.size.x, (h - 6.0) / r.size.y))
		if k >= 0.999 and r.position.y >= 2.0 and r.end.y <= h and absf(w * 0.5 - r.get_center().x) < 2.0:
			return
		# Scaling is about the viewport's corner, so the centre moves with it.
		var off := w * 0.5 - r.get_center().x * k
		var hangs: float = (r.end.y - floor_node.floor_y * holder.scale.y) * k
		var sc: float = holder.scale.x * k
		holder.scale = Vector2(sc, sc)
		floor_node.floor_y = minf(h - 4.0, h - 2.0 - hangs) / sc
		c.position.x += off / sc
		c.tick(0.0)


func _closer(holder: Node2D, floor_node: Node, w: float, h: float) -> void:
	# From the whole critter (fit()) to its head: from the top of its hat or
	# ears down to its neck, or to the end of its scarf or tie, at most `close`
	# times nearer, with its feet past the bottom of the box if they no longer
	# fit. All of what it wears is in the picture.
	if critter.head == null:
		return
	var s: float = holder.scale.x
	var top := drawn_rect(critter).position.y
	var head: Vector2 = critter.transform * critter.head.position
	# The cast's head turns on its neck; a redrawn one's is known by its middle.
	var below: float = critter.info.clips[critter.cur].head[3] * float(critter.info.px) if "info" in critter else 12.0
	var on := worn_rect(critter)
	var k := clampf((h - 6.0) / (maxf((head.y + below) * s, on.end.y) - top), 1.0, close)
	if on.size.x > 0.0:
		k = clampf((w * 0.5 - 2.0) / maxf(on.end.x - head.x * s, head.x * s - on.position.x), 1.0, k)
	var tall: float = (floor_node.floor_y * s - top) * k
	var hangs: float = (on.end.y - floor_node.floor_y * s) * k   # over 0: the turtle's scarf ends lower than its feet
	s *= k
	holder.scale = Vector2(s, s)
	floor_node.floor_y = (h - 2.0 - hangs if on.size.x > 0.0 and hangs > 0.0 else maxf(4.0 + tall, h - 4.0)) / s
	critter.position.x += w * 0.5 / s - head.x
	critter.tick(0.0)


func _give_turn_back() -> void:
	if _turn:
		_turn = false
		_drawing -= 1


func _exit_tree() -> void:
	_give_turn_back()


func _ready() -> void:
	if _later.is_valid():
		while _drawing >= AT_ONCE:
			await get_tree().process_frame
		_turn = true
		_drawing += 1
		_later.call()
	if still and critter != null:
		await _take_picture()
	# However that ended, the turn goes back: AT_ONCE kept for good would stop
	# every picture after them. A view on its way out gives its turn back as it
	# goes (_exit_tree), when its viewport has gone too.
	if not is_queued_for_deletion():
		_give_turn_back()


func _take_picture() -> void:
	# Once drawn, keep the picture and let the viewport go: dozens of
	# live viewports cost the critters frames even when idle.
	_vp.size = Vector2i(custom_minimum_size)
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not is_instance_valid(_vp):
		return
	var img := _vp.get_texture().get_image()
	if img == null:
		return   # nothing to read back: it stays the view it is
	var tex := _keep(_key, img)
	if get_parent() != null:
		_give_place(_still_of(tex, custom_minimum_size))


func _give_place(pic: Control) -> void:
	# What the view was given is its picture's: a shadow (light.gd shadow())
	# for a critter not yet met, and where it stands. Without that the Behaviour
	# Book's row of faces sat 4 px to the right until the page was turned.
	pic.modulate = modulate
	pic.material = material
	get_parent().add_child(pic)
	get_parent().move_child(pic, get_index())
	pic.position = position
	queue_free()


func _process(delta: float) -> void:
	if critter == null or still or not is_visible_in_tree():
		return
	_step += delta
	if _step < 1.0 / FPS:
		return
	critter.tick(_step)
	_step = 0.0
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
