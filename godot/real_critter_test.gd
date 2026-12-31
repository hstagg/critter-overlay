extends SceneTree
## A picture of a critter that is out shows that critter: its Rare or Epic
## version, and a Legendary visitor's own colour.
##
## Home's "On your desk now" strip, the small heads above it, the note when a
## critter arrives and the note when one brings a present were all told the
## species and nothing else, so a Rare kitten (the calico) was pictured as the
## everyday grey one under a "Rare" label, and a Legendary visitor in a colour
## picked at random (reported by the developer, 2026-12-06).
##
## Run: godot --headless --path godot --script res://real_critter_test.gd

const Critter := preload("res://critters/critter.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Species := preload("res://species.gd")
const Toasts := preload("res://gui/toast.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	Species.redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	await process_frame
	var rare := Species.version_for("kitten", "rare")
	var epic := Species.version_for("kitten", "epic")
	check(rare != "" and epic != "" and rare != epic, "the kitten has a Rare and an Epic version: %s, %s" % [rare, epic])

	# A preview draws the version it is asked for.
	var plain = CritterView.make("kitten", 104, 96, 0.9)
	var view = CritterView.make("kitten", 104, 96, 0.9, "sit", false, -1, [], false, {}, "", rare)
	root.add_child(plain)
	root.add_child(view)
	check(plain.critter.art_key() == "kitten", "asked for no version, a preview draws the Common one")
	check(view.critter.art_key() == "kitten/" + rare, "asked for the Rare one, it draws it: %s" % view.critter.art_key())
	check(Critter._textures.has("kitten/" + rare) and Critter._textures["kitten/" + rare]["body"] != Critter._textures["kitten"]["body"],
		"which is other art than the Common one's")

	# Home: an entry of main.gd status()'s desk is drawn as the critter it is.
	var out := {"species": "kitten", "tier": "epic", "napping": false, "version": epic, "variant": ""}
	var on_desk = Pages.desk_view(out, 104, 96, 0.9)
	root.add_child(on_desk)
	check(on_desk.critter.art_key() == "kitten/" + epic, "Home draws an Epic kitten that is out as the Epic one: %s" % on_desk.critter.art_key())
	var old = Pages.desk_view({"species": "kitten", "tier": "common", "napping": true}, 104, 96, 0.9, true)
	root.add_child(old)
	check(old.critter.art_key() == "kitten" and old.critter.is_napping(), "a Common one as the Common one, asleep if it is")
	var as_rare := out.duplicate()
	as_rare["version"] = rare
	check(Pages.desk_key({"desk": [out]}) != Pages.desk_key({"desk": [as_rare]}), "another version out: Home's pictures are drawn again")

	# A Legendary visitor: its own colour, not one picked at random.
	var visitor := ""
	for sp in Species.DATA:
		if Species.is_special(sp) and Species.variants(sp).size() > 1:
			visitor = sp
			break
	check(visitor != "", "there is a Legendary visitor with more than one colour")
	var colours: Array = Species.variants(visitor)
	for colour in [colours[0], colours[-1]]:
		var v = Pages.desk_view({"species": visitor, "tier": "legendary", "napping": false, "version": "", "variant": colour}, 104, 96, 0.9)
		root.add_child(v)
		check(str(v.critter.get("variant")) == colour, "Home draws a %s %s as %s" % [colour, visitor, colour])
		v.free()
	var other: String = colours[0]
	check(Pages.desk_key({"desk": [{"species": visitor, "tier": "legendary", "napping": false, "version": "", "variant": other}]})
			!= Pages.desk_key({"desk": [{"species": visitor, "tier": "legendary", "napping": false, "version": "", "variant": colours[-1]}]}),
		"another colour out: drawn again")

	# The notes.
	var toasts: Node = Toasts.new()
	root.add_child(toasts)
	toasts.show_sighting("kitten", "rare", "Rare", "A kitten has arrived", "Your first Rare kitten.", rare)
	check(toasts.toasts[-1].critter.art_key() == "kitten/" + rare, "the arrival note shows the Rare kitten that came")
	toasts.show_sighting(visitor, "legendary", "Legendary", "A visitor", "Take a moment.", "", colours[-1])
	check(str(toasts.toasts[-1].critter.get("variant")) == colours[-1], "and a Legendary visitor in the colour that came")
	toasts.show_sighting("kitten", "common", "A present", "A kitten brought you something", "The bow is yours.")
	check(toasts.toasts[-1].critter.art_key() == "kitten", "a Common one's note shows the Common one")

	# main.gd hands each picture the critter as it is.
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var status := src.get_slice("\nfunc status() -> Dictionary:", 1).get_slice("\nfunc ", 0)
	check(status.contains('"version": h.critter.version, "variant": _variant_of(h)'), "status() says each critter's version and colour")
	var announce := src.get_slice("\nfunc _announce(", 1).get_slice("\nstatic func ", 0)
	check(announce.contains("toasts.show_sighting(sp, tier, text[0], text[1], text[2], version, variant)"), "the arrival note is told them")
	check(src.contains("_announce(sp, h.tier, bonus and force_tier == \"\", _variant_of(h), h.critter.version)"), "by the arrival, from the critter that came")
	check(src.count("h.critter.version, _variant_of(h))") == 1, "and so is the note for a present")

	toasts.free()
	for v in [plain, view, on_desk, old]:
		v.free()
	print("REAL CRITTER TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
