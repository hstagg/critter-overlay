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
## plays at a time (book_page.gd). What a move needs it has: the clothes that
## give it (the disco headphones), and what host.gd adds round it on the desk
## (confetti, a dizzy one's stars).
##
## freeze() stops the scene at one moment instead: an unseen page's shadow.
## The way there is the scene itself, up to 40 s of it, so on a page it is
## gone through a little each frame (freeze_soon()) and shown when it stands.
##
## The art it alone loaded is let go when the book is left (critter.gd
## trim_art): a Rare kitten's page does not keep its pictures for the rest of
## the session. While the pages turn the last KEEP sets stay, about 5 MB each,
## so turning to and fro does not draw the same critters again every time.

const Species := preload("res://species.gd")
const Pairs := preload("res://pairs.gd")
const Critter := preload("res://critters/critter.gd")
const Behaviours := preload("res://behaviours.gd")
const Book := preload("res://book.gd")
const Host := preload("res://host.gd")     # its confetti and its dizzy stars
const Light := preload("res://gui/light.gd")
const CritterView := preload("res://gui/critter_view.gd")   # measures what a critter draws

const FPS := 24.0                  # as critter_view.gd: a preview redraws the whole window
const MAX_STEP := 0.1              # s: a stall is not played as a jump
const WALK_IN := 70.0              # px at zoom 1 the one coming over walks, before the act
const RUN_OFF := 100.0             # what the one that gets away needs to get away in,
const CREEP := 30.0                # the shorter walk of the one after it, who has a pounce to come,
const CLEAR := 34.0                # and how far short of the side it stops: away, not up against the wall
const LIDS := Color("#2B2330")     # a shadow's shut eyes: the darkest any species draws its own
# How wide a drawn critter's eye is, to its head's half width, and how unlike its open eyes a picture's are when they are shut.
const EYE := {"": 0.18, "hedgehog": 0.13, "panda": 0.15, "squirrel": 0.195, "duckling": 0.2, "turtle": 0.2, "unicorn": 0.21, "otter": 0.25}
const SHUT := 0.225
const KEEP := 6                    # art sets kept while the pages turn
const SLICE := 8000                # us a frame for the way to a shadow's moment
const SWEEP := 2.0                 # s since a big sheet was drawn, when it is let go of
const MARGIN := 10.0               # px kept clear at the stage's edges
const UNDER := 16.0                # and under the feet: a roll or a kick dips below them
# What each of the dragon's scenes covers, act to end: left, top, right and
# bottom of the dragon's feet, px at zoom 1. Its scenes are nothing like each
# other (a small fire, a flight round the sky), so each has a stage of its own
# size, and the dragon stays where that puts it. "" is a move not named here.
# book_stage_test.gd measures them all again and says so if one no longer fits.
const ROOM := {
	"": [-90, -97, 36, 46],
	"nap": [-84, -96, 25, 33],
	"clip:fire": [-138, -72, 24, 33],
	"clip:smokerings": [-101, -96, 24, 33],
	"clip:stretch": [-85, -72, 79, 43],
	"clip:tailchase": [-89, -115, 35, 45],
	"clip:sneeze": [-107, -72, 23, 33],
	"dragon_campfire": [-258, -103, 24, 43],
	"dragon_acorn": [-167, -72, 24, 41],
	"dragon_rain": [-181, -94, 23, 38],
	"dragon_floss": [-169, -93, 24, 34],
	"dragon_roll": [-135, -72, 130, 58],
	"dragon_aurora": [-315, -283, 93, 66],
	"dragon_mouse": [-287, -87, 24, 39],
	"dragon_surf": [-153, -132, 108, 49],
	"dragon_ride": [-132, -112, 24, 33],
	"dragon_hoard": [-169, -134, 37, 68],
	"dragon_ring": [-183, -193, 41, 44],
}
# And with a partner drawn anew (critters/drawn.gd), where that is not the same.
const ROOM_ANEW := {
	"dragon_campfire": [-239, -80, 24, 43],
	"dragon_acorn": [-176, -72, 24, 38],
	"dragon_rain": [-214, -94, 23, 41],
	"dragon_floss": [-176, -91, 24, 38],
	"dragon_mouse": [-296, -72, 24, 39],
	"dragon_surf": [-153, -110, 124, 49],
	"dragon_ride": [-178, -84, 24, 40],
}
const ROOM_MAX := 2.0              # drawn no larger than this: its sheets would blur

signal ended                       # the scene has played to its end

var pairs = Pairs.new()
var stands := []                   # Stand: [a, b] for a pair, [a] for a move
var area := Rect2()                # the stage in its own units (holder space)
var desk := Desk.new()             # what a Stand has for main.gd
var spot := Vector2.INF            # where the dragon's feet are, if the scene has a ROOM
var scene := ""                    # the pair's name or the move's
var solo := false
var promised := ""                 # a flag to set on its pair: the moment this page is of (book.gd MOMENTS)
var playing := false
var plays := 0                     # how many times it has been started
var _vp: SubViewport
var holder: Node2D
var frozen := false                # stopped at one moment (freeze())
var _step := 0.0
var _blink := 2.0                  # s until the shadows blink (shade())
var _shade := false
var _dusk := Color.BLACK           # and their colour
var _eyes := {}                    # drawn critter -> its two eyes (_eyes_of)
var _quick := false                # freeze(): on the way to its moment
var _aim := -1.0                   # that moment, while freeze_soon() is still going there
var _steps := 0                    # and how far it has gone
var _bits := []                    # confetti in the air
var _stars := []                   # round a dizzy one's head
var _shower := -1.0                # the celebration already showered, by its length
static var _loaded := {}           # art the stages loaded, that nothing had drawn before: theirs to let go; the last used is last
static var _up := 0                # stages on show
static var _big := {}              # their dragons: instance id -> when it was made, s


class Desk extends RefCounted:
	## The bits of main.gd that a dragon asks its host for. The screen is far
	## larger than the stage: it flies as far as it would on a desk.
	var area := Rect2(-3000, -3000, 6000, 6000)
	var stage: Node
	func pointer() -> Vector2:
		return stage.pointer() if is_instance_valid(stage) else Vector2(-9999, -9999)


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
	var main: Desk
	var y := 0.0                    # its feet, in the stage's units
	var zoom := 1.0
	var size := 240
	var foot_drop := 50.0
	var spin: Node2D
	var track: Node2D
	var win = null                  # no window of its own: both of a pair are drawn in this one (drawn.gd _show_partner)
	var reach := 0.0                # how far it draws to either side of its middle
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
	if solo:
		for own in Book.SAME:   # a kind that does a shared move by a clip of its own
			if Book.SAME[own] == name and own in Species.row(str(cast[0][0])).get("idles", []):
				scene = own
	pairs.frequency = 0.0           # it starts no pair of its own
	pairs.logs = false
	pairs.after = false
	stretch = true
	material = Light.straight()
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
	desk.stage = self
	var before: Dictionary = Critter._textures.duplicate()
	for i in cast.size():
		stands.append(_stand(cast[i], z))
	for key in Critter._textures:
		if not before.has(key):
			_loaded[key] = true
	for st in stands:
		if _loaded.erase(st.critter.art_key()):
			_loaded[st.critter.art_key()] = true
	if cast.any(func(c): return _big_kind(str(c[0]))) and (solo or ROOM.has(scene)):
		var anew: bool = stands[0].critter.has_method("pair_act") and ROOM_ANEW.has(scene)
		_give_room(w, h, ROOM_ANEW[scene] if anew else ROOM.get(scene, ROOM[""]))
	else:
		_make_room(w, h)
	if stands.all(func(st): return st.critter.has_method("pair_act")):
		holder.move_child(stands[0].spin, -1)   # their halves are drawn with the one that walks over in front
	_place_cast()


func _give_room(w: int, h: int, room: Array) -> void:
	# The scene in the middle of the stage, on its floor, as large as fits.
	var z: float = Critter.zoom
	var r := Rect2(room[0], room[1], room[2] - room[0], room[3] - room[1])
	r = Rect2(r.position * z, r.size * z)
	var k := minf(ROOM_MAX, minf((w - MARGIN * 2.0) / r.size.x, (h - MARGIN * 2.0) / r.size.y))
	holder.scale = Vector2(k, k)
	area = Rect2(Vector2.ZERO, Vector2(w, h) / k)
	spot = Vector2((area.size.x - r.size.x) * 0.5 - r.position.x, area.end.y - MARGIN / k - r.end.y)
	for st in stands:   # they come and go past the stage's sides
		st.world.left_x = desk.area.position.x
		st.world.right_x = desk.area.end.x


func _make_room(w: int, h: int) -> void:
	# An otter's tail goes a long way behind it: the stage is as wide as this
	# cast needs, and each one's walk stops while all of it is still on it.
	var reach := []
	for st in stands:
		var far := 40.0
		st.place()
		for way in [-1, 1]:
			st.critter.facing = way
			st.critter.want_facing = way
			st.critter.tick(1.0 / 30.0)
			var r: Rect2 = CritterView.drawn_rect(st.critter)
			var x: float = st.critter.position.x * holder.scale.x
			far = maxf(far, maxf(x - r.position.x, r.end.x - x) / holder.scale.x)
		reach.append(far + 8.0)   # a stride is a little longer than a sit
	var need := MARGIN * 2.0
	for far in reach:
		need += far * (2.0 if solo else 1.0)
	if solo:
		need += _goes()
	else:
		need += (_gap() + _walk_in() + (RUN_OFF if scene == "near_miss" else 0.0)) * Critter.zoom
	var k := minf(holder.scale.x, w / need)
	holder.scale = Vector2(k, k)
	area = Rect2(Vector2.ZERO, Vector2(w, h) / k)
	for i in stands.size():
		stands[i].reach = reach[i]
		stands[i].world.left_x = area.position.x + MARGIN + reach[i]
		stands[i].world.right_x = area.end.x - MARGIN - reach[i]


func _goes() -> float:
	# How far a move for one takes it along: a drawn kitten's hunt ends in a leap, and a drawn panda rolls right across.
	var cr = stands[0].critter
	return absf(cr._way(scene)) * cr.unit() + 4.0 if solo and cr.has_method("pair_act") and cr._way(scene) != 0.0 else 0.0


func _walk_in() -> float:
	return CREEP if scene == "near_miss" else WALK_IN


func _gap() -> float:
	return float(Pairs.PAIRS[scene][5]) if Pairs.PAIRS.has(scene) else 64.0


static func ready_for(cast: Array) -> bool:
	# Whether it can be built at once. The dragon's first sheet takes a quarter
	# of a second to read: asked for here, off the main thread.
	var there := true
	for c in cast:
		var kind = Species.DATA[str(c[0])]["script"]
		if _big_kind(str(c[0])):
			kind.ask(str(c[2]), "sit")
			there = there and not kind.reading()
	return there


static func _big_kind(sp: String) -> bool:
	# The dragon: drawn on big sheets, with a stage of its own size (ROOM). Not told by its window: a drawn critter may have a wide one.
	return sp in Book.OWN_SCENES_ONLY


static func room_for(name: String, for_two: bool, cast: Array) -> Vector2:
	# How much of the desk the scene needs, px at zoom 1: the critters, the
	# gap between them, a little walk and the room over their heads.
	var z: float = Critter.zoom
	var big := cast.any(func(c): return _big_kind(str(c[0])))
	if not for_two:
		if big:
			return Vector2(420, 330) * z
		# Room to go up in, and to pounce along.
		return Vector2(300 if name == "hunt" else 200, 200 if name in ["fly", "celebrate"] else 146) * z
	if big:
		return Vector2(720, 380) * z
	var gap: float = float(Pairs.PAIRS[name][5]) if Pairs.PAIRS.has(name) else 64.0
	return Vector2(maxf(280.0, gap + WALK_IN + 170.0), 146.0) * z


func _stand(c: Array, z: float) -> Stand:
	var st := Stand.new()
	st.species = str(c[0])
	st.version = str(c[1]) if c.size() > 1 else ""
	st.variant = str(c[2]) if c.size() > 2 else ""
	st.zoom = z
	st.main = desk
	st.size = int(float(Species.row(st.species).get("window", 240.0)) * z)
	st.foot_drop = 50.0 * z
	st.spin = Node2D.new()
	holder.add_child(st.spin)
	st.track = Node2D.new()
	st.spin.add_child(st.track)
	var g := Ground.new()
	g.host = st
	st.world = g
	st.add_child(g)
	add_child(st)
	var cr = Species.script_for(st.species, st.version).new()   # as on the desk (host.gd): drawn anew if they are
	# A move's page: that move and nothing else (no stretch after its nap).
	# A pair picks each one's part by what its kind can do (pairs.gd _act).
	cr.idles = [] if solo else Species.row(st.species)["idles"]
	cr.species = st.species
	cr.version = st.version
	if st.variant != "" and cr.has_method("set_variant"):
		cr.set_variant(st.variant)
	st.track.add_child(cr)
	cr.setup(g, area.get_center().x, -1, "sit")
	cr.mode_left = INF
	var item: String = Book.perk_item(scene) if solo else ""
	if item != "":
		cr.wear([item])
	st.critter = cr
	if _big_kind(st.species):
		_big[cr.get_instance_id()] = Time.get_ticks_msec() / 1000.0
	return st


func _place_cast() -> void:
	# Where each stands before the scene: the partner right of the middle,
	# facing the one that comes over from the left, so they meet about it.
	var z: float = Critter.zoom
	for st in stands:
		st.y = area.end.y - UNDER
	if solo:
		var a: Stand = stands[0]
		a.critter.position.x = area.get_center().x + _goes() * 0.5   # it faces left
		if spot != Vector2.INF:
			a.critter.position.x = spot.x
			a.y = spot.y
		a.critter.facing = -1
		a.critter.want_facing = -1
		a.critter._go_sit()
		a.critter.mode_left = INF
		if a.critter.has_method("pair_act"):
			_start_over(a.critter)
		a.critter.tick(1.0 / 30.0)
		a.place()
		return
	var a: Stand = stands[0]
	var b: Stand = stands[1]
	var gap := _gap() * z
	var mid := area.get_center().x
	a.critter.position.x = maxf(a.world.left_x, mid - gap * 0.5 - WALK_IN * z) if scene != "near_miss" else a.world.left_x
	b.critter.position.x = minf(b.world.right_x, a.critter.position.x + gap + _walk_in() * z)
	if spot != Vector2.INF:
		b.critter.position.x = spot.x   # the one that waits is the dragon
		a.critter.position.x = spot.x - WALK_IN * z
		a.y = spot.y
		b.y = spot.y
	for st in stands:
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
		if st.critter.has_method("pair_act"):
			_start_over(st.critter)
		st.critter.tick(1.0 / 30.0)
		st.place()


func _start_over(cr) -> void:
	# A drawn critter plays each clip to its end before the next: its picture goes back to its rest as well, facing as it was put.
	cr._end_scene()
	cr.todo.clear()
	cr._out = ""
	cr.goal = INF
	cr.slip = 0.0
	cr.lift = 0.0
	cr.from_lift = 0.0
	cr.face_shown = cr.facing
	cr._go_sit()
	cr.mode_left = INF
	cr._start("sit-rest", 0.0)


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
	for p in pairs.active.duplicate():
		pairs._finish(p)   # one still going is ended as the desk would, so nothing of it is left on them
	pairs.cool.clear()
	for bo in pairs.bolts:
		if is_instance_valid(bo[0]):
			bo[0].critter.cruise = bo[2]   # running off no longer
	pairs.bolts.clear()
	pairs.afters.clear()
	for st in stands:
		# Whatever it was in the middle of, a waking stretch included.
		st.critter.dozing = false
		st.critter.wake_up()
		st.critter.act = ""
		st.critter.act_pending = ""
		st.critter.act_after = ""
		st.critter.paired = false
		if "route" in st.critter:
			# The dragon plays each clip to its end before the next: its
			# picture goes back to its rest as well, facing as it was made.
			st.critter.cur = "sit"
			st.critter.cur_t = 0.0
			st.critter.route.clear()
			st.critter.twin = ""
			st.critter.path_scale = Vector2.ONE
			st.critter.face_shown = -1
	_place_cast()
	_clear_extras()
	frozen = false
	_aim = -1.0
	holder.visible = true
	plays += 1
	playing = true
	if solo:
		var cr = stands[0].critter
		if scene == "nap":
			cr._go_loaf(6.0)
			cr.doze_in = 0.8   # there is not long to nod off in
		else:
			cr.start_behaviour(scene, _length(cr))
		return
	if scene == "bump":
		# Two walking straight at each other (pairs.gd _bumps).
		var a: Stand = stands[0]
		var b: Stand = stands[1]
		var z: float = Critter.zoom
		a.critter.position.x = maxf(a.world.left_x, area.get_center().x - 90.0 * z)
		b.critter.position.x = minf(b.world.right_x, area.get_center().x + 90.0 * z)
		for st in stands:
			st.critter._go_walk()
			st.critter.mode_left = INF
		a.critter.facing = 1
		a.critter.want_facing = 1
		b.critter.facing = -1
		b.critter.want_facing = -1
		return
	pairs._start(scene, stands[0], stands[1], Critter.zoom)
	if spot != Vector2.INF:   # it comes from the side it is to stand on
		var p = pairs.active[0]
		stands[0].critter.position.x = spot.x + p.side * (p.gap + WALK_IN * Critter.zoom)
		stands[0].y = spot.y + float(p.get_meta("dy", 0.0))   # and on the floor: the dragon's feet are up on its cloud
		stands[0].place()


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
		if bumping:
			pairs._acc = 1.0   # looks every step: at once a second two can walk through each other
		_arrive()
		if promised != "" and not pairs.active.is_empty() and pairs.active[0].stage == "act":
			pairs.active[0].set_meta(promised, true)
		pairs.tick(delta, stands if bumping else [], Critter.zoom, true)
	for bo in pairs.bolts.duplicate():
		# One running off has got away once it is near the side; on the desk
		# it would run on.
		var x: float = bo[0].critter.position.x
		var short := CLEAR * Critter.zoom
		var other: Stand = stands[0] if bo[0] == stands[1] else stands[1]
		var turned: bool = bo[0].critter.has_method("pair_act") and bo[0].critter.scene == "" and (x - other.critter.position.x) * bo[0].critter.facing < 0.0   # drawn, it sees the side coming and turns by itself: it stops there, looking back
		if turned or x <= bo[0].world.left_x + short and bo[0].critter.facing < 0 or x >= bo[0].world.right_x - short and bo[0].critter.facing > 0:
			bo[0].critter.cruise = bo[2]
			bo[0].critter._go_sit()
			bo[0].critter.mode_left = INF
			pairs.bolts.erase(bo)
	for st in stands:
		if scene == "bump" and st.critter.mode == "walk" and _in_bump(st.critter):
			st.critter._go_sit()      # there is no room here to walk off in: it would turn back, into the other
			st.critter.mode_left = INF
		st.critter.tick(delta)
		st.place()
		if not _quick:   # at rest too: a tail goes on swaying
			_keep_on(st)
	if solo:
		_extras(delta)
	if not playing and not frozen:
		_rest()
	if playing and _over():
		playing = false
		ended.emit()


func _arrive() -> void:
	# The walk over always ends in the scene. A rabbit hops past its place and
	# back again until its time to walk is up, and on the desk the two then
	# just part; here it lands on it.
	if pairs.active.is_empty() or pairs.active[0].stage != "approach":
		return
	var p = pairs.active[0]
	var ka = p.a.critter
	var to: float = clampf(p.b.critter.position.x + p.side * p.gap, p.a.world.left_x, p.a.world.right_x)
	var past: bool = (to - ka.position.x) * p.side > 0.0 and not ka.airborne
	if _quick or past or p.t > 4.0:
		ka.position.x = to
		ka.vx = 0.0
		if ka.mode == "walk" and not ka.has_method("head_for"):      # a drawn critter stops by itself
			ka._go_sit()
			ka.mode_left = INF


func _keep_on(st: Stand) -> void:
	# A leap or a tumble stretches further than its walk's end allows for.
	if spot != Vector2.INF:
		return
	var r: Rect2 = CritterView.drawn_rect(st.critter)
	var over := maxf(0.0, -r.position.x) - maxf(0.0, r.end.x - area.end.x * holder.scale.x)
	st.spin.position.x += over / holder.scale.x


func _rest() -> void:
	# The scene is over: they stay where they are, sitting, so the page ends
	# on them. One running off gets to finish.
	var goes: Stand = null
	if not solo and pairs.bolts.is_empty():
		# One must not end up in front of the other: whoever has the more room
		# behind it steps back.
		var l: Stand = stands[0] if stands[0].critter.position.x <= stands[1].critter.position.x else stands[1]
		var r: Stand = stands[1] if l == stands[0] else stands[0]
		if r.critter.position.x - l.critter.position.x < _gap() * Critter.zoom * 0.9:
			goes = l if l.critter.position.x - l.world.left_x > r.world.right_x - r.critter.position.x else r
			var away := -1 if goes == l else 1
			var cr = goes.critter
			if cr.act == "" and (cr.mode != "walk" or cr.facing != away):
				cr._go_walk()
				cr.mode_left = INF
				cr.facing = away
				cr.want_facing = away
	for st in stands:
		var cr = st.critter
		if st == goes or cr.act != "" or pairs.bolts.any(func(bo): return bo[0] == st):
			continue
		if cr.mode == "walk":
			cr._go_sit()
		if cr.mode == "sit":
			cr.mode_left = INF


func freeze(part: float) -> void:
	# The scene stopped `part` of the way through (0 to 1): what an unseen
	# page shows. Walking over does not count: the act is the scene.
	freeze_soon(part)
	while _aim >= 0.0:
		_go_on(1200)


func freeze_soon(part: float) -> void:
	# The same, over as many frames as it takes: nothing shows until it stands.
	play()
	_aim = part
	_steps = 0
	holder.visible = false


func _go_on(most: int) -> void:
	_quick = true   # nobody sees the way there
	var from := Time.get_ticks_usec()
	for i in most:
		if not playing or _progress() >= _aim or _steps >= 1200:
			_stand_still()
			break
		if most < 1200 and (Time.get_ticks_usec() - from > SLICE or _reading()):
			break
		step(1.0 / 30.0)
		_steps += 1
	_quick = false


func _reading() -> bool:
	return stands.any(func(st): return st.critter.has_method("reading") and st.critter.reading())


func _stand_still() -> void:
	_quick = false
	_aim = -1.0
	holder.visible = true
	for st in stands:
		_keep_on(st)
	playing = false
	frozen = true
	if _shade:
		shade(_dusk)
	if _vp != null:
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _progress() -> float:
	# How far into its act the scene is, 0 before it.
	if solo:
		var cr = stands[0].critter
		if scene == "nap":
			return 1.0 - cr.mode_left / 6.0 if cr.mode == "loaf" else 0.0
		return cr.act_t / maxf(cr.act_len, 0.01) if cr.act != "" else 0.0
	if scene == "bump":
		return 1.0 if stands.any(func(st): return st.critter.airborne or _in_bump(st.critter)) else 0.0
	if pairs.active.is_empty() or pairs.active[0].stage != "act":
		return 0.0
	# One that ends itself is given minutes (pairs.gd): the table says about how long it is.
	var long: float = pairs.active[0].length
	return pairs.active[0].t / maxf(long if long < 60.0 else float(Pairs.PAIRS[scene][1][1]), 0.01)


func _extras(delta: float) -> void:
	# What host.gd draws round a critter on the desk (_confetti, _dizzy_stars).
	var st: Stand = stands[0]
	var cr = st.critter
	if cr.act == "celebrate" and cr.act_t < 0.2 and _shower != cr.act_len:
		_shower = cr.act_len
		for i in 22:
			var p := Host.Particle.new()
			p.position = Vector2(cr.position.x, st.y - cr.head_top_px() * st.zoom)
			p.v = Vector2.from_angle(randf_range(-PI * 0.95, -PI * 0.05)) * randf_range(90.0, 220.0) * st.zoom
			p.colour = [Color("#F590B4"), Color("#7FBCF5"), Color("#86D9B0"), Color("#FFCF5C"), Color("#C8A8FF")].pick_random()
			p.life = randf_range(0.8, 1.4)
			p.r = randf_range(2.5, 4.5) * st.zoom
			holder.add_child(p)
			_bits.append(p)
	for p in _bits.duplicate():
		if not p.step(delta):
			_bits.erase(p)
			p.queue_free()
	if cr.act != "dizzy":
		for s in _stars:
			s.queue_free()
		_stars.clear()
		return
	if _stars.is_empty():
		for i in 3:
			var s := Host.DizzyStar.new()
			s.phase = TAU * i / 3.0
			s.zoom = st.zoom
			holder.add_child(s)
			_stars.append(s)
	for s in _stars:
		s.phase += delta * 5.0
		s.position = Vector2(cr.position.x, st.y - (cr.head_height + 34.0) * st.zoom) + Vector2(cos(s.phase) * 30.0, sin(s.phase) * 8.0) * st.zoom
		s.modulate.a = clampf(minf(cr.act_t / 0.3, (cr.act_len - cr.act_t) / 0.4), 0.0, 1.0)
		s.z_index = 1 if sin(s.phase) > 0.0 else -1
		s.queue_redraw()


func _clear_extras() -> void:
	for n in _bits + _stars:
		n.queue_free()
	_bits.clear()
	_stars.clear()
	_shower = -1.0


func _over() -> bool:
	if solo:
		var cr = stands[0].critter
		return cr.act == "" and cr.act_pending == "" and cr.mode != "loaf"
	if scene == "bump":
		# Over once both have hopped back and turned away.
		var a = stands[0].critter
		var b = stands[1].critter
		if _in_bump(a) or _in_bump(b):
			return false
		return pairs.cool.size() >= 2 and not a.airborne and not b.airborne
	return pairs.active.is_empty()


static func _in_bump(cr) -> bool:
	# Drawn, a bump is a clip of its own.
	return cr.has_method("pair_act") and str(cr.cur).begins_with("bump")


func shade(colour: Color) -> void:
	# Its critters as shadows, but for their eyes: somebody is in there. Once
	# more when it stands still (freeze()): a scene brings things of its own
	# (a campfire, a pearl, the dragon's other sheets), which would give it away.
	_shade = true
	_dusk = colour
	for i in stands.size():
		var cr = stands[i].critter
		var own := colour if stands.size() == 1 else colour.lightened(0.08) if i == 0 else colour.darkened(0.12)   # two that touch are still two
		if cr.has_method("pair_act"):
			_shade_drawn(cr, own)
			continue
		var m := Light.shadow(own)
		var open := [cr.eyes, cr.get("eye_side")]
		cr.material = m
		var left: Array = cr.get_children()
		while not left.is_empty():
			var n = left.pop_back()
			if n in open or not n is CanvasItem:
				continue
			n.use_parent_material = true
			left.append_array(n.get_children())
		if cr.eyes_shut != null:
			cr.eyes_shut.material = Light.shadow(LIDS)   # its own may be a brown that is lost on the shadow
		var second = cr.get("pair_draw")   # two dragons in their ring are both drawn by one of them
		for k in second if second is Dictionary else {}:
			second[k].use_parent_material = false
			second[k].material = Light.shadow(colour.darkened(0.12) if k != "pearl" else colour.lightened(0.3))
	for p in pairs.active:
		for pr in p.get_meta("props", []):
			pr.node.material = Light.shadow(colour.lightened(0.16))
			for n in pr.node.get_children():
				n.use_parent_material = true


func _shade_drawn(cr, colour: Color) -> void:
	# A drawn critter is one picture, coloured in by its own shader (drawn.gdshader): that has a shadow in it, and is told where the eyes are.
	var pic = cr.pic
	if pic.over.material == pic.body.material:
		pic.over.material = pic.body.material.duplicate()      # a paw in front of a hat: its picture has its own place
	for s in [pic.body, pic.over] + pic.layers.reduce(func(all, l): return all + l.get_children(), []):
		s.material.set_shader_parameter("shade", colour)
	_eyes[cr] = _eyes_of(cr)
	_open_eyes(cr, 1.0)


func _open_eyes(cr, wide: float) -> void:
	for i in 2:
		var e: Vector4 = _eyes[cr][i]
		cr.pic.body.material.set_shader_parameter("eye_" + "ab"[i], e if e.w < 0.0 else Vector4(e.x, e.y, e.z, e.w * wide))


static func _eyes_of(cr) -> Array:
	# Where each eye is in the picture it shows, and how wide and high: below 0 high if it is shut, all 0 if it is turned away.
	return [0, 1].map(func(i):
		var e := _eye(cr, cr.cur, cr._frame(), i)
		if e.w > 0.0 and _is_shut(cr, e):
			e.w = -e.w
		return e)


static func _eye(cr, clip: String, f: int, i: int) -> Vector4:
	var of: Dictionary = cr.info.clips[clip]
	var seen: float = of.eyes[f * 6 + i * 3 + 2]
	if seen < 0.15:
		return Vector4.ZERO
	var u: float = cr.px() * float(cr.size)      # its units -> the picture's pixels
	var r: float = of.head[f * 7 + 3] * u * float(EYE.get(cr.species, EYE[""]))
	var row: PackedInt32Array = cr.file(cr.shape, clip).at
	return Vector4(of.eyes[f * 6 + i * 3] * u - row[f * 6 + 4], -of.eyes[f * 6 + i * 3 + 1] * u - row[f * 6 + 5], r * (0.25 + 0.75 * minf(1.0, seen)), r)


static func _is_shut(cr, e: Vector4) -> bool:
	# The pictures do not say, but a shut eye looks nothing like an open one: those it sits down with.
	var now := _look_into(cr, cr.cur, cr._frame(), e)
	var least := 1.0
	for i in 2:
		var open := _look_into(cr, "sit-rest", 0, _eye(cr, "sit-rest", 0, i))
		var off := 0.0
		for k in open.size():
			off += absf(open[k].r - now[k].r) + absf(open[k].g - now[k].g) + absf(open[k].b - now[k].b)
		least = minf(least, off / (open.size() * 3.0))
	return least > SHUT


static func _look_into(cr, clip: String, f: int, e: Vector4) -> Array:
	# The colours of an eye in one of its pictures (drawn.gd strip), here and there across it.
	var d: Dictionary = cr.file(cr.shape, clip)
	var row: PackedInt32Array = d.at.slice(f * 6, f * 6 + 6)
	var s: PackedInt32Array = d.strips.slice(row[0] * 4, row[0] * 4 + 4)
	var raw: PackedByteArray = d.bytes.slice(s[0], s[0] + s[1]).decompress(s[2] * s[3], FileAccess.COMPRESSION_DEFLATE)
	var out := []
	for y in range(-3, 4):
		for x in range(-3, 4):
			if x * x + y * y > 11:
				continue
			var at := Vector2i(int(e.x + x / 3.5 * e.z), int(e.y + y / 3.5 * e.w))
			if at.x < 0 or at.y < 0 or at.x >= row[2] or at.y >= row[3]:
				out.append(Color.BLACK)
				continue
			var k: int = (cr.look_row() * 256 + raw[at.y * s[2] + row[1] + at.x]) * 4
			var a: float = d.bytes[k + 3] / 255.0
			out.append(Color(d.bytes[k] / 255.0 * a, d.bytes[k + 1] / 255.0 * a, d.bytes[k + 2] / 255.0 * a))
	return out


func _wink(delta: float) -> void:
	# A shadow blinks now and then: two or three frames drawn, then none for
	# seconds.
	_blink -= delta
	if _blink > 0.0:
		return
	var shut := _blink > -0.14
	if not shut:
		_blink = randf_range(2.5, 5.0)
	for st in stands:
		if st.critter.has_method("pair_act"):
			_open_eyes(st.critter, 0.12 if shut else 1.0)
			continue
		for e in [st.critter.eyes, st.critter.get("eye_side")]:
			if e != null:
				e.scale.y = 0.1 if shut else 1.0
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(delta: float) -> void:
	if stands.is_empty() or not is_visible_in_tree() or get_window().mode == Window.MODE_MINIMIZED:
		return
	if _aim >= 0.0:
		_go_on(1199)
		return
	if frozen:
		if _shade:
			_wink(delta)
		return
	if _reading():
		return   # a sheet on its way: the scene waits for it, not the app
	_step += delta
	if _step < 1.0 / FPS:
		return
	step(_step)
	_step = 0.0
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _enter_tree() -> void:
	_up += 1


func _exit_tree() -> void:
	_up -= 1
	# The page closed: the pair ends (its props fade with it) and the art only
	# this stage drew is let go.
	for p in pairs.active.duplicate():
		pairs._finish(p)
	for st in stands:
		if is_instance_valid(st.critter):
			if _big_kind(st.species):
				# A kind with big sheets keeps each for a minute after it was
				# last drawn: turning its pages, they would pile up. All but
				# the last moments' go now, and those in a moment.
				st.critter.queue_free()
				_sweep(st.critter.get_script())
				get_tree().create_timer(SWEEP + 0.5).timeout.connect(_sweep.bind(st.critter.get_script()))
			st.critter.queue_free()
	stands.clear()
	if not _loaded.is_empty() and not get_tree().process_frame.is_connected(let_go_art):
		# After the frame, when the sprites have gone. What the next page's
		# stage draws too stays, and stays on the list, until that one goes.
		get_tree().process_frame.connect(let_go_art, CONNECT_ONE_SHOT)


static func _sweep(kind: Script) -> void:
	var before := Time.get_ticks_msec() / 1000.0 - SWEEP
	for i in _big.keys():
		if not is_instance_id_valid(i):
			_big.erase(i)
		elif not instance_from_id(i).is_queued_for_deletion():
			before = minf(before, _big[i] - 0.1)   # what the page now open has asked for stays, though its scene has not come to it yet
	if kind._about > _big.size():
		return   # one is out on the desk, and what it is about to draw is among them: main.gd lets go of the rest within a minute
	kind.sweep(before + float(kind.RELEASE_AFTER))


static func let_go_art() -> void:
	Critter.trim_art(_loaded.keys().slice(0, maxi(0, _loaded.size() - KEEP) if _up > 0 else _loaded.size()))
	for key in _loaded.keys():
		if not Critter._textures.has(key):
			_loaded.erase(key)
