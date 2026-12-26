extends SceneTree
## Headless checks that a player's saves survive bad writes and bad files
## (save_file.gd, and how economy.gd and settings.gd use it).
## Run: godot --headless --path godot --script res://save_test.gd

const SaveFile := preload("res://save_file.gd")
const Economy := preload("res://economy.gd")
const Settings := preload("res://settings.gd")
# Not there: the developer's own Economy.INFINITE_FLAG mustn't change what loads.
const NO_FLAG := "user://save_test_no_infinite_flag"

var fails := 0
var checks := 0
var dir := OS.get_temp_dir().path_join("critter_save_test")


func hold(p: String, share: String) -> void:
	# Another program has p open for the next 0.7 s, letting others do `share`.
	var held := p + ".held"
	OS.create_process("powershell", ["-NoProfile", "-Command", "$f = [IO.File]::Open('%s', 'Open', 'Read', '%s'); Set-Content '%s' x; Start-Sleep -Milliseconds 700; $f.Close()" % [p, share, held]])
	for i in 1000:   # (PowerShell can be slow to start)
		if not FileAccess.file_exists(held):
			OS.delay_msec(20)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func put(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text)
	f.close()


func corrupt_copies(path: String) -> Array:
	return Array(DirAccess.get_files_at(path.get_base_dir())).filter(func(n): return n.begins_with(path.get_file() + ".corrupt-"))


func clean() -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	for n in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(n))


func _init() -> void:
	clean()
	var p := dir.path_join("a.json")

	# --- Writing keeps the last good copy.
	check(SaveFile.write(p, {"n": 1}), "a first write succeeds")
	check(SaveFile.read(p) == {"n": 1.0}, "and reads back")
	SaveFile.write(p, {"n": 2})
	check(SaveFile.read(p).n == 2.0 and SaveFile.read(p + ".bak").n == 1.0, "a second write keeps the first as .bak")
	check(not FileAccess.file_exists(p + ".tmp"), "no .tmp is left behind")

	# --- A damaged file is set aside, never overwritten, and the .bak is used.
	put(p, "{\"n\": 3, broken")
	var d = SaveFile.read(p)
	check(d != null and d.n == 1.0, "a damaged file falls back to the last good copy")
	var cc := corrupt_copies(p)
	check(cc.size() == 1 and FileAccess.get_file_as_string(dir.path_join(cc[0])) == "{\"n\": 3, broken", "the damaged file is kept byte for byte")
	SaveFile.write(p, {"n": 4})
	check(SaveFile.read(p).n == 4.0 and SaveFile.read(p + ".bak").n == 1.0, "the next write does not rotate the damaged file into .bak")

	# --- A crash between the two renames leaves the new copy as .tmp.
	DirAccess.remove_absolute(p)
	put(p + ".tmp", "{\"n\": 5}")
	check(SaveFile.read(p).n == 5.0, "with no file, a complete .tmp is the newest copy")

	# --- The renames failed (both files read-only): the last save is the .tmp.
	clean()
	put(p, "{\"n\": 6}")
	put(p + ".bak", "{\"n\": 5}")
	for f in [p, p + ".bak"]:
		FileAccess.set_read_only_attribute(f, true)
	SaveFile.write(p, {"n": 7})
	check(SaveFile.read(p).n == 7.0, "a save beside a read-only file is the one read")
	put(p + ".tmp", "{\"n\": 8")
	check(SaveFile.read(p).n == 6.0 and corrupt_copies(p + ".tmp").is_empty(), "but not one cut short")
	for f in [p, p + ".bak"]:
		FileAccess.set_read_only_attribute(f, false)

	# --- Another program (a backup) reads the file during the last save before
	# the game closes: the renames fail then too.
	clean()
	var q := dir.path_join("b.json")   # (still held in the next part)
	put(q, "{\"n\": 7}")
	hold(q, "Read")
	check(not SaveFile.write(q, {"n": 8}), "(it can't be replaced now)")
	check(SaveFile.read(q).n == 8.0, "a save beside a file in use is the one read")

	# --- Another program holds the file open as the game starts: not damage.
	clean()
	put(p, "{\"n\": 9}")
	put(p + ".bak", "{\"n\": 8}")
	hold(p, "None")
	check(FileAccess.open(p, FileAccess.READ) == null, "(it can't be opened now)")
	check(SaveFile.read(p).n == 9.0 and corrupt_copies(p).is_empty(), "a file another program holds is waited for")
	check(SaveFile.patience_ms < 3000, "out of one allowance for every file")

	# --- Nothing readable at all.
	clean()
	put(p, "not json")
	check(SaveFile.read(p) == null and corrupt_copies(p).size() == 1, "nothing readable reads as null, and the file is still kept aside")

	# --- The economy: a damaged save starts fresh but is kept.
	clean()
	var ep := dir.path_join("economy.json")
	put(ep, "{\"berries\": 500,")
	var e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.load_save()
	check(e.berries == 0 and corrupt_copies(ep).size() == 1, "a damaged economy save is kept aside")
	e.free()

	# --- The economy: wrong types read as defaults, without errors.
	put(ep, JSON.stringify({"version": 2, "berries": "lots", "collection": [], "owned": {}, "worn": [], "bond": 5, "day": 7}))
	e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.load_save()
	check(e.berries == 0 and e.collection == {} and e.owned == [] and e.worn == {} and e.bond == {}, "wrong-typed fields load as defaults")
	e.free()

	# --- The economy: a save from a newer version is never written over.
	var newer := JSON.stringify({"version": 99, "berries": 12})
	put(ep, newer)
	e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.load_save()
	e.berries += 50
	e.save()
	check(e.read_only and FileAccess.get_file_as_string(ep) == newer, "a newer version's save is left as it is")
	e.free()

	# --- The economy: one long frame (sleep, a stall) is not hours of focus.
	clean()
	e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.tick(3600.0, true)
	check(e.day_focus_min <= Economy.MAX_TICK_S / 60.0 + 0.0001, "an hour-long frame counts at most %.1f s (got %.2f min)" % [Economy.MAX_TICK_S, e.day_focus_min])
	check(e.next_gift == 0, "and opens no gifts")
	e.free()

	# --- Settings: wrong types read as defaults; unknown keys are kept.
	var sp := dir.path_join("settings.json")
	put(sp, JSON.stringify({"species": {"kitten": [], "rabbit": {"visits": 3}}, "system": {"pause_key": 5}, "critters": {"size": "big"}, "focus": [], "later": {"x": 1}}))
	var s = Settings.new()
	s.path = sp
	s.load_file()
	check(s.sp("kitten", "visits") == 2 and s.sp("rabbit", "visits") == 3, "a wrong-typed species reads as its defaults, others load")
	check(s.value("system.pause_key").vk == 0x50 and s.value("critters.size") == 120 and s.value("focus.max_out") == 8, "wrong-typed settings read as defaults")
	check(s.data.has("later"), "unknown keys are kept")

	# --- Settings: a damaged file is kept aside, and a change is flushed on quit.
	put(sp, "{oops")
	s.load_file()
	check(corrupt_copies(sp).size() == 1 and s.value("focus.max_out") == 8, "a damaged settings file is kept aside")
	s.set_value("focus.max_out", 5)
	s.flush()
	var saved = SaveFile.read(sp)
	check(saved != null and int(saved.focus.max_out) == 5, "flush writes a pending change at once")
	s.free()

	# --- Economy keys this version doesn't know survive a load and a save
	# (a later version's, such as its codes' purses).
	clean()
	put(ep, JSON.stringify({"version": Economy.SAVE_VERSION, "berries": 5, "from_later": {"a": [1, 2]}, "later_n": 3}))
	e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.load_save()
	e.berries += 1
	e.save()
	var kept = SaveFile.read(ep)
	check(kept.get("from_later") == {"a": [1.0, 2.0]} and kept.get("later_n") == 3.0, "economy keys this version doesn't know survive a load and a save")
	check(kept.berries == 6.0 and kept.version == float(Economy.SAVE_VERSION), "beside its own, which win")
	e.from_dict({"berries": 1, "version": Economy.SAVE_VERSION})
	check(not e.to_dict().has("from_later"), "a save loaded later brings only its own")
	e.free()

	# --- Start over: everything new, the old saves kept beside the new ones.
	clean()
	e = Economy.new()
	e.save_path = ep
	e.infinite_flag = NO_FLAG
	e.berries = 400
	e.collection = {"kitten:common": {"first": 1, "count": 3}}
	e.v2_custom_seen = {"custom:x": {"rare": 1}}
	e.save()
	e.start_over()
	var before = SaveFile.read(ep + ".before-start-over")
	check(e.berries == 0 and e.collection.is_empty() and before != null and before.berries == 400.0, "start over empties the economy and keeps the old save")
	check(e.v2_custom_seen.has("custom:x") and SaveFile.read(ep).v2_custom_seen.has("custom:x"), "v2.0's custom sightings survive starting over")
	e.free()
	s = Settings.new()
	s.path = sp
	s.load_file()
	s.set_value("system.onboarded", true)
	s.set_value("system.v2_seen_done", true)
	s.set_value("focus.max_out", 3)
	s.save()
	s.start_over()
	check(not s.value("system.onboarded") and s.value("focus.max_out") == 8 and s.value("system.v2_seen_done"), "start over resets settings and the welcome, but not what v2.0 brought over")
	check(FileAccess.file_exists(sp + ".before-start-over"), "and keeps the old settings file")
	s.free()

	# --- A first run is one with no save and no copy of one. main.gd brings
	# v2.0's choices over on a first run only: with settings.json gone but its
	# .tmp or .bak there (a save cut short), it brought them over again, on
	# top of the player's own settings read from the copy.
	clean()
	var fp := dir.path_join("first.json")
	check(not SaveFile.any(fp), "no save and no copy: a first run")
	for ext in ["", ".tmp", ".bak"]:
		clean()
		put(fp + ext, '{"world": {"pairs": false}}')
		check(SaveFile.any(fp), "a save%s is there: not a first run" % ("" if ext == "" else " cut short (only %s)" % ext))
		var fs := Settings.new()
		fs.path = fp
		fs.load_file()
		check(fs.has_file() and fs.value("world.pairs") == false, "and settings reads it%s" % ("" if ext == "" else " from %s" % ext))
		fs.free()
	clean()
	put(fp, "not json")
	check(SaveFile.any(fp), "a damaged save is still a save: its owner's choices are not v2.0's")
	var ready := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(ready.contains("var v2 := _v2_settings() if real_run and not settings.has_file() else {}")
		and not ready.contains("not FileAccess.file_exists(settings.path) else {}"),
		"main.gd brings v2.0's choices over only when settings have never been saved")

	# --- What a player would miss is saved as it happens. Windows ends the
	# app at a shutdown with no chance to save, so anything newer than the
	# last save is gone at the next start.
	clean()
	var gp := dir.path_join("gift.json")
	var g := Economy.new()
	g.save_path = gp
	g.infinite_flag = NO_FLAG
	g.gifts_since_item = Economy.GIFT_PITY   # the next gift holds an item
	g.session_min = Economy.GIFTS[0][0] - 0.001
	g.tick(0.1, true)
	check(g.gift_items.size() == 1, "a gift with an item is opened")
	var after = SaveFile.read(gp)
	check(after != null and after.gift_items == g.gift_items, "and the item is in the save at once")
	check(after != null and int(after.next_gift) == 1, "with the gift counted, so it is not given twice")
	g.free()
	var announce := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n").get_slice("\nfunc _announce(", 1).get_slice("\nstatic func ", 0)
	var kept_at := announce.find("economy.save()")
	check(announce.contains("if first or tier in Economy.LUCKY:") and kept_at > announce.find("economy.record_sighting(") and kept_at < announce.find("return"),
		"main.gd saves a first or a lucky meeting as it happens, notes on or off")

	print("SAVE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
