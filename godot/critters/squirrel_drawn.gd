extends "res://critters/drawn.gd"
## The squirrel, drawn: design/studio/squirrel_*.py. Its clips are in art/drawn/squirrel.
## Its walk is v2.0's dart and freeze: a burst of a few bounds, a dead stop to look, and off again.

var freeze_in := 3.0              # s of running before the next one


func _define() -> void:
	species = "squirrel"
	shape = "squirrel"
	speed_range = Vector2(86.0, 104.0)     # it was drawn at 95 px a second
	super()


func tick(delta: float) -> void:
	if cur == "walk":
		freeze_in -= delta
	super(delta)


func _next() -> String:
	if freeze_in <= 0.0 and cur == "walk" and mode == "walk" and act == "" and scene == "" and todo.is_empty() and goal == INF and wall.is_empty() and not entering and want_facing == facing:
		todo = ["walk-stop", "freeze"]
		freeze_in = rng.randf_range(1.5, 4.0)
	return super()
