extends SceneTree
## Headless check that the app's own windows get full speed at once.
##
## main.gd draws at a resting rate while nothing needs more (_pace_frames: 30
## frames a second with critters out, 10 with everyone asleep, 5 with nothing
## on the screen) and at full speed while one of its own windows is open. It
## asked once a second, so Settings, the tray panel and the notes opened at
## the resting rate and stayed there for up to a second: a window that sat
## still, then caught up (2026-12-08). Now it asks every frame, and at once
## when Settings opens, as it already did for the Studio and a report. A
## critter held in the hand gets full speed as well: a throw is read from it.
##
##   godot --headless --path godot --script res://pace_test.gd

var checks := 0
var fails := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: " + what)


func body(src: String, from: String, to: String) -> String:
	var a := src.find(from)
	var b := src.find(to, a + from.length()) if a >= 0 else -1
	return src.substr(a, b - a) if a >= 0 and b > a else ""


func _init() -> void:
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")

	var frame := body(src, "\nfunc _process(delta: float) -> void:", "\nfunc ")
	check(frame != "", "main.gd has its frame loop")
	var once_a_second := body(frame, "if busy_check <= 0.0:", "tray_in -= delta")
	check(once_a_second != "" and not once_a_second.contains("_pace_frames()"), "the frame rate is not chosen in the once-a-second checks")
	var before := frame.substr(0, frame.find("busy_check -= delta"))
	check(before.contains("\n\t\t_pace_frames()"), "the frame rate is chosen every frame")

	for opener in [["open_settings", "settings_win.open("], ["open_studio", "studio_win.open("], ["open_report", "report_win.open("]]:
		var f := body(src, "\nfunc %s(" % opener[0], "\nfunc ")
		var at := f.find(opener[1])
		check(at >= 0 and f.find("_pace_frames()", at) > at, "%s: full speed as soon as its window is open" % opener[0])

	var pace := body(src, "\nfunc _pace_frames() -> void:", "\n\n\n")
	check(pace.get_slice("var ui_open: bool =", 1).get_slice("var cap", 0).contains("h.state == \"held\""), "a critter in the hand has full speed")

	print("PACE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
