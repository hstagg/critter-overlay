extends SceneTree
## A visitor walks in from where it is told to, off the screen or on it.
##
## main.gd starts a newcomer 80 px outside the left or the right edge, and it
## walks in. host.gd took any place below 0 to mean "anywhere", so on a PC
## with one screen everyone from the left, half of all visitors, came out of
## thin air somewhere in the middle (every release up to 3.5.0; found on
## 26 December 2026, filming the first critter that comes straight back). So
## did everyone sent to a place on a monitor left of or above the main one.
##
## Run: godot --headless --path godot --script res://arrive_test.gd

const Host := preload("res://host.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	for i in 50:
		check(Host.place(-80.0, 0.0, 1280.0) == -80.0, "one from the left starts off the left edge")
		check(Host.place(-1200.0, -1920.0, 0.0) == -1200.0, "a place on a monitor to the left is that place")
		var any := Host.place(Host.ANYWHERE, 200.0, 900.0)
		check(any >= 200.0 and any <= 900.0, "anywhere is somewhere between the two: %.0f" % any)
	check(Host.place(1360.0, 0.0, 1280.0) == 1360.0, "one from the right starts off the right edge")
	var setup := FileAccess.get_file_as_string("res://host.gd")
	check(setup.contains("x0 = place(at.x,") and setup.contains("y = place(at.y,"), "a critter is put where place() says")
	print("ARRIVE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
