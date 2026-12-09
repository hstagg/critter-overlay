extends SceneTree
## A window that has not drawn yet shows as nothing, not as a pale box: the
## project's default clear colour is black (project.godot).
##
## A window moved onto the screen (every arriving critter, every note, one
## coming back from a pause) is blank until the game's next frame. Blank is
## the default clear colour with no alpha, and where Godot draws through ANGLE
## (the test VM, and a player's PC whose OpenGL drivers are too old) that is
## added to whatever is behind the window. Godot's own default is a 30% grey:
## each arrival lightened a square of the screen by exactly 77 in 255 for a
## frame, a white box over a light window (seen in a picture of Settings,
## then measured in every one of 14 starts on the test VM, 2026-12-07).
## Waiting longer off the screen changed nothing; this colour did.
##
## Black, and opaque: Windows is given only the red, green and blue, and
## Godot makes its paint brush again only for a colour that is not exactly
## Color(0, 0, 0, 0). The colour at rest is the same one while the game runs
## (UI.UNDRAWN; first_frame_test.gd), so nothing changes the first time
## Settings is painted in its own colour and put back.
##
## The screen itself is checked by the release check's "arrive" row
## (tools/soak/vm/release_check.ps1). This test keeps the setting from being
## lost: Godot drops a project setting that equals its default, so nothing
## else would say why it is there.
##
## Run: godot --headless --path godot --script res://blank_frame_test.gd

const UI := preload("res://gui/ui.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	var key := "rendering/environment/defaults/default_clear_color"
	var c: Color = ProjectSettings.get_setting(key, Color(0.3, 0.3, 0.3))
	check(c.r == 0.0 and c.g == 0.0 and c.b == 0.0, "the project's default clear colour has no red, green or blue to add to the screen: %s" % c)
	check(c == UI.UNDRAWN and c.to_argb32() != 0, "and is the colour the game goes back to while it runs, never exactly Color(0, 0, 0, 0): %s" % c)
	var src := FileAccess.get_file_as_string("res://project.godot").replace("\r\n", "\n")
	check(src.contains("\nenvironment/defaults/default_clear_color=Color(0, 0, 0, 1)\n"), "set in project.godot itself, which is what a window is painted with from the start")
	# The other colour a blank window can show, before the first frame.
	var boot: Color = ProjectSettings.get_setting("application/boot_splash/bg_color", Color(0.14, 0.14, 0.14))
	check(boot.r == 0.0 and boot.g == 0.0 and boot.b == 0.0 and boot.a == 0.0, "the start-up background is clear too: %s" % boot)
	# The game's windows are see-through, which is what makes a blank one
	# show as an added colour and not as a solid box.
	check(bool(ProjectSettings.get_setting("display/window/per_pixel_transparency/allowed", false)), "per-pixel transparency is on")
	print("BLANK FRAME TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
