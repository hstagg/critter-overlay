extends SceneTree
## Headless check of the GUI's colours (gui/palette.gd), dark and light.
## The look is words on purple, and purple on purple is easy to get too
## close to read: every pair in Palette.READS must reach its contrast in
## both themes. Also: the two tables name the same colours, every name the
## GUI's code asks for is there, a panel can be told from the window and a
## thing from a panel, and a fresh install starts in the dark theme while a
## saved choice is kept.
## Run: godot --headless --path godot --script res://palette_test.gd

const Palette := preload("res://gui/palette.gd")
const Settings := preload("res://settings.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func asked_for() -> Dictionary:
	# Every colour name the GUI's code reads from the palette (c.name,
	# K.c.name), by the file that asks.
	var out := {}
	var re := RegEx.new()
	re.compile("\\b(?:K\\.c|c)\\.([a-z][a-z_0-9]*)\\b(?!\\()")
	var dirs := ["res://gui", "res://gui/studio"]
	for d in dirs:
		for f in DirAccess.get_files_at(d):
			if not f.ends_with(".gd"):
				continue
			var text := FileAccess.get_file_as_string(d + "/" + f)
			for m in re.search_all(text):
				out[m.get_string(1)] = f
	return out


func _init() -> void:
	for name in ["dark", "light"]:
		var dark: bool = name == "dark"
		var c := Palette.colours(dark)
		for pair in Palette.READS:
			var got := Palette.contrast(c[pair[0]], c[pair[1]])
			check(got >= pair[2], "%s: %s on %s is %.2f, needs %.1f" % [name, pair[0], pair[1], got, pair[2]])
		for t in Palette.TIERS:
			var tc := Palette.tier(t, dark)
			check(Palette.contrast(tc.ink, tc.tint) >= 4.5, "%s: %s's ink on its tint is %.2f" % [name, t, Palette.contrast(tc.ink, tc.tint)])
			if t != "fresh":
				check(Palette.contrast(tc.ink, c.surface) >= 4.5, "%s: %s's ink on a panel is %.2f" % [name, t, Palette.contrast(tc.ink, c.surface)])
		# Told apart with no outline: a panel on the window, a thing on a
		# panel and on the window, a quiet button on each.
		check(Palette.contrast(c.surface, c.ground) >= 1.06, "%s: a panel on the window is %.3f" % [name, Palette.contrast(c.surface, c.ground)])
		check(Palette.contrast(c.thing, c.ground) >= 1.12, "%s: a thing on the window is %.3f" % [name, Palette.contrast(c.thing, c.ground)])
		check(Palette.contrast(c.raised, c.surface) >= 1.3, "%s: a quiet button on a panel is %.3f" % [name, Palette.contrast(c.raised, c.surface)])
		check(Palette.contrast(c.raised, c.ground) >= 1.15, "%s: a quiet button on the window is %.3f" % [name, Palette.contrast(c.raised, c.ground)])
		check(Palette.contrast(c.sil, c.ph_bg) >= 1.2, "%s: a critter not yet met on its tile is %.3f" % [name, Palette.contrast(c.sil, c.ph_bg)])
		check(c.line == c.surface, "%s: a panel's border is the panel's own colour" % name)

	var d: Array = Palette.DARK.keys()
	var l: Array = Palette.LIGHT.keys()
	d.sort()
	l.sort()
	check(d == l, "the dark and light tables name the same colours")
	var asked := asked_for()
	check(asked.size() > 20, "the GUI's colour names were found in its code (%d)" % asked.size())
	var names := Palette.colours(true)
	# Not colours: fields of other things that happen to be read off a `c`.
	var other := ["r", "g", "b", "a", "x", "y", "h", "s", "v", "size", "position", "text", "pic", "tick", "visible", "modulate", "name", "species"]
	for k in asked:
		if k in other:
			continue
		check(names.has(k), "the palette has no colour named %s (%s asks for it)" % [k, asked[k]])

	# A fresh install starts dark; a choice already saved is kept.
	check(Settings.DEFAULTS.system.theme == "dark", "a fresh install starts in the dark theme")
	for saved in ["system", "light"]:
		var data: Dictionary = Settings.DEFAULTS.duplicate(true)
		Settings._merge(data, {"system": {"theme": saved}})
		check(data.system.theme == saved, "a player who saved the theme \"%s\" keeps it" % saved)

	print("palette_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
