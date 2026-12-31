extends SceneTree
## Headless checks for edition.gd (docs/split-build-plan.md, step 1): free or
## Founder, decided once from the saves already here and kept in
## user://edition.json; and that main.gd decides it before anything can
## write a save (read from its source, as boot_test.gd does: main.gd cannot
## run headless).
## Run: godot --headless --path godot --script res://edition_test.gd

const Edition := preload("res://edition.gd")
const Codes := preload("res://codes.gd")
const Admin := preload("res://admin.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")

var fails := 0
var checks := 0
var dir := OS.get_temp_dir().path_join("critter_edition_test")
var clock := 1_790_000_000.0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func clean() -> void:
	_rm(dir)
	DirAccess.make_dir_recursive_absolute(dir.path_join("custom"))
	DirAccess.make_dir_recursive_absolute(dir.path_join("v2custom"))


func _rm(p: String) -> void:
	if not DirAccess.dir_exists_absolute(p):
		return
	for d in DirAccess.get_directories_at(p):
		_rm(p.path_join(d))
	for n in DirAccess.get_files_at(p):
		DirAccess.remove_absolute(p.path_join(n))
	DirAccess.remove_absolute(p)


func put(name: String, text := "{}") -> void:
	var f := FileAccess.open(dir.path_join(name), FileAccess.WRITE)
	f.store_string(text)
	f.close()


func edition(v2 := false) -> RefCounted:
	# A start: the edition decided from the saves in the test folder.
	var e = Edition.new()
	e.path = dir.path_join("edition.json")
	e.now_fn = func() -> float: return clock
	e.decide([dir.path_join("settings.json"), dir.path_join("economy.json"), dir.path_join("codes.json")],
		[dir.path_join("custom"), dir.path_join("v2custom")], v2, "3.6.0")
	return e


func saved() -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("edition.json")))
	return d if typeof(d) == TYPE_DICTIONARY else {}


func body_of(src: String, head: String) -> String:
	return src.get_slice("\n" + head, 1).get_slice("\nfunc ", 0)


func _init() -> void:
	# --- A fresh install: no saves, free, and written down.
	clean()
	var e = edition()
	check(e.which() == "free" and not e.is_full(), "no saves: the free edition")
	var d := saved()
	check(d.size() == 5 and d.get("version") == 1.0 and d.get("founder") == false and d.get("decided") == clock
		and d.get("by") == "3.6.0" and d.get("dragon_sent") == false, "and edition.json says so: " + str(d))
	check(not FileAccess.file_exists(dir.path_join("settings.json")), "deciding writes nothing but edition.json")

	# --- Each kind of save from before the split: a Founder.
	for name in ["settings.json", "economy.json", "codes.json"]:
		for end in ["", ".tmp", ".bak"]:
			clean()
			put(name + end)
			e = edition()
			check(e.which() == "founder" and e.is_full(), "%s%s there: a Founder" % [name, end])
			check(saved().get("founder") == true, "and edition.json says so (%s%s)" % [name, end])
	clean()
	put("settings.json", "{ damaged")
	check(edition().which() == "founder", "a damaged save is still a save: a Founder")
	clean()
	DirAccess.make_dir_recursive_absolute(dir.path_join("custom").path_join("abc123"))
	check(edition().which() == "founder", "a homemade critter's folder: a Founder")
	clean()
	put("custom/stray.txt")
	check(edition().which() == "free", "a file in the custom folder that is no critter: still free")
	clean()
	check(edition(true).which() == "founder", "v2.0 settings the app would import: a Founder")
	clean()
	DirAccess.make_dir_recursive_absolute(dir.path_join("v2custom").path_join("old1"))
	check(edition().which() == "founder", "a v2.0 custom critter: a Founder")
	clean()
	_rm(dir.path_join("custom"))
	_rm(dir.path_join("v2custom"))
	check(edition().which() == "free", "no custom folders at all: free")

	# --- Decided once: the second start reads the file and doesn't look again.
	clean()
	edition()
	put("economy.json")
	put("settings.json")
	clock += 100.0
	e = edition(true)
	check(e.which() == "free", "free stays free once saves appear")
	check(saved().decided == int(clock - 100.0), "and the file is not written again")
	clean()
	put("economy.json")
	edition()
	DirAccess.remove_absolute(dir.path_join("economy.json"))
	check(edition().which() == "founder", "a Founder stays one with the saves gone")

	# --- Start over and Reset all never touch it.
	clean()
	put("economy.json")
	edition()
	var before := FileAccess.get_file_as_string(dir.path_join("edition.json"))
	var s = Settings.new()
	s.path = dir.path_join("settings.json")
	s.load_file()
	s.reset_all()
	s.start_over()
	var ec = Economy.new()
	ec.save_path = dir.path_join("economy.json")
	ec.infinite_flag = dir.path_join("no_infinite_flag")
	ec.load_save()
	ec.start_over()
	check(FileAccess.get_file_as_string(dir.path_join("edition.json")) == before, "Start over and Reset all leave edition.json alone")
	check(edition().which() == "founder", "and a Founder is still one after them")
	s.free()
	ec.free()
	var main_src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(not "edition" in body_of(main_src, "func start_over() -> void:"), "main.gd's Start over doesn't touch the edition")

	# --- A damaged file falls back to its .bak; with neither, it is decided again.
	clean()
	edition()
	put("edition.json", "{ damaged")
	put("economy.json")
	check(edition().which() == "free", "a damaged edition.json falls back to its .bak")
	clean()
	put("edition.json", "{ damaged")
	put("economy.json")
	e = edition()
	check(e.which() == "founder" and saved().get("founder") == true, "with no copy that reads, it is decided again")
	check(Array(DirAccess.get_files_at(dir)).any(func(n): return n.begins_with("edition.json.corrupt-")), "and the damaged one is set aside")

	for odd in ["yes", 1, [true], {}, null]:
		clean()
		put("edition.json", JSON.stringify({"version": odd, "founder": odd, "decided": odd, "by": odd, "dragon_sent": odd, "later": "x"}))
		e = edition()
		check(e.which() == "free" and e.data.get("later") == "x" and not e.owes_dragon(), "a founder mark that is %s is not one, and the rest is kept" % [odd])

	# --- Keys it doesn't know are kept; a newer file is read and never written.
	clean()
	put("edition.json", JSON.stringify({"version": 1, "founder": true, "decided": 5, "by": "3.6.0", "dragon_sent": true, "later": "x"}))
	e = edition()
	e.save()
	check(e.which() == "founder" and saved().get("later") == "x" and saved().get("dragon_sent") == true, "keys from a later version survive a save")
	clean()
	var future := JSON.stringify({"version": 2, "founder": true, "decided": 5, "by": "4.0.0"})
	put("edition.json", future)
	e = edition()
	check(e.read_only and e.which() == "founder", "a file from a newer version is read")
	e.save()
	check(FileAccess.get_file_as_string(dir.path_join("edition.json")) == future, "but never written")

	# --- Full: a full or creator code, or the Steam build.
	clean()
	e = edition()
	var c = Codes.new()
	c.path = dir.path_join("codes.json")
	c.trust(Admin.TEST_KEYS)
	c.load_file()
	e.codes = c
	check(e.which() == "free", "free with no code")
	c.set_session("creator", true)
	check(e.which() == "free", "a session creator pack doesn't make it full")
	c.set_session("creator", false)
	c.redeem(Admin.TEST_CODES.full)
	check(e.which() == "full" and e.is_full(), "a full code gives the full edition")
	c.forget()
	c.redeem(Admin.TEST_CODES.creator)
	check(e.which() == "full", "so does a creator code")
	e.codes = null
	e.steam = true
	check(e.which() == "full", "the Steam build is full")
	check(not Edition.new().steam, "this build is not the Steam build")

	# --- The Admin page: a session switch that writes nothing, and Forget the edition.
	clean()
	e = edition()
	before = FileAccess.get_file_as_string(dir.path_join("edition.json"))
	for w in ["full", "founder", "free"]:
		e.session = w
		check(e.which() == w and e.is_full() == (w != "free"), "the session switch: " + w)
	e.session = ""
	check(e.which() == "free" and FileAccess.get_file_as_string(dir.path_join("edition.json")) == before, "and it writes nothing")
	e.save()
	e.forget()
	check(not FileAccess.file_exists(e.path) and not FileAccess.file_exists(e.path + ".bak"), "Forget the edition: edition.json and its .bak go")
	check(FileAccess.file_exists(e.path + ".before-forget"), "set aside as edition.json.before-forget")
	put("economy.json")
	check(edition().which() == "founder", "and the next start decides again")

	# --- The dragon's one thank-you visit, when the full edition unlocks.
	clean()
	e = edition()
	check(not e.owes_dragon(), "free is owed no dragon")
	e.session = "full"
	check(not e.owes_dragon(), "nor is the Admin page's session switch")
	e.session = ""
	e.codes = c   # the creator code redeemed above
	check(e.owes_dragon(), "a code that opens the full edition: the dragon is owed")
	e.dragon_came()
	check(not e.owes_dragon() and saved().get("dragon_sent") == true, "it came, and edition.json says so")
	e = edition()
	e.codes = c
	check(e.which() == "full" and not e.owes_dragon(), "and never again, after a restart")
	clean()
	put("economy.json")
	e = edition()
	check(e.owes_dragon(), "a Founder's first start: owed")
	check(edition().owes_dragon(), "still owed after a quit before it came")
	e.dragon_came()
	check(not edition().owes_dragon(), "once here, not again")
	clean()
	put("edition.json", JSON.stringify({"version": 1, "founder": true, "decided": 5, "by": "3.6.0"}))
	check(edition().owes_dragon(), "a file without the key: owed")
	clean()
	put("edition.json", future)
	check(not edition().owes_dragon(), "a newer version's file, never written, could not say it came: not sent each start")
	var visit := body_of(main_src, "func _dragon_visit() -> void:")
	for want in ["owes_dragon()", "dragon_due() and t >= WEEKLY_AFTER and settings.value(\"world.rarity\")", "here(1.0)", "settings.sp(\"dragon\", \"enabled\")", "edition.path != \"user://edition.json\"", "waiting_welcome", "busy_hidden", "_quiet()", "HARD_MAX"]:
		check(want in visit, "main.gd's visit minds " + want)
	check(visit.find("if send_dragon(thanks):") > 0 and visit.find("if send_dragon(thanks):") < visit.find("edition.dragon_came()"), "and is kept as come only once it is here")

	# --- And its weekly visit after that: a week by the clock, and five hours here.
	var was := clock
	var day := 86400.0
	clean()
	put("economy.json")
	e = edition()
	e.here(9.0 * 3600.0)
	check(not e.dragon_due() and not saved().has("dragon_at"), "no weekly visit before the thank-you has been")
	e.dragon_came()
	check(saved().get("dragon_at") == int(clock) and saved().get("dragon_hours") == 0.0, "the thank-you starts the week")
	clock += 8.0 * day
	e.here(4.9 * 3600.0)
	check(not e.dragon_due(), "eight days on but not five hours here: not yet")
	e.here(0.2 * 3600.0)
	check(e.dragon_due() and edition().dragon_due(), "both: due, and still due after a restart")
	e.dragon_came()
	check(not e.dragon_due() and not edition().dragon_due(), "it came: not due again")
	clock += 6.9 * day
	e.here(60.0 * 3600.0)
	check(not e.dragon_due(), "sixty hours here in under a week: not yet")
	clock += 30.0 * day
	check(e.dragon_due(), "a month on: due")
	e.dragon_seen()
	check(not e.dragon_due() and not edition().dragon_due(), "one that comes by luck counts, and one visit is owed, never four")
	var sent := 0
	for i in 50:   # the clock put forward a year, over and over, in two hours
		clock += 365.0 * day
		e.here(144.0)
		sent += int(e.dragon_due())
	check(sent == 0, "putting the clock forward brings nothing")
	clock = was   # and set right: the last visit is years ahead of now
	e.here(17.9 * 3600.0)
	check(not e.dragon_due(), "a clock put back: not at once")
	e.here(0.2 * 3600.0)
	check(e.dragon_due(), "but after twenty hours here, not in fifty years")
	e.dragon_came()
	check(saved().get("dragon_at") == int(was) and not e.dragon_due(), "and from then on by the clock as it is")
	clock = 1.0e9   # dead at the start, years behind, until Windows sets it
	e = edition()
	e.here(6.0 * 3600.0)
	check(not e.dragon_due(), "a clock that is dead when the PC starts: not due")
	clock = was + 7.1 * day
	check(e.dragon_due(), "and right again once it is set")

	# Kept every ten minutes and when the app quits.
	e.dragon_came()
	for i in 599:
		e.here(1.0)
	check(saved().get("dragon_hours") == 0.0, "the hours are not written every second")
	e.here(1.0)
	check(is_equal_approx(saved().get("dragon_hours"), 600.0 / 3600.0), "but every ten minutes")
	e.here(60.0)
	e.keep()
	check(is_equal_approx(edition().data.dragon_hours, 660.0 / 3600.0), "and at a quit")
	check("edition.keep()" in body_of(main_src, "func _quit(code: int) -> void:"), "main.gd keeps them as it quits")
	check(visit.find("edition.here(1.0)") > visit.find("fixed_perimeter > 0:"), "a testing or filming run counts no hours into the player's file")
	var spawn := body_of(main_src, "func _spawn(")
	var told := spawn.find("edition.dragon_seen()")
	check(told > spawn.find("	elif rolled:") and told < spawn.find("_maybe_bring(h)") and main_src.count("edition.dragon_seen()") == 1,
		"only a dragon that comes by luck tells the edition: not one the Admin page sends, nor one drawn again")
	check("not busy_hidden and not presence.away" in spawn, "nor one that nobody can see")
	check(not "edition." in body_of(main_src, "func send_dragon("), "and sending one writes nothing by itself")

	# Forget the edition, then quit, on a Founder's PC with hours not yet kept.
	e.here(60.0)
	e.forget()
	e.keep()
	e.save()
	e.dragon_seen()
	e.dragon_came()
	check(not FileAccess.file_exists(e.path), "forgotten and quit: no empty edition.json is left")
	put("economy.json")
	check(edition().which() == "founder" and edition().owes_dragon(), "so the next start makes a Founder again, and sends the dragon")

	# A file from 3.6, whose dragon has been but which kept no date.
	clean()
	put("edition.json", JSON.stringify({"version": 1, "founder": true, "decided": 5, "by": "3.6.0", "dragon_sent": true}))
	e = edition()
	check(e.which() == "founder" and not e.dragon_due() and not saved().has("dragon_at"), "a file from 3.6 loads as before")
	e.here(1.0)
	check(saved().get("dragon_at") == int(clock) and saved().get("version") == 1 and saved().get("by") == "3.6.0", "its week starts now, and 3.6 can still read it: " + str(saved()))
	e.here(6.0 * 3600.0)
	clock += 7.0 * day
	check(e.dragon_due(), "due a week later")
	for w in ["free", "full"]:
		e.session = w
		check(not e.dragon_due(), "not for the Admin page's session switch: " + w)

	# Free, a newer version's file, and a damaged one.
	clean()
	e = edition()
	e.here(40.0 * 3600.0)
	clock += 40.0 * day
	check(not e.dragon_due() and not saved().has("dragon_hours"), "never in the free edition, which keeps no hours")
	e.codes = c
	e.dragon_came()
	clock += 7.0 * day
	e.here(5.0 * 3600.0)
	check(e.dragon_due(), "with a code: due")
	clean()
	put("edition.json", JSON.stringify({"version": 2, "founder": true, "dragon_sent": true, "dragon_at": 0, "dragon_hours": 99}))
	check(not edition().dragon_due(), "a newer version's file could not say it had come: not sent each start")
	for odd in ["x", true, null, [1], {"a": 1}, -5, 1e300]:
		clean()
		put("edition.json", JSON.stringify({"version": 1, "founder": true, "dragon_sent": true, "dragon_at": odd, "dragon_hours": odd}))
		e = edition()
		e.here(1.0)
		e.dragon_due()
		check(e.which() == "founder", "still a Founder with dragon numbers that are %s" % str(odd))
		e.dragon_came()
		check(not edition().dragon_due() and saved().get("dragon_hours") == 0.0, "and put right by the next visit")
	clock = was

	# --- main.gd decides it first, before anything can write a save.
	var ready := body_of(main_src, "func _ready() -> void:")
	var at := ready.find("_decide_edition()")
	check(at > ready.find("selftest = true"), "main.gd decides the edition after reading its flags")
	for later in ["settings = Settings.new()", "settings.load_file()", "settings.import_v2(", "_heal_startup()",
			"economy.load_save()", "codes.load_file()", "economy.import_v2_seen(", "Customs.load_all()",
			"Customs.add_folder(", "Customs.carry_over(", "Report.mark("]:
		check(at > 0 and ready.find(later) > at, "and before " + later)
	check("edition.codes = codes" in ready, "main.gd gives the edition its codes")
	check(ready.find("print(\"EDITION \"") > ready.find("edition.codes = codes"), "and logs the edition after that, so a buyer's log says full")
	var decide := body_of(main_src, "func _decide_edition() -> void:")
	check("_beside(esave, \"edition\")" in decide, "a run with its own economy save keeps its edition beside it")
	check("_beside(esave, \"codes\")" in ready, "as it keeps its codes")
	check("if (OS.has_feature(\"admin\") or not OS.has_feature(\"template\")) and ResourceLoader.exists(ADMIN_SCRIPT):" in ready,
		"a player build loads no Admin page, not even one put beside it")
	check("FileAccess.file_exists(_v2_file())" in decide, "v2.0's settings count damaged too, as v3's do")
	var props := ready.get_slice("for pid in props_flag:", 1).get_slice("sync_props()", 0)
	check(props.find("Codes.pack_of(pid)") > 0 and props.find("not economy.sold(pid)") < props.find("owned.append"),
		"--props puts nothing of a pack's or the full edition's in the save")
	check("if species_fixed and not Species.meetable([species], full())" in body_of(main_src, "func _pick_species(tier := \"common\") -> String:"),
		"--species brings free no full-only kind")
	check("_economy_path()" in decide and "economy.save_path = _economy_path()" in ready, "the economy save is the one the edition looked at")

	_rm(dir)
	print("edition_test: %d checks, %d failed" % [checks, fails])
	quit(0 if fails == 0 else 1)
