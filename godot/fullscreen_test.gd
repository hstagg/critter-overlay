extends SceneTree
## Headless checks of fullscreen.gd: the game's own look at whether a
## full-screen app has the screen the critters live on. Windows' answer is for
## the main screen only, so a film on a second screen was not seen and the
## critters walked over it (2026-12-08).
##
##   godot --headless --path godot --script res://fullscreen_test.gd

const Fullscreen := preload("res://fullscreen.gd")

const A := Rect2i(-675, -1080, 1920, 1080)   # the critters' screen, above the main one
const B := Rect2i(0, 0, 1280, 720)           # the main screen

var checks := 0
var fails := 0


class FakeNative extends RefCounted:
	var front := {}
	var filling := {}    # window id -> the screen it fills

	func front_window() -> Dictionary:
		return front

	func window_fills(id: int, screen: Rect2i) -> bool:
		return filling.get(id) == screen

	func put(id: int, screen: Rect2i, fills: bool, own := false, shell := false) -> void:
		front = {"id": id, "own": own, "shell": shell, "screen": screen, "fills": fills}
		if fills:
			filling[id] = screen
		else:
			filling.erase(id)


class OldNative extends RefCounted:
	pass


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: " + what)


func _init() -> void:
	var n := FakeNative.new()
	var f := Fullscreen.new()
	check(not f.taken(n, A), "nothing in front: the screen is free")

	n.put(7, A, true)
	check(f.taken(n, A), "a film full screen on the critters' screen, which is not the main one: taken")

	n.put(9, B, false)
	check(f.taken(n, A), "a click on the other screen while the film plays on: still taken")
	n.put(10, B, true)
	check(f.taken(n, A), "something full screen on the other screen as well: still taken")

	n.filling.erase(7)
	check(not f.taken(n, A), "the film leaves full screen: free again")

	n.put(7, A, true)
	check(f.taken(n, A), "full screen again: taken")
	n.front = {"id": 8, "own": false, "shell": false, "screen": A, "fills": false}
	check(not f.taken(n, A), "another window in front on that screen, the film still full size behind it: free")

	n.put(7, A, true)
	f.taken(n, A)
	n.front = {"id": 3, "own": true, "shell": false, "screen": A, "fills": false}
	check(f.taken(n, A), "the game's own window in front (Settings): the film keeps the screen")
	n.front = {"id": 4, "own": false, "shell": true, "screen": A, "fills": false}
	check(f.taken(n, A), "the taskbar in front: the film keeps the screen")
	n.front = {}
	check(f.taken(n, A), "no window in front: the film keeps the screen")

	f = Fullscreen.new()
	n = FakeNative.new()
	n.put(7, B, true)
	check(not f.taken(n, A), "a film on the other screen only: the critters' screen is free")
	n.put(5, A, true, false, true)
	check(not f.taken(n, A), "the desktop fills the screen and is the shell's: free")
	n.put(6, A, true, true)
	check(not f.taken(n, A), "the game's own window filling the screen: free")
	n.put(8, A, false)
	check(not f.taken(n, A), "a maximised window (its drawing area is not the whole screen): free")

	check(not f.taken(null, A), "no native layer: never taken")
	check(not f.taken(OldNative.new(), A), "an older native layer without the look: never taken")
	check(Fullscreen.windows_rect(B) == Rect2i(B.position - DisplayServer.screen_get_position(DisplayServer.get_primary_screen()), B.size),
		"windows_rect counts from the main screen's corner")

	# main.gd asks both, hides for either, and holds its notes for either.
	var src := FileAccess.get_file_as_string("res://main.gd")
	check(src.contains("fullscreen.taken(native, Fullscreen.windows_rect(screen_rect))"), "main.gd looks at the critters' screen")
	check(src.contains("screen_busy = windows or own"), "main.gd: Windows' answer or the game's own look")
	check(src.contains("return paused or screen_busy"), "main.gd: no notes over a full-screen app on either count")
	check(src.contains("if screen_busy and toasts != null:") and src.contains("toasts.clear()"), "main.gd: the notes already showing go when the screen is taken")

	print("FULLSCREEN TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
