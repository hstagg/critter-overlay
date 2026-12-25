extends SceneTree
## The toasts' time on screen (gui/toast.gd): each goes after its six seconds,
## the pointer on one pauses that, and the pause ends by itself.
##
## It did not: a toast that slid in under a pointer left resting in the
## bottom-right corner stayed for as long as the pointer did (on the test VM a
## Rare Hour note stayed up for whole runs), and while any toast is up the app
## draws at full speed instead of 30 frames a second (found 2026-12-06).
##
## Run: godot --headless --path godot --script res://toast_test.gd

const Toasts := preload("res://gui/toast.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func run(toasts: Node, seconds: float) -> void:
	# The clock, a quarter of a second at a time.
	for i in int(seconds * 4.0):
		toasts._process(0.25)


func _initialize() -> void:
	var toasts: Node = Toasts.new()
	root.add_child(toasts)

	# Left alone, a toast goes after its time.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	check(toasts.toasts.size() == 1, "a note shows")
	run(toasts, Toasts.LIFE - 0.5)
	check(toasts.toasts.size() == 1, "it is still there just before its time is up")
	run(toasts, 1.0)
	check(toasts.toasts.is_empty(), "and gone just after")

	# The pointer on it pauses the clock.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	var t = toasts.toasts[0]
	run(toasts, 2.0)
	t.hovered = true
	run(toasts, 10.0)
	check(toasts.toasts.size() == 1 and is_equal_approx(t.left, Toasts.LIFE - 2.0), "the pointer on a toast pauses it: %.2f s left" % t.left)
	t.hovered = false
	run(toasts, Toasts.LIFE - 2.0 - 0.5)
	check(toasts.toasts.size() == 1, "the pointer gone, it has the time it had left")
	run(toasts, 1.0)
	check(toasts.toasts.is_empty(), "and then goes")

	# A pointer that never leaves holds it for HOLD seconds, not for ever.
	toasts.show_rare_hour("9:00 pm", 2.0)
	t = toasts.toasts[0]
	t.hovered = true
	run(toasts, Toasts.HOLD - 0.5)
	check(toasts.toasts.size() == 1 and is_equal_approx(t.left, Toasts.LIFE), "a resting pointer holds a toast: %.2f s left" % t.left)
	run(toasts, Toasts.LIFE + 1.0)
	check(toasts.toasts.is_empty(), "but only for %d seconds: then its time runs and it goes" % int(Toasts.HOLD))
	check(Toasts.HOLD >= 10.0 and Toasts.HOLD <= 60.0, "long enough to read one, short enough not to hold the frame rate up")

	# A page of the Behaviour Book: its note is made, and a click on it opens
	# the page with the best stamp.
	var opened := []
	toasts.open_page.connect(func(id): opened.append(id))
	var seen := {"move:nap": {"count": 1, "best": 0}, "pair:near_miss": {"count": 1, "best": 2}}
	toasts.show_pages(["move:nap", "pair:near_miss"], seen)
	check(toasts.toasts.size() == 1, "two pages are one note")
	if not toasts.toasts.is_empty() and toasts.toasts[0].click.is_valid():
		toasts.toasts[0].click.call()
	check(opened == ["pair:near_miss"], "a click opens the better of them (%s)" % [opened])
	toasts.clear()
	seen["move:nap"].cast = ["panda:rare"]
	toasts.show_pages(["move:nap"], seen)
	check(toasts.toasts[0].critter != null and toasts.toasts[0].critter.version == Toasts.Species.version_for("panda", "rare"), "the note shows who did it")
	toasts.clear()

	# A full-screen app takes the screen: every note goes at once.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	toasts.show_rare_hour("9:00 pm", 2.0)
	var closed := [0]
	toasts.show_update("Update", "A new version", "Click to install.", func(): pass, func(): closed[0] += 1)
	check(toasts.toasts.size() == 3, "three notes show")
	toasts.clear()
	check(toasts.toasts.is_empty(), "clear() takes every note away")
	check(closed[0] == 0, "and an update note is not counted as closed by the player")

	toasts.free()
	print("TOAST TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
