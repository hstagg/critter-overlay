extends SceneTree
## Critters keep out of the app's own window while you are busy in it.
##
## Every test player pressed a critter by mistake over the Settings window (a
## click on Shop popped the otter), and had one standing on the words they were
## reading. While the pointer is in the window (main.gd _make_way), a click goes
## through a critter to the page, and whoever stands over it walks out and waits
## beside it (host.gd "Out of the way").
##
## Critters placed as host.gd places them, in no real window. Checks, for every
## everyday species as it was and redrawn, and the dragon:
##   - over the window a click goes through it; before and after it is its own;
##   - it walks out within a few seconds and does not come back in for a minute;
##   - it walks at its own pace again, and once the pointer has gone it may go
##     anywhere again;
##   - a napping one gets up; one that was not in the way stays as it was;
##   - picked up, it is the player's.
## And where it waits: the nearer side with room, spread out, or half off the
## edge of the screen when the window fills it.
## Run: godot --headless --path godot --script res://out_of_way_test.gd

const Species := preload("res://species.gd")
const Host := preload("res://host.gd")
const Drawn := preload("res://critters/drawn.gd")

const SCREEN := Rect2(0, 0, 1920, 1040)
const OVER := Rect2(420, 160, 1080, 720)

var fails := 0
var checks := 0


class Game extends Node:
	# What host.gd asks of main.gd.
	var area := SCREEN
	var screen_rect := Rect2i(0, 0, 1920, 1080)
	var no_passthrough := true
	func note_throw() -> void:
		pass


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func drawings(sp: String) -> bool:
	# Whether its redrawn pictures are here, in either size.
	for s in ["2", "1.5"]:
		if FileAccess.file_exists("%s/%s/x%s/index.json" % [Drawn.DIR, sp, s]):
			Drawn.size = s
			return Drawn.have(sp)
	return false


func host_of(sp: String, script: GDScript, feet: Vector2, mode := "sit") -> Node:
	# Standing with its feet there, as host.gd's setup() builds it, less the window.
	var h = Host.new()
	h.main = Game.new()
	h.species = sp
	h.parked = true
	h.size = int(Host.WINDOW)
	h.spin = Node2D.new()
	h.spin.position = Vector2(h.size, h.size) * 0.5
	root.add_child(h.spin)
	h.track = Node2D.new()
	h.spin.add_child(h.track)
	h.world = Host.World.new()
	h.world.host = h
	h.spin.add_child(h.world)
	h.world.left_x = SCREEN.position.x + h.size * 0.3
	h.world.right_x = SCREEN.end.x - h.size * 0.3
	h.hand = Vector2(960, 200)     # the pointer: in the window, on none of them
	h.critter = script.new()
	h.critter.idles = Species.row(sp)["idles"]
	h.critter.species = sp
	h.track.add_child(h.critter)
	h.critter.setup(h.world, feet.x, 1, mode)
	h.y = feet.y
	h.kind = "roam"
	h.state = "live"
	h._place()
	return h


func gone(h: Node) -> void:
	h.spin.free()
	h.main.free()
	h.free()


func run(h: Node, s: float) -> void:
	for i in int(s * 60.0):
		h.tick(1.0 / 60.0)


func over(h: Node) -> bool:
	var b: Rect2 = h._critter_box()
	return Rect2(Vector2(h.at) + b.position, b.size).intersects(OVER)


func one(sp: String, script: GDScript, who: String, share := 0.0) -> void:
	var h = host_of(sp, script, Vector2(700, 600))
	run(h, 0.2)
	var middle: Vector2 = h._critter_box().get_center()
	check(over(h) and not h.hole_at(middle).has_area(), "%s: over the window with the pointer elsewhere, a click on it is its own" % who)
	var pace: float = h.critter.cruise
	h.keep_clear(OVER)
	check(h.hole_at(middle).has_point(middle), "%s: with the pointer in the window, a click goes through it" % who)
	h._aside_share = share
	var took := 0.0
	while took < 12.0 and over(h):
		run(h, 0.1)
		took += 0.1
	check(not over(h), "%s: it is out of the way within a few seconds (%.1f s, at %s)" % [who, took, h.feet_on_screen()])
	while took < 40.0 and h.critter.making_way:
		run(h, 0.1)
		took += 0.1
	print("  %s: %.1f s, waits at %d" % [who, took, h.feet_on_screen().x])
	check(h.feet_on_screen().x < OVER.position.x and h.feet_on_screen().x >= 0.0, "%s: on the nearer side, still on the screen" % who)
	check(is_equal_approx(h.critter.cruise, pace), "%s: and walks at its own pace again" % who)
	var back := 0
	for i in 60:
		run(h, 1.0)
		back += 1 if over(h) else 0
	check(back <= 4, "%s: it waits there (over the window %d s of 60)" % [who, back])
	h.keep_clear(Rect2())
	check(h.world.left_x > 0.0 and h.world.right_x < SCREEN.end.x and h._aside == INF and is_equal_approx(h.critter.cruise, pace), "%s: once the pointer has gone it goes where it likes" % who)
	gone(h)


func _initialize() -> void:
	# --- Where it waits.
	var wide := 100.0
	check(Host.beside(700, OVER, SCREEN, wide) == 370.0 and Host.beside(1200, OVER, SCREEN, wide) == 1550.0, "it waits beside the window, on its own side")
	check(Host.beside(700, OVER, SCREEN, wide, 1.0) == 50.0 and Host.beside(1200, OVER, SCREEN, wide, 1.0) == 1870.0, "a crowd spreads out as far as the screen goes")
	var left_edge := Rect2(20, 100, 1080, 720)
	check(Host.beside(200, left_edge, SCREEN, wide) == 1150.0, "with no room on its side it goes to the other")
	check(Host.beside(200, SCREEN, SCREEN, wide) == 0.0 and Host.beside(1700, SCREEN, SCREEN, wide) == 1920.0, "a window that fills the screen leaves it half off the edge")
	var second := Rect2(-1280, 0, 1280, 700)
	check(Host.beside(-1000, second.grow(-200), second, wide) == -1130.0, "the same on a screen left of the main one")

	# --- Every kind, as it was and redrawn.
	# Redrawn only where its drawings are: they are not in the repository.
	var skipped := []
	for sp in Species.DATA:
		if Species.is_special(sp) and sp != "dragon":
			continue
		one(sp, Species.row(sp)["script"], sp)
		var redrawn := "res://critters/%s_drawn.gd" % sp
		if sp != "dragon" and ResourceLoader.exists(redrawn) and load(redrawn) != Species.row(sp)["script"]:
			if drawings(sp):
				one(sp, load(redrawn), sp + " redrawn")
			else:
				skipped.append(sp)
	if not skipped.is_empty():
		print("SKIP redrawn, no drawings here: ", ", ".join(skipped))

	one("turtle", Species.row("turtle")["script"], "the slowest, sent the furthest", 1.0)

	# --- Asleep on the page.
	for script in [load("res://critters/kitten.gd")] + ([load("res://critters/kitten_drawn.gd")] if drawings("kitten") else []):
		var h = host_of("kitten", script, Vector2(1300, 600))
		h.critter.go_to_sleep()
		run(h, 4.0)
		h.keep_clear(OVER)
		run(h, 14.0)
		check(not over(h) and h.feet_on_screen().x > OVER.end.x, "one napping on the page gets up and goes to its side of it")
		gone(h)

	# --- The window dragged along: whoever waits keeps ahead of it, at its own pace again in the end.
	var pushed = host_of("kitten", load("res://critters/kitten.gd"), Vector2(1300, 600))
	var own: float = pushed.critter.cruise
	for i in 240:
		pushed.keep_clear(Rect2(OVER.position + Vector2(-300.0 + i, 0), OVER.size))
		pushed.tick(1.0 / 60.0)
	var last: Rect2 = pushed.clear_of
	run(pushed, 14.0)
	check(pushed.feet_on_screen().x > last.end.x and not pushed.critter.making_way and is_equal_approx(pushed.critter.cruise, own), "dragging the window along sends it no other way (at %s)" % pushed.feet_on_screen())
	gone(pushed)

	# --- Not in the way, and picked up.
	var far = host_of("kitten", load("res://critters/kitten.gd"), Vector2(150, 600))
	far.critter.mode_left = INF
	far.keep_clear(OVER)
	run(far, 5.0)
	check(is_equal_approx(far.critter.position.x, 150.0) and not far.critter.making_way, "one that is not in the way stays where it is")
	gone(far)
	var held = host_of("kitten", load("res://critters/kitten.gd"), Vector2(700, 600))
	var pace: float = held.critter.cruise
	held.keep_clear(OVER)
	run(held, 1.0)
	check(held.critter.making_way, "one on its way out ...")
	held._end_aside()
	check(not held.critter.making_way and is_equal_approx(held.critter.cruise, pace), "... picked up, stops being on its way")
	gone(held)

	# --- Its speed changed in Settings on the way.
	for there in [true, false]:
		var changed = host_of("kitten", load("res://critters/kitten.gd"), Vector2(700, 600))
		changed.keep_clear(OVER)
		run(changed, 1.0)
		check(changed.critter.making_way, "one on its way out, given another speed ...")
		changed.critter.cruise = 41.0   # as main.gd _personalise does
		if there:
			run(changed, 40.0)
		else:
			changed.keep_clear(Rect2())
		check(not changed.critter.making_way and is_equal_approx(changed.critter.cruise, 41.0), "... keeps that one (%.1f)" % changed.critter.cruise)
		gone(changed)

	print("OUT OF WAY TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
