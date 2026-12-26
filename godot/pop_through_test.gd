extends SceneTree
## A popped critter's window lets clicks through.
##
## A critter's window takes clicks only on the critter: anywhere else there
## is a hole in it under the pointer (region.gd), and the click lands on
## whatever is below. A popped critter's window stays for POP_TIME while its
## sparkles fly, and for that time it had no hole at all: the whole window,
## 240 px across with nothing to see in it but sparkles, took every click and
## did nothing with it. So a second critter under it could not be popped
## until the sparkles were gone: two in a pile, double-clicked, lost one pop,
## and so did two neighbours popped one after the other (reported by the
## developer, 2026-12-10). Nor did a click reach the desktop or another app.
## Now the hole is under the pointer wherever it is over a popped critter's
## window.
##
## A critter placed as host.gd places it, asked where the hole is
## (Host.hole_at). Checks:
##   - a live critter takes a click on its body, and lets one through beside it;
##   - a popped one lets a click through where it was clicked, and everywhere
##     else in its window, and the click-through shape Windows is given leaves
##     the pointer's place out;
##   - no hole for a pointer off the window;
##   - host.gd gives Windows the hole that hole_at works out.
## Run: godot --headless --path godot --script res://pop_through_test.gd

const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")
const Host := preload("res://host.gd")
const Region := preload("res://region.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func host_of(sp: String) -> Node:
	# A critter sitting in a window as host.gd's setup() builds one, without
	# the window itself.
	var h = Host.new()
	h.size = int(Host.WINDOW)
	h.spin = Node2D.new()
	h.spin.position = Vector2(h.size, h.size) * 0.5
	root.add_child(h.spin)
	h.track = Node2D.new()
	h.spin.add_child(h.track)
	var world := CritterView.Floor.new()
	h.spin.add_child(world)
	var c = Species.row(sp)["script"].new()
	c.idles = Species.row(sp)["idles"]
	c.species = sp
	h.track.add_child(c)
	c.setup(world, 0.0, 1, "sit")
	c.mode_left = INF
	for i in 4:
		c.tick(1.0 / 60.0)
	h.track.position = Vector2(-c.position.x, Host.FOOT_DROP)
	h.critter = c
	return h


func through(h: Node, m: Vector2) -> bool:
	# Whether a click at m goes through the window: the pointer's place is
	# left out of the shape Windows is given.
	var hole: Rect2 = h.hole_at(m)
	return hole.has_point(m) and not Region.inside_even_odd(Region.polygon(Vector2(h.size, h.size), hole), m + Vector2(0.5, 0.5))


func _initialize() -> void:
	var missed := 0
	var points := 0
	for sp in ["kitten", "panda", "turtle"]:
		var h = host_of(sp)
		var body: Vector2 = h._critter_box().get_center()
		var beside := Vector2(6, 6)
		check(Rect2(Vector2.ZERO, Vector2(h.size, h.size)).has_point(body), "%s: its body is in its window (%s)" % [sp, body])

		h.state = "live"
		check(not h.hole_at(body).has_area(), "%s live: a click on its body is its own" % sp)
		check(through(h, beside), "%s live: a click beside it goes through" % sp)

		h.state = "popping"
		check(through(h, body), "%s popped: a click where it was goes through (hole %s)" % [sp, h.hole_at(body)])
		for x in range(1, h.size, 8):
			for y in range(1, h.size, 8):
				points += 1
				if not through(h, Vector2(x, y)):
					missed += 1
		for off in [Vector2(-5, 100), Vector2(100, -5), Vector2(h.size + 5, 100), Vector2(100, h.size + 5)]:
			check(not h.hole_at(off).has_area(), "%s popped: no hole for a pointer off the window (%s)" % [sp, off])
		h.spin.free()
		h.free()

	# Two dragons in their ring are drawn up in the sky, both in one window, and stand where they set off from: a click
	# there is not theirs.
	var d = host_of("dragon")
	d.state = "live"
	var stood: Vector2 = d._critter_box().get_center()
	check(not d.hole_at(stood).has_area(), "a dragon at rest takes a click on its body")
	d.critter.twin = "twin-ring"
	check(through(d, stood), "in the ring, a click where it stood goes through")
	d.critter.twin = ""
	d.critter.unseen = true
	check(through(d, stood), "and so for the one the other draws")

	# A critter lent to the dragon's window is clicked where it is drawn, by a pointer told in its own window.
	var lent = host_of("hedgehog")
	lent.state = "live"
	lent.win = Window.new()
	lent.win.position = Vector2i(300, 200)
	root.add_child(lent.win)
	lent.spin.reparent(lent.win, false)
	var own: Rect2 = lent._critter_box()
	var dragons := Window.new()
	dragons.position = Vector2i(250, 160)
	root.add_child(dragons)
	var holder := Node2D.new()
	holder.position = lent.spin.position + Vector2(50, 40)   # where it stands on the screen, in that window
	dragons.add_child(holder)
	lent.track.reparent(holder, false)
	await process_frame   # in the tree, so it knows its window
	check(lent._critter_box().position.distance_to(own.position) < 0.01, "lent to the dragon's window, its box stays where it is drawn (%s, was %s)" % [lent._critter_box(), own])
	lent.win = null

	check(missed == 0, "a popped critter's window lets a click through everywhere: %d of %d points did not" % [missed, points])

	var src := FileAccess.get_file_as_string("res://host.gd")
	check(src.count("var hole := hole_at(Vector2(DisplayServer.mouse_get_position() - at))") == 1,
		"host.gd gives Windows the hole that hole_at works out")

	print("pop-through test: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
