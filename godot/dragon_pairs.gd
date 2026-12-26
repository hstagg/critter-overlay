extends RefCounted
## The dragon's pairs: one with each kind of critter (the developer,
## 2026-12-21: witty ones), and two dragons together. pairs.gd runs them as it
## runs every pair: the partner walks over, both act, they go their ways.
##
## Each is a script that comes with the dragon's clip (clips.json "scripts",
## written beside the drawing: design/studio/dragon_set.py and
## dragon_together.py), so the two always agree. This file plays it:
##
##   partner  the kind of critter         side   +1 in front of the dragon, -1 behind
##   stand    [x, y] where the partner stands, frame units from the dragon's feet
##   after    s the pair goes on after the clip
##   lent     drawn in the dragon's window, between its far and near layers
##   guest    {from, to (if it is done with before the end), at: [[x, y, turn, size], ..]}: where the partner is taken, frame
##            by frame from `from` s: riding, rolling, surfing
##   do       [[s, [moves], how long], ..]: what the partner does; the first of the
##            moves it can do. "doze" and "wake" too; "face" turns it to 1 (the way
##            the dragon faces) or -1, and "trot" has it side on, legs going, facing so
##   props    [{name, from, to, at: [x, y] or path: [[x, y, turn, size, -1 if it
##            faces back], ..], 20 a second from `from`, show: [[s, first, last, fps, loop], ..],
##            by: "dragon" or "partner" (whose window has room for it), over}, ..]
##
## The dragon is always the one that waits: it can stop only where its walk
## lets it (dragon.gd), so it lands where it is and the partner walks to its
## place, on the floor the dragon's hanging tail reaches (clips.json
## rest_floor), a little below its own feet line.

const Dragon := preload("res://critters/dragon.gd")

const CLIPS := {
	"dragon_campfire": "act-kindle", "dragon_acorn": "act-kindle", "dragon_rain": "act-puff", "dragon_floss": "act-floss",
	"dragon_roll": "act-roll", "dragon_aurora": "act-aurora", "dragon_mouse": "act-mouse", "dragon_surf": "act-surf",
	"dragon_ride": "act-carry", "dragon_hoard": "act-hoard",
}
# A drawn critter (critters/drawn.gd) has a half of its own in two of these, made to the dragon's times (design/studio/panda_dragon.py and
# unicorn_dragon.py): who, the pose it waits in, and its clips from the moment the dragon's starts, in place of the script's "do". "turn": it turns round.
const DRAWN := {
	"dragon_campfire": ["panda", "sit", ["campfire-in", "campfire", "campfire-nod", "campfire-doze", "campfire-out"]],
	"dragon_aurora": ["unicorn", "stand", ["aurora-greet", "aurora-turn", "aurora-up", "aurora-whee", "aurora-over", "aurora-off", "turn", "aurora-thanks"]],
}
const FADE := 0.8               # s a prop takes to fade when the pair ends
const DIM := 0.3                # its glow while they act: it is drawn over the partner, and washed it out


static func has(name: String) -> bool:
	return CLIPS.has(name) or name == "dragon_ring"


static func script_of(name: String) -> Dictionary:
	return Dragon.info().clips.get(CLIPS.get(name, ""), {}).get("scripts", {}).get(name, {})


static func clip_seconds(name: String) -> float:
	var c: Dictionary = Dragon.info().clips.get(CLIPS[name], {})
	return float(c.get("frames", 10)) / float(c.get("fps", 10.0))


static func drawn_half(p) -> Array:
	# The clips of the partner's own half, or none.
	var d: Array = DRAWN.get(p.name, [])
	var ka = p.a.critter
	if d.is_empty() or ka.species != d[0] or not ka.has_method("pair_act") or not d[2].all(ka.has_clip):
		return []
	return d[2]


static func floor_fu() -> float:
	# How far below the dragon's feet line its partners stand: the floor its hanging tail reaches.
	return float(Dragon.info().get("rest_floor", 0.0))


static func setup(p) -> void:
	# pairs.gd's _start: the partner (p.a) walks to the dragon (p.b).
	if p.name == "dragon_ring":
		_ring_setup(p)
		return
	var sc := script_of(p.name)
	var kd = p.b.critter
	var k: float = kd.px() * kd.zoom
	p.side = kd.face_shown * int(sc.side)
	p.gap = absf(float(sc.stand[0])) * k
	p.set_meta("dy", float(sc.stand[1]) * k)
	p.length = clip_seconds(p.name) + float(sc.after)
	var half := drawn_half(p)
	if not half.is_empty():
		p.length = maxf(p.length, half.reduce(func(sum, c): return sum + p.a.critter._length(c), 0.0))      # the fire stays till it has woken
	p.set_meta("props", [])
	p.set_meta("done", {})
	kd.want_facing = kd.facing           # it stays as it is: the partner comes round to its side
	Dragon.ask(kd.variant, CLIPS[p.name])


static func ready(p) -> bool:
	# The dragon has landed and rests: the partner can stop walking and the act begin.
	if p.name == "dragon_ring":
		return _ring_ready(p)
	var kd = p.b.critter
	if not drawn_half(p).is_empty():
		var wait: String = DRAWN[p.name][1] + "-rest"
		if p.a.critter.arrive != wait:
			p.a.critter.arrive = wait         # it sits down first
			return false
	return kd.cur == "sit" and not kd.catching_up()


static func act(p) -> void:
	if p.name == "dragon_ring":
		_ring_act(p)
		return
	var ka = p.a.critter
	var kd = p.b.critter
	var clip: String = "clip:" + str(CLIPS[p.name]).trim_prefix("act-")
	if ka.mode == "walk":
		ka._go_sit()       # it can arrive still easing out of its walk, and would walk on after its first move
	ka.mode_left = INF
	ka.facing = -p.side
	ka.want_facing = -p.side
	kd.path_scale = _room(p)
	kd.start_behaviour(clip, kd.clip_length(clip))
	p.b.world.look_at = Vector2.INF
	p.a.world.look_at = head(p.b)
	if not drawn_half(p).is_empty():
		var sat: bool = not ka.standing and DRAWN[p.name][1] == "sit"
		ka._go_sit()             # it stays as it is till the dragon's clip starts (step)
		ka.standing = not sat
		ka.mode_left = INF
		return
	ka.start_behaviour("look_at_cursor", clip_seconds(p.name) * 0.5)


static func _room(p) -> Vector2:
	# A clip that flies about the screen: how much of its flight there is room for here.
	var path: Array = Dragon.info().clips[CLIPS[p.name]].get("path", [])
	if path.is_empty():
		return Vector2.ONE
	var kd = p.b.critter
	var k: float = kd.px() * kd.zoom
	var r: Rect2 = p.b.main.area
	var lo := Vector2.ZERO
	var hi := Vector2.ZERO
	for q in path:
		var v := Vector2(float(q[0]) * kd.face_shown, float(q[1])) * k
		lo = lo.min(v)
		hi = hi.max(v)
	var at := Vector2(kd.position.x, p.b.y)
	var pad := Vector2(p.b.size * 0.4, p.b.size * 0.7)
	var out := Vector2.ONE
	if hi.x > 1.0:
		out.x = minf(out.x, maxf(0.0, r.end.x - pad.x - at.x) / hi.x)
	if lo.x < -1.0:
		out.x = minf(out.x, maxf(0.0, at.x - r.position.x - pad.x) / -lo.x)
	if lo.y < -1.0:
		out.y = minf(out.y, maxf(0.0, at.y - r.position.y - pad.y) / -lo.y)
	return out


static func head(h) -> Vector2:
	return h.feet_on_screen() - Vector2(0, h.critter.head_height * h.zoom)


static func _once(p, key: String) -> bool:
	var done: Dictionary = p.get_meta("done")
	if done.has(key):
		return false
	done[key] = true
	return true


static func step(p, delta: float) -> bool:
	# Each frame of the act. Returns false while the dragon's clip has not yet
	# started (it is still landing), so pairs.gd holds the pair's clock.
	if p.name == "dragon_ring":
		return _ring(p, delta)
	var sc := script_of(p.name)
	var ka = p.a.critter
	var kd = p.b.critter
	var playing: bool = kd.cur == CLIPS[p.name]
	if ka.mode != "loaf":
		ka.mode_left = INF   # the partner doesn't wander off between its moves (a doze keeps its own time)
	if ka.mode == "walk" and ka.act == "" and not p.get_meta("trots", false):
		ka._go_sit()         # a move that ends on its feet (the hedgehog's stretch) would walk on
		ka.mode_left = INF
	if not playing and not p.has_meta("t"):
		return false
	# Lent for just as long as the clip plays: before and after, the dragon's window is over its own, and a kitten that
	# stands close would jump in front of the dragon's face.
	if not playing:
		give_back(p)
	elif sc.get("lent", false) and _once(p, "lent"):
		lend(p)
	_glow(p.b, DIM)
	kd.mode_left = INF   # nor the dragon, till the pair ends (the panda dozes by its fire); pairs.gd sends both off
	var t: float = kd.cur_t if playing else maxf(float(p.get_meta("t")), clip_seconds(p.name)) + delta
	p.set_meta("t", t)
	var half := drawn_half(p)
	if not half.is_empty():
		_half(p, half, t)
	var i := 0
	for d in sc.get("do", []) if half.is_empty() else []:
		if t >= float(d[0]) and _once(p, "do%d" % i):
			_do(p, d)
		i += 1
	if sc.has("guest"):
		_take(p, sc.guest, t)
	_props(p, sc.get("props", []), t, delta)
	if p.has_meta("holder"):
		_place(p)
	return true


static func _half(p, half: Array, t: float) -> void:
	# A drawn partner plays its clips one after another; drawn.gd moves on through them by itself.
	var ka = p.a.critter
	if _once(p, "half"):
		var kd = p.b.critter
		ka.scene = p.name
		ka.act = ""
		ka.mode = "act"
		ka.mode_left = INF
		ka.goal = INF
		ka.todo = half.duplicate()
		ka._start(ka._next(), t)
		ka.slip = kd.position.x + p.side * p.gap - ka.position.x      # the last few px to its place
	elif not ka.todo.is_empty() and ka.todo[0] == "turn":
		ka.todo.pop_front()
		ka.want_facing = -ka.face_shown       # between two clips it turns to the way it wants to face


static func _do(p, d: Array) -> void:
	var ka = p.a.critter
	ka.act = ""
	p.set_meta("trots", false)
	for b in d[1]:
		match str(b):
			"doze":
				ka._go_loaf(float(d[2]))
				return
			"wake":
				ka._wake()
				ka.mode_left = INF
				return
			"trot":              # side on, its legs going, till the next move: a rider
				p.set_meta("trots", true)
				ka._go_walk()
				ka.mode_left = INF
				ka.facing = int(d[2]) * p.b.critter.face_shown
				ka.want_facing = ka.facing
				return
			"face":
				ka.facing = int(d[2]) * p.b.critter.face_shown
				ka.want_facing = ka.facing
				return
		if ka.can_do(b):
			if ka.mode == "loaf":
				ka._go_sit()
			ka.start_behaviour(b, float(d[2]))
			ka.mode_left = INF
			return


static func _take(p, g: Dictionary, t: float) -> void:
	# The partner is where the clip has it: up on the dragon's head, rolling beside it.
	if g.has("to") and t >= float(g.to):
		give_back(p)         # back on its own feet, in its own window
		return
	var at: Array = g.at
	var fps: float = p.b.critter.atlas.fps[CLIPS[p.name]]
	var f := int((t - float(g.from)) * fps + 0.001)
	if f < 0:
		return
	var q: Array = at[mini(f, at.size() - 1)]
	var kd = p.b.critter
	var k: float = kd.px() * kd.zoom
	p.a.critter.position.x = kd.position.x + float(q[0]) * k * kd.face_shown
	p.a.y = p.b.y + float(q[1]) * k
	if p.get_meta("trots", false):
		p.a.critter.facing = kd.face_shown        # whatever it thinks of the edges of the screen
		p.a.critter.want_facing = kd.face_shown
	p.set_meta("turn", float(q[2]) * kd.face_shown if q.size() > 2 else 0.0)
	p.set_meta("size", float(q[3]) if q.size() > 3 else 1.0)


static func finish(p) -> void:
	# The props fade, and they go their ways (pairs.gd).
	give_back(p)
	for h in [p.a, p.b]:
		_glow(h, 1.0)
	if p.name == "dragon_ring":
		if is_instance_valid(p.a) and not p.has_meta("ended"):
			# Ended early (one was picked up or popped): each shows itself again at once.
			p.a.critter.twin = ""
		if is_instance_valid(p.a):
			p.a.centre_off = Vector2.ZERO
			var ka = p.a.critter
			ka.other = null
			ka.self_off = Vector2.ZERO
			ka.other_off = Vector2.ZERO
		if is_instance_valid(p.b):
			p.b.critter.set_unseen(false)
		return
	if is_instance_valid(p.b):
		p.b.critter.path_scale = Vector2.ONE
	for pr in p.get_meta("props", []):
		pr.gone = true


# --- Two dragons -----------------------------------------------------------
# One walks over to stand facing the other, a ring's width away, and turns
# to face it. Then the walker's window draws them both (dragon.gd
# _show_other: their far layers, the pearl, their near layers) from the
# twin clips (dragon_sky.py): they bow, take off, wind up round each other
# with a pearl rising between them, circle it nose to tail, and (rarely) one
# nips the other's tail, for berries; then they draw back, breathe on the
# pearl together and it bursts into fireworks in their two colours, and they
# go home to their clouds. The other's own window draws nothing meanwhile.
# Where it really stands is a little off where the clips have it (the walker
# can stop only between hops): its picture starts there and slides in as they
# lift, and out as they come down.

const RING_LOOPS := 1             # times round the pearl; with a nip, that is the time round
const NIP_CHANCE := 0.12
const SHIFT := 0.8                # s its window takes to slide over to the middle of the two
static var force_nip := false     # the Admin page's: the next ring has a nip in it


static func reach(p, zoom: float) -> float:
	# How near the walker has to get. The dragon stops only between hops, so it comes within half of one.
	if p.name == "dragon_ring":
		var k = p.a.critter
		return k.cycle_px / 3.0 * 0.55
	if has(p.name):
		return 14.0 * zoom   # near enough: a rabbit's hop overshoots a nearer mark back and forth
	return 5.0 * zoom


static func _ring_sep(kd) -> float:
	# Frame units between the two, resting, in the clips.
	return float(kd.clip_info("twin-upb").get("rest_at", 60.0)) - float(kd.clip_info("twin-up").get("rest_at", -60.0))


static func _ring_setup(p) -> void:
	var kb = p.b.critter
	p.side = kb.face_shown                 # in front of it, where it looks
	p.gap = _ring_sep(kb) * kb.px() * kb.zoom
	p.length = 600.0                       # it ends itself (_ring)
	p.set_meta("dy", 0.0)
	p.set_meta("done", {})
	kb.want_facing = kb.facing
	for q in [[p.a.critter, "twin-up"], [kb, "twin-upb"], [kb, "twin-ring"]]:
		Dragon.ask(q[0].variant, q[1])


static func _ring_ready(p) -> bool:
	var ka = p.a.critter
	var kb = p.b.critter
	ka.want_facing = -p.side
	return ka.cur == "sit" and kb.cur == "sit" and not ka.catching_up() and not kb.catching_up() \
		and ka.face_shown == -p.side and kb.face_shown == p.side


static func _ring_act(p) -> void:
	var ka = p.a.critter
	ka.self_off = Vector2(-float(ka.clip_info("twin-up").get("rest_at", 0.0)), 0.0)
	p.set_meta("over", 0.0)            # how far its window is over the middle of the two
	p.set_meta("phase", "make room")
	p.set_meta("ring_t", 0.0)
	p.set_meta("nip", randf() < NIP_CHANCE or force_nip)
	force_nip = false


static func _ring(p, delta: float) -> bool:
	var ka = p.a.critter
	var kb = p.b.critter
	var on: bool = ka.cur.begins_with("twin")
	kb.mode_left = INF
	ka.mode_left = INF
	# Where the other really is against where the clips have it, in the walker's frame units.
	var s: float = ka.px() * ka.zoom
	var ideal: float = ka.position.x + ka.face_shown * _ring_sep(ka) * s
	var err := Vector2((kb.position.x - ideal) / s * ka.face_shown, (p.b.y - p.a.y) / s)
	var secs: float = ka._n(ka.cur) / float(ka.atlas.fps.get(ka.cur, 20.0))
	var away := 1.0                      # how far from where they stood: 0 resting, 1 up and about
	match ka.cur:
		"twin-up":
			away = smoothstep(0.0, 1.0, ka.cur_t / 2.5)
		"twin-end":
			away = 1.0 - smoothstep(secs - 3.0, secs - 0.6, ka.cur_t)
	ka.other_off = ka.self_off + err * (1.0 - away)
	# Their glows are round where they stood: gone while they are up in the sky.
	for h in [p.a, p.b]:
		_glow(h, 0.0 if on else 1.0)      # (and out till they are both down: one's washed the other out)
	# Its window slides over the middle of the two before it draws them both, and back after: they are further
	# apart than a window round its own feet has room for (the other's back was cut off as they started).
	var phase := str(p.get_meta("phase"))
	var over: float = move_toward(float(p.get_meta("over")), 0.0 if phase == "make way" else 1.0, delta / SHIFT)
	p.set_meta("over", over)
	p.a.centre_off = Vector2(ka.self_off.x * ka.face_shown * s * smoothstep(0.0, 1.0, over), 0.0)
	match phase:
		"make room":
			if over >= 1.0:
				ka.other = kb
				ka.twin = "twin-up"
				p.set_meta("phase", "up")
		"make way":
			if over <= 0.0:
				_ring_end(p)
				return false
		"up":
			if ka.cur == "twin-up":
				ka.twin = "twin-bite" if p.get_meta("nip") else "twin-ring"          # it plays to its end first
				Dragon.ask(kb.variant, "twin-endb")
				if p.get_meta("nip"):
					Dragon.ask(ka.variant, "twin-bite")
					Dragon.ask(kb.variant, "twin-bitten")
				p.set_meta("phase", "bite" if p.get_meta("nip") else "ring")
		"ring":
			if ka.cur == "twin-ring":
				p.set_meta("ring_t", float(p.get_meta("ring_t")) + delta)
				if float(p.get_meta("ring_t")) >= secs * (RING_LOOPS - 1) + 0.1:
					ka.twin = "twin-end"
					p.set_meta("phase", "end")
		"bite":
			if ka.cur == "twin-bite" and ka.cur_t >= float(ka.clip_info("twin-bite").nip) * secs and _once(p, "nipped"):
				p.set_meta("nipped", true)     # berries, and a note (main.gd)
				ka.twin = "twin-end"
				p.set_meta("phase", "end")
		"end":
			if ka.cur == "twin-end":
				ka.twin = ""
				if ka.cur_t >= float(ka.clip_info("twin-end").burst) and _once(p, "burst"):
					_fireworks(ka, kb)
			elif not on:
				ka.other = null
				kb.set_unseen(false)
				p.set_meta("phase", "make way")
	return true


static func _glow(h, a: float) -> void:
	# How bright a dragon's own glow should be; it eases there (dragon.gd).
	if is_instance_valid(h) and is_instance_valid(h.critter) and h.critter.get("glow") != null:
		h.critter.glow = a


static func _ring_end(p) -> void:
	p.a.centre_off = Vector2.ZERO
	var ka = p.a.critter
	var kb = p.b.critter
	ka.other = null
	ka.self_off = Vector2.ZERO
	ka.other_off = Vector2.ZERO
	kb.set_unseen(false)
	p.set_meta("ended", true)


# Each colour's two brightest: what the pearl bursts into.
const SPARKS := {"jade": ["#6FE3B0", "#FF7A62"], "azure": ["#6FB6FF", "#5FF0D4"], "midnight": ["#B08CFF", "#FFD36B"], "imperial": ["#FF6A5C", "#FFC24D"]}


static func _fireworks(ka, kb) -> void:
	var f := Fireworks.new()
	f.position = (Vector2(ka.clips.ring_at[0], ka.clips.ring_at[1]) + ka.self_off) * ka.PART_SCALE
	f.z_index = Dragon.NEAR_Z + 3
	f.colours = SPARKS.get(ka.variant, SPARKS.jade) + SPARKS.get(kb.variant, SPARKS.azure)
	ka.body.add_child(f)


class Fireworks extends Node2D:
	## The pearl bursting: three bursts, each a shell of sparks that fly out, slow, and fall twinkling, with a trail.
	const LIFE := 1.9
	const BURSTS := [[0.0, Vector2(0, 0), 205.0, 30], [0.38, Vector2(-95, -45), 130.0, 20], [0.62, Vector2(100, -30), 135.0, 20]]   # s, where, how far, sparks
	var colours := ["#FFFFFF"]
	var t := 0.0

	func _process(delta: float) -> void:
		t += delta
		if t > LIFE + 0.7:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		if t < 0.25:                                     # the flash
			var u := t / 0.25
			draw_circle(Vector2.ZERO, 30.0 + 80.0 * u, Color(1.0, 0.97, 0.85, 0.75 * (1.0 - u)))
		for b in BURSTS.size():
			var d: Array = BURSTS[b]
			var u: float = (t - float(d[0])) / LIFE
			if u <= 0.0 or u >= 1.0:
				continue
			for i in int(d[3]):
				var a := TAU * i / int(d[3]) + 0.4 * b
				var far: float = float(d[2]) * (1.0 if i % 3 else 0.62)
				var c := Color.from_string(colours[(i + b) % colours.size()], Color.WHITE)
				var at := _spark(d[1], a, far, u)
				var fade := 1.0 - smoothstep(0.45, 1.0, u)
				if u > 0.5 and int(t * 22.0 + i) % 3 == 0:
					fade *= 0.35                             # twinkling out
				draw_line(_spark(d[1], a, far, maxf(0.0, u - 0.09)), at, Color(c, 0.55 * fade), 4.5, true)
				draw_circle(at, 6.0 * (1.0 - 0.5 * u), Color(c, fade))
				draw_circle(at, 2.6 * (1.0 - 0.5 * u), Color(1, 1, 1, 0.9 * fade))

	func _spark(from: Vector2, a: float, far: float, u: float) -> Vector2:
		return from + Vector2(cos(a), sin(a)) * far * (1.0 - pow(1.0 - u, 3.0)) + Vector2(0, 90.0 * u * u)


# --- A partner lent to the dragon's window ---------------------------------
# Its track (the node its critter walks in) is moved into a holder in the
# dragon's window, at the depth between the dragon's layers. Its own host
# goes on moving it as always; the holder is set where its window would be
# against the dragon's. Its own window meanwhile shows nothing but its aura.

static func lend(p) -> void:
	if p.has_meta("holder") or not (is_instance_valid(p.a) and is_instance_valid(p.b)):
		return
	var holder := Node2D.new()
	holder.z_index = Dragon.GUEST_Z
	p.b.spin.add_child(holder)
	var tr: Node2D = p.a.track
	p.set_meta("track_index", tr.get_index())
	p.a.spin.remove_child(tr)
	holder.add_child(tr)
	p.set_meta("holder", holder)
	_place(p)


static func _place(p) -> void:
	var holder: Node2D = p.get_meta("holder")
	if not (is_instance_valid(p.a) and is_instance_valid(p.b)) or p.b.state != "live" or p.a.state != "live":
		give_back(p)
		return
	var at := Vector2(p.a.critter.position.x - p.b.critter.position.x, p.a.y - p.b.y)
	# Turned and sized about its middle (a ball, a somersault), or about its feet (a rider: turned about its middle, the
	# unicorn's feet left the dragon's back as they went over the top of the loop, and it rode the belly).
	var c := Vector2(0, p.a.foot_drop)
	if script_of(p.name).get("hinge", "") != "feet":
		c.y -= p.a.critter.body_centre_px() * p.a.zoom
	var sz: float = p.get_meta("size", 1.0)
	holder.transform = Transform2D(0.0, at + c) * Transform2D(deg_to_rad(float(p.get_meta("turn", 0.0))), Vector2.ZERO).scaled(Vector2(sz, sz)) * Transform2D(0.0, -c)
	holder.modulate = p.a.spin.modulate


static func give_back(p) -> void:
	if not p.has_meta("holder"):
		return
	var holder: Node2D = p.get_meta("holder")
	p.remove_meta("holder")
	if is_instance_valid(p.a) and is_instance_valid(p.a.track) and is_instance_valid(p.a.spin):
		var tr: Node2D = p.a.track
		if tr.get_parent() != null:
			tr.get_parent().remove_child(tr)
		p.a.spin.add_child(tr)
		p.a.spin.move_child(tr, mini(int(p.get_meta("track_index", 0)), p.a.spin.get_child_count() - 1))
	if is_instance_valid(holder):
		holder.queue_free()


# --- Props ------------------------------------------------------------------
# {node, name, t (s since it came), gone (fading away)}

static func _props(p, list: Array, t: float, delta: float) -> void:
	var out: Array = p.get_meta("props")
	for i in list.size():
		var d: Dictionary = list[i]
		var t0 := float(d.from)
		if t >= t0 and _once(p, "prop%d" % i):
			var pr := _add_prop(p, d)
			if not pr.is_empty():
				out.append(pr)
	for pr in out:
		if pr.gone:
			continue
		var d: Dictionary = pr.d
		var u: float = t - float(d.from)
		if d.has("to") and t >= float(d.to):
			pr.gone = true
			continue
		if d.has("path"):
			_put(p, pr, d.path[clampi(int(u * float(d.get("fps", 20.0)) + 0.001), 0, d.path.size() - 1)])
		var show := [0.0, 0, 0, 1.0, false]
		for s in d.get("show", []):
			if u >= float(s[0]):
				show = s
		var n: int = int(show[2]) - int(show[1]) + 1
		var f := int((u - float(show[0])) * float(show[3]) + 0.001)
		pr.frame = int(show[1]) + (f % n if show[4] else mini(f, n - 1))
	for pr in out:
		_tick_prop(pr, delta)


static func _add_prop(p, d: Dictionary) -> Dictionary:
	var tex := Dragon.tex("props", str(d.name))
	if tex == null or not Dragon.info().get("props", {}).has(d.name):
		return {}
	var kd = p.b.critter
	var spr := Sprite2D.new()
	spr.texture = tex
	spr.centered = false
	spr.region_enabled = true
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var node := Node2D.new()
	node.add_child(spr)
	node.modulate.a = 0.0
	node.z_index = Dragon.NEAR_Z + 2 if d.get("over", true) else -1
	var by = p.a if str(d.get("by", "dragon")) == "partner" else p.b
	by.critter.get_parent().add_child(node)      # in that one's track: its window has room for it
	var pr := {"node": node, "name": str(d.name), "t": 0.0, "gone": false, "frame": 0, "d": d, "by": by}
	_put(p, pr, d.path[0] if d.has("path") else d.at)
	_show_frame(pr)
	return pr


static func _put(p, pr: Dictionary, q: Array) -> void:
	# At a spot in frame units from the dragon's feet, in the track it hangs in.
	var kd = p.b.critter
	var k: float = kd.px() * kd.zoom
	var by = pr.by
	var at := Vector2(kd.position.x + float(q[0]) * k * kd.face_shown, p.b.y + float(q[1]) * k)
	pr.node.position = Vector2(at.x, by.world.floor_y + at.y - by.y)
	pr.node.rotation = deg_to_rad(float(q[2])) * kd.face_shown if q.size() > 2 else 0.0
	var z: float = kd.critter_scale * kd.zoom * (float(q[3]) if q.size() > 3 else 1.0)
	pr.node.scale = Vector2(z * kd.face_shown * (float(q[4]) if q.size() > 4 else 1.0), z)


static func tick_left(props: Array, delta: float) -> Array:
	# Props of pairs that ended, fading; the ones still there.
	for pr in props:
		_tick_prop(pr, delta)
	return props.filter(func(pr): return is_instance_valid(pr.node) and not pr.node.is_queued_for_deletion())


static func _tick_prop(pr: Dictionary, delta: float) -> void:
	if not is_instance_valid(pr.node) or pr.node.is_queued_for_deletion():
		return
	pr.t += delta
	if pr.gone:
		pr.node.modulate.a -= delta / FADE
		if pr.node.modulate.a <= 0.0:
			pr.node.queue_free()
			return
	else:
		pr.node.modulate.a = minf(1.0, pr.node.modulate.a + delta / 0.2)
	_show_frame(pr)


static var _places := {}


static func _show_frame(pr: Dictionary) -> void:
	var pinfo: Dictionary = Dragon.info().props[pr.name]
	if not _places.has(pr.name):
		_places[pr.name] = Dragon.places(pinfo.rects.all)
	var at: Array = _places[pr.name]
	var q: Array = at[clampi(pr.frame, 0, at.size() - 1)]
	var spr := pr.node.get_child(0) as Sprite2D
	spr.region_rect = q[0]
	spr.position = Vector2(pinfo.box[0], pinfo.box[1]) * 0.75 + q[1]
	Dragon.tex("props", pr.name)   # drawn: keep its sheet
