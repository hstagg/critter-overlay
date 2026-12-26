extends SceneTree
## Headless checks of Settings > World > Screen: which screen the critters live on.
## Until it there was only the main screen (main.gd measured the primary in
## two places), so on a PC with two monitors nothing could be on the second.
##   - the choice: -1 is the main screen, and so is a screen not plugged in;
##   - the list Settings offers, the others named by where they are;
##   - a critter moved to another screen stands as far across and down it;
##   - main.gd asks for the critters' screen in one place, measures it again
##     once the settings are read, and again when the choice changes;
##   - when Windows has no screen for a moment, the last one stands.
## The move itself needs two real screens: the Admin page's "Critters live on
## the screen chosen" row is the check for that.
## Run: godot --headless --path godot --script res://screen_test.gd

const Settings := preload("res://settings.gd")
const Pages := preload("res://gui/settings_pages.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func body_of(src: String, head: String) -> String:
	return src.get_slice("\n" + head, 1).get_slice("\nfunc ", 0).get_slice("\nstatic func ", 0)


func _init() -> void:
	# The choice.
	check(Settings.DEFAULTS.world.screen == -1, "new players' critters live on the main screen")
	check(Settings.screen_choice(-1, 2, 0) == 0 and Settings.screen_choice(-1, 3, 2) == 2, "-1 is the main screen, whichever number it has")
	check(Settings.screen_choice(1, 2, 0) == 1 and Settings.screen_choice(0, 2, 1) == 0, "a screen that is there is the one chosen")
	check(Settings.screen_choice(1, 1, 0) == 0 and Settings.screen_choice(5, 2, 1) == 1, "one that is not plugged in: the main screen")

	# What Settings offers.
	var wide := Rect2i(0, 0, 1920, 1080)
	var opts: Array = Pages.screen_options([wide, Rect2i(1920, 0, 2560, 1440)], 0)
	check(opts == [["Main screen", -1], ["Screen on the right (2560 x 1440)", 1]], "two side by side: %s" % [opts])
	opts = Pages.screen_options([Rect2i(-1920, 0, 1920, 1080), Rect2i(0, 0, 2560, 1440)], 1)
	check(opts == [["Main screen", -1], ["Screen on the left (1920 x 1080)", 0]], "the main screen need not be the first: %s" % [opts])
	opts = Pages.screen_options([wide, Rect2i(0, -1080, 1920, 1080), Rect2i(200, 1080, 1280, 720)], 0)
	check(opts.size() == 3 and opts[1][0] == "Screen above (1920 x 1080)" and opts[2][0] == "Screen below (1280 x 720)", "one above and one below: %s" % [opts])
	check(Pages.screen_options([wide], 0) == [["Main screen", -1]], "one screen: nothing else to choose")

	# A place carried to another screen.
	var Main = load("res://main.gd")
	var from := Rect2(0, 0, 1920, 1040)
	var to := Rect2(1920, 0, 2560, 1400)
	check(Main.carried(Vector2(960, 520), from, to).is_equal_approx(Vector2(3200, 700)), "the middle of one is the middle of the other")
	check(Main.carried(Vector2(1920, 1040), from, to).is_equal_approx(Vector2(4480, 1400)), "its bottom right corner is the other's")
	check(to.grow(0.01).has_point(Main.carried(Vector2(37, 911), from, to)), "anywhere on one is somewhere on the other")
	check(Main.carried(Vector2(37, 911), Rect2(), to) == Vector2(37, 911), "on the same screen nobody is moved")

	# main.gd: one place decides the screen, and it is measured when it can change.
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var measure := body_of(src, "func _measure_screen() -> bool:")
	check(measure.contains("critter_screen()") and not measure.contains("get_primary_screen"), "the critters' screen is measured, not the main one")
	check(body_of(src, "func critter_screen() -> int:").contains("Settings.screen_choice("), "and it is the one Settings > World > Screen chose")
	var ready := body_of(src, "func _ready() -> void:")
	var loaded := ready.find("settings.load_file()")
	check(loaded > 0 and ready.find("_measure_screen()", loaded) > loaded, "it is measured again once the settings are read")
	check(body_of(src, "func _on_setting(key: String) -> void:").contains("if key == \"world.screen\":\n\t\t_check_screen()"), "and when the choice changes")
	check(body_of(src, "func _check_screen() -> void:").contains("_redraw_all(from if screen_rect.position != was else Rect2())"), "moving screen, everyone is carried across")

	# No screen at all, as Windows can say for a moment (seen on the test VM).
	# The headless display has none either. The last screen stands: measured as
	# nothing, the work area was a point, and everyone out was put in the top
	# left corner.
	check(DisplayServer.get_screen_count() == 0, "the headless display has no screen")
	var m = Main.new()
	m.screen_rect = wide
	m.area = from
	m.ui_scale = 1.5
	check(not m._measure_screen() and m.screen_rect == wide and m.area == from and m.ui_scale == 1.5, "with no screen the last one stands: %s, %s, %s" % [m.screen_rect, m.area, m.ui_scale])
	m.free()

	print("SCREEN TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
