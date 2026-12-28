extends SceneTree
## Headless checks for tickling: host.gd's Rub tells a rub (the pointer going
## back and forth over a critter) from a pass, and every species, once
## tickled, squirms with its eyes shut and mouth open, keeps going while the
## rubbing does, and then settles.
## Run: godot --headless --path godot --script res://tickle_test.gd

const Species := preload("res://species.gd")
const Host := preload("res://host.gd")

var fails := 0
var checks := 0
var world: Node


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func path(points: Array, dt := 1.0 / 60.0, steps := 8) -> bool:
	# Feeds a fresh Rub the pointer moving through points, `steps` frames
	# between each; true if it called it a rub at any point.
	var r := Host.Rub.new()
	var t := 0.0
	var hit := r.feed(t, points[0])
	for i in range(1, points.size()):
		for s in steps:
			t += dt
			hit = r.feed(t, points[i - 1].lerp(points[i], (s + 1.0) / steps)) or hit
	return hit


func _init() -> void:
	# --- The detector.
	Species.redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	var a := Vector2(100, 100)
	var b := Vector2(160, 100)
	check(not path([Vector2(0, 100), Vector2(300, 100)]), "passing straight over is not a rub")
	check(not path([a, b, a]), "over and back once (an overshoot) is not a rub")
	check(not path([a, b, a, b]), "over, back, over is not yet a rub")
	check(path([a, b, a, b, a]), "two back-and-forths side to side is a rub")
	check(path([Vector2(100, 80), Vector2(100, 130), Vector2(100, 80), Vector2(100, 130), Vector2(100, 80)]), "up and down counts too")
	check(not path([a, a + Vector2(6, 0), a, a + Vector2(6, 0), a, a + Vector2(6, 0), a]), "a jittery hand (under the span) is not a rub")
	check(not path([a, b, a, b, a], 1.0 / 60.0, 60), "rubbing very slowly (over WITHIN) is not a rub")
	var r := Host.Rub.new()
	r.feed(0.0, a)
	r.feed(0.1, b)
	r.feed(0.2, a)
	r.reset()
	check(not r.feed(0.3, b) and not r.feed(0.4, a), "leaving the critter starts the count again")

	# --- Every species.
	world = World.new()
	get_root().add_child(world)
	var dt := 1.0 / 60.0
	for id in Species.DATA:
		var c = Species.row(id)["script"].new()
		c.species = id
		c.idles = Species.row(id)["idles"]
		world.add_child(c)
		c.setup(world, 600.0, -1, "walk")
		c.entering = false
		c.vx = c.facing * c.cruise
		check(c.can_do("tickle"), "%s can be tickled" % id)
		c.tickle()
		check(c.act == "tickle" and absf(c.vx) < 0.01, "%s stops walking to giggle" % id)
		for i in 30:
			c.tick(dt)
		var p: Dictionary = c._base_params()
		c._behaviour_params(p)
		check(p.eyes_closed and p.mouth > 0.3, "%s squeezes its eyes shut and laughs" % id)
		var len0: float = c.act_len
		for i in 60:
			c.tickle()   # still being rubbed
			c.tick(dt)
		check(c.act == "tickle" and c.act_len > len0, "%s keeps giggling while rubbed" % id)
		for i in 240:
			c.tick(dt)
		check(c.act != "tickle", "%s settles once the rubbing stops" % id)
		c.go_to_sleep()
		c.tickle()
		check(c.act != "tickle", "%s asleep is left asleep" % id)
		c.queue_free()

	print("TICKLE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
