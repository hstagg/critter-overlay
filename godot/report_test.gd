extends SceneTree
## Crash reports and Report a problem (report.gd, gui/report_window.gd):
## godot --headless --path godot -s res://report_test.gd
##
## The mark a run leaves when it never reaches its end, the log that goes with
## it, the Windows event log read for a shutdown, what a report holds and that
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
var began := 0           # ms: the relay gets 20 s, not a count of frames, which fly by here
var win: Window
var app: StubMain
var peer: StreamPeerTCP
var answered := false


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


func _privacy() -> void:
	# The app's own Privacy text (Settings > System) says what a build with
	# reports on can send. It said "Nothing about you or your critters is
	# sent" after the relay's address went in.
	var text: String = load("res://gui/settings_pages.gd").PRIVACY
	check(Report.URL == "" or (text.contains("only when you press Send") and text.contains("Report a problem")),
		"with reports on, the Privacy text says when a report is sent")
	check(text.contains("Windows user name taken out") and text.contains("read all of it first"), "and what is in one")
	# The Steam build never asks GitHub (updater.gd steam), and says so.
	var pages: GDScript = load("res://gui/settings_pages.gd")
	check(pages.privacy(false) == text and text.contains("ask GitHub"), "the Privacy text says the app looks for updates")
	var on_steam: String = pages.privacy(true)
	check(not on_steam.contains("GitHub") and on_steam.contains("Steam keeps it up to date") and on_steam.contains("only when you press Send"),
		"the Steam build's says Steam does, and the rest stays")


func _init() -> void:
	_privacy()
	var crash := "START Critter Overlay 3.3.3 | Windows\nSIGHTING kitten common\nCRASH TEST: crashing on purpose (now)\n"

	# --- a run that never reached its end --------------------------------------
	var logs := ROOT.path_join("logs")
	var mark := ROOT.path_join("running.json")
	clear_dir(logs)
	DirAccess.make_dir_recursive_absolute(logs)
	DirAccess.remove_absolute(mark)
	check(Report.ended_badly(mark).is_empty(), "no mark: the run before ended as it should (or there was none)")
	Report.mark(mark, "3.3.3")
	var before := Report.ended_badly(mark)
	check(before.get("version") == "3.3.3" and absi(int(before.get("alive", 0)) - int(Time.get_unix_time_from_system())) < 5, "a mark left behind says the run never ended, and when it was last going")
	Report.unmark(mark)
	check(Report.ended_badly(mark).is_empty(), "a run that ends as it should takes its mark with it")
	check(Report.end_line({"alive": 1797881798, "version": "3.5.0"}, 0) == "REPORT the last run did not reach its end; Windows ended the session: no; last going 2026-12-21 19:36:38 UTC, version 3.5.0", "the log says when that run was last going, and which version it was")
	check(Report.end_line({"alive": 1797881798, "version": ""}, -1).ends_with("Windows ended the session: could not tell; last going 2026-12-21 19:36:38 UTC, version unknown"), "and says so when the version or the event log could not be read")
	put(mark, "{\"alive\": 17")
	check(Report.ended_badly(mark).get("alive", 0) > 1000, "a mark cut short in the writing still counts, by its file time")
	for wrong in ["null", "\"abc\"", "[]", "{}", "true", "-7", "1e300", "1e999"]:
		put(mark, "{\"alive\": %s, \"version\": \"3.5.0\"}" % wrong)
		var got := Report.ended_badly(mark)
		check(got.get("version") == "3.5.0" and absi(got.alive - int(Time.get_unix_time_from_system())) < 60, "and so does one whose time is %s" % wrong)
	DirAccess.remove_absolute(mark)
	check(Report.last_log(logs) == "", "no earlier log: nothing to send with it")
	put(logs.path_join("godot.log"), "this run")
	put(logs.path_join("godot2026-12-01T10.00.00.log"), "older")
	put(logs.path_join("godot2026-12-02T10.00.00.log"), crash)
	check(Report.last_log(logs) == crash, "the log of the run before is the newest of the earlier ones, not this run's")
	if OS.get_name() == "Windows":
		check(Report.session_ended(int(Time.get_unix_time_from_system()) + 3600) == 0, "the event log is read: Windows has not shut down in the hour to come")
	put(logs.path_join("cut.log"), "abc")
	var f := FileAccess.open(logs.path_join("cut.log"), FileAccess.READ_WRITE)
	f.seek_end()
	f.store_buffer(PackedByteArray([0, 0, 0, 0]))
	f.store_string("def")
	f.close()
	check(Report.read_end(logs.path_join("cut.log")) == "abcdef", "zero bytes in a log another copy cut short are left out")

	# --- what a report holds --------------------------------------------------
	check(Report.scrub("C:\\Users\\Robin Hale\\AppData and c:/users/robin hale/x", "Robin Hale") == "C:\\Users\\<user>\\AppData and c:/users/<user>/x", "the Windows user name is taken out of paths, whatever its case")
	check(Report.scrub('was ("C:\\Users\\robin.OLD PC\\AppData\\x.exe" --a), {"d": "C:\\\\Users\\\\Røbin\\\\x"} D:/users/J/y', "Robin Hale")
		== 'was ("C:\\Users\\<user>\\AppData\\x.exe" --a), {"d": "C:\\\\Users\\\\<user>\\\\x"} D:/users/<user>/y', "and so is their folder's, when it is another")
	check(Report.scrub("C:\\Users\\J\\x", "J") == "C:\\Users\\<user>\\x", "and a name of one letter")
	check(Report.scrub("two users/players here", "Robin Hale") == "two users/players here", "a word that isn't a folder stays")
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
	check(b.log.length() <= Report.LOG_MAX and b.log.ends_with(crash) and not b.log.contains("\r"), "the end of the log, its last lines and all, cut to size")
	check(json.length() < 60000, "small enough for the inbox (%d characters)" % json.length())
	check(Report.bundle("nonsense", "", "1", "", {}, "").kind == "manual", "an unknown kind is filed as a problem report")
	var shown := Report.as_text(b)
	check(shown.contains("It closed when I opened the Shop.") and shown.contains(b.log) and shown.contains(b.settings) and shown.contains(b.system), "See what is sent shows all of it")

	# --- main.gd: the mark, and no build offers reports until the relay's address is in
	var main_src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(main_src.contains("if not before.is_empty() and reports_on():\n\t\t\t_crash_check(before)"), "main.gd offers a crash report only with reports on")
	check(main_src.find("Report.ended_badly(Report.MARK)") > 0 and main_src.find("Report.ended_badly(Report.MARK)") < main_src.find("Report.mark(Report.MARK, VERSION)"), "main.gd reads the last run's mark before it writes its own")
	check(main_src.contains("if ended == 0:\n\t\topen_report(\"crash\", log)"), "and offers nothing when Windows ended the session, or it could not tell")
	var quit_src := main_src.get_slice("\nfunc _quit(code: int) -> void:", 1).get_slice("\nfunc ", 0)
	check(quit_src.contains("if marked:\n\t\tReport.unmark(Report.MARK)") and quit_src.find("Report.unmark(") < quit_src.find("OS.kill("), "main.gd _quit takes its own mark away before the process goes")
	check(FileAccess.get_file_as_string("res://gui/settings_pages.gd").contains('w.main.open_report("manual")))] if w.main.reports_on() else []'), "Settings shows Report a problem only with reports on")
	check(Report.URL == "" or Report.URL.begins_with("https://"), "the relay's address is https, or not set yet")

	process_frame.connect(_frame)


func _frame() -> void:
	frames += 1
	if frames == 1:
		began = Time.get_ticks_msec()
		_window()
		check(server.listen(PORT, "127.0.0.1") == OK, "the stand-in relay listens")
		Report.send(app, Report.bundle("test", "hello", "9.9.9", "s", {}, "log"), "http://127.0.0.1:%d/report" % PORT, func(ok: bool, why: String): sent.append([ok, why]))
		Report.send(app, {}, "", func(ok: bool, why: String): sent.append([ok, why]))
	# The stand-in relay, a little each frame: the sender needs frames too.
	if peer == null and server.is_connection_available():
		peer = server.take_connection()
	if peer != null and not answered:
		peer.poll()
		var n := peer.get_available_bytes()
		if n > 0:
			got += peer.get_utf8_string(n)
		if got.contains("\r\n\r\n") and got.get_slice("\r\n\r\n", 1).ends_with("}"):
			answered = true
			peer.put_data("HTTP/1.1 200 OK\r\nContent-Length: 11\r\nConnection: close\r\n\r\n{\"ok\":true}".to_utf8_buffer())
	if sent.size() == 2 or Time.get_ticks_msec() - began > 20000:
		var body = JSON.parse_string(got.get_slice("\r\n\r\n", 1))
		check(got.begins_with("POST /report ") and got.to_lower().contains("content-type: application/json"), "Send POSTs JSON to the relay")
		check(typeof(body) == TYPE_DICTIONARY and body.get("kind") == "test" and body.get("note") == "hello" and body.get("log") == "log", "the report arrives whole")
		check(sent.size() == 2 and sent.any(func(s): return s[0]) and sent.any(func(s): return not s[0] and s[1] != ""), "sent is told as sent; with no relay it says why not")
		server.stop()
		app.free()
		clear_dir(ROOT.path_join("logs"))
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
	var box: TextEdit = _card().find_children("*", "TextEdit", true, false)[0]
	box.text = "The Shop went blank."
	box.text_changed.emit()
	check(not _button("Send report").disabled and win.note == "The Shop went blank.", "and on once it is")
	_button("See what is sent").pressed.emit()
	var peek: Array = _card().find_children("*", "TextEdit", true, false)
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


func _card() -> Node:
	# What the window shows now: the last thing build() added (what it
	# replaced is still there, waiting to be freed).
	return win.get_child(win.get_child_count() - 1)


func _button(text: String) -> Button:
	for b in _card().find_children("*", "Button", true, false):
		if b.text == text:
			return b
	return null
