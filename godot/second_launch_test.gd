extends SceneTree
## A second launch leaves a note, and the running copy opens Settings
## (second_launch.gd): godot --headless --path godot -s res://second_launch_test.gd
##
## The note itself is checked here, and that main.gd leaves it and looks for
## it. That Settings really opens is checked on the built installer, by the
## release check's `second` row (tools/soak/vm/release_check.ps1).
##
## The second copy also gives the running copy its log back: Godot sets the
## log aside as every copy starts, and for a second copy that log is the
## running copy's. The row checks the log file still has the running copy's
## START line after the second launch.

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

	# --- The log. As the second copy finds things: its own few lines are
	# godot.log, and the running copy's log has been set aside under a date.
	var dir := "user://second_launch_test-logs"
	var put := func(name: String, text: String) -> void:
		var f := FileAccess.open(dir.path_join(name), FileAccess.WRITE)
		f.store_string(text)
		f.close()
	var fresh := func() -> void:
		DirAccess.make_dir_recursive_absolute(dir)
		for n in DirAccess.get_files_at(dir):
			DirAccess.remove_absolute(dir.path_join(n))
	var running := "Godot Engine v4\nSTART Critter Overlay 3.4.0 | Windows\nSIGHTING rare otter\n"
	fresh.call()
	put.call("godot2026-12-05T10.00.00.log", "Godot Engine v4\nSTART Critter Overlay 3.3.3 | Windows\n")
	put.call("godot2026-12-06T23.06.24.log", running)
	put.call("godot.log", "Godot Engine v4\nCritter Overlay is already running\n")
	check(SecondLaunch.put_log_back(dir), "a second copy puts the log back")
	check(FileAccess.get_file_as_string(dir.path_join("godot.log")) == running, "godot.log is the running copy's log again")
	var left := Array(DirAccess.get_files_at(dir))
	left.sort()
	check(left == ["godot.log", "godot2026-12-05T10.00.00.log"], "the earlier run's log is as it was, and nothing else is left: %s" % [left])

	# Two second copies at once: the newest log set aside is the other
	# copy's few lines, not the running copy's. Left alone.
	fresh.call()
	put.call("godot2026-12-06T23.06.24.log", running)
	put.call("godot2026-12-06T23.06.30.log", "Godot Engine v4\nCritter Overlay is already running\n")
	put.call("godot.log", "Godot Engine v4\n")
	check(not SecondLaunch.put_log_back(dir), "a log set aside that is not a running copy's is not put back")
	check(FileAccess.get_file_as_string(dir.path_join("godot.log")) == "Godot Engine v4\n" and DirAccess.get_files_at(dir).size() == 3, "and nothing is moved")
	fresh.call()
	put.call("godot.log", "Godot Engine v4\n")
	check(not SecondLaunch.put_log_back(dir), "with no log set aside there is nothing to put back")
	fresh.call()
	DirAccess.remove_absolute(dir)
	check(leaving.contains("SecondLaunch.put_log_back(Report.LOGS)") or src.get_slice("native.single_instance(", 1).get_slice("_quit(0)", 0).contains("SecondLaunch.put_log_back(Report.LOGS)"),
		"main.gd: the second copy puts the log back before it quits")
	check(SecondLaunch.RUN_LINE == "START Critter Overlay" and src.contains("return \"START Critter Overlay %s%s"), "the line a running copy's log is known by is the one main.gd prints")

	print("SECOND LAUNCH TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
