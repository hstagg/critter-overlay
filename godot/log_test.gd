extends SceneTree
## The player build's log file keeps every line.
##
## A release build of Godot holds printed lines in memory and writes them to
## user://logs/godot.log only when an error is logged or the file is closed.
## The app never closes it: _quit ends the process at once (the Intel GL
## teardown crash), and a crash does the same. So a player's log stopped at
## the last error, without the START line or anything printed after it, and
## Copy diagnostics read the same short file (found 2026-12-06 on the VM: a
## run that printed START and two sightings left an 860-byte log ending at
## the audio warnings). run/flush_stdout_on_print writes each line as it is
## printed.
##
## This build (the editor's, a debug build) always flushes, so the setting is
## read from project.godot itself. release.ps1's check on the test VM reads
## the built app's own log file.
## Run: godot --headless --path godot --script res://log_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	var cfg := ConfigFile.new()
	check(cfg.load("res://project.godot") == OK, "project.godot loads")
	check(cfg.get_value("application", "run/flush_stdout_on_print", false) == true,
		"run/flush_stdout_on_print is on: without it the player build's log loses everything after its last error")
	check(cfg.get_value("debug", "file_logging/enable_file_logging", true) == true
			and cfg.get_value("debug", "file_logging/enable_file_logging.pc", true) == true,
		"file logging is not turned off")
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
