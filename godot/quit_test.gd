extends SceneTree
## How the app ends (main.gd _quit): godot --headless --path godot -s res://quit_test.gd
##
## _quit ends the process without Godot's own teardown (the Intel OpenGL exit
## crash), so whatever must happen at the end has to happen in it, before the
## process goes. That it really quits, and keeps its saves, is checked on the
## built installer (tools/soak/vm/release_check.ps1, the quit row).

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var body := src.get_slice("\nfunc _quit(code: int) -> void:", 1).get_slice("\nfunc ", 0)
	var end := body.find("OS.kill(")
	check(end > 0, "_quit ends the process itself")
	for step in [["economy.save()", "the save is written"], ["settings.flush()", "the settings are written"],
			["presence.stop()", "the idle poller is stopped"], ["tray.indicator.visible = false", "the tray icon is taken down"]]:
		var at := body.find(step[0])
		check(at > 0 and at < end, "before it goes, %s" % step[1])
	print("QUIT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
