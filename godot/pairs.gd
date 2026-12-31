extends RefCounted
## Pair interactions (v2.0's src/behaviours.py, the is_pair entries): two
## roaming critters near each other stop, face each other and do something
## together. One walks over to the other, they act, then go their ways.
##
##   sniff          one sniffs, the other looks at it
##   stare_contest  both stare; one gives in with an ear flick
##   play_bow       both bow, then one bounces
##   mutual_groom   both wash (a turtle or unicorn, with no wash, looks on)
##   sit_together   they settle down side by side for a short doze
##   kitten_tussle  two kittens crouch, wiggle and pounce (kittens only)
##   near_miss      a kitten stalks a rabbit, which bolts (kitten and rabbit)
##   splash_play    an otter and a duckling wash together
##   hedgehog_defence  a kitten comes close and the hedgehog curls into a ball
##   panda_snuggle  a panda and anyone settle and wash
##   bump           two walking straight at each other bump, hop and turn away
##   dragon_*       the dragon's, one with each kind (dragon_pairs.gd): it lights
##                  the panda a campfire, toasts the squirrel an acorn, rains on
##                  the otter, spins the rabbit candyfloss out of smoke, rolls
##                  about with the hedgehog, flies the unicorn round the sky,
##                  sends a smoke mouse for the kitten to hunt, is a river for
##                  the duckling to surf, gives the turtle a ride on its head,
##                  and hoards the golden kitten. The dragon does no other pairs.
##
## Settings > World > Pair interactions turns it all off; nothing starts while you are
## away or the critters are paused.
##
## `seen` tells the Behaviour Book (book.gd) of a scene played to its end, and
## of a bump; one cut short (a critter picked up, leaving, the pairs turned
## off) is not a sighting.

signal seen(name: String, a: Node, b: Node, p: RefCounted)

# name: [weight, seconds, cooldown, species a, species b, gap (px at zoom 1)]
# Empty species means any. The first critter is the one that walks over.
const PAIRS := {
	"sniff": [1.0, [0.8, 1.5], 25.0, [], [], 46.0],
	"stare_contest": [0.6, [2.0, 4.0], 60.0, [], [], 70.0],
	"play_bow": [0.7, [1.6, 2.0], 45.0, [], [], 72.0],
	"mutual_groom": [0.5, [3.2, 3.6], 60.0, [], [], 58.0],
	"sit_together": [0.6, [4.0, 7.0], 90.0, [], [], 56.0],
	"kitten_tussle": [1.0, [2.4, 3.2], 50.0, ["kitten"], ["kitten"], 96.0],
	"near_miss": [0.9, [2.4, 3.2], 60.0, ["kitten"], ["rabbit"], 110.0],
	"splash_play": [1.0, [2.0, 3.0], 45.0, ["otter"], ["duckling"], 60.0],
	"hedgehog_defence": [0.8, [2.0, 3.5], 60.0, ["hedgehog"], ["kitten"], 70.0],
	"panda_snuggle": [0.8, [3.0, 5.0], 90.0, ["panda"], [], 52.0],
	# The dragon's (dragon_pairs.gd sets how long and where the partner stands).
	"dragon_campfire": [1.0, [8.0, 8.0], 120.0, ["panda"], ["dragon"], 0.0],
	"dragon_acorn": [1.0, [8.0, 8.0], 120.0, ["squirrel"], ["dragon"], 0.0],
	"dragon_rain": [1.0, [8.0, 8.0], 120.0, ["otter"], ["dragon"], 0.0],
	"dragon_floss": [1.0, [8.0, 8.0], 120.0, ["rabbit"], ["dragon"], 0.0],
	"dragon_roll": [1.0, [8.0, 8.0], 120.0, ["hedgehog"], ["dragon"], 0.0],
	"dragon_aurora": [1.0, [8.0, 8.0], 120.0, ["unicorn"], ["dragon"], 0.0],
	"dragon_mouse": [1.0, [8.0, 8.0], 120.0, ["kitten"], ["dragon"], 0.0],
	"dragon_surf": [1.0, [8.0, 8.0], 120.0, ["duckling"], ["dragon"], 0.0],
	"dragon_ride": [1.0, [8.0, 8.0], 120.0, ["turtle"], ["dragon"], 0.0],
	"dragon_hoard": [1.0, [8.0, 8.0], 120.0, ["golden_kitten"], ["dragon"], 0.0],
	"dragon_ring": [1.0, [20.0, 20.0], 180.0, ["dragon"], ["dragon"], 0.0],
}
const DragonPairs := preload("res://dragon_pairs.gd")

signal nipped(p)   # two dragons in their ring, and one nipped the other's tail: berries (main.gd)
# The generic pairs a homemade critter may join, and what each side must be
# able to do (any one of): docs/custom-critters-build-plan.md P16. Pairs
# naming species stay theirs; bump (in _bumps) needs nothing.
const HOMEMADE := {
	"sniff": [["nose_twitch", "listen"], ["look_at_cursor"]],
	"stare_contest": [["look_at_cursor"], ["look_at_cursor"]],
	"play_bow": [["stretch"], ["stretch"]],
	"sit_together": [["nap"], ["nap"]],
}
# What they do once a scene is over, where walking off would be a poor end to it. Only the drawn critters (drawn.gd): they have
# the moves for it. [which one, s after the end, the move, whether it turns to the other for it]. A play bow ends in a chase, and the chase nose to nose (_chase).
const AFTER := {
	"near_miss": [["a", 0.0, "groom", false], ["b", 1.4, "stand_lookout", true]],      # "I meant to do that"; and from a safe distance it looks back
	"hedgehog_defence": [["b", 0.0, "listen", true], ["b", 2.0, "look_at_cursor", true]],      # it stays, wonders at what is opening in front of it, and watches it go
	"kitten_tussle": [["b", 0.0, "groom", false], ["a", 1.5, "groom", false], ["b", 3.5, "look_at_cursor", false]],     # one washes, and then the other has to: a glance across
}
const AFTER_LIMIT := 5.0          # s it may be late: then it has found something else to do
const CHASE := [1.7, 2.6, 0.6, 340.0]      # how much quicker, for how long (s), how often, and the room it needs (px at zoom 1)
const NEAR := 420.0               # px at zoom 1: close enough to notice each other
const ROW := 140.0                # and this close up or down the screen
const CHANCE := 0.12              # per close pair per second, times behaviour frequency
const APPROACH_LIMIT := 8.0       # s to walk over before giving up, at least: more for a long walk
const MAX_ACTIVE := 2
const Y_SPEED := 70.0             # px/s the walker drifts to its partner's level

var active := []                  # Pair
var props_left := []              # the dragon's props of pairs that ended, fading
var cool := {}                    # host instance id -> seconds until it may pair again
var bolts := []                   # [host, seconds left, cruise before]: a rabbit running off
var afters := []                  # [host, the other, s left, the move, whether it turns]: AFTER, still to come
var watching := []                # [host, the other]: its eyes follow the other one, for as long as it looks
var after := true                 # false in the book: a replay ends with its scene
var rng := RandomNumberGenerator.new()
var _acc := 0.0
var frequency := 1.0
var logs := true                  # false in the book (gui/book_stage.gd): a replay is not a meeting


class Pair:
	var name := ""
	var a: Node                   # walks over
	var b: Node
	var stage := "approach"       # approach | act
	var t := 0.0
	var length := 1.0
	var gap := 60.0
	var side := 1                 # which side of b that a stands: -1 left, +1 right
	var done := false
	var limit := 0.0              # s to walk over; set from the distance on the first step


func _init() -> void:
	rng.randomize()


func tick(delta: float, hosts: Array, zoom: float, enabled: bool) -> void:
	for k in cool.keys():
		cool[k] -= delta
		if cool[k] <= 0.0:
			cool.erase(k)
	for p in active.duplicate():
		_step(p, delta, zoom)
	if not props_left.is_empty():
		props_left = DragonPairs.tick_left(props_left, delta)
	for bo in bolts:
		bo[1] -= delta
		if bo[1] <= 0.0 and is_instance_valid(bo[0]):
			bo[0].critter.cruise = bo[2]
	bolts = bolts.filter(func(bo): return bo[1] > 0.0 and is_instance_valid(bo[0]))
	if not enabled:
		afters.clear()
		for p in active.duplicate():
			_finish(p)
		return
	_afters(delta, zoom)
	_watch()
	_acc += delta
	# Two drawn critters are watched every frame: their bump starts where they touch.
	_bumps(hosts.filter(func(h): return h.critter.has_method("pair_act")), zoom)
	if _acc < 1.0:
		return
	_acc = 0.0
	_bumps(hosts, zoom)
	if active.size() < MAX_ACTIVE:
		_look_for_pairs(hosts, zoom)


static func _free(h) -> bool:
	return h.kind == "roam" and h.state == "live" and not h.leaving and not h.critter.entering \
		and h.critter.can_start_behaviour() and h.critter.mode in ["sit", "walk"]


func _ok(h) -> bool:
	return _free(h) and not cool.has(h.get_instance_id())


func _look_for_pairs(hosts: Array, zoom: float) -> void:
	var free := hosts.filter(func(h): return _ok(h))
	for i in free.size():
		for j in range(i + 1, free.size()):
			var x = free[i]
			var y = free[j]
			if absf(x.critter.position.x - y.critter.position.x) > NEAR * zoom or absf(x.y - y.y) > ROW * zoom:
				continue
			if rng.randf() > CHANCE * frequency:
				continue
			var pick := _pick(x.species, y.species, x.critter.idles, y.critter.idles)
			if pick.is_empty():
				continue
			if DragonPairs.has(pick[0]) and not DragonPairs.fits(pick[0], x if pick[1] else y):
				continue   # beside an edge of the screen: it comes when there is room
			if pick[1]:
				_start(pick[0], y, x, zoom)
			else:
				_start(pick[0], x, y, zoom)
			return


func _pick(sa: String, sb: String, ia := [], ib := []) -> Array:
	# [name, swapped] weighted among the interactions these two can do. With
	# a homemade critter (ia, ib: each one's idles), only HOMEMADE pairs whose
	# needs each side meets.
	var names := []
	var weights := []
	var swaps := []
	var total := 0.0
	var homemade := sa.begins_with("custom:") or sb.begins_with("custom:")
	var dragon := sa == "dragon" or sb == "dragon"
	var can := func(idles: Array, any: Array) -> bool:
		return any.any(func(b): return b in idles or b == "nap")
	for n in PAIRS:
		var d: Array = PAIRS[n]
		var fits_ab: bool = (d[3].is_empty() or sa in d[3]) and (d[4].is_empty() or sb in d[4])
		var fits_ba: bool = (d[3].is_empty() or sb in d[3]) and (d[4].is_empty() or sa in d[4])
		if homemade:
			if not HOMEMADE.has(n):
				continue
			var need: Array = HOMEMADE[n]
			fits_ab = fits_ab and can.call(ia, need[0]) and can.call(ib, need[1])
			fits_ba = fits_ba and can.call(ib, need[0]) and can.call(ia, need[1])
		if not (fits_ab or fits_ba):
			continue
		if dragon and not ("dragon" in d[3] or "dragon" in d[4]):
			continue   # the dragon does its own pairs only
		if n == "mutual_groom" and not ia.is_empty() and not ib.is_empty() and not ("groom" in ia or "groom" in ib):
			continue   # a turtle and a unicorn: nobody would be washing
		names.append(n)
		weights.append(d[0])
		swaps.append(not fits_ab)
		total += d[0]
	if names.is_empty():
		return []
	var r := rng.randf() * total
	for i in names.size():
		r -= weights[i]
		if r <= 0.0:
			return [names[i], swaps[i]]
	return [names[-1], swaps[-1]]


func _start(name: String, a, b, zoom: float) -> void:
	var p := Pair.new()
	p.name = name
	p.a = a
	p.b = b
	var d: Array = PAIRS[name]
	p.length = rng.randf_range(d[1][0], d[1][1])
	p.gap = d[5] * zoom
	p.side = 1 if a.critter.position.x > b.critter.position.x else -1
	if DragonPairs.has(name):
		DragonPairs.setup(p)
		p.set_meta("script", DragonPairs.script_of(name))
	for h in [a, b]:
		h.critter.paired = true
		h.critter.act = ""
		h.critter.act_pending = ""
	# The partner waits, facing the one coming over; that one walks.
	b.critter._go_sit()
	b.critter.mode_left = INF
	b.critter.want_facing = p.side if not DragonPairs.has(name) else b.critter.facing
	a.critter._go_walk()
	a.critter.mode_left = INF
	for h in [a, b]:
		if h.critter.has_method("pair_setup"):
			h.critter.pair_setup(p)   # a drawn critter's half says how far apart and how long (drawn.gd)
	active.append(p)
	if logs:
		print("PAIR start ", name, " ", a.species, " to ", b.species)


func _step(p: Pair, delta: float, zoom: float) -> void:
	if p.done:
		return
	var a = p.a
	var b = p.b
	if not is_instance_valid(a) or not is_instance_valid(b) or a.state != "live" or b.state != "live" or a.leaving or b.leaving:
		_finish(p)
		return
	p.t += delta
	var ka = a.critter
	var kb = b.critter
	if p.stage == "approach":
		var target: float = clampf(kb.position.x + p.side * p.gap, a.world.left_x, a.world.right_x)
		var to_y: float = b.y + float(p.get_meta("dy", 0.0))
		var dx: float = target - ka.position.x
		if p.limit <= 0.0:
			# Time to walk the gap at its own pace, and a little more: a slow
			# critter far away used to give up halfway (soak finding 5).
			p.limit = clampf(absf(dx) / maxf(ka.cruise, 10.0) + 3.0, APPROACH_LIMIT, 25.0)
			if DragonPairs.has(p.name):
				p.limit += 6.0   # the dragon lands first
			if ka.has_method("head_for"):
				p.limit += 6.0   # a drawn critter gets up, turns and stops in its own time
			if p.name == "dragon_ring":
				p.limit += 14.0  # and one walking over rises, stops only between hops, turns to face, and lands
		a.y = move_toward(a.y, to_y, Y_SPEED * zoom * delta)
		ka.mode_left = INF
		if ka.has_method("head_for") and not ka.head_for(target, -p.side):
			pass   # a drawn critter walks there and stops by itself
		elif absf(dx) > DragonPairs.reach(p, zoom) and not ka.has_method("head_for"):
			if ka.mode != "walk":
				ka._go_walk()
				ka.mode_left = INF
			ka.want_facing = 1 if dx > 0.0 else -1
		elif absf(a.y - to_y) < 4.0 * zoom and absf(ka.vx) < 6.0 and (not DragonPairs.has(p.name) or DragonPairs.ready(p)) \
				and [ka, kb].all(func(k): return not k.has_method("pair_ready") or k.pair_ready(p)):
			_act(p)
			for k in [ka, kb]:
				if k.has_method("pair_act"):
					k.pair_act(p)   # a drawn critter plays its own half, in place of those moves
		elif not ka.has_method("head_for"):
			ka.want_facing = -p.side   # arrived: face the partner, stop
			if ka.mode == "walk":
				ka._go_sit()
				ka.mode_left = INF
		if p.t > p.limit:
			_finish(p)
		return
	# Acting.
	if DragonPairs.has(p.name):
		var was := Vector2(ka.position.x, a.y)
		if not DragonPairs.step(p, delta):
			p.t -= delta   # the dragon is still landing: its clip, and the pair's time, start after
		elif ka.has_method("pair_act"):
			ka.carry(p, was)        # where its own part has it, if that is drawn
			if not p.has_meta("begun"):
				p.set_meta("begun", true)
				ka.pair_act(p)      # and that starts as the dragon's does
		if p.get_meta("nipped", false) and not p.has_meta("paid"):
			p.set_meta("paid", true)
			nipped.emit(p)
		if p.has_meta("ended"):
			_finish(p)
			return
	match p.name:
		"near_miss":
			# The rabbit bolts just before the pounce lands.
			if not p.get_meta("bolted", false) and p.t > p.get_meta("bolt", p.length * 0.6):
				p.set_meta("bolted", true)
				kb.act = ""
				kb.poke()
				kb.paired = false
				kb._go_walk()
				kb.mode_left = 4.0
				kb.want_facing = -p.side
				bolts.append([b, 3.0, kb.cruise])
				kb.cruise *= 2.2
		"kitten_tussle", "play_bow":
			if not p.get_meta("bounced", false) and p.t > p.length * 0.85:
				p.set_meta("bounced", true)
				ka.poke()
				if p.name == "kitten_tussle":
					kb.poke()
	if p.t >= p.length:
		_finish(p)


func _act(p: Pair) -> void:
	if logs:
		print("PAIR act ", p.name)
	p.stage = "act"
	p.t = 0.0
	var ka = p.a.critter
	var kb = p.b.critter
	if DragonPairs.has(p.name):
		DragonPairs.act(p)   # the dragon keeps the way it faces
		return
	ka.facing = -p.side
	ka.want_facing = -p.side
	kb.facing = p.side
	kb.want_facing = p.side
	var heads := func(h) -> Vector2: return h.feet_on_screen() - Vector2(0, h.critter.head_height * h.zoom)
	match p.name:
		"sniff":
			ka.start_behaviour("nose_twitch" if ka.can_do("nose_twitch") else "listen", p.length)
			p.b.world.look_at = heads.call(p.a)
			kb.start_behaviour("look_at_cursor", p.length)
		"stare_contest":
			p.a.world.look_at = heads.call(p.b)
			p.b.world.look_at = heads.call(p.a)
			ka.start_behaviour("look_at_cursor", p.length)
			kb.start_behaviour("look_at_cursor", p.length)
		"play_bow":
			# Only a critter that can stretch bows; one that can't sits and looks.
			ka.start_behaviour("stretch" if ka.can_do("stretch") else "sit_and_look", p.length)
			kb.start_behaviour("stretch" if kb.can_do("stretch") else "sit_and_look", p.length)
		"mutual_groom", "splash_play", "panda_snuggle":
			# Each grooms if it can; one without groom art (the turtle, the
			# unicorn) looks fondly at the other instead.
			for side in [[ka, p.a, p.b], [kb, p.b, p.a]]:
				if side[0].can_do("groom"):
					side[0].start_behaviour("groom", p.length)
				else:
					side[1].world.look_at = heads.call(side[2])
					side[0].start_behaviour("look_at_cursor", p.length)
		"sit_together":
			ka._go_loaf(p.length)
			kb._go_loaf(p.length)
		"kitten_tussle":
			ka.start_behaviour("hunt", p.length)
			kb.start_behaviour("hunt", p.length)
		"near_miss":
			ka.start_behaviour("hunt", p.length)
			p.b.world.look_at = heads.call(p.a)
			kb.start_behaviour("look_at_cursor", p.length)
		"hedgehog_defence":
			# The kitten comes close and the hedgehog rolls up; the kitten
			# listens, puzzled.
			ka.start_behaviour("ball_up" if ka.can_do("ball_up") else "sit_and_look", p.length)
			kb.start_behaviour("listen", p.length)


func part(h) -> void:
	# A stroke ends its scene for two, as picking it up does: people stroke one
	# that sits still, and one sitting with a friend took no notice. A scene
	# with the dragon plays on, and one asleep is left asleep.
	if h.critter.mode == "loaf":
		return
	for p in active.duplicate():
		if h in [p.a, p.b] and not DragonPairs.has(p.name):
			_finish(p)


func _finish(p: Pair) -> void:
	if p.done:
		return
	p.done = true
	active.erase(p)
	if logs:
		print("PAIR end ", p.name, " (", p.stage, ")")
	var whole: bool = p.stage == "act" and (p.t >= p.length or p.has_meta("ended") or p.get_meta("over", false) is bool and p.get_meta("over", false))
	if DragonPairs.has(p.name):
		DragonPairs.finish(p)
		props_left.append_array(p.get_meta("props", []))
	var more: Array = AFTER.get(p.name, []) if whole and after and [p.a, p.b].all(func(h): return is_instance_valid(h) and h.critter.has_method("afterwards")) else []
	var cd: float = PAIRS[p.name][2]
	for h in [p.a, p.b]:
		if not is_instance_valid(h):
			continue
		cool[h.get_instance_id()] = cd
		h.world.look_at = Vector2.INF
		var k = h.critter
		if not k.paired:
			continue
		k.paired = false
		if p.stage == "act" and p.name == "stare_contest" and h == p.b and k.can_do("ear_flick"):
			k.act = ""
			k.start_behaviour("ear_flick", 0.4)   # the one that gives in
			k.act_paired = true                   # still the contest, not a page of its own
		var away: int = p.side if h == p.a else -p.side
		if p.has_meta("same_way"):
			away = p.get_meta("same_way")   # the duckling follows the dragon off
		var stays := more.filter(func(m): return m[0] == ("a" if h == p.a else "b") and (m[1] == 0.0 or not m[3]))
		if not stays.is_empty():
			k.stand_by()                    # it has not finished here
			k.mode_left = stays[-1][1] + 1.0
			continue
		if k.mode == "loaf":
			k._wake()
		elif k.act == "" and k.mode in ["sit", "walk", "act"]:
			# Go separate ways.
			k._go_walk()
		k.want_facing = away
	for m in more:
		afters.append([p.a, p.b, m[1], m[2], m[3]] if m[0] == "a" else [p.b, p.a, m[1], m[2], m[3]])
	if whole and after and p.name == "play_bow" and _room_to_chase(p):
		_chase(p)
	if whole and is_instance_valid(p.a) and is_instance_valid(p.b):
		seen.emit(p.name, p.a, p.b, p)


func _watch() -> void:
	for w in watching.duplicate():
		var there: bool = w.all(func(h): return is_instance_valid(h) and h.state == "live")
		if there and w[0].critter.act == "look_at_cursor" and not w[0].critter.paired:
			w[0].world.look_at = w[1].feet_on_screen() - Vector2(0, w[1].critter.head_height * w[1].zoom)
			continue
		watching.erase(w)
		if is_instance_valid(w[0]) and not w[0].critter.paired:
			w[0].world.look_at = Vector2.INF


func _afters(delta: float, zoom: float) -> void:
	for m in afters.duplicate():
		m[2] -= delta
		var gone: bool = [m[0], m[1]].any(func(h): return not is_instance_valid(h) or h.state != "live" or h.leaving)
		if m[2] <= 0.0 and m[3] == "" and not gone:
			afters.erase(m)
			_run(m[0], m[1].critter.want_facing, m[4])
		elif m[2] <= 0.0 and m[3] == "sniff" and not gone and _free(m[0]) and _free(m[1]):
			afters.erase(m)
			_start("sniff", m[0], m[1], zoom)       # caught: it stops, turns round, and the other trots up to it
		elif gone or m[2] < -AFTER_LIMIT or (m[2] <= 0.0 and m[3] != "sniff" and m[0].critter.afterwards(m[3], signi(int(m[1].critter.position.x - m[0].critter.position.x)) if m[4] else 0)):
			afters.erase(m)
			if m[3] == "look_at_cursor" and not gone and m[0].critter.act == m[3]:
				watching.append([m[0], m[1]])


func _room_to_chase(p: Pair) -> bool:
	if not [p.a, p.b].all(func(h): return is_instance_valid(h) and h.critter.has_method("afterwards")):
		return false
	var x: float = p.a.critter.position.x
	var room: float = p.a.world.right_x - x if p.side > 0 else x - p.a.world.left_x
	return room > CHASE[3] * p.a.critter.zoom and rng.randf() < CHASE[2]


func _chase(p: Pair) -> void:
	# The one that came over is off, away from the other, which goes after it: a moment later, and no quicker, or it would run into its tail.
	var fast: float = p.a.critter.cruise * CHASE[0]
	_run(p.a, p.side, fast)
	p.b.critter.stand_by()
	p.b.critter.want_facing = p.side
	afters.append([p.b, p.a, 0.9, "", fast])
	afters.append([p.b, p.a, CHASE[1] + 0.1, "sniff", false])


func _run(h, way: int, fast: float) -> void:
	var k = h.critter
	if k.held or k.act != "" or not k.mode in ["sit", "walk"]:
		return
	bolts.append([h, CHASE[1], k.cruise])
	k.cruise = minf(k.cruise * CHASE[0], fast)
	k._go_walk()
	k.mode_left = CHASE[1]
	k.want_facing = way


func _bumps(hosts: Array, zoom: float) -> void:
	# Two walking straight at each other, close: bump, hop back, turn away.
	var walkers := hosts.filter(func(h): return _ok(h) and h.critter.mode == "walk")
	for i in walkers.size():
		for j in range(i + 1, walkers.size()):
			var x = walkers[i]
			var y = walkers[j]
			var dx: float = y.critter.position.x - x.critter.position.x
			var near := 94.0 if x.critter.has_method("pair_act") and y.critter.has_method("pair_act") else 64.0   # drawn ones touch noses there
			if absf(dx) > near * zoom or absf(x.y - y.y) > 24.0 * zoom:
				continue
			if x.critter.facing != signi(int(dx)) or y.critter.facing != -signi(int(dx)):
				continue
			if logs:
				print("PAIR bump ", x.species, " ", y.species)
			for h in [x, y]:
				var k = h.critter
				k._kick_squash(-1.5)
				k.poke()
				k.want_facing = -k.facing
				cool[h.get_instance_id()] = 10.0
			seen.emit("bump", x, y, null)
			return
