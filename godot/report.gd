## Crash reports and "Report a problem": finding a crash, what a report holds,
## and sending it.
##
## Nothing is sent unless the player presses Send (gui/report_window.gd), and
## the window shows the whole report first. A report is the app's version and
## screens (the log's START line), the settings, the end of a log file and
## whatever the player typed. The Windows user name is taken out of all of it.
##
## A crash is found at the next start, in the log files Godot keeps
## (user://logs): the engine's crash handler writes its lines there as the
## app dies. Each earlier log is looked at once, so one crash is offered once.
## A run that Windows ended (shutdown, sign-out, Task Manager) leaves no such
## lines and is not offered: Report a problem in Settings is for those.
##
## Reports go to a small relay (tools/report-relay), which files them in a
## private inbox. The app holds no key: the relay does.
extends RefCounted

const SaveFile := preload("res://save_file.gd")

const URL := ""                      # the relay; empty until it is deployed
const LOGS := "user://logs"
const SEEN := "user://reports-seen.json"   # the earlier logs already looked at
const SIGNS: Array[String] = ["Program crashed", "CrashHandlerException", "Dumping the backtrace"]
const OLD_S := 7 * 86400             # a crash older than this is not offered
const READ_MAX := 400000             # bytes read from the end of a log
const LOG_MAX := 30000               # characters of log in a report
const NOTE_MAX := 2000
const SETTINGS_MAX := 12000
const KINDS: Array[String] = ["crash", "manual", "test"]


static func crashed(text: String) -> bool:
	for s in SIGNS:
		if text.contains(s):
			return true
	return false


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


static func find_crash(dir := LOGS, seen_path := SEEN, now := -1) -> Dictionary:
	# The newest earlier run that ended in a crash and has not been offered:
	# {"file": name, "log": text}, or {}. Every earlier log there is then
	# marked as looked at.
	if now < 0:
		now = int(Time.get_unix_time_from_system())
	var record = SaveFile.read(seen_path)
	var seen := {}
	if typeof(record) == TYPE_DICTIONARY and typeof(record.get("files")) == TYPE_ARRAY:
		for v in record["files"]:
			seen[str(v)] = true
	var found := {}
	var names := []
	var files := Array(DirAccess.get_files_at(dir))
	files.sort()   # named by date: the newest last
	for name in files:
		if not name.ends_with(".log") or name == "godot.log":
			continue   # godot.log is this run's
		names.append(name)
		if seen.has(name):
			continue
		var path: String = dir.path_join(name)
		if now - int(FileAccess.get_modified_time(path)) > OLD_S:
			continue
		var text := read_end(path)
		if crashed(text):
			found = {"file": name, "log": text}
	if names != Array(seen.keys()):
		SaveFile.write(seen_path, {"files": names})
	return found


static func scrub(text: String, user := "") -> String:
	# The Windows user name out of paths and anywhere else it shows.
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
