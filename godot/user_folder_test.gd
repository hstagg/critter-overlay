extends SceneTree
## A script that forgets to name a save file cannot reach the player's
## (user_folder.gd): godot --headless --path godot -s res://user_folder_test.gd
##
## The runs below are real ones. Each starts Godot again on this same file,
## with APPDATA at a made-up AppData\Roaming that holds a player's files, to
## load one script and save to its usual place. Every file there must stay as
## it was. Two more runs show the test would notice: a run given an APPDATA of
## its own and a run with --real-save do write in the game's folder.

# What each script writes when nobody tells it where.
const SAVES := {
	"economy": "economy.json", "settings": "settings.json", "codes": "codes.json", "customs": "custom/zz/custom.json",
	"save_file": "economy.json", "updater": "updates/update.json", "report": "running.json", "second_launch": "second-launch",
}
const ROOT := "critter_user_folder_test_"
const THEIRS := '{"theirs": "%s"}'

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--child"):
		_save_as_usual(args[args.find("--child") + 1])
		quit()
		return
	_check_who()
	_check_runs()
	_check_every_script()
	print("USER FOLDER TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func _save_as_usual(name: String) -> void:
	# The child: one script, loaded and used as a scratch script would. Never
	# outside the made-up AppData, whatever went wrong before.
	if not OS.get_user_data_dir().contains(ROOT):
		print("NOT IN THE MADE-UP APPDATA: ", OS.get_user_data_dir())
		return
	var s = load("res://%s.gd" % name)
	match name:
		"economy", "settings", "codes":
			var it = s.new()
			it.save()
			if it is Node:
				it.free()
		"customs":
			DirAccess.make_dir_recursive_absolute(s.dir.path_join("zz"))
			s.all = {"zz": {"_dir": s.dir.path_join("zz"), "name": "Made up"}}
			s.save("zz")
		"save_file":
			s.write("user://economy.json", {"made": "up"})
		"updater":
			var it = s.new()
			it._save()
			it.free()
		"report":
			s.mark(s.MARK, "0.0.0")
		"second_launch":
			s.ask()


func _check_who() -> void:
	# Which runs are not the game. A build and the editor never get this far
	# (_static_init).
	var F = load("res://user_folder.gd")
	var real := "C:\\Users\\me\\AppData\\Roaming"
	for row in [
		[[], [], false, real, false, "the game from source in a window"],
		[[], ["--admin"], false, real, false, "the same with the Admin page"],
		[["res://main.tscn"], [], false, real, false, "the game's own scene by name"],
		[["main.tscn"], [], false, real, false, "the same, the short way"],
		[["--script", "x.gd"], [], true, real, true, "a test"],
		[["-s", "x.gd"], [], true, real, true, "a test, the short way"],
		[["--script", "x.gd"], [], false, real, true, "a script with a window"],
		[[], [], true, real, true, "the game with no screen"],
		[["res://gui/tray_demo.tscn"], [], false, real, true, "a demo scene"],
		[[], ["--demo=loaf"], false, real, true, "one critter's demo"],
		[[], ["--admin", "--admin-run=berries"], false, real, true, "an Admin button pressed by a flag"],
		[[], ["--set=sound.volume:0"], false, real, true, "a setting changed by a flag"],
		[[], ["--a-flag-not-written-yet"], false, real, true, "any other flag"],
		[["--script", "x.gd"], [], true, "", true, "a script with no APPDATA (Linux, a Mac)"],
		[["--script", "x.gd"], [], true, real.to_lower().replace("\\", "/") + "/", true, "a script, APPDATA written another way"],
		[["--script", "x.gd"], [], true, "C:\\Temp\\mine", false, "a script with an APPDATA of its own"],
		[["--script", "x.gd"], ["--real-save"], true, real, false, "a script that means the real save"],
	]:
		check(F.not_the_game(PackedStringArray(row[0]), PackedStringArray(row[1]), row[2], row[3]) == row[4],
			"%s %s" % [row[5], "keeps out of the player's folder" if row[4] else "has the usual folder"])


func _check_runs() -> void:
	var root := OS.get_temp_dir().path_join(ROOT + str(OS.get_process_id()))
	var was := OS.get_environment("APPDATA")
	for name in SAVES:
		var appdata := root.path_join(name).path_join("AppData/Roaming")
		var game := _players(appdata)
		var before := _files(game)
		_run(appdata, name, [])
		check(_files(game) == before, "%s.gd left the player's folder as it was: %s" % [name, _changed(before, _files(game))])
		check(FileAccess.file_exists(appdata.path_join("Critter Overlay tests").path_join(SAVES[name])), "%s.gd did save, in the tests' folder" % name)
	for row in [["own", [], "an APPDATA of its own"], ["real/AppData/Roaming", ["--real-save"], "--real-save"]]:
		var appdata := root.path_join(row[0])
		var game := _players(appdata)
		var before := _files(game)
		_run(appdata, "economy", row[1])
		check(_changed(before, _files(game)).has("economy.json"), "a run with %s saves in the game's folder" % row[2])
	OS.set_environment("APPDATA", was)
	_remove(root)


func _run(appdata: String, name: String, flags: Array) -> void:
	OS.set_environment("APPDATA", appdata.replace("/", "\\"))
	var out := []
	OS.execute(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--log-file", appdata.path_join("child.log"),
		"--script", "res://user_folder_test.gd", "--", "--child", name] + flags, out, true)
	check(not "".join(out).contains("SCRIPT ERROR") and not "".join(out).contains("NOT IN"), "%s.gd ran: %s" % [name, "".join(out)])


func _players(appdata: String) -> String:
	# A player's folder, with every file the scripts would write to.
	var game := appdata.path_join("Critter Overlay")
	for file in SAVES.values():
		var p := game.path_join(file)
		DirAccess.make_dir_recursive_absolute(p.get_base_dir())
		for x in ["", ".bak"]:
			var f := FileAccess.open(p + x, FileAccess.WRITE)
			f.store_string(THEIRS % (file + x))
			f.close()
	return game


func _files(dir: String, under := "") -> Dictionary:
	var out := {}
	for f in DirAccess.get_files_at(dir):
		out[under + f] = FileAccess.get_file_as_string(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out.merge(_files(dir.path_join(d), under + d + "/"))
	return out


func _changed(before: Dictionary, after: Dictionary) -> Array:
	return (before.keys() + after.keys().filter(func(k): return not before.has(k))).filter(func(k): return before.get(k) != after.get(k))


func _remove(dir: String) -> void:
	for d in DirAccess.get_directories_at(dir):
		_remove(dir.path_join(d))
	for f in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(f))
	DirAccess.remove_absolute(dir)


func _check_every_script() -> void:
	# A script written later that names a place in user:// must load
	# user_folder.gd too, itself or through what it preloads. Tests as well:
	# this one has no need to, as its parent run writes nothing there.
	var named := 0
	for path in _scripts("res://"):
		if path == "res://user_folder_test.gd" or not FileAccess.get_file_as_string(path).contains('"user://'):
			continue
		named += 1
		check(_loads(path).has("res://user_folder.gd"), "%s names a place in user://, so it must load user_folder.gd" % path)
	check(named > 30, "the scripts that name one were found: %d" % named)


func _scripts(dir: String) -> Array:
	var out := Array(DirAccess.get_files_at(dir)).filter(func(f): return f.ends_with(".gd")).map(func(f): return dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out += _scripts(dir.path_join(d))
	return out


func _loads(path: String, seen := {}) -> Dictionary:
	if seen.has(path):
		return seen
	seen[path] = true
	var re := RegEx.create_from_string('(?m)(?:preload\\(|^extends )"(res://[^"]+\\.gd)"')
	for m in re.search_all(FileAccess.get_file_as_string(path)):
		_loads(m.get_string(1), seen)
	return seen
