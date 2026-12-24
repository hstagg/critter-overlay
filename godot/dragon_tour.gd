extends Node
## --dragon-tour: everything the dragon does, one after another, for one
## film (tools/film: vm_take.py with --film, then edit.py with
## tools/film/cuts/dragon-tour.json, which titles each part at its mark).
## Loaded by path from main.gd, like build_film.gd: nothing else needs it.
##
## Its walk, turning round, landing and resting, each of its own moves,
## curling up to nap and waking, being picked up and let go, being thrown and
## crawling back dizzy, going up one side of the screen and down the other,
## then each of its pairs in turn, two dragons together (with a tail nip),
## and its four colours.

const DragonPairs := preload("res://dragon_pairs.gd")
const Species := preload("res://species.gd")
const Critter := preload("res://critters/critter.gd")

var main: Node
var area: Rect2


func _mark(name: String) -> void:
	print("TOUR ", name)
	main.film_extra["mark"] = name


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while t < limit and not cond.call():
		await get_tree().process_frame
		t += get_process_delta_time()


func _clear() -> void:
	for h in main.hosts.duplicate():
		if h.state == "live" and not h.leaving:
			h.leave(true)
	await _wait(1.5)


func _dragon(at: Vector2, colour := "jade", mode := "sit"):
	var h = main._spawn("roam", mode, at, "dragon", "legendary", "", colour)
	if h != null:
		h.critter.mode_left = INF
		h.critter.activity = 0.0
		_hold(h)
	return h


func _hold(h) -> void:
	# Out of the pairs the game finds by itself: the tour starts its own.
	main.pairs.cool[h.get_instance_id()] = 1e9


func start(part := "all") -> void:
	area = main.area
	var mid := area.get_center() + Vector2(0, area.size.y * 0.12)
	await _wait(2.0)
	if part in ["all", "solo"]:
		await _solo(mid)
	if part in ["all", "pairs"]:
		await _pairs(mid, DragonPairs.CLIPS)
	if part in DragonPairs.CLIPS:        # or one pair by its name
		await _pairs(mid, [part])
	if part in ["all", "ring"]:
		await _ring(mid)
	_mark("done")
	await _wait(1.0)
	main._quit(0)


func _solo(mid: Vector2) -> void:

	# Its walk, a turn, landing, resting.
	_mark("walk")
	var h = _dragon(Vector2(area.position.x + area.size.x * 0.25, mid.y), "jade", "walk")
	var k = h.critter
	k.want_facing = 1
	await _wait(7.0)
	_mark("turn")
	k.want_facing = -1
	await _until(func(): return k.face_shown == -1 and k.cur == "walk", 8.0)
	await _wait(3.0)
	_mark("land")
	k._go_sit()
	k.mode_left = INF
	await _until(func(): return k.cur == "sit", 8.0)
	await _wait(4.0)

	# Its own moves, from the rest.
	for b in Species.row("dragon").idles:
		if not str(b).begins_with("clip:"):
			continue
		_mark(str(b).trim_prefix("clip:"))
		k.start_behaviour(b, k.clip_length(b))
		await _until(func(): return k.act == "" and k.cur == "sit", 20.0)
		await _wait(1.5)

	# A nap, and waking.
	_mark("nap")
	k._go_loaf(7.0)
	await _until(func(): return k.cur == "nap", 8.0)
	await _wait(6.0)
	_mark("wake")
	k._wake()
	k.mode_left = INF
	await _until(func(): return k.cur == "sit", 8.0)
	await _wait(2.0)

	# Picked up and let go; then thrown, and crawling back dizzy.
	_mark("held")
	await _hold_up(h, 3.2)
	_mark("drop")
	h.spun = 0.0
	h._settle()
	k._go_sit()
	k.mode_left = INF
	await _until(func(): return k.cur == "sit", 12.0)
	await _wait(1.0)
	_mark("thrown")
	# From the hand, as a player throws it, and away from the nearer side.
	var way := -1.0 if h.feet_on_screen().x > area.get_center().x else 1.0
	await _hold_up(h, 1.2)
	h.launch(Vector2(1500.0 * way, -300.0))
	await _until(func(): return k.cur == "dizzy", 8.0)
	k.mode_left = INF
	await _until(func(): return k.cur == "sit", 14.0)
	await _wait(1.0)
	_mark("rise")
	k._go_walk()
	k.mode_left = INF
	await _wait(4.0)
	await _clear()

	# Round the edge of the screen: up the right side, then down it the other way.
	_mark("climb")
	var c = main._spawn("perimeter", "walk", Vector2(area.position.x + area.size.x - 480.0, 0), "dragon", "legendary", "", "azure")
	if c != null:
		c.critter.facing = 1
		c.critter.want_facing = 1
		c.critter.face_shown = 1
		c.critter.mode_left = INF
		c.critter.activity = 0.0
		await _until(func(): return c.critter.wall == "out", 60.0)
		await _until(func(): return c.critter.wall == "", 10.0)
		await _wait(3.0)
	await _clear()
	_mark("dive")
	var side: float = c.edges[1] if is_instance_valid(c) else area.size.y - 120.0
	var e = main._spawn("perimeter", "walk", Vector2(area.position.x + area.size.x + side + 430.0, 0), "dragon", "legendary", "", "midnight")
	if e != null:
		e.critter.facing = -1
		e.critter.want_facing = -1
		e.critter.face_shown = -1
		e.critter.mode_left = INF
		e.critter.activity = 0.0
		await _until(func(): return e.critter.wall == "out", 60.0)
		await _until(func(): return e.critter.wall == "", 10.0)
		await _wait(3.0)
	await _clear()


func _hold_up(h, secs: float) -> void:
	# Picked up by the pretend pointer (host.gd), so it is really held, and swung about a little.
	var Host = h.get_script()
	var at: Vector2 = h.feet_on_screen()
	h.foot = at
	h.grab_offset = Vector2(0, 60)
	Host.hand = at - h.grab_offset
	Host.hand_down = true
	h.state = "held"
	h.critter.held = true
	var t := 0.0
	while t < secs:
		t += get_process_delta_time()
		Host.hand = at - h.grab_offset + Vector2(sin(t * 2.2) * 40.0, -90.0 * smoothstep(0.0, 0.8, t))
		await get_tree().process_frame
	Host.hand = Vector2.INF
	Host.hand_down = false


func _pairs(mid: Vector2, names) -> void:
	for n in names:
		_mark(n)
		var who := str(DragonPairs.script_of(n).partner)
		var a = main._spawn("roam", "sit", mid - Vector2(220, 0), who, "legendary" if Species.is_special(who) else "common")
		var b = _dragon(mid + Vector2(120, 0), ["jade", "azure", "midnight", "imperial"].pick_random())
		if a == null or b == null:
			continue
		a.critter.mode_left = INF
		_hold(a)
		# It starts on the side it will stand on, a short walk off: the film is of what they do.
		var sc := DragonPairs.script_of(n)
		var k: float = b.critter.px() * b.critter.zoom
		a.critter.position.x = b.critter.position.x + b.critter.face_shown * int(sc.side) * (absf(float(sc.stand[0])) * k + 45.0 * b.critter.zoom)
		a.y = b.y + float(sc.stand[1]) * k
		await _wait(1.5)
		a.critter.paired = false
		b.critter.paired = false
		main.pairs.cool.clear()
		main.pairs._start(n, a, b, Critter.zoom)
		var p = main.pairs.active[-1] if not main.pairs.active.is_empty() else null
		await _until(func(): return p == null or not p in main.pairs.active, 60.0)
		await _wait(2.5)
		await _clear()



func _ring(mid: Vector2) -> void:
	# Two dragons, and a tail nip; then its four colours.
	_mark("ring")
	var r1 = _dragon(mid - Vector2(260, 0), "azure")
	var r2 = _dragon(mid + Vector2(140, 0), "midnight")
	await _wait(1.5)
	if r1 != null and r2 != null:
		r2.critter.want_facing = -1
		DragonPairs.force_nip = true
		r1.critter.paired = false
		r2.critter.paired = false
		main.pairs.cool.clear()
		main.pairs._start("dragon_ring", r1, r2, Critter.zoom)
		var p = main.pairs.active[-1]
		await _until(func(): return not p in main.pairs.active, 70.0)
		await _wait(3.0)
	await _clear()

	# Its four colours.
	_mark("colours")
	var i := 0
	for colour in Species.variants("dragon"):
		var q = _dragon(Vector2(area.position.x + area.size.x * (0.2 + 0.2 * i), mid.y), colour, "walk")
		if q != null:
			q.critter.want_facing = 1 if i % 2 == 0 else -1
		i += 1
	await _wait(10.0)
	await _clear()
