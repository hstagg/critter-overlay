extends RefCounted
## The edition (docs/split-build-plan.md, step 1; docs/editions-plan.md,
## section 5): free, full, or a Founder's full. Owned by main.gd.
##
## Full comes from the Founder mark, a full or creator code in the codes
## store, or the Steam build (the `steam` feature tag, later).
##
## The Founder mark lives in its own file, user://edition.json, written
## through save_file.gd: {"version", "founder", "decided", "by",
## "dragon_sent"}. Never in economy.json or settings.json, so Start over,
## Reset all and going back a version all leave it alone.
##
## It is decided once, the first thing a start does, before anything can
## write a save (main.gd _decide_edition): a file that reads is taken as it
## is. With none, any save from before the split (settings, economy or
## codes, each with its .tmp or .bak, a homemade critter's folder, or v2.0
## data the app would import) makes this PC a Founder; free otherwise. It is
## written either way, so the question is never asked again: a free install
## never becomes a Founder by updating, and a Founder never stops being one.
## dragon_sent: whether the dragon has made its one thank-you visit for the
## full edition (step 7; main.gd _thank_you_dragon).
## Known gap, accepted: deleting edition.json while keeping the saves, or
## copying an old save folder in, makes a Founder.

const SaveFile := preload("res://save_file.gd")

const FILE_VERSION := 1
# Beside the saves, left by the Steam copy at each start. The itch copy plays
# on the same saves, and its uninstaller deletes nothing where this file is
# (installer-v3.iss SteamPlaysHere): it must keep its name and place.
const STEAM_MARK := "user://steam-copy.txt"

var path := "user://edition.json"
var codes: RefCounted = null       # codes.gd: a full or creator code makes it full
var steam := OS.has_feature("steam")
var founder := false
var session := ""                  # the Admin page: "free", "full" or "founder" for this session, not saved
var data := {}                     # as saved, keys this version doesn't know included
var read_only := false             # the file is from a newer version: never write over it
var fresh := false                 # this start decided the edition (no edition.json before): the Founder thank-you
var now_fn := func() -> float: return Time.get_unix_time_from_system()


func decide(saves: Array, dirs: Array, v2: bool, version: String) -> void:
	# saves: the save files to look for (with their .tmp and .bak); dirs:
	# folders where any folder inside is a homemade critter; v2: v2.0's
	# settings are there to import.
	var d = SaveFile.read(path)
	if d != null:
		SaveFile.fit_record(d, {"founder": false, "dragon_sent": false})   # damaged: neither is taken as true
		data = d
		var v = d.get("version", FILE_VERSION)
		read_only = typeof(v) in [TYPE_INT, TYPE_FLOAT] and int(v) > FILE_VERSION
		founder = d.get("founder") == true
		return
	founder = v2
	for p in saves:
		founder = founder or SaveFile.any(p)
	for dir in dirs:
		founder = founder or (DirAccess.dir_exists_absolute(dir) and not DirAccess.get_directories_at(dir).is_empty())
	data = {"version": FILE_VERSION, "founder": founder, "decided": int(now_fn.call()), "by": version, "dragon_sent": false}
	read_only = false
	fresh = true
	save()


static func mark_steam(at := STEAM_MARK) -> void:
	if FileAccess.file_exists(at):
		return
	var f := FileAccess.open(at, FileAccess.WRITE)
	if f != null:
		f.store_string("Critter Overlay from Steam plays on the saves in this folder.\nWhile this file is here, uninstalling the copy from itch.io leaves them alone.\n")
		f.close()


func which() -> String:
	# "free", "full" or "founder": for About and the Admin page.
	if session != "":
		return session
	if founder:
		return "founder"
	if steam or (codes != null and codes.has_full()):
		return "full"
	return "free"


func is_full() -> bool:
	return which() != "free"


func owes_dragon() -> bool:
	# The full edition's thank-you: the dragon visits once, when it unlocks (a
	# code, or a Founder's first start). Not for the Admin page's session
	# switch, nor from a newer version's file, which could not say it had come.
	return session == "" and not read_only and not data.is_empty() and data.get("dragon_sent") != true and is_full()


func dragon_came() -> void:
	data["dragon_sent"] = true
	save()


func save() -> void:
	if not read_only:
		SaveFile.write(path, data)
		SaveFile.write(path, data)   # again, so edition.json.bak has it too: most PCs write this once, ever


func forget() -> void:
	# The Admin page: edition.json set aside as edition.json.before-forget,
	# so the next start decides again.
	if FileAccess.file_exists(path):
		DirAccess.copy_absolute(path, path + ".before-forget")
	for p in [path, path + ".tmp", path + ".bak"]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	founder = false
	data = {}
	session = ""
	read_only = false
