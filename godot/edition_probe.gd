extends RefCounted
## The release check's two flags (tools/soak/vm/release_check.ps1, the
## founder, free and code rows; docs/split-build-plan.md, step 6). Both ship
## in the player build, so both are kept here, small, where
## edition_probe_test.gd holds them to their promises:
##
## --edition-probe only reports. The Studio's door is asked, not opened
## (main.studio_allowed, the test open_studio itself makes). A 4th homemade
## critter is tried in a scratch store in its own folder, never the
## player's: the store is pointed at an empty folder, filled to free's limit
## and one more, emptied, and pointed back. Run by hand on a player's PC it
## changes no save and unlocks nothing; the edition is only read.
##
## --redeem-file=PATH does what pasting the file's text into Settings >
## Edition and codes and pressing Redeem does: the same call
## (main.redeem_code), so the same checks. Its log line has the result, the
## kind and the edition after; never the code.

const Customs := preload("res://customs.gd")
const Codes := preload("res://codes.gd")

const SCRATCH := "user://edition_probe"
const KINDS := {Codes.SUPPORTER: "supporter", Codes.CREATOR: "creator", Codes.FULL: "full"}


static func probe(game) -> String:
	var studio: bool = game.studio_allowed()
	var real_dir := Customs.dir
	var real_refused := Customs.refused
	var fourth := "refused"
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.9, 0.5, 0.3))
	_clear(SCRATCH)
	Customs.dir = SCRATCH
	Customs.load_all()
	for i in Customs.FREE_KEEPS + 1:
		if Customs.add("Probe %d" % (i + 1), [img]) != "" and i == Customs.FREE_KEEPS:
			fourth = "kept"
	_clear(SCRATCH)
	Customs.dir = real_dir
	Customs.refused = real_refused
	Customs.load_all()
	# Make a critter's locked ways (my_critters.gd LOCKED): all on free, none on full.
	var locks := 0 if game.full() else ["shapes", "kit", "frames"].filter(func(w): return Customs.way_on(w)).size()
	return "PROBE edition=%s studio=%s fourth=%s locks=%d homemade=%d" % [
		game.edition.which(), "opens" if studio else "refused", fourth, locks, Customs.all.size()]


static func redeem_from(game, path: String) -> String:
	var r: Dictionary = game.redeem_code(FileAccess.get_file_as_string(path))
	return "REDEEM %s %s edition=%s" % [r.get("result", ""), KINDS.get(r.get("kind", 0), "-"), game.edition.which()]


static func _clear(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		_clear(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)
