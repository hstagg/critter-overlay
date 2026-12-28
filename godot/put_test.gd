extends "res://out_of_way_test.gd"
## A critter stays where you put it (host.gd "Out of the way").
##
## Three test players of three, a report open on the screen, dragged one off
## the words they were reading and found it back on them minutes later. Picked
## up, carried and let go with a real press and release, for every everyday
## species as it was and redrawn, and the dragon:
##   - one put down is still there ten minutes later;
##   - taken elsewhere (by a friend, a bump, the app's window) it walks back;
##   - one that is thrown, and one nobody has touched, go where they like;
##   - picked up again it is free, and put where it is put next;
##   - the end of its visit takes it off the screen as ever.
## Run: godot --headless --path godot --script res://put_test.gd

const AT := Vector2(1700, 500)


func press(h: Node, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.position = h._critter_box().get_center()
	h._on_input(e)


func carry(h: Node, to: Vector2, speed := 0.0) -> void:
	# Picked up, its feet brought to `to`, and let go: with a still hand, or moving at `speed` px/s to the left.
	h.hand = Vector2(h.at) + h._critter_box().get_center()
	h.hand_down = true
	press(h, true)
	for i in 30:
		h.hand_t += 1.0 / 60.0
		h.hand += Vector2(4, 0) if i < 5 else Vector2.ZERO
		h.tick(1.0 / 60.0)
	h.hand += to - h.foot
	for i in 20:
		h.hand_t += 1.0 / 60.0
		h.hand += Vector2(-speed / 60.0, 0)
		h.tick(1.0 / 60.0)
	h.hand_down = false
	press(h, false)
	h.spin_v = 0.0   # nor dizzy after: there is no window here for its stars
	h.hand = Vector2(960, 60)
	run(h, 8.0)


func farthest(h: Node, from: Vector2, minutes: float) -> float:
	var far := 0.0
	for i in int(minutes * 60.0 * 20.0):   # twenty frames a second: enough for walking about
		h.tick(0.05)
		far = maxf(far, h.feet_on_screen().distance_to(from))
	return far


func stays(sp: String, script: GDScript, who: String) -> void:
	var h = host_of(sp, script, Vector2(700, 600))
	run(h, 0.2)
	var pace: float = h.critter.cruise
	carry(h, AT)
	check(h.state == "live" and h.put.distance_to(AT) < 60.0, "%s: put down, it is where it was put (%s)" % [who, h.put])
	var spot: Vector2 = h.put
	var far := farthest(h, spot, 10.0)
	print("  %s: at most %.0f px from its spot in ten minutes" % [who, far])
	check(far < 160.0, "%s: and is there for ten minutes (%.0f px away at most)" % [who, far])
	check(is_equal_approx(h.critter.cruise, pace), "%s: at its own pace" % who)
	gone(h)


func _initialize() -> void:
	seed(5)
	for sp in Species.DATA:
		if Species.is_special(sp) and sp != "dragon":
			continue
		stays(sp, Species.row(sp)["script"], sp)
		var redrawn := "res://critters/%s_drawn.gd" % sp
		if sp != "dragon" and ResourceLoader.exists(redrawn) and load(redrawn) != Species.row(sp)["script"] and drawings(sp):
			stays(sp, load(redrawn), sp + " redrawn")

	var kitten: GDScript = load("res://critters/kitten.gd")
	# --- Nobody has touched it.
	var free = host_of("kitten", kitten, AT)
	check(farthest(free, AT, 10.0) > 300.0, "one nobody has put anywhere goes where it likes")
	gone(free)

	# --- Taken elsewhere.
	var h = host_of("kitten", kitten, Vector2(700, 600))
	carry(h, AT)
	var spot: Vector2 = h.put
	h.critter.position.x = 900.0
	h.y = 700.0
	run(h, 60.0)
	check(h.feet_on_screen().distance_to(spot) < 80.0, "taken elsewhere, it walks back (%s)" % h.feet_on_screen())
	check(not h.critter.making_way and h._aside == INF and h.world.right_x < SCREEN.end.x, "and is done walking there")
	h.knock(Vector2(-900, 0))
	run(h, 4.0)
	check(h.feet_on_screen().distance_to(spot) > 100.0, "knocked, it goes")
	run(h, 90.0)
	check(h.feet_on_screen().distance_to(spot) < 80.0, "... and comes back")
	var slid := 0.0        # the most it went up or down in a second without walking
	h.y = spot.y + 350.0
	run(h, 0.05)           # moved by the test, not by itself
	for i in 240:
		var from: Vector2 = h.feet_on_screen()
		run(h, 0.5)
		var by: Vector2 = h.feet_on_screen() - from
		if absf(by.x) < 1.0:
			slid = maxf(slid, absf(by.y))
	check(h.feet_on_screen().distance_to(spot) < 80.0, "moved straight down, it comes back up (%s)" % h.feet_on_screen())
	check(slid < 45.0, "... walking, not sliding (%.0f px)" % slid)

	# --- At the very edges, past where a walk goes: taken off, it comes back
	# and stops, and does not pace up and down for ever.
	for at: Vector2 in [Vector2(960, 60), Vector2(20, 60), Vector2(1900, 60), Vector2(20, 600), Vector2(1900, 600), Vector2(20, 1035), Vector2(1900, 1035)]:
		carry(h, at)
		spot = h.put
		h.critter.position.x = 960.0 + (200.0 if at.x < 960.0 else -200.0)
		h.y = 420.0
		run(h, 90.0)
		var walked := 0.0
		for i in 2400:
			var was: Vector2 = h.feet_on_screen()
			h.tick(0.05)
			walked += h.feet_on_screen().distance_to(was)
		check(h.feet_on_screen().distance_to(spot) < 80.0 and walked < 400.0,
			"put at %s: back there, and still (%s, %.0f px walked in two minutes)" % [spot, h.feet_on_screen(), walked])

	# --- Put down in the app's own window: out of the way of it, back once the pointer has gone.
	carry(h, Vector2(900, 600))
	spot = h.put
	h.keep_clear(OVER)
	run(h, 40.0)
	check(not over(h), "put down over the app's window, it makes way as ever")
	h.keep_clear(Rect2())
	run(h, 90.0)
	check(h.feet_on_screen().distance_to(spot) < 80.0, "... and goes back to its place after")

	# --- Asleep somewhere else it is left to sleep.
	h.critter.position.x = 500.0
	h.critter.go_to_sleep()
	h.critter.hold_nap = true
	run(h, 30.0)
	check(h.critter.is_napping() and absf(h.critter.position.x - 500.0) < 1.0, "asleep in another place, it is left to sleep")
	h.critter.hold_nap = false
	h.critter.wake_up()
	run(h, 90.0)
	check(h.feet_on_screen().distance_to(spot) < 80.0, "... and goes back when it wakes")

	# --- Picked up again, and thrown.
	carry(h, Vector2(300, 800))
	check(h.put.distance_to(Vector2(300, 800)) < 60.0, "put somewhere else, that is its place")
	carry(h, Vector2(1200, 600), 1500.0)
	check(h.put == Vector2.INF, "thrown, it has no place")
	check(farthest(h, h.feet_on_screen(), 10.0) > 300.0, "... and goes where it likes")

	# --- The end of the visit.
	carry(h, AT)
	h.leave()
	var out := false
	for i in 120:
		if h.is_queued_for_deletion() or h.feet_on_screen().x > SCREEN.end.x or h.feet_on_screen().x < 0.0:
			out = true
			break
		run(h, 0.5)
	check(out, "at the end of its visit it walks off as ever")
	gone(h)

	print("PUT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
