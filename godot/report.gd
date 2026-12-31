## Crash reports and "Report a problem": finding a crash, what a report holds,
## and sending it.
##
## Nothing is sent unless the player presses Send (gui/report_window.gd), and
## the window shows the whole report first. A report is the app's version and
## screens (the log's START line), the settings, the end of a log file and
## whatever the player typed. The Windows user name is taken out of all of it.
##
## A crash is found at the next start. A player build's log has nothing in it
## about a crash (tried: --crash-test leaves no crash lines), so the app keeps
## a mark while a real run is going (user://running.json), written at the
## start, again each minute, and removed when the app ends as it should
## (main.gd _quit). A mark still there at the start means the run before never
## reached its end. Windows shutting down or signing out ends the app the
## same way, and is no fault of the app: the System event log says whether
## that happened (session_ended), and then nothing is offered. What is left
## is a crash, or the app ended from Task Manager because it looked dead:
## the report is offered, once, with the end of that run's log.
##
## Reports go to a small relay (tools/report-relay), which files them in a
## private inbox. The app holds no key: the relay does.
extends RefCounted

const UserFolder := preload("res://user_folder.gd")   # keeps tests and tools out of the player's folder

const URL := "https://critter-reports.critteroverlay.workers.dev/report"   # the relay (tools/report-relay)
const LOGS := "user://logs"
const MARK := "user://running.json"   # there while a real run is going
const SESSION_EVENTS := "1074,6006,6008,41,7002"   # shutdown asked for, clean shutdown, dirty shutdown (two), sign-out
const SLACK_S := 120                 # Windows logs a shutdown a little before it ends the app
const READ_MAX := 400000             # bytes read from the end of a log
const LOG_MAX := 30000               # characters of log in a report
const NOTE_MAX := 2000
const SETTINGS_MAX := 12000
const KINDS: Array[String] = ["crash", "manual", "test"]


static func read_end(path: String, most := READ_MAX) -> String:
	# The end of a file as text. A log another copy cut short has a run of
	# zero bytes in it: taken out.
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return ""
	var n := f.get_length()
	if n > most:
		f.seek(n - most)
	var bytes := f.get_buffer(mini(n, most))
	f.close()
	var kept := PackedByteArray()
	for b in bytes:
		if b != 0:
			kept.append(b)
	return kept.get_string_from_utf8()


static func mark(path: String, version: String) -> void:
	# This run is going, as of now.
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"alive": int(Time.get_unix_time_from_system()), "version": version}))
		f.close()


static func unmark(path: String) -> void:
	# This run ended as it should.
	DirAccess.remove_absolute(path)


static func ended_badly(path: String) -> Dictionary:
	# The run before this one, if it never reached its end: {"alive": when it
	# was last known to be going, "version"}. {} if it ended as it should, or
	# there was none. Call it before mark().
	if not FileAccess.file_exists(path):
		return {}
	var out := {"alive": int(FileAccess.get_modified_time(path)), "version": ""}
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(d) == TYPE_DICTIONARY:
		# A damaged time gives way to the file's own: it can't be later than that.
		var alive = d.get("alive")
		if alive is float and alive > 0.0 and alive < out.alive + 60.0:
			out.alive = int(alive)
		out.version = str(d.get("version", ""))
	return out


static func end_line(before: Dictionary, ended: int) -> String:
	# The log's line about a run that never reached its end: whether Windows
	# ended it, when it was last known to be going (its mark is written again
	# each minute) and which version it was. Without the time there is no
	# telling what the PC was doing when it stopped (a run found dead on
	# 2026-12-21 had been started eight days before).
	var version := str(before.get("version", ""))
	return "REPORT the last run did not reach its end; Windows ended the session: %s; last going %s UTC, version %s" % [
		{1: "yes", 0: "no"}.get(ended, "could not tell"),
		Time.get_datetime_string_from_unix_time(int(before.get("alive", 0)), true),
		version if version != "" else "unknown"]


static func last_log(dir := LOGS) -> String:
	# The end of the log of the run before this one: the newest of the
	# earlier logs Godot keeps (it sets the last one aside at each start).
	var files := Array(DirAccess.get_files_at(dir)).filter(func(n): return n.ends_with(".log") and n != "godot.log")
	files.sort()   # named by date
	return read_end(dir.path_join(files[-1])) if not files.is_empty() else ""


static func session_ended(since: int) -> int:
	# Whether Windows shut down, restarted or signed out at or after `since`
	# (the System event log): 1 yes, 0 no, -1 could not tell. It starts
	# PowerShell and takes a second or two: call it from a thread.
	if OS.get_name() != "Windows":
		return -1
	var cmd := "$t=[DateTimeOffset]::FromUnixTimeSeconds(%d).LocalDateTime; @(Get-WinEvent -FilterHashtable @{LogName='System'; Id=%s; StartTime=$t} -MaxEvents 1 -ErrorAction SilentlyContinue).Count" % [since, SESSION_EVENTS]
	var out := []
	var code := OS.execute("powershell", PackedStringArray(["-NoProfile", "-NonInteractive", "-Command", cmd]), out)
	var text := str(out[0]).strip_edges() if not out.is_empty() else ""
	if code != 0 or not text.is_valid_int():
		return -1
	return 1 if int(text) > 0 else 0


static func scrub(text: String, user := "") -> String:
	# The Windows user name out of paths and anywhere else it shows. Their
	# folder can have another name (a renamed account keeps its old one), so
	# what stands after Users\ goes, whatever it is.
	text = RegEx.create_from_string("(?i)([\\\\/]users[\\\\/]+)[^\\\\/:*?\"<>|\\r\\n]+").sub(text, "$1<user>", true)
	if user == "":
		user = OS.get_environment("USERNAME")
	if user.length() < 2:
		return text
	var re := RegEx.new()
	var escaped := ""
	for ch in user:
		escaped += ("\\" + ch) if "\\^$.|?*+()[]{}".contains(ch) else ch
	if re.compile("(?i)(?<![A-Za-z0-9])" + escaped + "(?![A-Za-z0-9])") != OK:
		return text
	return re.sub(text, "<user>", true)


static func tail(text: String, most: int) -> String:
	# The last `most` characters, from the start of a line.
	if text.length() <= most:
		return text
	var cut := text.substr(text.length() - most)
	var nl := cut.find("\n")
	return cut.substr(nl + 1) if nl >= 0 and nl < 400 else cut


static func bundle(kind: String, note: String, version: String, system: String, settings_data: Dictionary, log: String, user := "") -> Dictionary:
	# What is sent, all of it text the player can read first (as_text).
	return {
		"kind": kind if kind in KINDS else "manual",
		"version": version,
		"when": Time.get_datetime_string_from_system(true) + "Z",
		"note": scrub(note.strip_edges().left(NOTE_MAX), user),
		"system": scrub(system, user).left(600),
		"settings": scrub(JSON.stringify(settings_data, " "), user).left(SETTINGS_MAX),
		"log": tail(scrub(log.replace("\r\n", "\n"), user), LOG_MAX),
	}


static func as_text(b: Dictionary) -> String:
	# The report as the player sees it under "See what is sent".
	var kind := {"crash": "Crash report", "manual": "Problem report", "test": "Test report"}
	return "\n".join(PackedStringArray([
		"%s from Critter Overlay %s, %s" % [kind.get(b.kind, "Report"), b.version, b.when], "",
		"Your note:", b.note if b.note != "" else "(none)", "",
		"Your computer:", b.system, "",
		"Your settings:", b.settings, "",
		"The app's log:", b.log]))


static func send(parent: Node, b: Dictionary, url: String, done: Callable) -> void:
	# POSTs the report to the relay. done(ok, why) once, either way.
	if url == "":
		done.call(false, "Reports are not set up in this build.")
		return
	var http := HTTPRequest.new()
	http.timeout = 25.0
	parent.add_child(http)
	http.request_completed.connect(func(result: int, code: int, _headers: PackedStringArray, _body: PackedByteArray):
		http.queue_free()
		if result != HTTPRequest.RESULT_SUCCESS:
			done.call(false, "The report could not be sent. Check your internet connection and try again.")
		elif code < 200 or code >= 300:
			done.call(false, "The report was not accepted (code %d). Try again later." % code)
		else:
			done.call(true, ""))
	var err := http.request(url, PackedStringArray(["Content-Type: application/json", "X-Critter-Report: 1"]), HTTPClient.METHOD_POST, JSON.stringify(b))
	if err != OK:
		http.queue_free()
		done.call(false, "The report could not be sent (error %d)." % err)
