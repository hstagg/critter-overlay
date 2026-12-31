extends SceneTree
## A second launch leaves a note, and the running copy opens Settings
## (second_launch.gd): godot --headless --path godot -s res://second_launch_test.gd
##
## The note itself is checked here, and that main.gd leaves it and looks for
## it. That Settings really opens is checked on the built installer, by the
## release check's `second` row (tools/soak/vm/release_check.ps1).
##
## The second copy also puts the running copy's log back: as every copy
## starts Godot copies the log aside, cuts it short and writes from its top,
## and for a second copy that log is the running copy's, still being
## written. The row checks the log file still has the running copy's START
## line after the second launch.

const SecondLaunch := preload("res://second_launch.gd")


class Layer:
	# Stands in for the native layer: what close_other_copies answers.
	var answer := 0
	var waited := -1

	func close_other_copies(wait_ms: int) -> int:
		waited = wait_ms
		return answer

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
	var leaving := src.get_slice('print("Critter Overlay is already running")', 1).get_slice("\n\t\treturn", 0)
	check(leaving.contains("SecondLaunch.ask()") and leaving.find("SecondLaunch.ask()") < leaving.find("_quit("),
		"main.gd: the second copy leaves the note, then quits")
	# Without the native layer there is no lock: a running copy is one that
	# takes the note.
	var mark := "user://second_launch_test-mark"
	DirAccess.remove_absolute(mark)
	var t0 := Time.get_ticks_msec()
	check(not SecondLaunch.answered(mark, note, 5000) and Time.get_ticks_msec() - t0 < 2500, "no lock, no mark: nobody runs, and nothing is waited for")
	FileAccess.open(mark, FileAccess.WRITE).store_string("{}")
	check(not SecondLaunch.answered(mark, note, 300), "no lock, a mark a crash left: nobody answers")
	check(SecondLaunch.asked(note), "and the note is still there, for the start to drop")
	var other := Thread.new()
	other.start(func():
		while not SecondLaunch.asked(note):
			OS.delay_msec(20))
	check(SecondLaunch.answered(mark, note, 20000), "no lock, a copy that runs: it takes the note")
	other.wait_to_finish()
	check(not SecondLaunch.answered(mark, "user://no-such-folder/note", 300), "a note that can't be left is not an answer")
	DirAccess.remove_absolute(mark)
	check(src.contains("else SecondLaunch.answered(Report.MARK)"), "main.gd: asks so when the native layer is missing")
	# The one that holds the lock drops an old note at its start, and looks
	# for a new one as it runs. A timed test run does neither.
	check(src.contains("only_copy = not timed"), "main.gd: only a copy that took the lock answers")
	check(src.count("if only_copy and SecondLaunch.asked():") == 1, "main.gd: the running copy looks for the note")
	var answer := src.get_slice("\nfunc _second_launch() -> void:", 1).get_slice("\nfunc ", 0)
	check(answer.contains("open_settings("), "main.gd: and opens Settings")
	check(src.find("SecondLaunch.asked()   # a note left") > 0 and src.find("SecondLaunch.asked()   # a note left") < src.find("if only_copy and SecondLaunch.asked():"),
		"main.gd: a note left while nothing ran is dropped at the start")

	# The Steam copy takes over from a running itch copy: only that build, and
	# before anything is read that the other one is about to save.
	var takes := src.find("if OS.has_feature(\"steam\") and native != null and seconds <= 0.0 and demo == \"\":\n\t\tvar closed := SecondLaunch.take_over(")
	check(takes > 0 and src.count("take_over(") == 1, "main.gd: the Steam copy, and no other, takes over")
	for later_on in ["\n\t_decide_edition()\n", "\n\tsettings.load_file()\n", "native.single_instance("]:
		check(src.count(later_on) == 1 and takes < src.find(later_on), "main.gd: before %s" % later_on.strip_edges())

	# --- The log, as the second copy finds it: Godot has copied the running
	# copy's log aside under a date, cut godot.log short and written this
	# copy's lines at its top; the running copy has since written one more
	# line where it had got to, after a gap.
	var dir := "user://second_launch_test-logs"
	var put := func(name: String, bytes: PackedByteArray) -> void:
		var f := FileAccess.open(dir.path_join(name), FileAccess.WRITE)
		f.store_buffer(bytes)
		f.close()
	var fresh := func() -> void:
		DirAccess.make_dir_recursive_absolute(dir)
		for n in DirAccess.get_files_at(dir):
			DirAccess.remove_absolute(dir.path_join(n))
	var running := "Godot Engine v4\nOpenGL API 3.3 - Compatibility\nSTART Critter Overlay 3.4.0 | Windows\nSIGHTING rare otter\n".to_utf8_buffer()
	var second := "Godot Engine v4\nCritter Overlay is already running\n".to_utf8_buffer()
	var later := "SETTINGS opened for a second launch\n".to_utf8_buffer()
	var cut := second.duplicate()
	cut.resize(running.size())      # the gap: zero bytes up to where the running copy had got to
	cut.append_array(later)
	var old_run := "Godot Engine v4\nSTART Critter Overlay 3.3.3 | Windows\n".to_utf8_buffer()
	fresh.call()
	put.call("godot2026-12-05T10.00.00.log", old_run)
	put.call("godot2026-12-06T23.06.24.log", running)
	put.call("godot.log", cut)
	check(SecondLaunch.put_log_back(dir), "a second copy puts the log back")
	var whole := running.duplicate()
	whole.append_array(later)
	check(FileAccess.get_file_as_bytes(dir.path_join("godot.log")) == whole,
		"godot.log is the running copy's log again: what it had written, then what it wrote since, with no gap")

	# The same log, where this copy stays and the other has gone.
	var layer := Layer.new()
	for n in [0, -1, 1]:
		put.call("godot.log", cut)
		layer.answer = n
		check(SecondLaunch.take_over(layer, dir, 7) == n and layer.waited == 7, "take_over asks the native layer, and says what it said (%d)" % n)
		check(FileAccess.get_file_as_bytes(dir.path_join("godot.log")) == (second if n > 0 else cut),
			"godot.log %s" % ("is this copy's alone" if n > 0 else "is left as it is where no copy has gone (%d)" % n))
	put.call("godot.log", second)
	check(SecondLaunch.take_over(layer, dir) == 1 and FileAccess.get_file_as_bytes(dir.path_join("godot.log")) == second, "a log with no gap stays whole")
	var left := Array(DirAccess.get_files_at(dir))
	left.sort()
	check(left == ["godot.log", "godot2026-12-05T10.00.00.log"], "the copy set aside is gone and the earlier run's log is as it was: %s" % [left])
	check(FileAccess.get_file_as_bytes(dir.path_join("godot2026-12-05T10.00.00.log")) == old_run, "untouched")

	# Two second copies at once: the newest copy set aside is of the other
	# one's lines, not of a running copy's log. Left alone.
	fresh.call()
	put.call("godot2026-12-06T23.06.24.log", running)
	put.call("godot2026-12-06T23.06.30.log", second)
	put.call("godot.log", second)
	check(not SecondLaunch.put_log_back(dir), "a copy set aside that is not of a running copy's log is not put back")
	check(FileAccess.get_file_as_bytes(dir.path_join("godot.log")) == second and DirAccess.get_files_at(dir).size() == 3, "and nothing is changed")
	fresh.call()
	put.call("godot.log", second)
	check(not SecondLaunch.put_log_back(dir), "with no copy set aside there is nothing to put back")
	fresh.call()
	DirAccess.remove_absolute(dir)
	check(leaving.contains("SecondLaunch.put_log_back(Report.LOGS)") and leaving.find("print(") < 0
			and leaving.find("SecondLaunch.put_log_back(") > leaving.find("SecondLaunch.ask()") and leaving.find("SecondLaunch.put_log_back(") < leaving.find("_quit("),
		"main.gd: the second copy puts the log back last, after anything it prints, then quits")
	check(SecondLaunch.RUN_LINE == "START Critter Overlay" and src.contains("return \"START Critter Overlay %s%s"), "the line a running copy's log is known by is the one main.gd prints")

	print("SECOND LAUNCH TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
