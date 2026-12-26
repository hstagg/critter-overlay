extends SceneTree
## Headless checks for the release check's two flags (edition_probe.gd),
## which ship in the player build: --edition-probe only reports, and leaves
## the player's homemade critters, the edition and every lock as they were;
## --redeem-file makes the Redeem button's own call with the file's text and
## never puts the code in its line.
## Run: godot --headless --path godot --script res://edition_probe_test.gd

const Probe := preload("res://edition_probe.gd")
const Customs := preload("res://customs.gd")
const Edition := preload("res://edition.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubGame extends RefCounted:
	# What the flags ask of main.gd; the real main's are the same calls.
	var edition := Edition.new()
	var given := []                 # every text handed to redeem_code
	var answer := {"result": "ok", "kind": 3, "id": "x"}
	func full() -> bool:
		return edition.is_full()
	func studio_allowed() -> bool:
		return full()
	func redeem_code(text: String) -> Dictionary:
		given.append(text)
		return answer


func snapshot(path: String, out: Dictionary = {}) -> Dictionary:
	# Every file under path, with its size and its bytes' hash.
	if not DirAccess.dir_exists_absolute(path):
		return out
	for d in DirAccess.get_directories_at(path):
		snapshot(path.path_join(d), out)
	for f in DirAccess.get_files_at(path):
		var b := FileAccess.get_file_as_bytes(path.path_join(f))
		out[path.path_join(f)] = [b.size(), hash(b)]
	return out


func picture() -> Image:
	var img := Image.create(80, 80, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	img.fill_rect(Rect2i(20, 20, 40, 40), Color(0.4, 0.6, 0.9))
	return img


func _init() -> void:
	var root := "user://edition_probe_test"
	Probe._clear(root)
	Probe._clear(Probe.SCRATCH)
	var game := StubGame.new()
	game.edition.path = root.path_join("edition.json")
	Customs.full_fn = game.full
	Customs.all_ways_on()
	Customs.dir = root.path_join("custom")
	Customs.load_all()

	# --- The probe only reports: free, then full, then Founder, with the
	# player's own store at 0, 2 and 3 critters (free's limit).
	for have in [0, 2, 3]:
		game.edition.session = "full"
		while Customs.all.size() < have:
			Customs.add("Mine %d" % (Customs.all.size() + 1), [picture()])
		Customs.refused = ""
		for which in ["free", "full", "founder"]:
			game.edition.session = which
			var before := snapshot(Customs.dir)
			var ids := Customs.all.keys()
			ids.sort()
			var line := Probe.probe(game)
			var free: bool = which == "free"
			var want := "PROBE edition=%s studio=%s fourth=%s locks=%d homemade=%d" % [
				which, "refused" if free else "opens", "refused" if free else "kept", 3 if free else 0, have]
			check(line == want, "%d of mine, %s: %s (got %s)" % [have, which, want, line])
			var after_ids := Customs.all.keys()
			after_ids.sort()
			check(snapshot(Customs.dir) == before, "%d, %s: the player's critters' files are as they were" % [have, which])
			check(after_ids == ids and Customs.dir == root.path_join("custom"), "%d, %s: the store is the player's again, with the same critters" % [have, which])
			check(Customs.refused == "", "%d, %s: no refusal is left for the page to show" % [have, which])
			check(game.edition.which() == which and game.edition.session == which, "%d, %s: the edition is only read" % [have, which])
			check(not DirAccess.dir_exists_absolute(Probe.SCRATCH), "%d, %s: the scratch store is gone" % [have, which])
			check(not FileAccess.file_exists(game.edition.path), "%d, %s: edition.json is not written" % [have, which])

	# --- --redeem-file: the Redeem button's own call, with what was pasted.
	var secret := "CRIT-FULL-TEST-SECRET-7Q2"
	var path := root.path_join("code.txt")
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(secret + "\n")
	f.close()
	game.edition.session = "free"
	var line := Probe.redeem_from(game, path)
	check(game.given == [secret + "\n"], "the code goes to redeem_code as if pasted into the box, nothing added: %s" % [game.given])
	check(not line.contains(secret) and not line.contains("SECRET"), "the REDEEM line never holds the code: %s" % line)
	check(line == "REDEEM ok full edition=free", "it says the result, the kind and the edition after: %s" % line)
	check(game.edition.session == "free", "the flag sets no edition itself: only a code redeem_code takes can")
	game.answer = {"result": "wrong", "kind": 0, "id": ""}
	line = Probe.redeem_from(game, path)
	check(line == "REDEEM wrong - edition=free", "a wrong code: %s" % line)

	# The real game makes the same calls (main.gd and settings_pages.gd).
	var main := FileAccess.get_file_as_string("res://main.gd")
	var pages := FileAccess.get_file_as_string("res://gui/settings_pages.gd")
	check(pages.contains("w.main.redeem_code(code_text)"), "Settings' Redeem calls main.redeem_code")
	check(main.contains("EditionProbe.redeem_from(self, redeem_file)") and main.contains("EditionProbe.probe(self)"), "main's flags call only edition_probe.gd")
	check(main.contains("if not studio_allowed() and (studio_win == null or not studio_win.visible):"), "open_studio asks studio_allowed, the door the probe asks")

	Probe._clear(root)
	print("edition_probe_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
