extends SceneTree
## What v2.0 left behind (its settings.json with the Seen Log in it, and each
## of its critters' meta.json) with any one value in it damaged
## (test_data/damage.gd): the rest still comes over, without an error.
##
## main.gd reads these in _ready(), where an error ends the start: with
## "rarity" damaged the game said it could not start, and closed, every time
## (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_v2_test.gd

const Damage := preload("res://test_data/damage.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Customs := preload("res://customs.gd")
const ROOT := "user://damaged_v2_test"
const V2 := {"visual": {"animal_size": 100, "opacity": 90, "animation_detail": "simple"}, "audio": {"sound_enabled": false, "volume": 30},
	"spawn": {"primary_interval_min": 7, "primary_count_min": 2, "primary_count_max": 4, "solo_enabled": false, "solo_interval_min": 20},
	"behaviour": {"day_night_enabled": false, "behaviour_frequency": 1.5, "interactions_enabled": false},
	"rarity": {"enabled": true, "distribution": {"common": 0.9, "rare": 0.1}, "rare_hour": {"enabled": true, "start_hour": 4}, "seen_log_enabled": true,
		"seen_log": {"duck": {"common": 15}, "kitten": {"rare": 2}, "custom:x": {"rare": 5}}},
	"animals": {"duck": {"enabled": true, "weight": 1.5, "speed_multiplier": 1.2, "idle_rate": 0.1, "trail_style": "none", "rarity_min": "common", "rarity_max": "epic", "sound": false}}}
const META := {"name": "Blob", "size_multiplier": 1.5, "speed_multiplier": 1.2, "frame_count": 2, "procedural_animation": false,
	"import_method": "animated_gif", "sound_profile": "kitten", "trail_palette": ["#fa0a14", "#010203"]}

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func put(path: String, d: Dictionary) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(d).replace(":inf", ":1e999"))   # (a number JSON can't write)
	f.close()


func _init() -> void:
	Customs._remove_tree(ROOT)
	DirAccess.make_dir_recursive_absolute(ROOT)
	var file := ROOT.path_join("v2.json")
	var damage := Damage.new()
	damage.each(JSON.parse_string(JSON.stringify(V2)), func(d: Dictionary, top: String, case: String):
		put(file, d)
		var v2 := Settings.read_v2(file)
		if case == "animals is missing":
			return   # not v2.0's file at all
		var s := Settings.new()
		s.path = ROOT.path_join("settings.json")
		s.import_v2(v2)
		if not s.value("system.from_v2", false) or (top != "audio" and s.value("sound.volume") != 30) or (top != "rarity" and s.value("world.rare_hour_start") != 4):
			damage.fault("what is not damaged does not come over", case)
		s.free()
		var e := Economy.new()
		e.read_only = true   # nothing written
		e.import_v2_seen(v2.get("rarity", {}).get("seen_log", {}))   # (as main.gd reads it)
		if top != "rarity" and e.collection.size() != 2 or (case.contains("seen_log.duck") and not e.collection.has("kitten:rare")):
			damage.fault("what was met does not come over", case)
		e.free())
	check(damage.faults.is_empty(), "v2.0's settings and Seen Log: " + damage.summary())

	# v2.0's own critters: a damaged one comes over as far as it can, and the
	# one beside it always.
	var img := Image.create(40, 40, false, Image.FORMAT_RGBA8)
	img.fill_rect(Rect2i(8, 8, 24, 24), Color.CORAL)
	var old := ROOT.path_join("old")
	for n in ["a", "b"]:
		DirAccess.make_dir_recursive_absolute(old.path_join(n).path_join("frames"))
		for i in 2:
			img.save_png(old.path_join(n).path_join("frames/frame_%d.png" % i))
	put(old.path_join("b/meta.json"), META)
	damage = Damage.new()
	damage.each(JSON.parse_string(JSON.stringify(META)), func(d: Dictionary, top: String, case: String):
		put(old.path_join("a/meta.json"), d)
		Customs.dir = ROOT.path_join("store")
		Customs._remove_tree(Customs.dir)
		Customs.all.clear()
		if Customs.carry_over(old, {"custom:a": 4}) != 2:
			damage.fault("not both came over", case)
		elif not Customs.all.values().all(func(c): return c.frames == 2) and not case in ["frame_count is minus", "procedural_animation is true"]:
			damage.fault("it lost its animation", case))
	check(damage.faults.is_empty(), "v2.0's critters: " + damage.summary())

	Customs._remove_tree(ROOT)
	print("DAMAGED V2 TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
