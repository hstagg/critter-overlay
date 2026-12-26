extends SceneTree
## The settings file with any one value in it damaged (test_data/damage.gd):
## every other setting is as it was, and every value the game asks for is one
## it can use.
##
## The kind of each value was checked, but not whether it made sense: a "most
## at once" below 1 left the desk empty for good, "nap after" below 0 kept
## every critter asleep, and a volume could be any number. A species' own
## settings were not checked at all (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_settings_test.gd

const Damage := preload("res://test_data/damage.gd")
const Settings := preload("res://settings.gd")

var fails := 0
var checks := 0
var path := OS.get_temp_dir().path_join("critter_damaged_settings.json")


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func loaded(d: Dictionary) -> Node:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(d).replace(":inf", ":1e999"))   # (a number JSON can't write)
	f.close()
	var s := Settings.new()
	s.path = path
	s.load_file()
	return s


func _init() -> void:
	var good := Settings.DEFAULTS.duplicate(true)
	good.critters.size = 90
	good.focus.max_out = 14
	good.focus.mode = "timer"
	good.species = {"kitten": Settings.SPECIES_DEFAULTS.duplicate(), "rabbit": {"visits": 3, "trail": "hearts", "later": "x"}}
	good.system.v2_seen_done = true
	good.system.update_checked = 1700000000
	good["later"] = {"x": 1}
	good = JSON.parse_string(JSON.stringify(good))
	var s := loaded(good)
	check(JSON.parse_string(JSON.stringify(s.data)) == good, "good settings come back as they were")
	s.free()

	var damage := Damage.new()
	damage.each(good, func(d: Dictionary, top: String, case: String):
		var x := loaded(d)
		var got: Dictionary = JSON.parse_string(JSON.stringify(x.data))
		for k in good:
			if k != top and got.get(k) != good[k]:
				damage.fault("%s is lost" % k, case)
		use(x, damage, case)
		x.free())
	check(damage.faults.is_empty(), "any one value damaged: %s" % damage.summary())

	# Changed by hand, past what the controls offer: still the player's.
	s = loaded({"critters": {"size": 300}, "focus": {"gather_every_min": 0.5, "tidy_after_min": 300}, "species": {"kitten": {"visits": 0, "speed": 9}}})
	check(s.value("critters.size") == 300 and s.value("focus.gather_every_min") == 0.5 and s.value("focus.tidy_after_min") == 300, "a value past the controls' ends is kept")
	check(s.sp("kitten", "visits") == 0 and s.sp("kitten", "speed") == 2, "in a species' settings only the wrong one goes")
	s.free()
	# The clock was years ahead when it last looked for an update.
	s = loaded({"system": {"update_checked": Time.get_unix_time_from_system() + 1e8}})
	check(s.value("system.update_checked") == 0, "a check for updates in the future doesn't stop the next one")
	s.free()

	print("DAMAGED SETTINGS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func use(s: Node, damage: RefCounted, case: String) -> void:
	# Every value as main.gd takes it: of its own kind, and in range.
	for id in ["kitten", "rabbit"]:
		var row: Dictionary = s.species(id)
		for a in [["visits", Settings.VISITS], ["speed", Settings.SPEEDS], ["activity", Settings.ACTIVITY]]:
			if not (row[a[0]] is float or row[a[0]] is int) or int(row[a[0]]) < 0 or int(row[a[0]]) >= a[1].size():
				damage.fault("a species' %s is not one of its stops" % a[0], case)
		if not (row.enabled is bool and row.sound is bool and row.trail is String and row.trail in Settings.TRAILS):
			damage.fault("a species' on, sound or trail is wrong", case)
	for key in Settings.ALLOWED:
		if not Settings._allowed(s.value(key), Settings.ALLOWED[key]):
			damage.fault("%s is out of its range" % key, case)
	if int(Time.get_unix_time_from_system()) - int(s.value("system.update_checked")) < 0:   # main.gd _auto_update_check()
		damage.fault("it would never look for an update again", case)
	s.zoom()
	s.odds()
	Settings.key_text(s.value("system.pause_key"))
	Settings.key_text(s.value("system.spawn_key"))
