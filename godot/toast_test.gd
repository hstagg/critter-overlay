extends SceneTree
## The toasts' time on screen (gui/toast.gd): each goes after its six seconds,
## the pointer on one pauses that, and the pause ends by itself.
##
## It did not: a toast that slid in under a pointer left resting in the
## bottom-right corner stayed for as long as the pointer did (on the test VM a
## Rare Hour note stayed up for whole runs), and while any toast is up the app
## draws at full speed instead of 30 frames a second (found 2026-12-06).
##
## Run: godot --headless --path godot --script res://toast_test.gd

const Toasts := preload("res://gui/toast.gd")
const Critter := preload("res://critters/critter.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func run(toasts: Node, seconds: float) -> void:
	# The clock, a quarter of a second at a time.
	for i in int(seconds * 4.0):
		toasts._process(0.25)


func _initialize() -> void:
	var toasts: Node = Toasts.new()
	root.add_child(toasts)

	# Left alone, a toast goes after its time.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	check(toasts.toasts.size() == 1, "a note shows")
	run(toasts, Toasts.LIFE - 0.5)
	check(toasts.toasts.size() == 1, "it is still there just before its time is up")
	run(toasts, 1.0)
	check(toasts.toasts.is_empty(), "and gone just after")

	# The pointer on it pauses the clock.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	var t = toasts.toasts[0]
	run(toasts, 2.0)
	t.hovered = true
	run(toasts, 10.0)
	check(toasts.toasts.size() == 1 and is_equal_approx(t.left, Toasts.LIFE - 2.0), "the pointer on a toast pauses it: %.2f s left" % t.left)
	t.hovered = false
	run(toasts, Toasts.LIFE - 2.0 - 0.5)
	check(toasts.toasts.size() == 1, "the pointer gone, it has the time it had left")
	run(toasts, 1.0)
	check(toasts.toasts.is_empty(), "and then goes")

	# A pointer that never leaves holds it for HOLD seconds, not for ever.
	toasts.show_rare_hour("9:00 pm", 2.0)
	t = toasts.toasts[0]
	t.hovered = true
	run(toasts, Toasts.HOLD - 0.5)
	check(toasts.toasts.size() == 1 and is_equal_approx(t.left, Toasts.LIFE), "a resting pointer holds a toast: %.2f s left" % t.left)
	run(toasts, Toasts.LIFE + 1.0)
	check(toasts.toasts.is_empty(), "but only for %d seconds: then its time runs and it goes" % int(Toasts.HOLD))
	check(Toasts.HOLD >= 10.0 and Toasts.HOLD <= 60.0, "long enough to read one, short enough not to hold the frame rate up")

	# A long name keeps the note's width: "A Strawberry hedgehog brought you
	# something" ran off the edge of it and took the close button along (3.4.0 and
	# 3.5.0). It goes on to a second line instead, and
	# the note is tall enough for it.
	var two := 0
	await process_frame
	for sp in Toasts.Species.DATA:
		for tier in ["common", "rare", "epic", "legendary"]:
			var version: String = Toasts.Species.version_for(sp, tier)
			var who: String = Toasts.Collection.a_critter(sp, tier, version)
			who = who[0].to_upper() + who.substr(1)
			for title in ["%s has arrived" % who, "%s brought you something" % who]:
				toasts.show_sighting(sp, tier, "A present", title, "The paw-print beret is yours. Find it in the Shop.", version)
				var note: Window = toasts.toasts[-1].win
				var card: Control = note.get_children().filter(func(ch): return ch is PanelContainer and not ch.is_queued_for_deletion())[0]
				await process_frame
				await process_frame
				var says: Label = card.find_children("*", "Label", true, false).filter(func(l): return l.text == title)[0]
				two += int(says.get_line_count() > 1)
				var x: Button = card.find_children("*", "Button", true, false)[0]
				var f: float = note.content_scale_factor
				if card.size.x > Toasts.W or card.size.y * f > note.size.y or x.get_global_rect().end.x > Toasts.W:
					check(false, "\"%s\" fits its note: %s in %s" % [title, card.size, Vector2(note.size) / f])
				checks += 1
				toasts.clear()
	check(two > 0, "and the longest take two lines (%d do)" % two)

	# A page of the Behaviour Book: its note is made, and a click on it opens
	# the page with the best stamp.
	var opened := []
	toasts.open_page.connect(func(id): opened.append(id))
	var seen := {"move:nap": {"count": 1, "best": 0}, "pair:near_miss": {"count": 1, "best": 2}}
	toasts.show_pages(["move:nap", "pair:near_miss"], seen)
	check(toasts.toasts.size() == 1, "two pages are one note")
	if not toasts.toasts.is_empty() and toasts.toasts[0].click.is_valid():
		toasts.toasts[0].click.call()
	check(opened == ["pair:near_miss"], "a click opens the better of them (%s)" % [opened])
	toasts.clear()
	seen["move:nap"].cast = ["panda:rare"]
	toasts.show_pages(["move:nap"], seen)
	check(toasts.toasts[0].critter != null and toasts.toasts[0].critter.version == Toasts.Species.version_for("panda", "rare"), "the note shows who did it")
	toasts.clear()

	# The critter on a note is whole, also at 1.5 and 2: on a screen set to
	# 150%, or with bigger critters, the otter and the panda had no face there
	# and the rabbit no ears (every release up to 3.6; found 2026-12-26).
	for z in [1.0, 1.5, 2.0]:
		Critter.zoom = z
		for sp in Toasts.Species.DATA:
			for tier in (["legendary"] if Toasts.Species.is_special(sp) else ["common", "rare", "epic"]):
				toasts.show_sighting(sp, tier, tier, "It has arrived", "", Toasts.Species.version_for(sp, tier))
				var drawn: Rect2 = Toasts.CritterView.drawn_rect(toasts.toasts[0].critter)
				check(drawn.size.y > 20.0 and Rect2(0, 0, 60, 60).grow(0.5).encloses(drawn), "a %s %s is whole on its note at %.1f (drawn %s)" % [tier, sp, z, drawn])
				toasts.clear()
	Critter.zoom = 1.0

	# A full-screen app takes the screen: every note goes at once.
	toasts.show_note(null, "Gift", "A gift", "Five berries.")
	toasts.show_rare_hour("9:00 pm", 2.0)
	var closed := [0]
	toasts.show_update("Update", "A new version", "Click to install.", func(): pass, func(): closed[0] += 1)
	check(toasts.toasts.size() == 3, "three notes show")
	toasts.clear()
	check(toasts.toasts.is_empty(), "clear() takes every note away")
	check(closed[0] == 0, "and an update note is not counted as closed by the player")

	# A critter's own picture is far bigger than the note's ring: it covered
	# the words of the Studio's "Saved" note. It is drawn inside the ring.
	for px in [Vector2i(40, 40), Vector2i(60, 60), Vector2i(192, 192), Vector2i(512, 512), Vector2i(50, 192), Vector2i(192, 50)]:
		var pic := ImageTexture.create_from_image(Image.create(px.x, px.y, false, Image.FORMAT_RGBA8))
		toasts.show_note(pic, "Saved", "ruby is on your desk", "It visits with the rest from now on.")
		var ic: TextureRect = toasts.toasts[-1].win.find_children("*", "TextureRect", true, false).filter(func(r): return r.texture == pic)[0]
		var fits: bool = ic.get_combined_minimum_size().x <= 60.0 and ic.get_combined_minimum_size().y <= 60.0 and ic.size.x <= 60.0 and ic.size.y <= 60.0
		check(fits, "a %d by %d px picture stays in the ring: %s" % [px.x, px.y, ic.size])
		toasts.clear()

	toasts.free()

	# Windows asks one window of the app to close, the one on top: a note's,
	# from the first note on, showing or parked. It heard nothing, so an
	# uninstall with the app running ended it by force, unsaved (every
	# release from 3.0.0 to 3.5.0; found 2026-12-26 by the release check).
	var asked := [0]
	var heard: Node = Toasts.new()
	heard.pool.close_request = func(): asked[0] += 1
	root.add_child(heard)
	heard.show_note(null, "Gift", "A gift", "Five berries.")
	var win: Window = heard.toasts[0].win
	win.close_requested.emit()
	heard.clear()
	win.close_requested.emit()
	check(asked[0] == 2, "a note's window passes on a close request, showing and after")
	heard.free()
	check(FileAccess.get_file_as_string("res://main.gd").contains("toasts.pool.close_request = close_requested_by_windows"), "and main.gd is who hears it: it saves and quits")
	print("TOAST TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
