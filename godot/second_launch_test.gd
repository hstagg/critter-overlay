extends SceneTree
## A second launch leaves a note, and the running copy opens Settings
## (second_launch.gd): godot --headless --path godot -s res://second_launch_test.gd
##
## The note itself is checked here, and that main.gd leaves it and looks for
## it. That Settings really opens is checked on the built installer, by the
## release check's `second` row (tools/soak/vm/release_check.ps1).

const SecondLaunch := preload("res://second_launch.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	var note := "user://second_launch_test-note"
	DirAccess.remove_absolute(note)
	check(not SecondLaunch.asked(note), "with no note, nothing is asked")
	SecondLaunch.ask(note)
	check(FileAccess.file_exists(note), "a second launch leaves its note")
	check(SecondLaunch.asked(note), "the running copy finds it")
	check(not FileAccess.file_exists(note) and not SecondLaunch.asked(note), "once: the note is gone")
	SecondLaunch.ask(note)
	SecondLaunch.ask(note)
	check(SecondLaunch.asked(note) and not SecondLaunch.asked(note), "two launches before it looks open Settings once")

	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	# The copy that finds the app running leaves the note before it goes.
	var leaving := src.get_slice('print("Critter Overlay is already running")', 1).get_slice("\n\t\t\treturn", 0)
	check(leaving.contains("SecondLaunch.ask()") and leaving.find("SecondLaunch.ask()") < leaving.find("_quit("),
		"main.gd: the second copy leaves the note, then quits")
	# The one that holds the lock drops an old note at its start, and looks
	# for a new one as it runs. A timed test run does neither.
	check(src.contains("only_copy = not test_run"), "main.gd: only a copy that took the lock answers")
	check(src.count("if only_copy and SecondLaunch.asked():") == 1, "main.gd: the running copy looks for the note")
	var answer := src.get_slice("\nfunc _second_launch() -> void:", 1).get_slice("\nfunc ", 0)
	check(answer.contains("open_settings("), "main.gd: and opens Settings")
	check(src.find("SecondLaunch.asked()   # a note left") > 0 and src.find("SecondLaunch.asked()   # a note left") < src.find("if only_copy and SecondLaunch.asked():"),
		"main.gd: a note left while nothing ran is dropped at the start")

	print("SECOND LAUNCH TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
