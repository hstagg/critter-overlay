extends SceneTree
## Headless checks for the Steam build (docs/steam-build-plan.md, stage 1):
## the "Windows Steam" export preset, and what its `steam` feature tag does.
##
## A test run has no export feature tags, so the tag is set by hand on the
## two things that read it (edition.gd and updater.gd keep it in a `steam`
## var), and the presets file is read as text. Each part is checked with the
## tag and without it: without it nothing may change.
##
## What only the built folder can show (the tag really is in the exe, the
## same save folder in use, the tray, a second copy refused) is
## tools\soak\vm\steam_check.ps1, on the test VM.
## Run: godot --headless --path godot --script res://steam_build_test.gd

const Edition := preload("res://edition.gd")
const Updater := preload("res://updater.gd")

var fails := 0
var checks := 0
var tmp := OS.get_temp_dir().path_join("critter_steam_build_test")


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame   # the root is in the tree from the first frame
	_presets()
	_save_folder()
	_edition()
	_mark()
	await _updater()
	print("steam_build_test: %d checks, %d failed" % [checks, fails])
	quit(0 if fails == 0 and checks > 0 else 1)


# --- The export presets ------------------------------------------------------------

func _presets() -> void:
	var cfg := ConfigFile.new()
	check(cfg.load("res://export_presets.cfg") == OK, "export_presets.cfg reads")
	var by_name := {}
	for s in cfg.get_sections():
		if s.begins_with("preset.") and not s.ends_with(".options"):
			by_name[str(cfg.get_value(s, "name", ""))] = s
	for n in ["Windows Desktop", "Windows Admin", "Windows Steam"]:
		check(by_name.has(n), "there is a preset called %s" % n)
	if not by_name.has("Windows Steam") or not by_name.has("Windows Desktop"):
		return
	var steam: String = by_name["Windows Steam"]
	var player: String = by_name["Windows Desktop"]

	# The tag, on the Steam preset only.
	check(cfg.get_value(steam, "custom_features") == "steam", "the Steam preset carries the steam tag and nothing else")
	check(cfg.get_value(steam, "platform") == "Windows Desktop", "it is a Windows export")
	for n in by_name:
		if n != "Windows Steam":
			var tags := str(cfg.get_value(by_name[n], "custom_features", "")).split(",", false)
			check(not "steam" in Array(tags).map(func(t): return t.strip_edges()), "%s does not carry the steam tag" % n)
	check(cfg.get_value(player, "custom_features") == "", "the player build carries no feature tag")
	if by_name.has("Windows Admin"):
		check(cfg.get_value(by_name["Windows Admin"], "custom_features") == "admin", "the admin build carries only its own tag")

	# What goes in: the player build's files exactly, so no Admin page and no tests.
	var excluded := Array(str(cfg.get_value(steam, "exclude_filter")).split(",", false)).map(func(t): return t.strip_edges())
	for f in ["admin.gd", "gui/admin_page.gd", "*_test.gd", "test_data/*", "critters/kit/fixtures.gd", "gui/book_cards.gd", "gui/book_ticks.gd", "critters/drawn.gd", "critters/*_drawn.gd", "art/drawn/*"]:
		check(f in excluded, "the Steam build leaves out %s" % f)
	check(cfg.get_value(steam, "exclude_filter") == cfg.get_value(player, "exclude_filter"), "it leaves out what the player build leaves out")
	check(cfg.get_value(steam, "include_filter") == cfg.get_value(player, "include_filter"), "and takes in what it takes in")
	check(cfg.get_value(steam, "export_filter") == cfg.get_value(player, "export_filter"), "with the same export filter")

	# The exe's own options (icon, embedded pack, version stamps) are the player build's.
	var so := steam + ".options"
	var po := player + ".options"
	var same := cfg.has_section(so) and cfg.has_section(po) and cfg.get_section_keys(so) == cfg.get_section_keys(po)
	var differ := []
	if same:
		for k in cfg.get_section_keys(po):
			if cfg.get_value(so, k) != cfg.get_value(po, k):
				differ.append(k)
	check(same and differ.is_empty(), "the Steam exe's options are the player exe's (%s)" % [differ])

	# Its own folder, so a Steam export never lands in the installer's.
	var out := str(cfg.get_value(steam, "export_path"))
	check(out == "../build-steam/CritterOverlay.exe", "the Steam build exports to build-steam (%s)" % out)
	for n in by_name:
		if n != "Windows Steam":
			check(str(cfg.get_value(by_name[n], "export_path")).get_base_dir() != out.get_base_dir(), "%s exports somewhere else" % n)


# --- The save folder -----------------------------------------------------------------

func _save_folder() -> void:
	# The Steam build is the same project, so it keeps its saves where the
	# player build does (an itch player who moves to Steam keeps everything).
	# The tag could only change that through a "....steam" override in
	# project.godot: there must be none, for any setting.
	var cfg := ConfigFile.new()
	check(cfg.load("res://project.godot") == OK, "project.godot reads")
	var overridden := []
	for s in cfg.get_sections():
		for k in cfg.get_section_keys(s):
			if k.ends_with(".steam") or ".steam." in k:
				overridden.append("%s/%s" % [s, k])
	check(overridden.is_empty(), "no project setting is changed for the steam tag (%s)" % [overridden])
	check(ProjectSettings.get_setting("application/config/use_custom_user_dir") == true
		and ProjectSettings.get_setting("application/config/custom_user_dir_name") == "Critter Overlay",
		"the save folder is Critter Overlay, as the installer's copy has it")


# --- The edition -------------------------------------------------------------------

func _edition() -> void:
	var dir := tmp.path_join("edition")
	_wipe(dir)
	check(not Edition.new().steam, "this run is not the Steam build")

	# A first Steam start on a PC with no saves: full, and not a Founder.
	var e = Edition.new()
	e.path = dir.path_join("edition.json")
	e.steam = true
	e.decide([dir.path_join("settings.json")], [], false, "3.7.0")
	check(e.which() == "full" and e.is_full(), "the Steam build is full on a new PC (%s)" % e.which())
	var saved = JSON.parse_string(FileAccess.get_file_as_string(e.path))
	check(typeof(saved) == TYPE_DICTIONARY and saved.get("founder") == false, "and edition.json says not a Founder, so a free copy on the same PC stays free")

	# The same start without the tag: free, as before.
	_wipe(dir)
	e = Edition.new()
	e.path = dir.path_join("edition.json")
	e.decide([dir.path_join("settings.json")], [], false, "3.7.0")
	check(e.which() == "free", "without the tag a new PC is free (%s)" % e.which())

	# A player who had the game before the split (an itch copy's saves):
	# still a Founder on Steam.
	_wipe(dir)
	_write(dir.path_join("settings.json"), "{}".to_utf8_buffer())
	e = Edition.new()
	e.path = dir.path_join("edition.json")
	e.steam = true
	e.decide([dir.path_join("settings.json")], [], false, "3.7.0")
	check(e.which() == "founder" and e.is_full(), "an earlier player's saves make a Founder on Steam too (%s)" % e.which())


# --- The mark beside the saves -----------------------------------------------------

func _mark() -> void:
	# The itch copy's uninstaller deletes no saves where the Steam copy has
	# left its mark. Two languages, one file name: they must agree.
	var dir := tmp.path_join("mark")
	_wipe(dir)
	var at := dir.path_join(Edition.STEAM_MARK.get_file())
	Edition.mark_steam(at)
	var said := FileAccess.get_file_as_string(at)
	check(said.contains("Steam") and said.contains("itch.io"), "the Steam copy leaves its mark, which says what it is (%s)" % said)
	_write(at, "older words".to_utf8_buffer())
	Edition.mark_steam(at)
	check(FileAccess.get_file_as_string(at) == "older words", "a mark that is there is left as it is")
	check(Edition.STEAM_MARK.get_base_dir() == "user://", "it lies beside the saves (%s)" % Edition.STEAM_MARK)
	var iss := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../installer/installer-v3.iss"))
	check(iss.contains("FileExists(ExpandConstant('{userappdata}\\%s\\%s'))" % [ProjectSettings.get_setting("application/config/custom_user_dir_name"), Edition.STEAM_MARK.get_file()]),
		"and the uninstaller looks for it there, by that name")


# --- The updater -------------------------------------------------------------------

func _updater() -> void:
	# A PC that also has the itch copy: it was part way through an update,
	# and has an old installer waiting to be tidied away.
	var dir := tmp.path_join("updater")
	_wipe(dir)
	var store := JSON.stringify({"etag": "x", "pending": {"from": "3.6.0", "to": "9.9.9"}, "tries": {"9.9.9": 1}, "bad": {},
		"release": {"version": "9.9.9", "page": "https://example.com", "url": "https://example.com/a.exe", "size": 1, "sha256": "0".repeat(64)}})
	_write(dir.path_join("update.json"), store.to_utf8_buffer())
	_write(dir.path_join("CritterOverlaySetup-3.6.0.exe"), PackedByteArray([1]))
	var tcp := TCPServer.new()
	check(tcp.listen(0, "127.0.0.1") == OK, "the stand-in GitHub listens")
	var api := "http://127.0.0.1:%d/release" % tcp.get_local_port()

	var plain = Updater.new()
	check(not plain.steam, "this run's updater is not the Steam build's")
	plain.free()

	var u = Updater.new()
	u.dir = dir
	u.version = "3.7.0"
	u.api_url = api
	u.allow_http = true
	u.installed = true
	u.steam = true
	root.add_child(u)
	check(u.release.is_empty(), "the Steam build does not read update.json")
	check(u.on_launch().is_empty() and u.state == "idle", "it reports no update after a launch")
	check(FileAccess.file_exists(dir.path_join("CritterOverlaySetup-3.6.0.exe")), "and tidies nothing away")
	var answered := []
	u.check(true, func(ok): answered.append(ok))
	u.check(false, func(ok): answered.append(ok))
	check(answered == [false, false] and u.state == "idle", "Check now and the daily check do nothing (%s, %s)" % [answered, u.state])
	check(u.get_children().is_empty(), "no request is made")
	u.resume()
	u.retry()
	u.release = {"version": "9.9.9", "page": "https://example.com", "url": "https://example.com/a.exe", "size": 1, "sha256": ""}
	check(not u.one_click(), "nothing can be downloaded, even with a release known")
	u.download()
	check(u.fetch == null and u.state == "idle", "Download does nothing")
	u.state = "ready"
	var err: String = u.install(true)
	check(err != "" and u.state == "ready", "and nothing is installed (%s)" % err)
	for i in 30:
		await process_frame
	check(not tcp.is_connection_available(), "GitHub was never asked")
	check(FileAccess.get_file_as_string(dir.path_join("update.json")) == store, "update.json is left as the itch copy wrote it")
	u.queue_free()
	await process_frame

	# The same PC, the same calls, without the tag: the updater as it was.
	var v = Updater.new()
	v.dir = dir
	v.version = "3.7.0"
	v.api_url = api
	v.allow_http = true
	v.installed = true
	root.add_child(v)
	check(str(v.release.get("version", "")) == "9.9.9", "without the tag update.json is read")
	var out: Dictionary = v.on_launch()
	check(out.get("result") == "failed" and out.get("version") == "9.9.9", "and the update under way is reported (%s)" % [out])
	check(not FileAccess.file_exists(dir.path_join("CritterOverlaySetup-3.6.0.exe")), "and the old installer tidied away")
	v.check(true)
	check(v.state == "checking", "and Check now asks GitHub (%s)" % v.state)
	var until := Time.get_ticks_msec() + 5000
	while Time.get_ticks_msec() < until and not tcp.is_connection_available():
		await process_frame
	check(tcp.is_connection_available(), "which the stand-in hears")
	v.queue_free()
	tcp.stop()
	await process_frame


# --- Small things ------------------------------------------------------------------

func _wipe(d: String) -> void:
	var da := DirAccess.open(d)
	if da != null:
		for f in da.get_files():
			da.remove(f)
	DirAccess.make_dir_recursive_absolute(d)


func _write(path: String, bytes: PackedByteArray) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer(bytes)
	f.close()
