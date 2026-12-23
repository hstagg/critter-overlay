extends SubViewportContainer
## A page of the Behaviour Book playing its scene: the real critters, the
## same rigs as on the desktop, in a small viewport of their own (as
## critter_view.gd draws one critter in a panel).
##
## A scene for two is played by the game's own pairs.gd, as the Admin page
## forces one: each critter stands on a Stand, which is what pairs.gd (and
## dragon_pairs.gd) reads from a host on the desktop: its place (y), its
## world, its window's parts (spin, track) and the screen (main.area, here
## the stage). On the desktop each critter has a window of its own; here both
## are drawn in one, which is why a Stand places its spin where its window's
## middle would be: what the dragon's pairs lend between windows lands in the
## same place.
##
## A move for one is started on the critter, as the evaluator starts it.
##
## It plays once when shown (play()), then the critters carry on with their
## own lives (walk, sit, doze) inside the stage until played again. One stage
## plays at a time (book_page.gd). The art it alone loaded is let go when it
## is freed (critter.gd trim_art): a page left open on a Rare kitten does not
## keep the Rare kitten's pictures for the rest of the session.

const Species := preload("res://species.gd")
const Pairs := preload("res://pairs.gd")
const Critter := preload("res://critters/critter.gd")
const Behaviours := preload("res://behaviours.gd")

const FPS := 24.0                  # as critter_view.gd: a preview redraws the whole window
const MAX_STEP := 0.1              # s: a stall is not played as a jump
const WALK_IN := 70.0              # px at zoom 1 the one coming over walks, before the act
const MARGIN := 10.0               # px kept clear at the stage's edges

signal ended                       # the scene has played to its end

var pairs = Pairs.new()
var stands := []                   # Stand: [a, b] for a pair, [a] for a move
var area := Rect2()                # the stage in its own units (holder space): main.area to dragon_pairs.gd
var scene := ""                    # the pair's name or the move's
var solo := false
var playing := false
var plays := 0                     # how many times it has been started
var _vp: SubViewport
var holder: Node2D
var _step := 0.0
var _keys := []                    # art this stage loaded that was not loaded before it


class Ground extends Node:
	## What a critter reads from its world (host.gd's World): the floor, the
	## ends of its walk, and a point to look at.
	var floor_y := 0.0
	var left_x := -INF
	var right_x := INF
	var host: Node
	var look_at := Vector2.INF      # set by pairs.gd: the partner's head
	func mouse_local() -> Vector2:
		var at: Vector2 = look_at if look_at.x != INF else host.main.pointer()
		return host.to_critter(at)


class Stand extends Node:
	## One critter's place on the stage: what pairs.gd asks of a host.
	var kind := "roam"
	var state := "live"
	var leaving := false
	var species := ""
	var version := ""
	var variant := ""
	var critter: Node2D
	var world: Node
	var main: Node                  # the stage
	var y := 0.0                    # its feet, in the stage's units
	var zoom := 1.0
	var size := 240
	var foot_drop := 50.0
	var spin: Node2D
	var track: Node2D
	var centre_off := Vector2.ZERO  # the dragon's ring moves a window; here nothing needs to

	func feet_on_screen() -> Vector2:
		return Vector2(critter.position.x, y)

	func to_critter(at: Vector2) -> Vector2:
		return (spin.transform * track.transform).affine_inverse() * at

	func place() -> void:
		# As host.gd _place() for a roamer: the window's middle over its feet,
		# the track sliding under it.
		spin.position = Vector2(critter.position.x, y - foot_drop)
		track.position = Vector2(-critter.position.x, foot_drop)


static func make(name: String, cast: Array, w: int, h: int, for_two := true) -> SubViewportContainer:
	# A stage `w` x `h` px for a pair (`for_two`) or a move. `cast`: one entry
	# per critter, [species, version, variant] ("" for the Common look and a
	# random colour).
	var s = load("res://gui/book_stage.gd").new()
	s._build(name, cast, w, h, for_two)
	return s


func _build(name: String, cast: Array, w: int, h: int, for_two: bool) -> void:
	scene = name
	solo = not for_two
	pairs.frequency = 0.0           # it starts no pair of its own
	stretch = true
	custom_minimum_size = Vector2(w, h)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vp = SubViewport.new()
	_vp.transparent_bg = true
	_vp.size = Vector2i(w, h)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_vp)
	holder = Node2D.new()
	_vp.add_child(holder)
	var z: float = Critter.zoom
	var room := room_for(name, for_two, cast)
	var k := minf(float(w) / room.x, float(h) / room.y)
	holder.scale = Vector2(k, k)
	area = Rect2(Vector2.ZERO, Vector2(w, h) / k)
	var before: Dictionary = Critter._textures.duplicate()
	for i in cast.size():
		stands.append(_stand(cast[i], z))
	for key in Critter._textures:
		if not before.has(key):
			_keys.append(key)
	_place_cast()


static func room_for(name: String, for_two: bool, cast: Array) -> Vector2:
	# How much of the desk the scene needs, px at zoom 1: the critters, the
	# gap between them, a little walk and the room over their heads.
	var z: float = Critter.zoom
	var big := cast.any(func(c): return Species.row(str(c[0])).has("window"))
	if not for_two:
		return Vector2(300, 220) * z if not big else Vector2(420, 330) * z
	if big:
		return Vector2(720, 380) * z
	var gap: float = float(Pairs.PAIRS[name][5]) if Pairs.PAIRS.has(name) else 64.0
	return Vector2(maxf(360.0, gap + WALK_IN + 290.0), 220.0) * z


func _stand(c: Array, z: float) -> Stand:
	var st := Stand.new()
	st.species = str(c[0])
	st.version = str(c[1]) if c.size() > 1 else ""
	st.variant = str(c[2]) if c.size() > 2 else ""
	st.zoom = z
	st.main = self
	st.size = int(float(Species.row(st.species).get("window", 240.0)) * z)
	st.foot_drop = 50.0 * z
	st.spin = Node2D.new()
	holder.add_child(st.spin)
	st.track = Node2D.new()
	st.spin.add_child(st.track)
	var g := Ground.new()
	g.host = st
	g.left_x = area.position.x + MARGIN + 50.0 * z
	g.right_x = area.end.x - MARGIN - 50.0 * z
	st.world = g
	st.add_child(g)
	add_child(st)
	st.y = area.end.y - MARGIN
	var cr = Species.row(st.species)["script"].new()
	cr.idles = Species.row(st.species)["idles"]
	cr.species = st.species
	cr.version = st.version
	if st.variant != "" and cr.has_method("set_variant"):
		cr.set_variant(st.variant)
	st.track.add_child(cr)
	cr.setup(g, area.get_center().x, -1, "sit")
	cr.mode_left = INF
	st.critter = cr
	return st


func _place_cast() -> void:
	# Where each stands before the scene: the partner a little right of the
	# middle, facing the one that comes over from the left.
	var z: float = Critter.zoom
	if solo:
		var a: Stand = stands[0]
		a.critter.position.x = area.get_center().x
		a.critter.facing = -1
		a.critter.want_facing = -1
		a.critter._go_sit()
		a.critter.mode_left = INF
		a.critter.tick(1.0 / 30.0)
		a.place()
		return
	var a: Stand = stands[0]
	var b: Stand = stands[1]
	var gap: float = (float(Pairs.PAIRS[scene][5]) if Pairs.PAIRS.has(scene) else 64.0) * z
	var mid := area.get_center().x
	b.critter.position.x = mid + (gap + WALK_IN * z) * 0.5
	a.critter.position.x = b.critter.position.x - gap - WALK_IN * z
	for st in stands:
		st.y = area.end.y - MARGIN
		st.critter.act = ""
		st.critter.act_pending = ""
		st.critter.paired = false
		st.critter.wake_up()
		st.critter._go_sit()
		st.critter.mode_left = INF
		st.critter.vx = 0.0
	a.critter.facing = 1
	a.critter.want_facing = 1
	b.critter.facing = -1
	b.critter.want_facing = -1
	for st in stands:
		st.critter.tick(1.0 / 30.0)
		st.place()


func pointer() -> Vector2:
	# The real pointer, in the stage's units: a critter watching the pointer
	# in the book watches yours.
	if not is_inside_tree():
		return Vector2(-9999, -9999)
	return get_local_mouse_position() / holder.scale.x


func play() -> void:
	# The scene from its start.
	if stands.is_empty():
		return
	pairs.active.clear()
	pairs.cool.clear()
	pairs.bolts.clear()
	_place_cast()
	plays += 1
	playing = true
	if solo:
		var cr = stands[0].critter
		if scene == "nap":
			cr._go_loaf(6.0)
		else:
			cr.start_behaviour(scene, _length(cr))
		return
	if scene == "bump":
		# Two walking straight at each other (pairs.gd _bumps).
		var a: Stand = stands[0]
		var b: Stand = stands[1]
		var z: float = Critter.zoom
		a.critter.position.x = area.get_center().x - 90.0 * z
		b.critter.position.x = area.get_center().x + 90.0 * z
		for st in stands:
			st.critter._go_walk()
			st.critter.mode_left = INF
		a.critter.facing = 1
		a.critter.want_facing = 1
		b.critter.facing = -1
		b.critter.want_facing = -1
		return
	pairs._start(scene, stands[0], stands[1], Critter.zoom)


func _length(cr) -> float:
	# A move's length: its longest, so it reads (the Studio's More moves).
	if scene.begins_with("clip:") and cr.has_method("clip_length"):
		return cr.clip_length(scene)
	var e: Dictionary = Behaviours.entry(scene)
	if e.is_empty():
		return 2.0
	return maxf(1.2, float(e["dur"][1]))


func step(delta: float) -> void:
	# One step of the scene: what _process does, and what a test calls.
	delta = minf(delta, MAX_STEP)
	if not solo:
		var bumping := scene == "bump" and playing
		pairs.tick(delta, stands if bumping else [], Critter.zoom, true)
	for st in stands:
		st.critter.tick(delta)
		st.place()
	if playing and _over():
		playing = false
		ended.emit()


func _over() -> bool:
	if solo:
		var cr = stands[0].critter
		return cr.act == "" and cr.act_pending == "" and cr.mode != "loaf"
	if scene == "bump":
		# Over once both have hopped back and turned away.
		var a = stands[0].critter
		var b = stands[1].critter
		return pairs.cool.size() >= 2 and not a.airborne and not b.airborne
	return pairs.active.is_empty()


func _process(delta: float) -> void:
	if stands.is_empty() or not is_visible_in_tree():
		return
	_step += delta
	if _step < 1.0 / FPS:
		return
	step(_step)
	_step = 0.0
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _exit_tree() -> void:
	# The page closed: the pair ends (its props fade with it) and the art only
	# this stage drew is let go.
	for p in pairs.active.duplicate():
		pairs._finish(p)
	for st in stands:
		if is_instance_valid(st.critter):
			st.critter.queue_free()
	stands.clear()
	if not _keys.is_empty():
		var keys := _keys
		_keys = []
		# After the frame, when the sprites have gone.
		get_tree().process_frame.connect(func(): Critter.trim_art(keys), CONNECT_ONE_SHOT)
