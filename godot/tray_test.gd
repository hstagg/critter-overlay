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
## And where it opens: never over its own icon. Windows 11 keeps a new icon
## behind the taskbar's arrow, above the taskbar, just where the panel went:
## Quit came up under the pointer, and a double click on the icon quit the
## app (3.5.0 on the test VM, 2026-12-23).
##
## And it stays where it opened. When the arrow's flyout closes, Windows moves
## its answer for where the icon is, and the panel, built again for a new
## berry, jumped 57 px down: a click meant for Quit opened Settings (test VM,
## 2026-12-24).
##
## And its icon comes back when Explorer has ended and started again: Windows
## gives the new taskbar no icons, and Godot 4.7 doesn't hear it ask for them.
## And it closes when you click elsewhere, though from behind the arrow it
## never had Windows' focus to lose.
##
## And while Explorer hangs, nothing is said to the taskbar: the game stood
## still with it, for all of a 30 second hang (test VM, 2026-12-27).
##
## Run: godot --headless --path godot --script res://tray_test.gd

const Tray := preload("res://gui/tray.gd")

class Moved extends Tray:
	# A tray whose icon is where the test says.
	var at := Rect2i()

	func _icon_rect() -> Rect2i:
		return at

	func _usable(_icon: Rect2i) -> Rect2i:
		return Rect2i(0, 0, 1280, 752)


class Taskbar extends RefCounted:
	## The native layer's look at the icon, answered by the test.
	var has_icon := true
	var answers := true
	var asked := 0
	func keep_icon(_window: int) -> bool:
		asked += 1
		return has_icon
	func taskbar_answers() -> bool:
		return answers


class Drawn extends Tray:
	var pictures := []
	func _refresh_icon() -> void:
		super()
		pictures.append(info.mode)


class FakeNative extends RefCounted:
	var front := {}

	func front_window() -> Dictionary:
		return front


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


func _explorer_restarts() -> void:
	var tray := Drawn.new()
	var bar := Taskbar.new()
	tray.native = bar
	root.add_child(tray)
	tray.update({"mode": "paused"})
	tray.update({})
	check(tray.pictures == ["running", "paused"], "the icon is there: only its first picture and the paused one are drawn")
	bar.has_icon = false
	tray.update({})
	tray.update({})
	check(tray.pictures.size() == 2, "gone, or only just added: nothing to give a picture to yet")
	bar.has_icon = true
	tray.update({})
	tray.update({})
	check(tray.pictures == ["running", "paused", "paused"], "back: it gets the picture it had, once")
	tray.free()
	var old := Drawn.new()   # a native layer from before keep_icon
	old.native = RefCounted.new()
	root.add_child(old)
	old.update({})
	check(old.pictures.size() == 1, "an older native layer: as it was")
	old.free()
	check("tray.native = native" in FileAccess.get_file_as_string("res://main.gd"), "and main.gd gives the tray the native layer")


func _explorer_hangs() -> void:
	var tray := Drawn.new()
	var bar := Taskbar.new()
	tray.native = bar
	root.add_child(tray)
	tray.update({"out": 1})
	var before: String = tray.indicator.tooltip
	bar.answers = false
	bar.asked = 0
	tray.update({"mode": "paused", "out": 2})
	tray.update({})
	check(bar.asked == 0 and tray.pictures == ["running"] and tray.indicator.tooltip == before, "a silent taskbar is told nothing")
	check(tray.info.mode == "paused" and tray.info.out == 2, "but the tray knows the news, for its panel")
	bar.answers = true
	tray.update({})
	tray.update({})
	check(tray.pictures == ["running", "paused"] and tray.indicator.tooltip.ends_with("paused"), "and says it, once, when the taskbar answers again")
	tray.free()


func _places() -> void:
	# The test VM's screen and panel, and the icon where Windows had it.
	var usable := Rect2i(0, 0, 1280, 752)
	var size := Vector2i(320, 457)
	var on_bar := Rect2i(1062, 760, 32, 32)
	check(Tray.place(on_bar, usable, size) == Vector2i(790, 283), "an icon on the taskbar: the panel stands just above the bar, as it always has")
	check(Tray.place(Rect2i(), usable, size) == Vector2i(948, 283), "no word of where the icon is: in the corner, as it always has")
	var behind := Rect2i(1030, 698, 32, 32)
	var at := Rect2i(Tray.place(behind, usable, size), size)
	check(not at.intersects(behind), "an icon behind the arrow: the panel is not over it (%s)" % at)
	check(usable.encloses(at), "and is all on the screen")
	# A short screen, or a large display scale: no room above the icon.
	var low := Rect2i(0, 0, 1280, 500)
	behind.position.y = 446
	at = Rect2i(Tray.place(behind, low, size), size)
	check(not at.intersects(behind) and low.encloses(at), "with no room above, it is still not over the icon, and on the screen (%s)" % at)
	# The taskbar down the left side (Windows 10), and no room above the icon: nor is there any to its left.
	var side := Rect2i(62, 0, 1218, 500)
	var by_it := Rect2i(70, 446, 32, 32)
	at = Rect2i(Tray.place(by_it, side, size), size)
	check(not at.intersects(by_it) and side.encloses(at), "near the left of the screen it goes to the icon's right (%s)" % at)
	# A second screen, to the right and lower down.
	var second := Rect2i(1280, 200, 1920, 1032)
	behind.position = Vector2i(2900, 1180)
	at = Rect2i(Tray.place(behind, second, size), size)
	check(not at.intersects(behind) and second.encloses(at), "the same on a second screen (%s)" % at)


func _stays() -> void:
	# Open behind the arrow, the flyout closes, a berry comes in.
	var tray := Moved.new()
	root.add_child(tray)
	await process_frame
	tray.at = Rect2i(1030, 698, 32, 32)
	tray.update({"mode": "running", "berries": 57})
	tray.open()
	await process_frame
	var opened: Vector2i = tray.panel.position
	tray.at = Rect2i(1070, 760, 32, 32)
	tray.update({"berries": 58})
	await process_frame
	await process_frame
	check(says(tray, "58 berries") and tray.panel.position == opened, "the open panel stays where it is when Windows moves the icon (%s, then %s)" % [opened, tray.panel.position])
	tray.close()
	tray.open()
	await process_frame
	check(tray.panel.position != opened, "and opened again, it goes to where the icon is now (%s)" % tray.panel.position)
	# The paused panel is taller. Opened next after resuming, it was placed by
	# the old build's height, 28 px too high, and dropped at the next berry.
	tray.close()
	tray.open()
	var plain := Rect2i(tray.panel.position, tray.panel.size)
	tray.close()
	tray.update({"mode": "paused"})
	tray.open()
	var paused := Rect2i(tray.panel.position, tray.panel.size)
	tray.close()
	tray.update({"mode": "running"})
	tray.open()
	check(paused.size.y != plain.size.y and Rect2i(tray.panel.position, tray.panel.size) == plain, "opened after resuming, it stands where it always does (%s, not %s)" % [plain, Rect2i(tray.panel.position, tray.panel.size)])
	tray.panel.focus_exited.disconnect(tray.close)
	tray.free()


func _clicked_away() -> void:
	# As measured on the test VM: the arrow's flyout is in front while the
	# panel is read, and the desktop after a click on it.
	var flyout := {"id": 394134, "own": false}
	var desktop := {"id": 65780, "own": false}
	var tray := Moved.new()
	var windows := FakeNative.new()
	root.add_child(tray)
	await process_frame
	tray.native = windows
	windows.front = flyout
	tray.open()
	tray._process(0.0)
	tray._process(0.0)
	windows.front = {}
	tray._process(0.0)
	windows.front = flyout
	tray._process(0.0)
	check(tray.panel.visible, "opened behind the arrow, it stays while nothing else is clicked")
	windows.front = desktop
	tray._process(0.0)
	check(not tray.panel.visible, "and closes when the desktop is clicked")
	tray.open()
	tray._process(0.0)
	check(tray.panel.visible, "opened again, it stays with the desktop in front")
	windows.front = {"id": 7, "own": true}
	tray._process(0.0)
	check(tray.panel.visible, "and when it gets the focus itself, or a note of ours does")
	windows.front = {"id": 8, "own": false}
	tray._process(0.0)
	check(not tray.panel.visible, "and closes for another app")
	tray.native = null
	tray.open()
	tray._process(0.0)
	check(tray.panel.visible, "without the native layer it works as before")
	tray.panel.focus_exited.disconnect(tray.close)
	tray.free()


func _initialize() -> void:
	var tray: Node = Tray.new()
	root.add_child(tray)
	await process_frame   # its _ready makes the tray icon
	tray.update({"mode": "running", "out": 2, "focus_min": 10.2, "gift_min": 4.6, "gift_progress": 0.25, "berries": 40, "spawn_price": 30, "found": 3, "found_total": 48})
	tray.open()
	var pause := button(tray, "Pause and hide")
	check(pause != null and says(tray, "At your desk 10 min") and says(tray, "Gift in 5 min"), "the open panel shows the state")
	check(says(tray, "40 berries"), "with the berries, though a gift is counting down")
	check(says(tray, "costs 30") and not says(tray, "30 berries"), "and the chip beside Spawn says it is a price, not what you have")

	# The same state again, a little later: nothing to draw again.
	tray.update({"focus_min": 10.3, "gift_min": 4.5, "gift_progress": 0.5})
	check(button(tray, "Pause and hide") == pause, "half a second on, the buttons are the ones that were there")
	check(is_instance_valid(tray._gift_bar) and is_equal_approx(tray._gift_bar.value, 0.5), "and the gift bar has moved where it stands")
	var heard := [0]
	tray.pause_pressed.connect(func(): heard[0] += 1)
	if pause != null:
		pause.pressed.emit()
	check(heard[0] == 1, "so a click that began before it is heard")

	# What the panel shows has changed: it is built again.
	tray.open()
	pause = button(tray, "Pause and hide")
	tray.update({"focus_min": 10.6})
	check(says(tray, "At your desk 11 min") and button(tray, "Pause and hide") != pause, "a new minute of focus is shown")
	pause = button(tray, "Pause and hide")
	tray.update({"out": 3})
	check(says(tray, "Gathering \u00b7 3 critters out") and button(tray, "Pause and hide") != pause, "and one more critter out")
	tray.update({"gift_min": -1.0, "berries": 45})
	check(says(tray, "45 berries"), "with no gift left it shows the berries")
	tray.update({"berries": 50})
	check(says(tray, "50 berries"), "and each new one")
	tray.update({"mode": "paused"})
	check(button(tray, "Resume critters") != null and button(tray, "Pause and hide") == null, "paused, it offers Resume")
	check(says(tray, "50 berries"), "and still shows the berries")
	var resume := button(tray, "Resume critters")
	tray.update({"focus_min": 10.7, "gift_progress": 0.9})
	check(button(tray, "Resume critters") == resume, "and stays as built while nothing it shows changes")

	# The menu's Settings and a double click on the icon are two things
	# (main.gd): the page of settings, and the app's window on Home.
	tray.settings_pressed.connect(func(): heard.append("settings"))
	tray.app_pressed.connect(func(): heard.append("app"))
	button(tray, "Settings").pressed.emit()
	check(heard.slice(1) == ["settings"], "the menu's Settings asks for the settings: %s" % [heard.slice(1)])
	tray.close()
	tray._last_click = -10.0
	tray._on_pressed(1, Vector2i(600, 600))
	tray._on_pressed(1, Vector2i(600, 600))
	check(heard.slice(1) == ["settings", "app"], "a double click on the icon asks for the app: %s" % [heard.slice(1)])
	var src := FileAccess.get_file_as_string("res://main.gd")
	check(src.contains('tray.settings_pressed.connect(func(): open_settings("settings"))') and src.contains('tray.app_pressed.connect(func(): open_settings("home"))'), "and main.gd opens each")
	tray.open()

	_places()
	_explorer_restarts()
	_explorer_hangs()
	await _stays()
	await _clicked_away()
	tray.panel.focus_exited.disconnect(tray.close)
	tray.free()
	print("TRAY TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
