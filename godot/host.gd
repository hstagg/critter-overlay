extends Node
## One critter on the desktop: its own small transparent window that moves
## with it, so critters can go anywhere without a full-screen window (which
## the compositor promotes to fullscreen flip and turns black).
##
## The critter keeps its own walking logic along a single track (its x). The
## host turns that track into a place on screen:
##   roam       the track is screen x; the host drifts y while it walks, and
##              bounces it off the top and bottom (v2.0's free roamers)
##   perimeter  the track runs round the screen's edges, and the rig is
##              rotated to stand on whichever edge it is on (v2.0's solos)
## and owns what happens to it: drag, throw, pop.
##
## Throwing (design decision, 6 Oct): a gentle throw slides across the screen,
## bounces off its sides and stops; a hard one leaves the screen, at a capped
## speed so nothing flies off like a cannon. Sliding critters knock into each
## other like pool balls (main.gd _bumps).

signal gone(host)

const Region := preload("res://region.gd")
const Species := preload("res://species.gd")
const Aura := preload("res://aura.gd")
const Trail := preload("res://trail.gd")
const WinPool := preload("res://win_pool.gd")

const WINDOW := 240.0          # px across at zoom 1: room for a tall hat and a hop
const FOOT_DROP := 50.0        # px at zoom 1 the feet sit below the window's centre
const LEDGE := 120.0           # px below the top of the screen where top walkers' feet are
const ANYWHERE := -1.0        # an `at` with this for a place means any place
const DRAG_THRESHOLD := 8.0    # px of travel that turns a click into a drag
const ESCAPE_SPEED := 3000.0   # px/s: only a hard flick leaves the screen
const MAX_THROW := 3600.0      # px/s: the fastest anything goes
const SLIDE_FRICTION := 0.8    # 1/s: a good throw crosses the screen
const SLIDE_DECEL := 150.0     # px/s^2, so a slide comes to a definite stop
const DIZZY_TURNS := 1.0       # spun round at least this much: dizzy when it stops
const STOP_SPEED := 30.0       # px/s: slow enough to be back on its feet
const PUT_SPEED := 600.0       # px/s: let go of slower than this it was put down, not thrown
const PUT_NEAR := 45.0         # px at zoom 1 it may stray from where it was put before it walks back
const WALL_BOUNCE := 0.55      # speed kept off a side of the screen
const BODY_R := 40.0           # px at zoom 1: the round body that bumps
const POP_TIME := 0.7          # s of particles before the window closes

var main: Node                 # main.gd: the screen, the sound, the pointer
# Filming (main.gd's hand demos): a pretend pointer, shared by every critter
# and moved in game time, so a throw, a click or a rub filmed frame by frame
# goes through the same code as a hand's. INF: the real pointer and clock.
static var hand := Vector2.INF
static var hand_t := 0.0
static var hand_down := false
var species := ""
var version := ""              # set before setup(): a Rare or Epic version's art
var variant := ""              # a Legendary visitor's colour, "" for a random one
var has_vsync := false         # this window paces the frame (main.gd hands it on when it goes)
var critter: Node2D
var win: Window                # from main's win_pool; given back when this host goes
var at := Vector2i.ZERO        # where the window stands on the screen, even while parked
var parked := false            # off the screen (show_window)
var spin: Node2D               # rotated to the edge being walked on
var track: Node2D              # slides the critter's track under the window
var size := 200
var kind := "roam"             # roam | perimeter

# Roaming.
var y := 0.0
var vy := 0.0

# Perimeter: lengths of the four edges, bottom, right, top, left.
var edges := PackedFloat32Array()
var edges_ledge := 0.0

# Drag, throw, pop.
var state := "live"            # live | held | sliding | thrown | popping

# A visit: its rarity, how long it stays (seconds of focus), and leaving.
var tier := "common":
	set(v):
		tier = v
		_make_aura()
var aura: Node2D               # rare and up: the aura, behind and in front
var opacity := 1.0             # Settings > Desk > Opacity
var foot_drop := FOOT_DROP
var centre_off := Vector2.ZERO   # px its window is set off its feet: two dragons in their ring are drawn from one window, about the ring (dragon_pairs.gd)

# Walking to a showpiece for a nap (main.gd sends it when you step away).
var nap_goal := Vector2.INF        # screen px for its feet
var _showered := false             # this celebration has had its confetti
var nap_prop: Node = null
var nap_spot := -1
var trail: Node2D              # its trail, if it leaves one
var zoom := 1.0
var stay_left := INF
var leaving := false
var called := false            # by creator mode (main.gd call_critter): nothing it does goes in the Behaviour Book
var fade := 1.0
var fade_away := false
var grab_from := Vector2.ZERO  # screen px where the button went down
var grab_offset := Vector2.ZERO
var moved := 0.0
var history := []              # [time s, screen pos]
var foot := Vector2.ZERO       # screen px of the feet, while held or thrown
var throw_v := Vector2.ZERO
var spin_v := 0.0
var spun := 0.0                # radians turned in this slide
var pop_left := 0.0
var particles := []
var rub := Rub.new()           # the pointer rubbing it: a tickle

# Out of the way while the player is busy in the app's own window.
const ASIDE_IN := 4.0          # s it means to be out of the way in: it hurries that much ...
const ASIDE_PACE := [1.6, 3.2]   # ... between these times its own walking speed
var clear_of := Rect2()        # that window on the screen, with the pointer in it, or nothing (main.gd)
var _aside := INF              # the x its feet are sent to, and wait at; INF when it is not in the way
var put := Vector2.INF         # where the player put it down, its feet on the screen, or nowhere (Vector2.INF)
var _putting := false          # let go of gently: it is put where it comes to a stop
var _own_pace := 0.0           # its walking speed before that
var _hurry := 0.0              # and meanwhile
var _aside_share := randf()    # how far off it waits (beside): one for good, or dragging the window would send it here and there

# Click-through hole.
var _hole := Rect2(-1, -1, 0, 0)
var world: Node


class World extends Node:
	## What a critter reads from its world: the floor, the ends of its track,
	## and the pointer in its own coordinates.
	var floor_y := 0.0
	var left_x := -INF
	var right_x := INF
	var host: Node
	var look_at := Vector2.INF   # a screen point to look at instead of the pointer (pairs.gd)
	func mouse_local() -> Vector2:
		var at: Vector2 = look_at if look_at.x != INF else host._pointer()
		return host.to_critter(at)


class Rub:
	## Tells a rub from a pass: the pointer going back and forth over the
	## critter. Each change of direction after at least `span` px of travel is
	## a turn, on either axis; TURNS of them within WITHIN seconds is a rub.
	## Passing over once makes no turn, and overshooting and coming back
	## makes one, so only a deliberate rub (over, back, over, back) counts.
	const SPAN := 14.0           # px at zoom 1 between turns
	const TURNS := 3
	const WITHIN := 2.0          # s: a slow stroke is still one
	const AWAY := 0.4            # s it may be past the edge: strokes are wider than a critter
	var _on := false
	var _over := -INF            # when it was last on the critter
	var _far := [0.0, 0.0]       # per axis: the furthest point since the last turn
	var _dir := [0, 0]           # per axis: which way it is going, 0 not yet
	var _turns := []             # times of the recent turns

	func reset() -> void:
		_on = false
		_over = -INF
		_turns.clear()

	func feed(t: float, p: Vector2, span := SPAN, over := true) -> bool:
		# The pointer at p (any fixed frame) at time t, over the critter or
		# just past its edge; true while rubbing. Starting again at each edge,
		# a stroke half as wide again as the critter never counted.
		if over:
			_over = t
		elif t - _over > AWAY:
			reset()
			return false
		if not _on:
			_on = true
			_far = [p.x, p.y]
			_dir = [0, 0]
			return false
		for i in 2:
			var d: float = p[i] - _far[i]
			if _dir[i] == 0:
				if absf(d) >= span:
					_dir[i] = int(signf(d))
					_far[i] = p[i]
			elif signf(d) == _dir[i]:
				_far[i] = p[i]
			elif absf(d) >= span:
				_dir[i] = -_dir[i]
				_far[i] = p[i]
				_turns.append(t)
		while not _turns.is_empty() and t - _turns[0] > WITHIN:
			_turns.pop_front()
		return _turns.size() >= TURNS


class Particle extends Node2D:
	var v := Vector2.ZERO
	var colour := Color.WHITE
	var life := 0.0
	var age := 0.0
	var r := 5.0
	func step(delta: float) -> bool:
		age += delta
		v.y += 420.0 * delta
		v *= 1.0 - 1.5 * delta
		position += v * delta
		queue_redraw()
		return age < life
	func _draw() -> void:
		var a := 1.0 - age / life
		draw_circle(Vector2.ZERO, r * (0.4 + 0.6 * a), Color(colour, a))


func setup(main_ref: Node, species_id: String, zoom: float, how: String, start_mode: String, at := Vector2(-1, -1)) -> void:
	main = main_ref
	species = species_id
	kind = how
	self.zoom = zoom
	size = int(float(Species.row(species).get("window", WINDOW)) * zoom)   # the dragon is longer than the others
	foot_drop = FOOT_DROP * zoom

	# A spare window or a new one (win_pool.gd), put on the screen once the
	# critter is in place (end of setup).
	win = main.win_pool.take()
	win.size = Vector2i(size, size)
	# One window paces the frame; more vsyncs only cost frames.
	if not main.vsync_taken:
		main.vsync_taken = true
		has_vsync = true
	win.window_input.connect(_on_input)

	spin = Node2D.new()
	spin.position = Vector2(size, size) * 0.5
	win.add_child(spin)
	track = Node2D.new()
	spin.add_child(track)

	world = World.new()
	world.host = self
	add_child(world)
	var r: Rect2 = main.area
	if kind == "perimeter":
		# The sides stop at the top ledge, where they walk upright.
		edges_ledge = LEDGE * zoom
		var side := r.size.y - edges_ledge
		edges = PackedFloat32Array([r.size.x, side, r.size.x, side])
	else:
		world.left_x = r.position.x + size * 0.3
		world.right_x = r.end.x - size * 0.3

	critter = Species.script_for(species, version).new()
	critter.idles = Species.row(species)["idles"]
	critter.species = species   # the cast set their own in _define(); a homemade critter needs its id
	critter.version = version
	if variant != "" and critter.has_method("set_variant"):
		critter.set_variant(variant)
	track.add_child(critter)
	var face: int = [-1, 1].pick_random()
	var x0: float
	if kind == "perimeter":
		# Anywhere round the edges, or at a point on the bottom edge if asked.
		x0 = randf_range(0.0, 2.0 * (r.size.x + r.size.y)) if at.x == ANYWHERE else at.x - r.position.x
	else:
		x0 = place(at.x, world.left_x, world.right_x)
		y = place(at.y, r.position.y + size, r.end.y)
		vy = randf_range(-35.0, 35.0)
	critter.setup(world, x0, face, start_mode)
	_place()
	main.win_pool.put_out(win, at, has_vsync)
	main.layer(win)   # on top, or on the desktop (Stay on the desktop)


static func place(asked: float, from: float, to: float) -> float:
	# Where it is asked to be, or anywhere between the two. Not "below 0": one
	# walking in from the left starts 80 px off the screen, and on a monitor
	# left of or above the main one every place is below 0. Those used to come
	# out of thin air, somewhere in the middle.
	return randf_range(from, to) if asked == ANYWHERE else asked


func show_window(on: bool) -> void:
	# Paused, a full-screen app, or asleep inside the cottage: the window is
	# parked off the screen rather than hidden (win_pool.gd says why), and
	# what is in it stops. It stops drawing too, unless it is the window that
	# paces the frame: then something still waits for vsync while everyone is
	# parked and Settings is open.
	parked = not on
	if on:
		main.win_pool.reveal(win, at)   # drawn first, off the screen: no flash
	else:
		WinPool.park(win)
	win.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	WinPool.draw(win, on or has_vsync)


func release_window() -> void:
	# The window goes back to the pool for the next critter.
	if win != null and is_instance_valid(main) and is_instance_valid(main.win_pool):
		main.win_pool.give_back(win)
	win = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and win != null:
		release_window()


# --- Where it is ----------------------------------------------------------------

func _edge_pose(s: float) -> Array:
	# A distance round the perimeter -> [feet in screen px, rotation, mirrored].
	# Going up the track runs left to right along the bottom, up the right
	# wall, right to left along the top and down the left wall. Walls are
	# walked side-on, rotated to stand on them; the top is walked upright on a
	# ledge just below the edge, mirrored so the critter faces the way it goes,
	# never upside down.
	var r: Rect2 = main.area
	var top := r.position.y + edges_ledge
	var total := edges[0] + edges[1] + edges[2] + edges[3]
	var d := fposmod(s, total)
	if d < edges[0]:
		return [Vector2(r.position.x + d, r.end.y), 0.0, false]
	d -= edges[0]
	if d < edges[1]:
		return [Vector2(r.end.x, r.end.y - d), -PI * 0.5, false]
	d -= edges[1]
	if d < edges[2]:
		return [Vector2(r.end.x - d, top), 0.0, true]
	d -= edges[2]
	return [Vector2(r.position.x, top + d), PI * 0.5, false]


func _place() -> void:
	var feet: Vector2
	var rot := 0.0
	var mirror := false
	match state:
		"held", "sliding", "thrown", "popping":
			feet = foot
			rot = spin.rotation if state == "popping" else 0.0
			mirror = spin.scale.x < 0.0 and state == "popping"
		_:
			if kind == "perimeter":
				var p := _edge_pose(critter.position.x)
				var own: bool = critter.has_method("edge_place")   # the dragon: never turned on its side (dragon.gd)
				if own:
					p = critter.edge_place(p)
				feet = p[0]
				rot = p[1]
				mirror = p[2]
				if not own:
					critter.climbing = absf(rot) > 1.0   # the side walls
				if critter.climbing and critter.facing * sin(rot) > 0.0:
					# Its head would point down the wall: mirror it along the
					# wall instead, so it backs down tail-first like a cat.
					mirror = true
				critter.climb_turn = rad_to_deg(rot) * (-1.0 if mirror else 1.0)
			else:
				feet = Vector2(critter.position.x, y)
	spin.rotation = rot
	spin.scale = Vector2(-1.0 if mirror else 1.0, 1.0)
	# The critter's track slides under the window so it stays in the middle.
	track.position = Vector2(-critter.position.x, foot_drop) + tumble_shift(foot_drop, critter.rotation) - centre_off
	var centre := feet - Vector2(0, foot_drop).rotated(rot) + centre_off
	at = Vector2i((centre - Vector2(size, size) * 0.5).round())
	if not parked:
		main.win_pool.move(win, at)


static func tumble_shift(drop: float, turn: float) -> Vector2:
	# A thrown or sliding critter tumbles: critter.rotation turns it about its
	# feet, which are `drop` below the middle of its window with far less room
	# under them than over them. Upside down, a panda went 35 px out of the
	# bottom of its window, cut off for 145 degrees of every turn, and all
	# but the hedgehog and the turtle were cut a little (seen by the developer,
	# 2026-12-10). So it turns about the middle of its window, where there is
	# the same room on every side: this is how far that moves its feet.
	var middle := Vector2(0, -drop)
	return middle - middle.rotated(turn)


func feet_on_screen() -> Vector2:
	return Vector2(at) + Vector2(size, size) * 0.5 + Vector2(0, foot_drop).rotated(spin.rotation)


func to_critter(screen_pt: Vector2) -> Vector2:
	# A screen point in the coordinates the critter moves in.
	var local := screen_pt - Vector2(at)
	return (track.get_global_transform()).affine_inverse() * local


func _critter_box() -> Rect2:
	# The critter's hit box in window pixels: where it stands, which is also
	# the middle a sliding critter tumbles about (so less its feet's shift).
	if not critter.clickable():
		return Rect2(Vector2(-1e6, -1e6), Vector2.ZERO)
	var box: Rect2 = track.get_global_transform() * critter.hit_rect()
	box.position -= tumble_shift(foot_drop, critter.rotation)
	# Lent to the dragon's window for a scene (dragon_pairs.gd): the pointer is
	# still told in this one.
	var drawn_in := track.get_window() if win != null and track.is_inside_tree() else win
	if drawn_in != win:
		box.position += Vector2(drawn_in.position - win.position)
	return box


# --- Per frame ------------------------------------------------------------------

func tick(delta: float) -> void:
	match state:
		"live":
			_feel_rub()
			critter.tick(delta)
			if leaving and _left_the_screen(delta):
				_close()
				return
			_step_aside()
			if nap_goal.x != INF:
				_walk_to_nap(delta)
			elif put.x != INF and critter.making_way and not clear_of.has_area():
				# On the way back to its place, up or down to it as well: the
				# place may be nearer the top than a walk goes.
				y = move_toward(y, put.y, 80.0 * zoom * delta)
			elif kind == "roam" and critter.mode == "walk" and not critter.airborne:
				# Drift up or down the screen in step with the walk.
				if randf() < delta * 0.25:
					vy = randf_range(-40.0, 40.0)
				var r: Rect2 = main.area
				y += vy * delta * clampf(absf(critter.vx) / maxf(critter.cruise, 1.0), 0.0, 1.0)
				if y < r.position.y + size * 0.6 or y > r.end.y:
					vy = -vy
					y = clampf(y, r.position.y + size * 0.6, r.end.y)
		"held":
			critter.tick(delta)
			var m := _pointer()
			if critter.has_method("held_from"):
				grab_offset = grab_offset.lerp(critter.held_from(), 1.0 - exp(-12.0 * delta))   # a drawn critter hangs from its scruff
			foot = m + grab_offset
			moved = maxf(moved, m.distance_to(grab_from))
			history.append([_clock(), m])
			while history.size() > 2 and history[-1][0] - history[0][0] > 0.12:
				history.pop_front()
		"sliding":
			critter.tick(delta)
			var sp := throw_v.length()
			var nsp := maxf(0.0, sp * exp(-SLIDE_FRICTION * delta) - SLIDE_DECEL * delta)
			throw_v = throw_v * (nsp / sp) if sp > 0.0 else Vector2.ZERO
			foot += throw_v * delta
			# Off the sides of the screen, losing some speed each time.
			var r: Rect2 = main.area
			var lo := Vector2(r.position.x + size * 0.3, r.position.y + size * 0.6)
			var hi := Vector2(r.end.x - size * 0.3, r.end.y)
			for i in 2:
				if foot[i] < lo[i] or foot[i] > hi[i]:
					foot[i] = clampf(foot[i], lo[i], hi[i])
					throw_v[i] = -throw_v[i] * WALL_BOUNCE
			# Spinning, slowing with the slide, and coming round upright.
			spin_v *= exp(-0.9 * delta)
			if nsp < 260.0:
				spin_v *= exp(-6.0 * delta)
				critter.rotation = lerp_angle(critter.rotation, 0.0, 1.0 - exp(-7.0 * delta))
			if critter.tumbles:
				critter.rotation += spin_v * delta
			spun += absf(spin_v * delta)
			if nsp < STOP_SPEED:
				_settle()
		"thrown":
			# Off the screen in a straight line, tumbling.
			critter.tick(delta)
			foot += throw_v * delta
			if critter.tumbles:
				critter.rotation += spin_v * delta
			var bounds := Rect2(main.screen_rect).grow(size)
			if not bounds.has_point(foot):
				_close()
				return
		"popping":
			pop_left -= delta
			particles = particles.filter(func(p): return p.step(delta))
			if pop_left <= 0.0:
				_close()
				return
	_place()
	_celebrate()
	if state != "popping" and not particles.is_empty():
		particles = particles.filter(func(p):
			if p.step(delta):
				return true
			p.queue_free()
			return false)
	_dizzy_stars(delta)
	if trail != null:
		# The body's place on screen, and whether it is going anywhere.
		var body: Vector2 = (foot if state in ["held", "sliding", "thrown"] else feet_on_screen()) - Vector2(0, critter.body_centre_px() * zoom).rotated(spin.rotation)
		var moving: bool = state in ["sliding", "thrown"] or (state == "live" and critter.mode == "walk" and absf(critter.vx) > 5.0 * zoom)
		trail.step(delta, body, moving)
	_update_hole()


func set_trail(style: String, palette: Array) -> void:
	# "none" takes it away. Drawn under the critter.
	var key := "%s|%s" % [style, palette]
	if trail != null and trail.get_meta("key", "") == key:
		return
	if trail != null:
		trail.queue_free()
		trail = null
	if style == "none" or win == null:
		return
	trail = Trail.new()
	trail.setup(self, style, palette, zoom)
	trail.set_meta("key", key)
	win.add_child(trail)
	win.move_child(trail, 0)


# --- Pointer ------------------------------------------------------------------

func _on_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed and state in ["live", "sliding"] and _critter_box().has_point(event.position):
			critter.rotation = 0.0
			if spin.scale.x < 0.0:
				critter.facing = -critter.facing
				critter.want_facing = critter.facing
			if state == "live":
				foot = feet_on_screen()
			_end_aside()
			put = Vector2.INF
			state = "held"
			critter.held = true
			grab_from = _pointer()
			grab_offset = foot - grab_from
			moved = 0.0
			history = [[_clock(), grab_from]]
		elif not event.pressed and state == "held":
			_release()


func _pointer() -> Vector2:
	return hand if hand != Vector2.INF else Vector2(DisplayServer.mouse_get_position())


func _clock() -> float:
	return hand_t if hand != Vector2.INF else Time.get_ticks_msec() / 1000.0


func _feel_rub() -> void:
	# The pointer rubbing back and forth over it, no button down: a tickle.
	# Read from the pointer's place each frame, not from input events, so it
	# works whether or not the window is letting clicks through.
	var m := _pointer() - Vector2(at)
	var down := hand_down if hand != Vector2.INF else DisplayServer.mouse_get_button_state() != 0
	if parked or leaving or down or clear_of.has_point(_pointer()):
		rub.reset()
		return
	if rub.feed(_clock(), m, Rub.SPAN * zoom, _critter_box().grow(6.0).has_point(m)):
		if critter.paired:
			main.pairs.part(self)
		critter.tickle()


func release_if_up() -> void:
	# Called each frame by main.gd: the button can come up outside this
	# window, where its release event never arrives.
	if state == "held" and hand == Vector2.INF and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) \
		and not (DisplayServer.mouse_get_button_state() & MOUSE_BUTTON_MASK_LEFT):
		_release()


func _release() -> void:
	if moved < DRAG_THRESHOLD:
		critter.held = false
		pop()
		return
	var v := Vector2.ZERO
	if history.size() >= 2:
		var a = history[0]
		var b = history[-1]
		v = (b[1] - a[1]) / maxf(b[0] - a[0], 0.001)
	_putting = v.length() < PUT_SPEED
	launch(v)
	main.note_throw()
	if state == "thrown":
		main.play_sound(Species.row(species)["sound"], species)


func launch(v: Vector2) -> void:
	# Sends it off at v (capped): sliding if gentle, off the screen if hard.
	# Also how a bump knocks a standing critter (main.gd _bumps).
	critter.held = true   # no walking until it stops
	if v.length() > MAX_THROW:
		v = v.normalized() * MAX_THROW
	throw_v = v
	# Spins the way it is thrown: faster the harder.
	var turn: float = signf(v.x) if absf(v.x) > 1.0 else [-1.0, 1.0].pick_random()
	spin_v = turn * clampf(v.length() / 140.0, 3.0, 16.0)
	spun = 0.0
	state = "thrown" if v.length() >= ESCAPE_SPEED else "sliding"
	if state == "sliding" and v.length() < STOP_SPEED:
		_settle()


var _stars: Array = []


func _dizzy_stars(delta: float) -> void:
	var on: bool = state == "live" and critter.act == "dizzy"
	if not on:
		if not _stars.is_empty():
			for st in _stars:
				st.queue_free()
			_stars.clear()
		return
	if _stars.is_empty():
		for i in 3:
			var st := DizzyStar.new()
			st.phase = TAU * i / 3.0
			st.zoom = zoom
			win.add_child(st)
			_stars.append(st)
	var head: Vector2 = Vector2(size, size) * 0.5 + Vector2(0, foot_drop) - Vector2(0, (critter.head_height + 34.0) * zoom)
	var fade_k := clampf(minf(critter.act_t / 0.3, (critter.act_len - critter.act_t) / 0.4), 0.0, 1.0)
	for st in _stars:
		st.phase += delta * 5.0
		st.position = head + Vector2(cos(st.phase) * 30.0, sin(st.phase) * 8.0) * zoom
		st.modulate.a = fade_k * opacity
		st.z_index = 1 if sin(st.phase) > 0.0 else -1
		st.queue_redraw()


class DizzyStar extends Node2D:
	var phase := 0.0
	var zoom := 1.0
	func _draw() -> void:
		var pts := PackedVector2Array()
		for i in 10:
			var a := -PI * 0.5 + i * PI / 5.0
			var r := (7.0 if i % 2 == 0 else 3.0) * zoom
			pts.append(Vector2(cos(a), sin(a)) * r)
		draw_colored_polygon(pts, Color("#F6C945"))
		draw_polyline(pts + PackedVector2Array([pts[0]]), Color("#B9851B"), 1.2 * zoom, true)


func restate() -> void:
	# After a bump: fast enough to leave, or slowed into a slide.
	if state == "thrown" and throw_v.length() < ESCAPE_SPEED:
		state = "sliding"
	elif state == "sliding" and throw_v.length() >= ESCAPE_SPEED:
		state = "thrown"


func knock(v: Vector2) -> void:
	# Hit by a sliding critter: off it goes too.
	if state != "live":
		throw_v = v
		return
	cancel_nap()
	_end_aside()
	if critter.is_napping():
		critter.wake_up()
	critter.act = ""
	foot = feet_on_screen()
	launch(v)


func body_centre() -> Vector2:
	var feet: Vector2 = foot if state in ["held", "sliding", "thrown"] else feet_on_screen()
	return feet - Vector2(0, critter.body_centre_px() * zoom)


func can_bump() -> bool:
	# Standing roamers and anything on the move; not climbers on the walls,
	# not ones tucked inside a showpiece.
	if not win.visible or leaving:
		return false
	if state in ["sliding", "thrown"]:
		return true
	return state == "live" and not critter.climbing and nap_prop == null


func _settle() -> void:
	# Stopped: back on its feet where it is. An edge walker thrown into the
	# middle of the screen stays a free roamer from then on.
	state = "live"
	critter.held = false
	critter.rotation = 0.0
	throw_v = Vector2.ZERO
	if kind == "perimeter":
		kind = "roam"
		var r: Rect2 = main.area
		world.left_x = r.position.x + size * 0.3
		world.right_x = r.end.x - size * 0.3
		critter.climbing = false
		critter.climb_turn = 0.0
		vy = randf_range(-35.0, 35.0)
	critter.position.x = foot.x
	critter.vx = 0.0
	y = foot.y
	if _putting:
		_putting = false
		put = foot
	_place()
	if spun >= DIZZY_TURNS * TAU:
		critter.act = ""
		critter.start_behaviour("dizzy", randf_range(2.4, 3.2))
	spun = 0.0


func leave(quietly := false) -> void:
	# The visit is over. A roamer walks off the nearer side of the screen; an
	# edge walker, which has no side to walk off, fades away. `quietly`: fade
	# where it is (tidied away during a long break, napping, unwatched).
	if leaving or state != "live":
		return
	leaving = true
	fade_away = quietly
	if kind == "roam" and not quietly:
		world.left_x = -INF
		world.right_x = INF
		critter.hold_nap = false
		critter.act = ""
		critter._go_walk()
		_to_the_side()


func _to_the_side() -> void:
	# Walks to the nearer side of the screen, without stopping.
	critter.mode_left = INF
	critter.want_facing = -1 if critter.position.x < main.area.get_center().x else 1


func _left_the_screen(delta: float) -> bool:
	if kind == "roam" and not fade_away:
		# A move or a tickle on the way ends in a sit, which has to end too:
		# held as the walk is, it sat there until it was popped.
		if critter.mode == "walk" and critter.mode_left != INF:
			_to_the_side()
		var r: Rect2 = main.area
		return critter.position.x < r.position.x - size or critter.position.x > r.end.x + size
	fade -= delta / 1.2
	spin.modulate.a = clampf(fade, 0.0, 1.0) * opacity
	return fade <= 0.0


# --- Out of the way ---------------------------------------------------------------
# Every test player clicked a critter by mistake in the app's own window (a
# press on Shop popped the otter), and had one standing on what they were
# reading. So while the pointer is in that window a click goes through to it
# (hole_at), and whoever stands over it walks out and waits beside it.
#
# And where you put it. Three test players of three moved a critter off the
# page they were reading and found it back on the page within a quarter of an
# hour: "moving them is pointless". So one that was put down, not thrown, sits,
# naps and plays where it was put until it is moved, thrown or goes home.
# Whatever takes it elsewhere for a while (a friend, a bed, a bump, the app's
# own window), it walks back after.

func keep_clear(of: Rect2) -> void:
	# The app's window with the pointer in it, or Rect2() once it has gone.
	if of == clear_of:
		return
	clear_of = of
	_end_aside()   # its place beside the window has moved with it, or is not needed


static func beside(x: float, over: Rect2, screen: Rect2, wide: float, share := 0.0) -> float:
	# Where one standing at x waits: beside the window, on the nearer side with
	# room for a critter `wide` px across; `share` 0 is right by it, 1 as far
	# off as the screen goes, so that a crowd spreads out. No room on either
	# side, as when the window fills the screen: at the nearer edge, half of
	# it showing.
	var left := over.position.x - screen.position.x
	var right := screen.end.x - over.end.x
	var to_left := x < over.get_center().x
	if (left if to_left else right) < wide and (right if to_left else left) >= wide:
		to_left = not to_left
	var room := maxf((left if to_left else right) - wide, 0.0) * share
	if to_left:
		return maxf(over.position.x - wide * 0.5 - room, screen.position.x)
	return minf(over.end.x + wide * 0.5 + room, screen.end.x)


func _in_the_way() -> bool:
	if not clear_of.has_area() or kind != "roam" or nap_prop != null or critter.airborne:
		return false
	var box := _critter_box()
	return Rect2(Vector2(at) + box.position, box.size).intersects(clear_of)


func _step_aside() -> void:
	var k = critter
	if leaving or k.paired or nap_goal.x != INF:
		return   # on its way out already, busy with a friend, or off to bed
	if not critter.making_way:
		if k.act != "" or k.act_pending != "":
			return   # it finishes what it is doing; a click goes through it all the same
		var to: float = _way_out() if _in_the_way() else k.position.x
		if absf(to - k.position.x) > 12.0 * zoom:
			_send_aside(to)
		elif put.x != INF and not clear_of.has_area() and not k.is_napping() and absf(put.x - k.position.x) > PUT_NEAR * zoom:
			_send_aside(put.x, true)
		elif put.x != INF and not clear_of.has_area() and not k.is_napping() and absf(put.y - y) > PUT_NEAR * zoom:
			# Straight above or below it: a few steps in towards the middle and
			# back, going up or down as it walks. Nobody slides up a screen.
			var inward := signf(Rect2(main.area).get_center().x - put.x)
			_send_aside(k.position.x + (inward if inward != 0.0 else 1.0) * 120.0 * zoom, true)
		elif (_aside != INF or put.x != INF) and k.mode == "walk":
			k._go_sit()   # it waits there: no wandering back in, or off from where it was put
		return
	var dx: float = _aside - k.position.x
	var middle: Vector2 = clear_of.get_center() if clear_of.has_area() else Rect2(main.area).get_center()
	var face: int = 1 if middle.x > _aside else -1   # it watches what you do
	if k.has_method("head_for"):
		if k.head_for(_aside, face):
			_there()
	elif absf(dx) > k.stops_within():
		if k.mode != "walk":
			k._go_walk()
		k.mode_left = INF
		k.want_facing = 1 if dx > 0.0 else -1
	elif absf(k.vx) < 8.0:
		k.want_facing = face
		_there()
	else:
		k.want_facing = k.facing
		if k.mode == "walk":
			k._go_sit()
			k.mode_left = INF


func _way_out() -> float:
	var x: float = critter.position.x
	if _aside == INF:
		# Room for all of it, and for it stopping a little off the mark.
		var wide: float = maxf(size * 0.4, 2.0 * critter.reach() if critter.has_method("reach") else _critter_box().size.x)
		return beside(x, clear_of, main.area, wide + 2.0 * critter.stops_within(), _aside_share)
	# There already, and it still sticks out over the window (the otter is
	# long): further along by that much, or to the edge of the screen.
	var box := _critter_box()
	var from := at.x + box.position.x
	if x < clear_of.get_center().x:
		return maxf(x - (from + box.size.x - clear_of.position.x) - 30.0 * zoom, main.area.position.x)
	return minf(x + (clear_of.end.x - from) + 30.0 * zoom, main.area.end.x)


func _send_aside(to: float, stroll := false) -> void:
	_aside = to
	critter.making_way = true
	_own_pace = critter.cruise
	_hurry = _own_pace if stroll else _own_pace * clampf(absf(to - critter.position.x) / (_own_pace * ASIDE_IN), ASIDE_PACE[0], ASIDE_PACE[1])
	world.left_x = -INF   # there may be less room beside it than it keeps from the edge of the screen
	world.right_x = INF
	if critter.is_napping():
		critter.wake_up()
	critter.cruise = _hurry


func _there() -> void:
	critter.making_way = false
	_slow_down()
	critter._go_sit()
	if not clear_of.has_area():
		_end_aside()   # back where it was put, with the edges of the screen where they were


func _slow_down() -> void:
	# Not if something else has set its speed meanwhile: a change in Settings
	# (main.gd _personalise), or a run that has ended (pairs.gd bolts).
	if critter.cruise == _hurry:
		critter.cruise = _own_pace


func _end_aside() -> void:
	# The way is clear again, or the player has picked it up.
	if _aside == INF:
		return
	if critter.making_way:
		critter.making_way = false
		_slow_down()
		critter.mode_left = randf_range(0.5, 4.0)   # and off about its business
	_aside = INF
	if leaving:
		return
	var r: Rect2 = main.area
	world.left_x = r.position.x + size * 0.3
	world.right_x = r.end.x - size * 0.3


func go_nap_at(prop: Node, spot: int) -> void:
	nap_prop = prop
	nap_spot = spot
	nap_goal = prop.spot_feet(spot)
	critter.hold_nap = false
	critter.act = ""


func cancel_nap() -> void:
	nap_goal = Vector2.INF
	nap_prop = null
	nap_spot = -1


func _walk_to_nap(delta: float) -> void:
	# Over to the spot, level with it, then curl up there.
	var k = critter
	var gx: float = clampf(nap_goal.x, world.left_x, world.right_x)
	var dx: float = gx - k.position.x
	y = move_toward(y, nap_goal.y, 80.0 * zoom * delta)
	if k.has_method("head_for") and not k.head_for(gx, k.want_facing):
		return   # a drawn critter walks there and stops by itself (drawn.gd)
	if absf(dx) > k.stops_within() and not k.has_method("head_for"):
		if k.mode != "walk":
			k._go_walk()
		k.mode_left = INF
		k.want_facing = 1 if dx > 0.0 else -1
	elif absf(y - nap_goal.y) < 3.0 and absf(k.vx) < 8.0:
		k.go_to_sleep()
		if is_instance_valid(nap_prop):
			nap_prop.take(nap_spot, self)
		nap_goal = Vector2.INF
	elif not k.has_method("head_for"):       # a drawn one stands there until it is level with it
		k.want_facing = k.facing
		if k.mode == "walk":
			k._go_sit()
			k.mode_left = INF


func set_opacity(o: float) -> void:
	opacity = o
	if spin != null:
		spin.modulate.a = clampf(fade, 0.0, 1.0) * opacity


func _make_aura() -> void:
	# Common critters have none. The aura goes behind the critter's track in
	# the spin node and its front layer after it.
	if aura != null:
		aura.front.queue_free()
		aura.queue_free()
		aura = null
	if spin == null or not Aura.TIER.has(tier):
		return
	aura = Aura.new()
	aura.setup(tier, species, critter, zoom, foot_drop)
	spin.add_child(aura)
	spin.move_child(aura, 0)
	spin.add_child(aura.front)


func _celebrate() -> void:
	# One shower a celebration. Picked up part way through, the critter goes on
	# with it when put down, so it is over only when its act is.
	if critter.act != "celebrate" or critter.act_t <= 0.0:
		_showered = false
	elif state == "live" and not _showered:
		_showered = true
		_confetti()


func _confetti() -> void:
	# The confetti crown's shower, from just above the head.
	var at := Vector2(size, size) * 0.5 + Vector2(0, foot_drop - critter.head_top_px() * zoom).rotated(spin.rotation)
	var cols := [Color("#F590B4"), Color("#7FBCF5"), Color("#86D9B0"), Color("#FFCF5C"), Color("#C8A8FF")]
	for i in 22:
		var p := Particle.new()
		p.position = at
		p.v = Vector2.from_angle(randf_range(-PI * 0.95, -PI * 0.05)) * randf_range(90.0, 220.0) * zoom
		p.colour = cols.pick_random()
		p.life = randf_range(0.8, 1.4)
		p.r = randf_range(2.5, 4.5) * zoom
		win.add_child(p)
		particles.append(p)


func pop() -> void:
	# v2.0's click: a burst of particles, the species sound, and gone.
	state = "popping"
	foot = feet_on_screen()
	critter.visible = false
	if aura != null:
		aura.visible = false
		aura.front.visible = false
	pop_left = POP_TIME
	var at := Vector2(size, size) * 0.5
	for i in randi_range(10, 16):
		var p := Particle.new()
		p.position = at
		p.v = Vector2.from_angle(randf() * TAU) * randf_range(60.0, 170.0) - Vector2(0, 60)
		p.colour = Species.row(species)["pop"].pick_random()
		p.life = randf_range(0.4, POP_TIME)
		p.r = randf_range(3.0, 6.0)
		win.add_child(p)
		particles.append(p)
	main.note_pop(self)
	main.note_play(species)
	main.play_sound(Species.row(species)["sound"], species)


func _close() -> void:
	state = "gone"
	gone.emit(self)
	queue_free()


func _update_hole() -> void:
	# Clicks through the window, except on the critter: a hole under the
	# pointer when it is over this window but not over the critter.
	if main.no_passthrough:
		return
	var hole := hole_at(Vector2(DisplayServer.mouse_get_position() - at))
	if hole == _hole:
		return
	_hole = hole
	DisplayServer.window_set_mouse_passthrough(Region.polygon(Vector2(size, size), hole), win.get_window_id())


func hole_at(m: Vector2) -> Rect2:
	# The hole for a pointer at m, in window pixels: none (Rect2()) when the
	# pointer is off the window, or on a critter that can be picked up.
	# A popped critter is not there to click, but its window stays for
	# POP_TIME while the sparkles fly: with no hole it took every click in
	# its 240 px and did nothing with it, so a second critter under it could
	# not be popped until the sparkles had gone (pop_through_test.gd). Its
	# hole is under the pointer wherever that is.
	var s := Vector2(size, size)
	if not Rect2(Vector2.ZERO, s).has_point(m):
		return Rect2()
	var hole := Rect2(m + Region.HOLE_FROM, Region.HOLE_TO - Region.HOLE_FROM)
	if state == "live":
		if _critter_box().grow(4.0).has_point(m) and not clear_of.has_point(Vector2(at) + m):
			return Rect2()
		if hole.intersects(critter.region_rect()):
			hole = Rect2(m - Vector2(1, 1), Vector2(3, 3))   # nothing inside a hole is drawn
	elif state != "popping":
		return Rect2()
	return hole.intersection(Rect2(Vector2.ZERO, s))
