extends SceneTree
## main.gd's _on_setting is one list of "if a setting under this name
## changed" blocks, some with a test for one key inside. A key tested inside
## the block of another group never runs: `if key == "sound.device"` sat
## inside `if under.call("focus")`, so Settings > Sound > Play through did nothing until
## the app was started again (found by reading, 2026-12-06).
##
## main.gd cannot be run headless, so this reads the function: every
## `key == "a.b"` inside an `under.call("p")` block must be a key that block
## can be reached for.
## Run: godot --headless --path godot --script res://on_setting_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func reaches(prefix: String, key: String) -> bool:
	# under.call(prefix) in _on_setting, for this key.
	return key == prefix or key.begins_with(prefix + ".") or prefix.begins_with(key + ".")


func _init() -> void:
	var lines := FileAccess.get_file_as_string("res://main.gd").split("\n")
	var under := RegEx.create_from_string("under\\.call\\(\"([^\"]+)\"\\)")
	var keyed := RegEx.create_from_string("\\bkey == \"([^\"]+)\"")
	var inside := false
	var open := []   # [indent, [prefixes]] of the under.call blocks this line is in
	var found := 0
	var device := false
	for i in lines.size():
		var raw := lines[i].trim_suffix("\r")
		if raw.begins_with("func "):
			inside = raw.begins_with("func _on_setting(")
			open.clear()
			continue
		var text := raw.strip_edges()
		if not inside or text == "" or text.begins_with("#"):
			continue
		var indent := raw.length() - raw.lstrip("\t").length()
		while not open.is_empty() and open.back()[0] >= indent:
			open.pop_back()
		var prefixes := []
		for m in under.search_all(text):
			prefixes.append(m.get_string(1))
		if prefixes.is_empty():
			for m in keyed.search_all(text):
				var key := m.get_string(1)
				found += 1
				if open.is_empty():
					continue
				var ok := false
				for p in open.back()[1]:
					ok = ok or reaches(p, key)
				check(ok, "main.gd:%d tests key \"%s\" inside the block for %s, where it can never be true" % [i + 1, key, open.back()[1]])
		elif text.begins_with("if "):
			open.append([indent, prefixes])
			device = device or "sound.device" in prefixes
	check(found >= 4, "the scan reads _on_setting (it found %d key tests)" % found)
	check(device, "a change of sound.device has its own block (Settings > Sound > Play through applies at once)")
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
