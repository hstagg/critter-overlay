extends SceneTree
## The tray panel (gui/tray.gd) while it is open: main.gd sends it the state
## twice a second, and it is built again only when something it shows has
## changed.
##
## It was built again on every one, and on every berry: a button that is
## thrown away between the press and the release of a click never hears the
## click, so now and then a press on Pause, Spawn or Settings did nothing
## (found by reading, 2026-12-06).
##
## Run: godot --headless --path godot --script res://tray_test.gd

const Tray := preload("res://gui/tray.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func live(tray: Node, n: Node) -> bool:
	# In the panel as it stands, not in a build that is on its way out (the
	# panel throws the old card away by its top node).
	while n.get_parent() != tray.panel:
		n = n.get_parent()
	return not n.is_queued_for_deletion()


func button(tray: Node, text: String) -> Button:
	# The panel's button with this label (the label is a child, not its text).
	for b in tray.panel.find_children("*", "Button", true, false):
		if not live(tray, b):
			continue
		for l in b.find_children("*", "Label", true, false):
			if l.text == text:
				return b
	return null


func says(tray: Node, text: String) -> bool:
	for l in tray.panel.find_children("*", "Label", true, false):
		if live(tray, l) and l.text == text:
			return true
	return false


func _initialize() -> void:
	var tray: Node = Tray.new()
	root.add_child(tray)
	await process_frame   # its _ready makes the tray icon
	tray.update({"mode": "running", "out": 2, "focus_min": 10.2, "gift_min": 4.6, "gift_progress": 0.25, "berries": 40, "spawn_price": 30, "found": 3, "found_total": 48})
	tray.open()
	var pause := button(tray, "Pause critters")
	check(pause != null and says(tray, "Focused 10 min") and says(tray, "Gift in 5 min"), "the open panel shows the state")
	check(says(tray, "40 berries"), "with the berries, though a gift is counting down")
	check(says(tray, "costs 30") and not says(tray, "30 berries"), "and the chip beside Spawn says it is a price, not what you have")

	# The same state again, a little later: nothing to draw again.
	tray.update({"focus_min": 10.3, "gift_min": 4.5, "gift_progress": 0.5})
	check(button(tray, "Pause critters") == pause, "half a second on, the buttons are the ones that were there")
	check(is_instance_valid(tray._gift_bar) and is_equal_approx(tray._gift_bar.value, 0.5), "and the gift bar has moved where it stands")
	var heard := [0]
	tray.pause_pressed.connect(func(): heard[0] += 1)
	if pause != null:
		pause.pressed.emit()
	check(heard[0] == 1, "so a click that began before it is heard")

	# What the panel shows has changed: it is built again.
	tray.open()
	pause = button(tray, "Pause critters")
	tray.update({"focus_min": 10.6})
	check(says(tray, "Focused 11 min") and button(tray, "Pause critters") != pause, "a new minute of focus is shown")
	pause = button(tray, "Pause critters")
	tray.update({"out": 3})
	check(says(tray, "Gathering \u00b7 3 critters out") and button(tray, "Pause critters") != pause, "and one more critter out")
	tray.update({"gift_min": -1.0, "berries": 45})
	check(says(tray, "45 berries"), "with no gift left it shows the berries")
	tray.update({"berries": 50})
	check(says(tray, "50 berries"), "and each new one")
	tray.update({"mode": "paused"})
	check(button(tray, "Resume critters") != null and button(tray, "Pause critters") == null, "paused, it offers Resume")
	check(says(tray, "50 berries"), "and still shows the berries")
	var resume := button(tray, "Resume critters")
	tray.update({"focus_min": 10.7, "gift_progress": 0.9})
	check(button(tray, "Resume critters") == resume, "and stays as built while nothing it shows changes")

	tray.panel.focus_exited.disconnect(tray.close)
	tray.free()
	print("TRAY TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
