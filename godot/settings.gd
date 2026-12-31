extends Node
## Everything the Settings window can change, saved as JSON in
## user://settings.json (written to a temporary file and renamed, like the
## economy save). Loading merges the file over the defaults and keeps keys it
## does not know, so a newer version's settings survive an older build.
##
## Keys are dotted paths ("focus.max_out"). Each species has its own block
## under "species.<id>"; species() fills it in from the defaults.
##
## v2.0's values are kept where v2.0 had the setting (speed and activity
## stops, visit weights, sizes, odds, Rare Hour).

signal changed(key: String)

const SAVE_DELAY := 0.6

# v2.0's stops (src/settings_window.py).
const SPEEDS := [0.10, 0.30, 1.0, 2.5, 5.0, 12.0]
const SPEED_NAMES := ["snail", "slow", "average", "fast", "rapid", "supersonic"]
const ACTIVITY := [0.17, 0.44, 1.0, 2.5, 5.6, 13.9]      # v2.0 idle rates over "normal"
const ACTIVITY_NAMES := ["wired", "active", "normal", "lazy", "sleepy", "dormouse"]
const VISITS := [0.1, 1.0, 3.0, 5.0]
const VISIT_NAMES := ["Seldom", "Normal", "Often", "Constant"]
const TRAILS := ["none", "dots", "stars", "sparkles", "bubbles", "glitter", "hearts"]
const TIERS := ["common", "rare", "epic", "legendary"]

const DEFAULTS := {
	"critters": {"size": 120, "opacity": 100},
	"species": {},
	"focus": {
		"mode": "gather",          # gather | timer
		"start_with": 2,
		"gather_every_min": 10,
		"max_out": 8,
		"pause_fullscreen": true,
		"nap_after_min": 3,
		"tidy_after_min": 60,      # 0: never
		"timer_every_min": 5,
		"timer_min": 5,
		"timer_max": 10,
		"solo": true,
		"solo_every_min": 10,
	},
	"world": {
		"day_night": true,
		"behaviour_freq": 1.0,     # 0.3 to 2.0
		"pairs": true,
		"rarity": true,
		"odds": {"common": 95.2, "rare": 4.0, "epic": 0.7, "legendary": 0.1},
		"notes": "rare",           # off | rare | epic | legendary
		"rare_hour": true,
		"rare_hour_start": 15,     # an hour; Rare Hour lasts an hour at 2x (economy.gd)
		"on_desktop": false,       # Stay behind windows: behind every app window (native layer; main.gd)
		"screen": -1,              # the screen critters live on: -1 the main one, else its number (screen_choice)
	},
	"sound": {"pops": true, "volume": 50, "device": "Default"},   # device: an output by name, or Windows' default
	"system": {
		"pause_key": {"mods": 6, "vk": 0x50},   # Ctrl+Shift+P (MOD_CONTROL | MOD_SHIFT)
		"spawn_key": {"mods": 0, "vk": 0},      # not set
		"theme": "dark",           # system | light | dark. Dark for a fresh install (the 3.5.0 look is designed dark first)
		"detail": "detailed",      # detailed | simple
		"seen_log": true,
		"onboarded": false,
		"redrawn_told": false,     # the note that everyone has been redrawn has been shown (main.gd _after_update)
		"updates": "download",     # off | tell | download (and tell)
		"update_checked": 0,       # unix time of the last automatic check
		"update_dismissed": "",    # a version the user closed the note for
		"creator_mode": true,      # with a creator code: Settings > App > Creator and the tray's Call a critter
	},
	"studio": {"tips_seen": false},   # the Critter Studio's first-time tips (gui/studio/help.gd)
}

const SaveFile := preload("res://save_file.gd")

# What a saved value may be: one of these words, or from the first number to
# the second. Wider than the controls, so a file changed by hand still counts;
# outside them the game breaks (no critters at all, a sound at any volume).
const ALLOWED := {
	"critters.size": [20, 600], "critters.opacity": [5, 100],
	"focus.mode": ["gather", "timer"], "focus.start_with": [0, 100], "focus.gather_every_min": [0.1, 1440],
	"focus.max_out": [1, 100], "focus.nap_after_min": [0.1, 1440], "focus.tidy_after_min": [0, 1440],
	"focus.timer_every_min": [0.1, 1440], "focus.timer_min": [0, 100], "focus.timer_max": [0, 100],
	"focus.solo_every_min": [0.1, 1440],
	"world.behaviour_freq": [0.1, 10], "world.notes": ["off", "rare", "epic", "legendary"],
	"world.rare_hour_start": [0, 23], "world.screen": [-1, 99],
	"sound.volume": [0, 100],
	"system.pause_key.mods": [0, 15], "system.pause_key.vk": [0, 255],
	"system.spawn_key.mods": [0, 15], "system.spawn_key.vk": [0, 255],
	"system.theme": ["system", "light", "dark"], "system.detail": ["detailed", "simple"],
	"system.updates": ["off", "tell", "download"],
}
const SPECIES_ALLOWED := {"visits": [0, 3], "speed": [0, 5], "activity": [0, 5], "trail": TRAILS}

const SPECIES_DEFAULTS := {"enabled": true, "visits": 1, "speed": 2, "activity": 2, "trail": "none",
	"tier_min": "common", "tier_max": "epic", "sound": true}

var path := "user://settings.json"
var tuning := false                # the admin build: odds and tier ranges can be changed
var data := {}
var _save_in := -1.0


func _init() -> void:
	data = DEFAULTS.duplicate(true)


func has_file() -> bool:
	# Settings have been saved here before (main.gd: v2.0's choices come over
	# only when they have not).
	return SaveFile.any(path)


func load_file() -> void:
	# save_file.gd sets a damaged file aside and falls back to the last good copy.
	data = DEFAULTS.duplicate(true)
	var d = SaveFile.read(path)
	if d != null:
		_merge(data, d)
		_put_right()


static func _merge(into: Dictionary, from: Dictionary) -> void:
	# Saved values over the defaults. A value of the wrong kind (a list where
	# a table belongs, text where a number does) keeps the default; keys this
	# version does not know are kept as they are.
	for k in from:
		if not into.has(k):
			into[k] = from[k]
		elif typeof(into[k]) == TYPE_DICTIONARY:
			if typeof(from[k]) == TYPE_DICTIONARY:
				_merge(into[k], from[k])
		elif typeof(into[k]) == typeof(from[k]) or (_is_num(into[k]) and _is_num(from[k])):
			into[k] = from[k]


func _put_right() -> void:
	# A value nothing in the game can use goes back to its default.
	for key in ALLOWED:
		if not _allowed(value(key), ALLOWED[key]):
			_at(key)[key.get_slice(".", key.get_slice_count(".") - 1)] = _default(key, null)
	if not _allowed(value("system.update_checked"), [0, Time.get_unix_time_from_system()]):
		data.system.update_checked = 0   # the clock was wrong: it would never look again
	for id in data.species.keys():
		var block = data.species[id]
		if typeof(block) != TYPE_DICTIONARY:
			data.species.erase(id)
			continue
		for k in SPECIES_DEFAULTS:
			var like = SPECIES_DEFAULTS[k]
			if block.has(k) and not ((typeof(block[k]) == typeof(like) or (_is_num(block[k]) and _is_num(like)))
					and _allowed(block[k], SPECIES_ALLOWED.get(k, []))):
				block.erase(k)   # species() answers with its default


static func _allowed(v, those: Array) -> bool:
	if those.is_empty():
		return true
	return v in those if v is String else v >= those[0] and v <= those[1]


func _at(key: String) -> Dictionary:
	# The table a dotted key's value is in.
	var node: Dictionary = data
	for part in key.split(".").slice(0, -1):
		node = node[part]
	return node


static func _is_num(v) -> bool:
	return typeof(v) in [TYPE_INT, TYPE_FLOAT]


func save() -> void:
	_save_in = -1.0
	SaveFile.write(path, data)


func flush() -> void:
	# Quitting: a change still waiting for its save is written now.
	if _save_in > 0.0:
		save()


func _process(delta: float) -> void:
	if _save_in > 0.0:
		_save_in -= delta
		if _save_in <= 0.0:
			save()


func value(key: String, fallback = null):
	var node = data
	for part in key.split("."):
		if typeof(node) != TYPE_DICTIONARY or not node.has(part):
			return _default(key, fallback)
		node = node[part]
	return node


func _default(key: String, fallback):
	var parts := key.split(".")
	if parts.size() == 3 and parts[0] == "species":
		return SPECIES_DEFAULTS.get(parts[2], fallback)
	var node = DEFAULTS
	for part in parts:
		if typeof(node) != TYPE_DICTIONARY or not node.has(part):
			return fallback
		node = node[part]
	return node


static func screen_choice(want: int, count: int, primary: int) -> int:
	# world.screen as a screen that is there: the main one for -1, and for a
	# screen that is not plugged in now (the choice is kept for when it is).
	return want if want >= 0 and want < count else primary


func set_value(key: String, v) -> void:
	var parts := key.split(".")
	var node: Dictionary = data
	for i in parts.size() - 1:
		if not node.has(parts[i]) or typeof(node[parts[i]]) != TYPE_DICTIONARY:
			node[parts[i]] = {}
		node = node[parts[i]]
	if node.get(parts[-1]) == v:
		return
	node[parts[-1]] = v
	_save_in = SAVE_DELAY
	changed.emit(key)


func species(id: String) -> Dictionary:
	var out := SPECIES_DEFAULTS.duplicate()
	if id == "kitten":
		out["visits"] = 2          # v2.0: kittens come often
	var all = data.get("species", {})
	var mine = all.get(id, {}) if typeof(all) == TYPE_DICTIONARY else {}
	if typeof(mine) != TYPE_DICTIONARY:
		mine = {}
	var keep_tiers := [out.tier_min, out.tier_max]
	out.merge(mine, true)
	if not tuning:
		out.tier_min = keep_tiers[0]   # tier ranges are for the admin build only
		out.tier_max = keep_tiers[1]
	# Saved before the four tiers: Uncommon became Common, and an everyday
	# species tops out at Epic (Legendary is the special visitors).
	for k in ["tier_min", "tier_max"]:
		if out[k] == "uncommon" or not out[k] in TIERS:
			out[k] = "common" if k == "tier_min" else "epic"
		elif out[k] == "legendary":
			out[k] = "epic"
	return out


func sp(id: String, field: String):
	return species(id)[field]


func reset_species(id: String) -> void:
	data["species"].erase(id)
	_save_in = SAVE_DELAY
	changed.emit("species." + id)


func reset_all_species() -> void:
	data["species"] = {}
	_save_in = SAVE_DELAY
	changed.emit("species")


func reset_all() -> void:
	# Everything back to how it started. The Collection is the economy's and
	# is kept; so is having seen the welcome, and the note about the redrawing.
	var onboarded: bool = data.get("system", {}).get("onboarded", false)
	var told: bool = data.get("system", {}).get("redrawn_told", false)
	data = DEFAULTS.duplicate(true)
	data["system"]["onboarded"] = onboarded
	data["system"]["redrawn_told"] = told
	save()
	changed.emit("")


func start_over() -> void:
	# Settings > App > Start over: everything as on a first run, the
	# welcome included. The old file is kept beside the new one. What v2.0
	# brought over stays brought over, so it is not brought over twice.
	if FileAccess.file_exists(path):
		DirAccess.copy_absolute(path, path + ".before-start-over")
	var sys = data.get("system", {})
	var keep := {}
	for k in ["from_v2", "v2_seen_done", "v2_custom_noted", "redrawn_told"]:
		if typeof(sys) == TYPE_DICTIONARY and sys.has(k):
			keep[k] = sys[k]
	data = DEFAULTS.duplicate(true)
	data.system.merge(keep, true)
	save()
	changed.emit("")


# --- Coming from v2.0 ------------------------------------------------------------

# What each value in v2.0's settings is (SaveFile.fit_record).
const V2 := {"visual": {"animal_size": 0.0, "opacity": 0.0, "animation_detail": ""},
	"audio": {"sound_enabled": true, "volume": 0.0},
	"spawn": {"primary_interval_min": 0.0, "primary_count_min": 0.0, "primary_count_max": 0.0, "solo_enabled": true, "solo_interval_min": 0.0},
	"behaviour": {"day_night_enabled": true, "behaviour_frequency": 0.0, "interactions_enabled": true},
	"rarity": {"enabled": true, "distribution": {"": 0.0}, "rare_hour": {}, "seen_log_enabled": true, "seen_log": {}},
	"animals": {"": {}}}
const V2_RARE_HOUR := {"enabled": true, "start_hour": 0.0}
const V2_ANIMAL := {"enabled": true, "weight": 0.0, "speed_multiplier": 0.0, "idle_rate": 0.0, "trail_style": "", "rarity_min": "", "rarity_max": "", "sound": true}


static func read_v2(file: String) -> Dictionary:
	# v2.0's settings, or {} if there are none to read. A damaged value counts
	# as not there: the game reads these as it starts, and an error on one
	# used to end the start, that time and every time after.
	if not FileAccess.file_exists(file):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(file))
	if typeof(d) != TYPE_DICTIONARY or not d.has("animals"):
		return {}
	for part in V2:
		if not d.get(part) is Dictionary:
			d[part] = {}
		if part == "animals":
			d[part] = SaveFile.fit(d[part], V2[part], {})
		else:
			SaveFile.fit_record(d[part], V2[part])
	SaveFile.fit_record(d.rarity.get("rare_hour", {}), V2_RARE_HOUR)
	for a in d.animals.values():
		SaveFile.fit_record(a, V2_ANIMAL)
	return d


static func _nearest(values: Array, v: float) -> int:
	var best := 0
	for i in values.size():
		if absf(float(values[i]) - v) < absf(float(values[best]) - v):
			best = i
	return best


func import_v2(v2: Dictionary) -> void:
	# The first run after upgrading: v2.0's choices, where v3 has them.
	var vis: Dictionary = v2.get("visual", {})
	if vis.has("animal_size"):
		data.critters.size = clampi(int(vis.animal_size), 80, 200)
	if vis.has("opacity"):
		data.critters.opacity = clampi(int(vis.opacity), 50, 100)
	if vis.get("animation_detail", "") == "simple":
		data.system.detail = "simple"
	var au: Dictionary = v2.get("audio", {})
	data.sound.pops = bool(au.get("sound_enabled", true))
	data.sound.volume = clampi(int(au.get("volume", 50)), 0, 100)
	var sp: Dictionary = v2.get("spawn", {})
	data.focus.timer_every_min = clampi(int(sp.get("primary_interval_min", 5)), 1, 60)
	data.focus.timer_min = clampi(int(sp.get("primary_count_min", 5)), 1, 15)
	data.focus.timer_max = clampi(int(sp.get("primary_count_max", 10)), 1, 25)
	data.focus.solo = bool(sp.get("solo_enabled", true))
	data.focus.solo_every_min = clampi(int(sp.get("solo_interval_min", 10)), 1, 60)
	var be: Dictionary = v2.get("behaviour", {})
	data.world.day_night = bool(be.get("day_night_enabled", true))
	data.world.behaviour_freq = clampf(float(be.get("behaviour_frequency", 1.0)), 0.3, 2.0)
	data.world.pairs = bool(be.get("interactions_enabled", true))
	var ra: Dictionary = v2.get("rarity", {})
	data.world.rarity = bool(ra.get("enabled", true))
	if ra.has("distribution") and tuning:
		var o := {}
		for t in TIERS:
			o[t] = snappedf(float(ra.distribution.get(t, 0.0)) * 100.0, 0.01)
		data.world.odds = o
	var rh: Dictionary = ra.get("rare_hour", {})
	data.world.rare_hour = bool(rh.get("enabled", true))
	data.world.rare_hour_start = clampi(int(rh.get("start_hour", 21)), 0, 23)
	data.system.seen_log = bool(ra.get("seen_log_enabled", true))
	# Each species, by v3's name (v2.0's "duck" is the duckling).
	var idle_rates := [0.003, 0.008, 0.018, 0.045, 0.100, 0.250]
	for name in v2.get("animals", {}):
		var a: Dictionary = v2.animals[name]
		var id: String = "duckling" if name == "duck" else name
		data.species[id] = {
			"enabled": bool(a.get("enabled", true)),
			"visits": _nearest(VISITS, float(a.get("weight", 1.0))),
			"speed": _nearest(SPEEDS, float(a.get("speed_multiplier", 1.0))),
			"activity": _nearest(idle_rates, float(a.get("idle_rate", 0.018))),
			"trail": a.get("trail_style", "none") if a.get("trail_style", "none") in TRAILS else "none",
			"tier_min": a.get("rarity_min", "common"),
			"tier_max": a.get("rarity_max", "legendary"),
			"sound": bool(a.get("sound", true)),
		}
	data.system.from_v2 = true
	save()


# --- Derived values -----------------------------------------------------------

func zoom() -> float:
	# 120 px (v2.0's default size) is the art at its drawn size.
	return float(value("critters.size")) / 120.0




func odds() -> Dictionary:
	# The odds as fractions. They are relative weights, so they need not add up.
	# Only the admin build's own odds count; every player has the game's, so a
	# Legendary means the same for everyone.
	var w: Dictionary = value("world.odds") if tuning else DEFAULTS.world.odds
	var total := 0.0
	for t in TIERS:
		total += maxf(float(w.get(t, 0.0)), 0.0)
	var out := {}
	for t in TIERS:
		out[t] = maxf(float(w.get(t, 0.0)), 0.0) / total if total > 0.0 else (1.0 if t == "common" else 0.0)
	return out


static func key_text(k: Dictionary) -> PackedStringArray:
	# {"mods", "vk"} -> ["Ctrl", "Shift", "P"]; empty when not set.
	var out := PackedStringArray()
	if int(k.get("vk", 0)) == 0:
		return out
	var m := int(k.get("mods", 0))
	if m & 2:
		out.append("Ctrl")
	if m & 1:
		out.append("Alt")
	if m & 4:
		out.append("Shift")
	if m & 8:
		out.append("Win")
	var vk := int(k.vk)
	if vk >= 0x70 and vk <= 0x87:
		out.append("F%d" % (vk - 0x6F))
	else:
		out.append(char(vk))
	return out
