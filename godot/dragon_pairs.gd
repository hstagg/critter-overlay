extends RefCounted
## The dragon's pairs: one with each kind of critter (the developer,
## 2026-12-21: witty ones, it gives the turtle a ride, lights a fire for the
## panda), and two dragons together (dragon_twin.gd). pairs.gd runs them as
## it runs every pair: the partner walks over, both act, they go their ways.
## This file says where the partner stands, what each does when, and draws
## what the dragon makes for it.
##
## The dragon is always the one that waits: it can stop only where its walk
## lets it (dragon.gd), so it lands where it is and the partner walks to the
## spot its clip aims at, in front of it (behind it, for the duckling), on
## the floor its hanging tail reaches (clips.json rest_floor), a little below
## its own feet line.
##
## Its clips (design/studio/dragon_pairclips.py, dragon_carry.py) show only
## the dragon; their beats (clips.json, fractions of the clip) say when the
## partner moves and when the props come. The props (dragon_props.py: a
## campfire, a rain cloud, stepping-stone clouds, an acorn) are drawn in the
## partner's window, where they stay after the dragon's clip, and fade when
## the pair ends.

const Dragon := preload("res://critters/dragon.gd")

# name: partner, the dragon's clip, where the partner stands (px at zoom 1
# past the aim, the way the dragon faces), which side (+1 in front, -1
# behind), seconds the pair goes on after the clip, and the prop
const PAIRS := {
	"dragon_campfire": ["panda", "kindle", 106.0, 1, 7.0, "campfire"],   # it dozes just clear of its fire
	"dragon_acorn": ["squirrel", "kindle", 26.0, 1, 3.0, "acorn"],
	"dragon_rain": ["otter", "puff", 0.0, 1, 5.0, "raincloud"],
	"dragon_steps": ["rabbit", "puff3", 0.0, 1, 3.0, "cloud"],
	"dragon_warm": ["hedgehog", "warm", 26.0, 1, 2.0, ""],
	"dragon_rainbow": ["unicorn", "rainbow", 12.0, 1, 2.0, ""],
	"dragon_tease": ["kitten", "tease", 151.0, 1, 1.5, ""],   # its pounce (120 px) lands it on the tail tip
	"dragon_follow": ["duckling", "lookback", 0.0, -1, 0.0, ""],
	"dragon_ride": ["turtle", "carry", 0.0, 1, 1.0, ""],
	"dragon_guard": ["golden_kitten", "guard", 0.0, 1, 1.0, ""],
}
# The partner is lent to the dragon's window for these (lend()): it rides on
# its head, or the dragon goes round it.
const LENT := ["dragon_ride", "dragon_guard"]
const FADE := 0.8               # s a prop takes to fade when the pair ends


static func has(name: String) -> bool:
	return PAIRS.has(name) or name == "dragon_ring"


static func clip_of(name: String) -> String:
	return "act-" + str(PAIRS[name][1])


static func info(name: String) -> Dictionary:
	return Dragon.info().clips.get(clip_of(name), {}).get("info", {})


static func clip_seconds(name: String) -> float:
	var c: Dictionary = Dragon.info().clips.get(clip_of(name), {})
	return float(c.get("frames", 10)) / float(c.get("fps", 10.0))


static func beat(name: String, key: String, i := 0) -> float:
	var b = info(name).get("beats", {}).get(key, 1.0)
	return float(b[i]) if typeof(b) == TYPE_ARRAY else float(b)


static func aim_fu(name: String, i := 0) -> Vector2:
	# The clip's spot, in frame units from the dragon's feet: x the way it faces, y down.
	var inf := info(name)
	var a = inf.get("aims_fu", [inf.get("aim_fu", [100.0, 0.0])])[i] if inf.has("aims_fu") else inf.get("aim_fu", [100.0, 0.0])
	return Vector2(float(a[0]), float(a[1]))


static func floor_drop(kd) -> float:
	# How far below the dragon's feet line its partners stand: the floor its hanging tail reaches.
	return float(Dragon.info().get("rest_floor", 0.0)) * kd.px() * kd.zoom


static func setup(p) -> void:
	# pairs.gd's _start: the partner (p.a) walks to the dragon (p.b).
	if p.name == "dragon_ring":
		_ring_setup(p)
		return
	var d: Array = PAIRS[p.name]
	var kd = p.b.critter
	p.side = kd.face_shown * int(d[3])
	var aim := aim_fu(p.name, 1 if p.name == "dragon_steps" else 0)
	var dy := floor_drop(kd)
	match p.name:
		"dragon_ride":
			aim = Vector2(info(p.name).snout_fu[0][0] + 34.0, 0.0)   # just past its snout, where its head comes down
		"dragon_guard":
			var c: Array = info(p.name).centre_fu
			aim = Vector2(c[0], 0.0)                               # where the ring goes round
			dy = float(c[1]) * kd.px() * kd.zoom
	p.gap = absf(aim.x) * kd.px() * kd.zoom + float(d[2]) * kd.zoom
	p.set_meta("dy", dy)
	p.length = clip_seconds(p.name) + float(d[4])
	p.set_meta("props", [])
	p.set_meta("done", {})
	kd.want_facing = kd.facing           # it stays as it is: the partner comes round to its side


static func ready(p) -> bool:
	# The dragon has landed and rests: the partner can stop walking and the act begin.
	if p.name == "dragon_ring":
		return _ring_ready(p)
	var kd = p.b.critter
	return kd.cur == "sit" and not kd.catching_up()


static func act(p) -> void:
	if p.name == "dragon_ring":
		_ring_act(p)
		return
	var ka = p.a.critter
	var kd = p.b.critter
	if ka.mode == "walk":
		ka._go_sit()       # it can arrive still easing out of its walk, and would walk on after its first move
	ka.mode_left = INF
	ka.facing = -p.side
	ka.want_facing = -p.side
	kd.start_behaviour("clip:" + str(PAIRS[p.name][1]), kd.clip_length("clip:" + str(PAIRS[p.name][1])))
	p.b.world.look_at = Vector2.INF
	p.a.world.look_at = head(p.b)
	if p.name in LENT:
		lend(p)
	match p.name:
		"dragon_ride", "dragon_guard":
			ka.start_behaviour("sit_and_look", clip_seconds(p.name) + 2.0)
			ka.mode_left = INF
		"dragon_warm":
			ka.start_behaviour("ball_up", clip_seconds(p.name) * beat(p.name, "glow_off"))
		"dragon_follow":
			ka.start_behaviour("preen" if ka.can_do("preen") else "sit_and_look", clip_seconds(p.name) * beat(p.name, "turned"))
		_:
			ka.start_behaviour("look_at_cursor", clip_seconds(p.name) * 0.5)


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
	var ka = p.a.critter
	var kd = p.b.critter
	var clip := clip_of(p.name)
	var playing: bool = kd.cur == clip
	if ka.mode != "loaf":
		ka.mode_left = INF   # the partner doesn't wander off between its moves (a doze keeps its own time)
	if ka.mode == "walk" and ka.act == "" and not p.name in LENT:
		ka._go_sit()         # a move that ends on its feet (the hedgehog's stretch) would walk on
		ka.mode_left = INF
	if not playing and not p.has_meta("started"):
		return false
	p.set_meta("started", true)
	kd.mode_left = INF   # nor the dragon, till the pair ends (the panda dozes by its fire); pairs.gd sends both off
	var u: float = kd.cur_t / clip_seconds(p.name) if playing else 1.0
	_tick_props(p, delta)
	match p.name:
		"dragon_campfire", "dragon_acorn":
			var prop := "campfire" if p.name == "dragon_campfire" else "acorn"
			if _once(p, "prop"):
				_add_prop(p, prop, aim_fu(p.name))
			var on := beat(p.name, "flame_on")
			var off := beat(p.name, "flame_off")
			if prop == "campfire":
				_frame(p, 0, 0 if u < on else -1)
				if u >= 1.0 and _once(p, "doze"):
					ka.act = ""
					ka._go_loaf(float(PAIRS[p.name][4]))     # a doze by the fire
			else:
				var k := 0
				if u >= on and u < off:
					k = 1 + mini(2, int((u - on) / (off - on) * 3.0))
				elif u >= off:
					k = 4 + mini(3, int((u - off) / 0.12))
				_frame(p, 0, k)
				if u >= off and _once(p, "chitter"):
					ka.act = ""
					ka.start_behaviour("chitter" if ka.can_do("chitter") else "hello", 1.0)
				if u >= 1.0 and _once(p, "eat"):
					ka.act = ""
					ka.start_behaviour("groom", float(PAIRS[p.name][4]))
		"dragon_rain":
			if u >= beat(p.name, "arrive") and u >= 0.98 and _once(p, "prop"):
				_add_prop(p, "raincloud", Vector2(aim_fu(p.name).x, float(Dragon.info().get("rest_floor", 0.0))))
			if p.get_meta("props").size() > 0:
				var t: float = p.get_meta("props")[0][2]
				_frame(p, 0, 0 if t < 0.4 else -1)
				if t >= 0.6 and _once(p, "splash"):
					ka.act = ""
					ka.start_behaviour("belly_roll" if ka.can_do("belly_roll") else "groom", float(PAIRS[p.name][4]) - 1.6)
		"dragon_steps":
			for i in 3:
				if u >= beat(p.name, "arrive", i) and _once(p, "cloud%d" % i):
					_add_prop(p, "cloud", aim_fu(p.name, i))
					ka.act = ""
					ka.start_behaviour("hello", 0.6)         # a hop of delight at each step
		"dragon_warm":
			if u >= beat(p.name, "glow_off") and _once(p, "uncurl"):
				ka.act = ""
				ka.start_behaviour("stretch" if ka.can_do("stretch") else "wake_up", 1.6)
		"dragon_rainbow":
			if u >= beat(p.name, "arc_down") and _once(p, "prance"):
				ka.act = ""
				ka.start_behaviour("prance" if ka.can_do("prance") else "hello", 1.8)
		"dragon_tease":
			# The kitten's hunt ends in its pounce (kitten.gd: act_len - 0.6),
			# timed to land as the tail is caught.
			var pounce := beat(p.name, "pounce") * clip_seconds(p.name)
			var hunt_len := 2.6
			if kd.cur_t >= pounce - hunt_len + 0.55 and playing and _once(p, "hunt"):
				ka.act = ""
				ka.start_behaviour("hunt" if ka.can_do("hunt") else "hello", hunt_len)
		"dragon_follow":
			if u >= beat(p.name, "nod") and _once(p, "hello"):
				ka.act = ""
				ka.start_behaviour("hello", 0.6)
		"dragon_ride":
			_ride(p, u, kd._frame() if playing else -1)
		"dragon_guard":
			var b := info(p.name).beats as Dictionary
			if u >= float(b.guard[0]) + 0.04 and _once(p, "doze"):
				ka.act = ""
				ka.start_behaviour("nap" if ka.can_do("nap") else "sit_and_look", (float(b.guard[1]) - float(b.guard[0]) - 0.08) * clip_seconds(p.name))
			if u >= float(b.unwind[0]) and _once(p, "wake"):
				ka.act = ""
				ka.mode = "sit"
				ka.start_behaviour("stretch" if ka.can_do("stretch") else "hello", 1.4)
	if p.has_meta("holder"):
		_place(p)
	return true


static func _ride(p, u: float, f: int) -> void:
	# The turtle steps onto the dragon's snout as its head comes down, rides
	# its head while it sways, and steps off when it lays it down again.
	var ka = p.a.critter
	var kd = p.b.critter
	var inf := info(p.name)
	var b: Dictionary = inf.beats
	var s: Vector2 = kd.px() * kd.zoom * Vector2(kd.face_shown, 1)
	var feet := Vector2(kd.position.x, p.b.y)
	var stand: Vector2 = p.get_meta("stand", Vector2(ka.position.x, p.a.y))
	if not p.has_meta("stand"):
		p.set_meta("stand", stand)
	if f < 0:
		return
	var seat: Vector2 = feet + Vector2(inf.rider_fu[f][0], inf.rider_fu[f][1]) * s
	var snout: Vector2 = feet + Vector2(inf.snout_fu[f][0], inf.snout_fu[f][1]) * s
	var to := stand
	var board := Vector2(b.board[0], b.board[1])
	var alight := Vector2(b.alight[0], b.alight[1])
	if u >= board.x and u < board.y:
		var k := smoothstep(board.x, board.y, u)
		to = stand.lerp(snout, minf(1.0, k * 2.0)) if k < 0.5 else snout.lerp(seat, (k - 0.5) * 2.0)
	elif u >= board.y and u < alight.x:
		to = seat
	elif u >= alight.x and u < alight.y:
		var k := smoothstep(alight.x, alight.y, u)
		to = seat.lerp(snout, minf(1.0, k * 2.0)) if k < 0.5 else snout.lerp(stand, (k - 0.5) * 2.0)
	ka.position.x = to.x
	p.a.y = to.y
	var riding := u >= board.x + (board.y - board.x) * 0.5 and u < alight.x + (alight.y - alight.x) * 0.5
	ka.facing = kd.face_shown if riding else -kd.face_shown
	ka.want_facing = ka.facing
	if u >= (board.y + alight.x) * 0.5 and _once(p, "wave"):
		ka.act = ""
		ka.start_behaviour("hello", 0.8)            # a wave from up there
		ka.mode_left = INF


static func finish(p) -> void:
	# The props fade; the duckling follows the dragon off, the others go their ways (pairs.gd).
	give_back(p)
	if p.name == "dragon_ring":
		if is_instance_valid(p.a) and not p.has_meta("over"):
			# Ended early (one was picked up or popped): each shows itself again at once.
			p.a.critter.twin = ""
			p.a.critter.twin_back = false
		if is_instance_valid(p.a):
			p.a.centre_off = Vector2.ZERO
			var ka = p.a.critter
			ka.other = null
			ka.self_off = Vector2.ZERO
			ka.other_off = Vector2.ZERO
		if is_instance_valid(p.b):
			p.b.critter.unseen = false
		return
	for pr in p.get_meta("props", []):
		pr[3] = true
	if p.name == "dragon_follow" and is_instance_valid(p.a) and is_instance_valid(p.b):
		p.set_meta("same_way", p.b.critter.facing)


# --- Two dragons -----------------------------------------------------------
# One walks over to stand facing the other, a ring's width away, and turns
# to face it. Then the walker's window draws them both (dragon.gd
# _show_other: their far layers, the pearl, their near layers) from the
# twin clips: they lift off their clouds into the ring nose to tail, circle
# their pearl a few times, and (rarely) one nips the other's tail, for
# berries; then they settle back onto their clouds and go their ways. The
# other's own window draws nothing meanwhile. Where it really stands is a
# little off where the clips have it (the walker can stop only between
# hops): its picture starts there and slides into the ring as they lift.

const RING_LOOPS := 3
const NIP_CHANCE := 0.12
static var force_nip := false     # the Admin page's: the next ring ends in a nip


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
	var a: Dictionary = kd.clip_info("twin-liftA")
	var b: Dictionary = kd.clip_info("twin-liftB")
	return float(b.get("rest_at", 60.0)) - float(a.get("rest_at", -60.0))


static func _ring_setup(p) -> void:
	var kb = p.b.critter
	p.side = kb.face_shown                 # in front of it, where it looks
	p.gap = _ring_sep(kb) * kb.px() * kb.zoom
	p.length = 600.0                       # it ends itself (_ring)
	p.set_meta("dy", 0.0)
	p.set_meta("done", {})
	kb.want_facing = kb.facing


static func _ring_ready(p) -> bool:
	var ka = p.a.critter
	var kb = p.b.critter
	ka.want_facing = -p.side
	return ka.cur == "sit" and kb.cur == "sit" and not ka.catching_up() and not kb.catching_up() \
		and ka.face_shown == -p.side and kb.face_shown == p.side


static func _ring_act(p) -> void:
	var ka = p.a.critter
	var kb = p.b.critter
	ka.other = kb
	ka.twin = "twin-liftA"
	ka.twin_back = false
	ka.self_off = Vector2(-float(ka.clip_info("twin-liftA").get("rest_at", 0.0)), 0.0)
	p.set_meta("phase", "lift")
	p.set_meta("ring_t", 0.0)
	p.set_meta("nip", randf() < NIP_CHANCE or force_nip)
	force_nip = false


static func _ring(p, delta: float) -> bool:
	var ka = p.a.critter
	var kb = p.b.critter
	var on: bool = ka.cur.begins_with("twin")
	kb.unseen = on
	# Where the other really is against where the clips have it, in the walker's frame units.
	var s: float = ka.px() * ka.zoom
	var ideal: float = ka.position.x + ka.face_shown * _ring_sep(ka) * s
	var err := Vector2((kb.position.x - ideal) / s * ka.face_shown, (p.b.y - p.a.y) / s)
	var l := 1.0
	if ka.cur == "twin-liftA":
		l = clampf(float(ka._frame()) / maxf(1.0, ka._n("twin-liftA") - 1), 0.0, 1.0)
		l = l * l * (3.0 - 2.0 * l)
	ka.other_off = ka.self_off + err * (1.0 - l)
	# Its window is set over the ring, which is wider than a window round its feet has room for.
	p.a.centre_off = Vector2(ka.self_off.x * ka.face_shown * s, 0.0) if on else Vector2.ZERO   # the ring is ahead of it, towards the other
	var played: bool = ka.cur_t * float(ka.atlas.fps.get(ka.cur, 10.0)) >= ka._n(ka.cur) if on else false
	match str(p.get_meta("phase")):
		"lift":
			if ka.cur == "twin-liftA" and played:
				ka.twin = "twin-ring"
				p.set_meta("phase", "ring")
		"ring":
			if ka.cur == "twin-ring":
				p.set_meta("ring_t", float(p.get_meta("ring_t")) + delta)
				var loop: float = ka._n("twin-ring") / float(ka.atlas.fps["twin-ring"])
				if float(p.get_meta("ring_t")) >= loop * (RING_LOOPS - 1) - 0.05:
					if p.get_meta("nip") and ka.has_clip("twin-bite"):
						ka.twin = "twin-bite"
						p.set_meta("phase", "bite")
					else:
						_ring_down(p)
		"bite":
			if ka.cur == "twin-bite":
				# The moment of the nip (its fraction of the clip): berries, and a note.
				var nip: float = float(ka.clip_info("twin-bite").get("nip", 0.5))
				if ka.cur_t >= nip * ka._n("twin-bite") / float(ka.atlas.fps["twin-bite"]) and _once(p, "nipped"):
					p.set_meta("nipped", true)
				if played:
					_ring_down(p)
		"down":
			if ka.cur == "twin-liftA" and ka.cur_back and played:
				ka.twin = ""
				ka.twin_back = false
				p.set_meta("phase", "end")
		"end":
			if not ka.cur.begins_with("twin"):
				_ring_end(p)
				return false
	return true


static func _ring_down(p) -> void:
	var ka = p.a.critter
	ka.twin = "twin-liftA"
	ka.twin_back = true
	p.set_meta("phase", "down")


static func _ring_end(p) -> void:
	p.a.centre_off = Vector2.ZERO
	var ka = p.a.critter
	var kb = p.b.critter
	ka.other = null
	ka.self_off = Vector2.ZERO
	ka.other_off = Vector2.ZERO
	kb.unseen = false
	p.set_meta("over", true)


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
	holder.position = Vector2(p.a.critter.position.x - p.b.critter.position.x, p.a.y - p.b.y)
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
# [sprite, host, seconds since it came, fading, the prop's name]

static func _add_prop(p, prop: String, at_fu: Vector2) -> void:
	var pinfo: Dictionary = Dragon.info().get("props", {}).get(prop, {})
	var tex := Dragon.tex("props", prop)
	if pinfo.is_empty() or tex == null:
		return
	var kd = p.b.critter
	var ka = p.a.critter
	# The spot on the screen, then in the partner's track (its window follows its critter).
	var s: Vector2 = p.b.feet_on_screen() + Vector2(at_fu.x * kd.face_shown, at_fu.y) * kd.px() * kd.zoom
	var f: Vector2 = p.a.feet_on_screen()
	var spr := Sprite2D.new()
	spr.texture = tex
	spr.centered = false
	spr.region_enabled = true
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var holder := Node2D.new()
	holder.position = Vector2(ka.position.x + (s.x - f.x), ka.world.floor_y + (s.y - f.y))
	holder.scale = Vector2(kd.critter_scale * kd.zoom, kd.critter_scale * kd.zoom)
	var box: Array = pinfo.box
	spr.position = Vector2(box[0], box[1]) * kd.PART_SCALE
	holder.add_child(spr)
	holder.modulate.a = 0.0
	ka.get_parent().add_child(holder)
	var props: Array = p.get_meta("props")
	props.append([holder, prop, 0.0, false, -2])
	_show_frame(props[-1], 0)


static func _frame(p, i: int, k: int) -> void:
	# Prop i shows frame k; -1 its loop.
	var props: Array = p.get_meta("props")
	if i < props.size():
		props[i][4] = k


static func _tick_props(p, delta: float) -> void:
	for pr in p.get_meta("props", []):
		_tick_prop(pr, delta)


static func tick_left(props: Array, delta: float) -> Array:
	# Props of pairs that ended, fading; the ones still there.
	for pr in props:
		_tick_prop(pr, delta)
	return props.filter(func(pr): return is_instance_valid(pr[0]) and not pr[0].is_queued_for_deletion())


static func _tick_prop(pr: Array, delta: float) -> void:
	var holder: Node2D = pr[0]
	if not is_instance_valid(holder):
		return
	pr[2] += delta
	if pr[3]:
		holder.modulate.a -= delta / FADE
		if holder.modulate.a <= 0.0:
			holder.queue_free()
			return
	else:
		holder.modulate.a = minf(1.0, holder.modulate.a + delta / 0.25)
	var pinfo: Dictionary = Dragon.info().props[pr[1]]
	var k: int = pr[4]
	if k == -1:
		var loop: Array = pinfo.get("loop", [0, int(pinfo.frames) - 1])
		k = int(loop[0]) + int(pr[2] * float(pinfo.fps)) % (int(loop[1]) - int(loop[0]) + 1)
	elif k == -2:
		k = 0
	_show_frame(pr, k)


static func _show_frame(pr: Array, k: int) -> void:
	var holder: Node2D = pr[0]
	var pinfo: Dictionary = Dragon.info().props[pr[1]]
	var spr := holder.get_child(0) as Sprite2D
	var cell := Vector2(pinfo.cell[0], pinfo.cell[1])
	var cols := int(pinfo.cols)
	k = clampi(k, 0, int(pinfo.frames) - 1)
	spr.region_rect = Rect2(Vector2(k % cols, k / cols) * cell, cell)
	Dragon.tex("props", pr[1])   # drawn: keep its sheet
