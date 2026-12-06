extends SceneTree
## Crash reports and Report a problem (report.gd, gui/report_window.gd):
## godot --headless --path godot -s res://report_test.gd
##
## What counts as a crash (test_data/logs/crash.log is a player build's own
## log after --crash-test), one offer per crash, what a report holds and that
## the Windows user name is out of it, the window's states, and a report
## really POSTed to a stand-in relay on this computer. That the window shows
## on the screen, and a crash in the built installer is offered at the next
## start, are checked on the test VM (the settings tour; release_check.ps1).

const Report := preload("res://report.gd")
const ReportWindow := preload("res://gui/report_window.gd")

const ROOT := "user://report_test"
const PORT := 18473

var fails := 0
var checks := 0
var server := TCPServer.new()
var got := ""
var sent := []
var frames := 0
var win: Window
var app: StubMain


class StubSettings extends RefCounted:
	var data := {"sound": {"volume": 0.5}}


class StubMain extends Node:
	# What report_window.gd asks of main.gd.
	const VERSION := "9.9.9"
	var settings := StubSettings.new()
	var report_win: Window
	var report_url := ""
	func start_line() -> String:
		return "START Critter Overlay 9.9.9 | Windows | screens: 1280x800"


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func put(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text)
	f.close()


func clear_dir(path: String) -> void:
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func _init() -> void:
	var crash := FileAccess.get_file_as_string("res://test_data/logs/crash.log")
	var fine := "START Critter Overlay 3.3.3 | Windows\nSIGHTING kitten common\nERROR: something small\n"
	check(crash != "" and Report.crashed(crash), "a player build's log after a crash counts as a crash")
	check(not Report.crashed(fine), "an ordinary log, errors and all, does not")

	# --- one offer per crash --------------------------------------------------
	var logs := ROOT.path_join("logs")
	var seen := ROOT.path_join("seen.json")
	clear_dir(logs)
	DirAccess.remove_absolute(seen)
	DirAccess.remove_absolute(seen + ".bak")
	DirAccess.make_dir_recursive_absolute(logs)
	put(logs.path_join("godot.log"), crash)   # this run's own: never looked at
	put(logs.path_join("godot2026-12-01T10.00.00.log"), fine)
	check(Report.find_crash(logs, seen).is_empty(), "no crash in the earlier logs: nothing offered")
	put(logs.path_join("godot2026-12-02T10.00.00.log"), fine + crash)
	var found := Report.find_crash(logs, seen)
	check(found.get("file", "") == "godot2026-12-02T10.00.00.log" and Report.crashed(found.get("log", "")), "a crash in the newest earlier log is offered, with its log")
	check(Report.find_crash(logs, seen).is_empty(), "once: the next start does not offer it again")
	put(logs.path_join("godot2026-12-03T10.00.00.log"), crash)
	check(Report.find_crash(logs, seen, int(Time.get_unix_time_from_system()) + 8 * 86400).is_empty(), "a crash more than a week old is not offered")
	check(Report.find_crash(logs, seen).is_empty(), "nor later")
	put(logs.path_join("cut.log"), "abc")
	var f := FileAccess.open(logs.path_join("cut.log"), FileAccess.READ_WRITE)
	f.seek_end()
	f.store_buffer(PackedByteArray([0, 0, 0, 0]))
	f.store_string("def")
	f.close()
	check(Report.read_end(logs.path_join("cut.log")) == "abcdef", "zero bytes in a log another copy cut short are left out")

	# --- what a report holds --------------------------------------------------
	check(Report.scrub("C:\\Users\\Robin Hale\\AppData and c:/users/robin hale/x", "Robin Hale") == "C:\\Users\\<user>\\AppData and c:/users/<user>/x", "the Windows user name is taken out of paths, whatever its case")
	check(Report.scrub("sam's samurai, SAM.", "sam") == "<user>'s samurai, <user>.", "as a whole word only")
	check(Report.scrub("a.b (x)", "a.b") == "<user> (x)", "a name with dots in it is matched as written")
	var long := ""
	for i in 4000:
		long += "line %d of the log\n" % i
	var t := Report.tail(long, 1000)
	check(t.length() <= 1000 and t.begins_with("line ") and t.ends_with("line 3999 of the log\n"), "the end of a long log, from the start of a line")
	var b := Report.bundle("crash", "  It closed when I opened the Shop. " + "x".repeat(5000), "9.9.9", "START | C:\\Users\\Robin Hale", {"a": "C:\\Users\\robin hale\\x"}, long + "C:\\Users\\Robin Hale\\log\r\n" + crash, "Robin Hale")
	var json := JSON.stringify(b)
	check(b.kind == "crash" and b.version == "9.9.9" and b.note.begins_with("It closed when") and b.note.length() <= Report.NOTE_MAX, "a report has its kind, the version and the note, cut to size")
	check(not json.to_lower().contains("robin") and json.contains("<user>"), "no Windows user name anywhere in it")
	check(b.log.length() <= Report.LOG_MAX and Report.crashed(b.log) and not b.log.contains("\r"), "the end of the log, crash lines and all, cut to size")
	check(json.length() < 60000, "small enough for the inbox (%d characters)" % json.length())
	check(Report.bundle("nonsense", "", "1", "", {}, "").kind == "manual", "an unknown kind is filed as a problem report")
	var shown := Report.as_text(b)
	check(shown.contains("It closed when I opened the Shop.") and shown.contains(b.log) and shown.contains(b.settings) and shown.contains(b.system), "See what is sent shows all of it")

	# --- no build offers reports until the relay's address is in ---------------
	var main_src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(main_src.contains("if real_run and reports_on():\n") and main_src.count("Report.find_crash()") == 1, "main.gd looks for a crash only in a real run, with reports on")
	check(FileAccess.get_file_as_string("res://gui/settings_pages.gd").contains('w.main.open_report("manual")))] if w.main.reports_on() else []'), "Settings shows Report a problem only with reports on")
	check(Report.URL == "" or Report.URL.begins_with("https://"), "the relay's address is https, or not set yet")

	process_frame.connect(_frame)


func _frame() -> void:
	frames += 1
	if frames == 1:
		_window()
		check(server.listen(PORT, "127.0.0.1") == OK, "the stand-in relay listens")
		Report.send(app, Report.bundle("test", "hello", "9.9.9", "s", {}, "log"), "http://127.0.0.1:%d/report" % PORT, func(ok: bool, why: String): sent.append([ok, why]))
		Report.send(app, {}, "", func(ok: bool, why: String): sent.append([ok, why]))
	if server.is_connection_available():
		var peer := server.take_connection()
		for i in 200:
			peer.poll()
			var n := peer.get_available_bytes()
			if n > 0:
				got += peer.get_utf8_string(n)
			if got.contains("\r\n\r\n") and got.get_slice("\r\n\r\n", 1).ends_with("}"):
				break
			OS.delay_msec(5)
		peer.put_data("HTTP/1.1 200 OK\r\nContent-Length: 11\r\nConnection: close\r\n\r\n{\"ok\":true}".to_utf8_buffer())
	if sent.size() == 2 or frames > 1500:
		var body = JSON.parse_string(got.get_slice("\r\n\r\n", 1))
		check(got.begins_with("POST /report ") and got.to_lower().contains("content-type: application/json"), "Send POSTs JSON to the relay")
		check(typeof(body) == TYPE_DICTIONARY and body.get("kind") == "test" and body.get("note") == "hello" and body.get("log") == "log", "the report arrives whole")
		check(sent.size() == 2 and sent.any(func(s): return s[0]) and sent.any(func(s): return not s[0] and s[1] != ""), "sent is told as sent; with no relay it says why not")
		server.stop()
		app.free()
		clear_dir(ROOT.path_join("logs"))
		DirAccess.remove_absolute(ROOT.path_join("seen.json"))
		DirAccess.remove_absolute(ROOT.path_join("seen.json.bak"))
		DirAccess.remove_absolute(ROOT)
		print("REPORT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
		quit(0 if fails == 0 else 1)


func _window() -> void:
	# The window built without showing it, state by state.
	app = StubMain.new()
	root.add_child(app)
	win = ReportWindow.new()
	app.add_child(win)
	win.main = app
	win.kind = "manual"
	win.build()
	check(_button("Send report") != null and _button("Send report").disabled and _button("Cancel") != null, "Report a problem: Send is off until something is typed")
	var box: TextEdit = win.find_children("*", "TextEdit", true, false)[0]
	box.text = "The Shop went blank."
	box.text_changed.emit()
	check(not _button("Send report").disabled and win.note == "The Shop went blank.", "and on once it is")
	_button("See what is sent").pressed.emit()
	var peek: Array = win.find_children("*", "TextEdit", true, false).filter(func(n): return not n.is_queued_for_deletion())
	check(win.state == "peek" and peek.size() == 1 and not peek[0].editable and peek[0].text.contains("The Shop went blank.") and peek[0].text.contains("START Critter Overlay 9.9.9") and peek[0].text.contains("\"volume\""),
		"See what is sent shows the note, the computer and the settings")
	win.kind = "crash"
	win.crash_log = "the crashed run's log"
	win.note = ""
	win.state = "ask"
	win.build()
	check(not _button("Send report").disabled and _button("Don't send") != null, "the crash report can go with no note, or not at all")
	check(win.report().kind == "crash" and win.report().log == "the crashed run's log", "and holds the log of the run that crashed")
	win.why = "No connection."
	win.state = "failed"
	win.build()
	check(_button("Try again") != null and _button("Copy the report") != null and _button("Close") != null, "not sent: Try again, Copy the report, Close")
	app.report_win = win
	win.close()
	check(app.report_win == null and not win.visible, "closed, main.gd forgets it")


func _button(text: String) -> Button:
	for b in win.find_children("*", "Button", true, false):
		if b.text == text and not b.is_queued_for_deletion():
			return b
	return null
