extends "res://critters/sword_drawn.gd"
## The otter, drawn: design/studio/otter_*.py. Its clips are in art/drawn/otter.
## Its walk is v2.0's slide: every so often it breaks into a run, throws itself down and glides on its belly, and is up and
## walking again without a stop.
## And one roll on its back in three, it gets out its favourite pebble and juggles it.
## Two moves are nobody else's (design/studio/otter_river.py): `dive`, into a pool that opens at its paws and out of it again, and `nest`,
## of sticks and straw that it fetches and scrapes together, and then sleeps in. The pool, the nest and the water it shakes off are pieces of its art, laid under and
## over it as what it wears is (ALWAYS), each in its own clips and in no others.

const OWN := ["dive", "nest"]
const ROW := {"window": 410.0, "idles": ["stretch", "yawn", "sit_and_look", "nap", "wake_up", "groom", "ear_flick", "tail_swish", "sneeze", "shake_off",
	"look_at_cursor", "listen", "belly_roll", "dive", "nest"]}   # wide enough for the pool, all of which is in front of it
const ALWAYS := {"": ["pool", "spray", "nest"]}
const ROOM := {"dive": 410.0, "nest": 330.0}     # units in front of it that they take, of the screen or of what it stands on
const DRYING := ["sit-down", "sword-out", "guard-down", "sword-down", "shake_off"]      # the ways from the pool to the shake: with the toy sword, it lays that down first
const IN_NEST := ["settle", "nap", "wake"]        # it is still in it in these
const SPEEDS := {"march": 1.0}       # upright, with the toy sword
const SLIDE := ["lope-in", "slide-in", "slide", "slide-slow", "slide-out"]

var slide_in := 4.0               # s of walking before the next one
var rolls := 0
var nested := false                # asleep in the nest it made
var wet := false                   # just out of the pool: its next shake throws water off


func _define() -> void:
	species = "otter"
	speed_range = Vector2(46.0, 56.0)      # it was drawn at 50 px a second
	super()


func tick(delta: float) -> void:
	if cur == "walk":
		slide_in -= delta
	super(delta)


func _room_for(b: String) -> bool:
	return super(b) and _ahead(facing) >= ROOM.get(b, 0.0) * unit()


func _end_behaviour() -> void:
	var done := act
	super()
	match done:
		"nest":                # down in the middle of it, and asleep
			_go_loaf(rng.randf_range(20.0, 40.0))
			dozing = true
			nested = true
			todo = ["settle"]
		"dive":                # out, and it shakes the water off
			_go_sit()
			want_facing = facing       # it may have been about to walk off the other way: it would turn round first, and be dry
			wet = true
			todo = ["shake_off"]       # how it gets there is not said: no "sit-down", which one that holds the toy sword never does


func _start(c: String, t0: float) -> void:
	super(c, t0)
	nested = nested and c in IN_NEST
	wet = wet and c in DRYING


func _dress(w: Dictionary, c: Dictionary, f: int) -> void:
	if w.id == "pool" and cur != "dive" or w.id == "spray" and not (wet and cur == "shake_off") or w.id == "nest" and cur != "nest" and not nested:
		w.node.visible = false
		return
	super(w, c, f)
	if w.id == "nest":         # it is gone by the time it has woken up
		w.node.modulate.a = 1.0 - smoothstep(0.55, 0.95, cur_t / _len()) if cur == "wake" else 1.0


func _next() -> String:
	if cur == "belly_roll-in" and act == "belly_roll" and has_clip("pebble"):
		if rolls % 3 == 0:
			todo = ["pebble"]
		rolls += 1
	if slide_in <= 0.0 and strolling():
		var way := 0.0
		for c in SLIDE + ["walk", "walk-stop"]:
			way += info.clips[c].way.x * unit()
		if _ahead(facing) > way:
			todo = SLIDE.duplicate()
			slide_in = rng.randf_range(5.0, 10.0)
	return super()


func strolling() -> bool:
	# Between two strides of a walk to nowhere in particular.
	return cur == "walk" and mode == "walk" and act == "" and scene == "" and todo.is_empty() and goal == INF and wall.is_empty() and not entering and want_facing == facing
