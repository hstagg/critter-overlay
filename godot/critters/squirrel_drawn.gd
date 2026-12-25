extends "res://critters/drawn.gd"
## The squirrel, drawn: design/studio/squirrel_*.py. Its clips are in art/drawn/squirrel.
## Its walk is v2.0's dart and freeze: a burst of a few bounds, a dead stop to look, and off again. And now and then, sitting about,
## it finds the acorn it keeps in its tail, has a nibble and hides the rest.

var freeze_in := 3.0              # s of running before the next stop
var acorn_in := 40.0              # s before it thinks of its acorn


func _define() -> void:
	species = "squirrel"
	speed_range = Vector2(86.0, 104.0)     # it was drawn at 95 px a second
	super()


func tick(delta: float) -> void:
	acorn_in -= delta
	if cur == "walk":
		freeze_in -= delta
	super(delta)


func _next() -> String:
	if freeze_in <= 0.0 and strolling():
		todo = ["walk-stop", "freeze"]
		freeze_in = rng.randf_range(1.5, 4.0)
	return super()


func strolling() -> bool:
	# Between two bounds of a run to nowhere in particular.
	return cur == "walk" and mode == "walk" and act == "" and scene == "" and todo.is_empty() and goal == INF and wall.is_empty() and not entering and want_facing == facing


func _next_mode() -> void:
	if mode == "sit" and not standing and acorn_in <= 0.0 and can_start_behaviour():
		acorn_in = rng.randf_range(120.0, 240.0)
		start_behaviour("acorn", 3.5)
		todo = ["acorn-in", "acorn-turn"]
		return
	super()


func _plan_climb(h) -> void:
	# Getting onto the wall takes it some of the way up, so that much less is left to climb.
	var rise: float = info.clips["wall-on"].way.y * unit() if "wall-on" in todo else 0.0
	wall.feet.y -= rise
	super(h)
	wall.feet.y += rise
