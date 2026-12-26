extends SceneTree
## A Rare or Epic critter goes by its own name, then its kind: "Calico
## kitten", not "Rare kitten" (gui/collection.gd critter_name).
##
## Every critter is its own thing with its own name, and its kind (kitten) is
## the group it belongs to: the developer's direction, 2026-12-06. Until then
## the labels on Home, the notes and the Collection's diary named a critter by
## its tier and kind, so the calico and every other Rare kitten there might
## ever be read the same.
##
## Run: godot --headless --path godot --script res://own_names_test.gd

const Collection := preload("res://gui/collection.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	await process_frame
	var N := func(id: String, tier: String, version := "") -> String: return Collection.critter_name(id, tier, version)
	check(N.call("kitten", "rare") == "Calico kitten", "the Rare kitten is the Calico kitten: %s" % N.call("kitten", "rare"))
	check(N.call("kitten", "epic") == "Snow kitten", "the Epic kitten is the Snow kitten: %s" % N.call("kitten", "epic"))
	check(N.call("kitten", "common") == "Kitten" and N.call("kitten", "") == "Kitten", "an everyday one is its kind")
	check(N.call("unicorn", "legendary") == "Legendary unicorn" and N.call("golden_kitten", "legendary") == "Legendary golden kitten",
		"a Legendary visitor keeps its tier and kind")
	check(N.call("kitten", "rare", "snow") == "Snow kitten", "a critter whose own version is known is named for that one")
	check(N.call("kitten", "common", "calico") == "Calico kitten", "whatever tier it was asked for at")

	# Every version in the game: its own name, and no two critters share one.
	var names := {}
	var said := 0
	for sp in Species.DATA:
		var own := []
		for tier in ["rare", "epic"]:
			var v := Species.version_for(sp, tier)
			if v == "":
				continue
			var n: String = N.call(sp, tier)
			said += 1
			own.append(n)
			check(not n.begins_with(tier.capitalize()) and n.ends_with(" " + Collection.species_name(sp).to_lower()) and n[0] == n[0].to_upper(),
				"%s %s has a name of its own, then its kind: %s" % [tier, sp, n])
			check(not names.has(n), "and nobody else is called %s" % n)
			names[n] = true
		check(own.size() < 2 or own[0] != own[1], "the Rare and the Epic %s are not called the same" % sp)
	check(said >= 16, "the eight everyday kinds each have a named Rare and Epic: %d names" % said)

	# In a sentence.
	var A := func(id: String, tier: String, version := "") -> String: return Collection.a_critter(id, tier, version)
	check(A.call("kitten", "rare") == "a Calico kitten", "a Calico kitten: %s" % A.call("kitten", "rare"))
	check(A.call("hedgehog", "epic") == "an Albino hedgehog", "an Albino hedgehog: %s" % A.call("hedgehog", "epic"))
	check(A.call("kitten", "common") == "a kitten" and A.call("otter", "common") == "an otter", "an everyday one in small letters: a kitten, an otter")
	check(A.call("unicorn", "legendary") == "a Legendary unicorn", "a Legendary unicorn")

	# The note when one arrives.
	var Main = load("res://main.gd")
	var t: Array = Main.sighting_text("kitten", "rare", true, false, true, 1)
	check(t == ["Rare", "A Calico kitten has arrived", "Your first Calico kitten. Added to your Collection."], "a first Rare kitten: %s" % [t])
	t = Main.sighting_text("hedgehog", "epic", false, false, true, 3)
	check(t[0] == "Epic" and t[1] == "An Albino hedgehog has arrived" and t[2].begins_with("Only about 1 in ") and t[2].ends_with(" critters is Epic."), "an Epic hedgehog seen before: %s" % [t])
	t = Main.sighting_text("kitten", "rare", true, false, true, 1, Main.Economy.BASE_ODDS, "snow")
	check(t[1] == "A Snow kitten has arrived", "the note names the one that came: %s" % t[1])
	t = Main.sighting_text("unicorn", "legendary", true, false, false, 1)
	check(t == ["Legendary", "A Legendary unicorn", "Your first Legendary. Take a moment."], "a Legendary visitor's note reads as it did: %s" % [t])
	t = Main.sighting_text("rabbit", "rare", false, true, true, 1)
	check(t[1] == "A Dutch rabbit has arrived" and t[2] == "The first visitor of each day is always Rare or better.", "the day's first visitor: %s" % [t])

	# Home's labels.
	var desk := [{"species": "kitten", "tier": "common", "napping": false},
		{"species": "otter", "tier": "rare", "napping": false},
		{"species": "otter", "tier": "rare", "napping": false, "version": "snow", "variant": ""},
		{"species": "unicorn", "tier": "legendary", "napping": false, "version": "", "variant": "sky"}]
	var labels: Array = Pages.desk_labels(desk)
	check(labels == ["Kitten", "Sea otter", "Snow otter", "Legendary unicorn"], "Home labels each by its own name, an everyday one by its kind: %s" % [labels])
	Customs.all["custom:maple-ea9ed2"] = {"name": "Maple"}
	labels = Pages.desk_labels([{"species": "custom:maple-ea9ed2", "tier": "common", "napping": false}])
	check(labels == ["Maple"], "a homemade critter by the name it was given, not its id: %s" % [labels])
	Customs.all.erase("custom:maple-ea9ed2")
	var full := desk + [{"species": "hedgehog", "tier": "epic", "napping": false}, {"species": "rabbit", "tier": "common", "napping": false}, {"species": "squirrel", "tier": "epic", "napping": false}]
	labels = Pages.desk_labels(full)
	check(labels == ["", "Rare", "Rare", "Legendary", "Epic", "", "Epic"], "on a crowded desk the tier alone, an everyday one unnamed: %s" % [labels])
	var seven := []
	for i in 7:
		seven.append({"species": "hedgehog", "tier": "rare", "napping": false})
	labels = Pages.desk_labels(seven)
	check(labels.all(func(l): return l == "Rare"), "a crowded desk still says the tier alone: %s" % [labels])

	# The lists of sightings.
	var pages_src := FileAccess.get_file_as_string("res://gui/settings_pages.gd").replace("\r\n", "\n")
	check(pages_src.contains("UI.label(Collection.critter_name(sg.species, sg.tier), 14, t.ink, 800)"), "Home's Recent sightings name each critter")
	var col_src := FileAccess.get_file_as_string("res://gui/collection.gd").replace("\r\n", "\n")
	check(col_src.contains("var what := critter_name(s.species, s.tier)"), "the Collection's diary does")
	check(col_src.contains('"Newest rare find: %s, %s." % [a_critter(s.species, s.tier), _when(int(s.t), true)]'), "and its Newest line")
	var main_src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(main_src.contains("var who := Collection.a_critter(h.species, h.tier, h.critter.version)"), "the note for a present names the one that brought it")
	check(main_src.contains('.get("count", 1), economy.odds, version)'), "and the arrival note is told which one came")

	print("OWN NAMES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
