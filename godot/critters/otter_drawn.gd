extends "res://critters/drawn.gd"
## The otter, drawn: design/studio/otter_*.py. Its clips are in art/drawn/otter.
## Its walk is v2.0's slide: every so often it breaks into a run, throws itself down and glides on its belly, and is up and
## walking again without a stop.

const SLIDE := ["lope-in", "slide-in", "slide", "slide", "slide-out"]

var slide_in := 4.0               # s of walking before the next one


func _define() -> void:
	species = "otter"
	speed_range = Vector2(46.0, 56.0)      # it was drawn at 50 px a second
	super()


func tick(delta: float) -> void:
	if cur == "walk":
		slide_in -= delta
	super(delta)


func _next() -> String:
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


func _plan_climb(h) -> void:
	# Getting onto the wall takes it some of the way up, so that much less is left to climb.
	var rise: float = info.clips["wall-on"].way.y * unit() if "wall-on" in todo else 0.0
	wall.feet.y -= rise
	super(h)
	wall.feet.y += rise
