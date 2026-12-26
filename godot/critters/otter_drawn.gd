extends "res://critters/sword_drawn.gd"
## The otter, drawn: design/studio/otter_*.py. Its clips are in art/drawn/otter.
## Its walk is v2.0's slide: every so often it breaks into a run, throws itself down and glides on its belly, and is up and
## walking again without a stop.
## And one roll on its back in three, it gets out its favourite pebble and juggles it.

const ROW := {"window": 300.0}   # a tall hat, at the top of a jump for joy
const SPEEDS := {"march": 1.0}       # upright, with the toy sword
const SLIDE := ["lope-in", "slide-in", "slide", "slide", "slide-out"]

var slide_in := 4.0               # s of walking before the next one
var rolls := 0


func _define() -> void:
	species = "otter"
	speed_range = Vector2(46.0, 56.0)      # it was drawn at 50 px a second
	super()


func tick(delta: float) -> void:
	if cur == "walk":
		slide_in -= delta
	super(delta)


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
