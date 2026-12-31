extends SceneTree
## Headless checks for book_watch.gd: what counts as seen, what a sighting
## keeps, and how often the player is told.
## Run: godot --headless --path godot --script res://book_watch_test.gd

const Watch := preload("res://book_watch.gd")
const Economy := preload("res://economy.gd")
const Critter := preload("res://critters/critter.gd")
const Pairs := preload("res://pairs.gd")
const Book := preload("res://book.gd")
const Toasts := preload("res://gui/toast.gd")
const Species := preload("res://species.gd")
const SaveFile := preload("res://save_file.gd")
const SAVE := "user://book_watch_test.json"   # keep() saves: never over the player's own

var fails := 0
var checks := 0


class Away:
	var away := false


class Told:
	var said := []
	func show_pages(pages: Array, _seen: Dictionary, _better := []) -> void:
		said.append(pages)


class Prefs:
	var notes := "rare"
	func value(_k: String) -> String:
		return notes


class Main extends Node:
	var presence := Away.new()
	var paused := false
	var busy_hidden := false
	var screen_busy := false
	var economy = Economy.new()
	var toasts := Told.new()
	var settings := Prefs.new()
	func _init() -> void:
		economy.save_path = SAVE
	func _quiet() -> bool:
		return paused or screen_busy
	var kept_back := []   # with `busy`, the notes that wait
	var busy := false
	func note_when_free(tell: Callable, _special := false) -> void:
		if busy:
			kept_back.append(tell)
		else:
			tell.call()
	func _variant_of(h) -> String:
		return h.variant


class Host extends Node:
	var kind := "roam"
	var state := "live"
	var species := "kitten"
	var tier := "common"
	var variant := ""
	var called := false
	var critter
	var world := Ground.new()


class Ground:
	var look_at := Vector2.INF


class Floor extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	var look_at := Vector2.INF
	func mouse_local() -> Vector2:
		return Vector2(-9999, 0)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func host(sp: String, tier := "common", variant := "") -> Host:
	var h := Host.new()
	h.species = sp
	h.tier = tier
	h.variant = variant
	h.critter = Species.row(sp if Species.has(sp) else "kitten")["script"].new()
	root.add_child(h)
	h.add_child(h.critter)
	return h


func saved() -> Array:
	var d = SaveFile.read(SAVE)
	return d.book.keys() if d is Dictionary else []


func clean() -> void:
	for end in ["", ".bak", ".tmp"]:
		DirAccess.remove_absolute(SAVE + end)


func _initialize() -> void:
	clean()
	var m := Main.new()
	var w := Watch.new()
	w.main = m
	root.add_child(m)
	var book: Dictionary = m.economy.book
	var kept := []
	w.kept.connect(func(id, how): kept.append([id, how]))

	var kit := host("kitten")
	w.watch(kit)
	kit.critter.behaviour_done.emit("stretch")
	check(book.has("move:stretch") and book["move:stretch"].cast == ["kitten:common"], "a finished stretch is kept: %s" % [book])
	check(kept == [["move:stretch", "first"]], "and said to be the first")
	# Windows ends the app at a shutdown with no chance to save.
	check(saved() == book.keys(), "and in the save at once, not at the next minute: %s" % [saved()])
	kit.critter.behaviour_done.emit("clip:nothing_known")
	check(book.size() == 1, "an unknown move ticks nothing")

	# Nobody there, or nothing on show.
	for how in ["away", "paused", "busy_hidden"]:
		(m.presence if how == "away" else m).set(how, true)
		kit.critter.behaviour_done.emit("yawn")
		check(not book.has("move:yawn"), "not a sighting while %s" % how)
		(m.presence if how == "away" else m).set(how, false)
	kit.state = "thrown"
	kit.critter.behaviour_done.emit("yawn")
	check(not book.has("move:yawn"), "nor from one that is leaving")
	kit.state = "live"
	kit.called = true
	kit.critter.behaviour_done.emit("yawn")
	check(not book.has("move:yawn"), "nor from one called in creator mode, which could fill the book to order")
	kit.called = false
	m.screen_busy = true
	kit.critter.behaviour_done.emit("sneeze")
	check(book.has("move:sneeze"), "a full-screen app they stay out over: still a sighting")
	m.screen_busy = false
	var edge := host("rabbit")
	edge.kind = "perimeter"
	w.watch(edge)
	edge.critter.behaviour_done.emit("nose_twitch")
	check(book.has("move:nose_twitch"), "a walker along the edge is seen like any other")

	# Back from a nap: only from a nap.
	var pip := host("panda")
	w.watch(pip)
	pip.critter.idles = Species.row("panda")["idles"]
	pip.critter.setup(Floor.new(), 200.0, -1, "sit")
	root.add_child(pip.critter.world)
	pip.critter.start_behaviour("wake_up", 0.5)
	for i in 40:
		pip.critter.tick(0.05)
	check(pip.critter.act != "wake_up" and not book.has("move:wake_up"), "a blink and a shake of the head with no nap before it is not back from one")
	for tries in 60:   # it stretches as often as not
		pip.critter._go_loaf(5.0)
		pip.critter.wake_up()
		for i in 40:
			pip.critter.tick(0.05)
		if book.has("move:wake_up"):
			break
	check(book.has("move:wake_up"), "woken from one, it is")

	# A dragon takes no part in these: rubbed or greeted, it only sits there.
	var drake := host("dragon", "legendary", "jade")
	w.watch(drake)
	for b in ["tickle", "hello"]:
		drake.critter.behaviour_done.emit(b)
		check(not book.has("move:" + b), "a dragon does not tick %s" % b)
	w.met("bump", drake, kit, null)
	check(not book.has("pair:bump"), "nor the bump, whose page it is not in")

	# Scenes, rarer casts, homemade ones, moments.
	var rab := host("rabbit")
	var snow := host("kitten", "epic")
	w.met("sniff", kit, rab, null)
	check(int(book["pair:sniff"].best) == 0, "a sniff between Commons")
	w.met("sniff", snow, rab, null)
	check(int(book["pair:sniff"].best) == 2 and kept[-1] == ["pair:sniff", "better"], "an Epic one betters it")
	check(int(SaveFile.read(SAVE).book["pair:sniff"].best) == 2, "and the better stamp is in the save too")
	w.met("sniff", kit, rab, null)
	check(int(book["pair:sniff"].best) == 2 and int(book["pair:sniff"].count) == 3, "a Common one after only counts")
	var mine := host("custom:mine")
	w.met("bump", mine, rab, null)
	check(not book.has("pair:bump"), "a homemade critter's meeting is outside the book")
	var uni := host("unicorn", "legendary", "sky")
	w.watch(uni)
	uni.critter.behaviour_done.emit("prance")
	check(book["move:prance"].cast == ["unicorn:legendary:sky"] and int(book["move:prance"].best) == 3, "a visitor is kept with its colour")

	# The nip in two dragons' ring has a page of its own, for a ring that had one.
	var jade := host("dragon", "legendary", "jade")
	var azure := host("dragon", "legendary", "azure")
	var ring := Pairs.Pair.new()
	ring.name = "dragon_ring"
	ring.set_meta("nip", true)      # it was going to: not yet a nip
	w.met("dragon_ring", jade, azure, ring)
	check(book.has("pair:dragon_ring") and not book.has("moment:tail_nip"), "a ring with no nip ticks the ring")
	ring.set_meta("nipped", true)
	var rings := int(book["pair:dragon_ring"].count)
	w.moments(ring, jade, azure)
	check(book.has("moment:tail_nip") and int(book["pair:dragon_ring"].count) == rings, "a nip ticks its page at the bite, though the ring may be cut short")
	w.met("dragon_ring", jade, azure, ring)
	check(int(book["moment:tail_nip"].count) == 1 and int(book["pair:dragon_ring"].count) == rings + 1, "and once only, when the ring ends whole")
	check(book.has("moment:tail_nip") and int(book["moment:tail_nip"].best) == 6, "one with a nip ticks the nip too")

	# main.gd, which cannot be run headless, joins all this to the game: every
	# critter that comes is watched, once it is made, and every scene heard.
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var spawn := src.get_slice("\nfunc _spawn(", 1).get_slice("\nfunc ", 0)
	check(spawn.find("\n\tbook_watch.watch(h)") > spawn.find("\n\th.setup("), "every critter that comes is watched, once it has been made")
	for line in ["book_watch.main = self", "add_child(book_watch)", "pairs.seen.connect(book_watch.met)", "toasts.open_page.connect("]:
		check(src.get_slice("\nfunc _ready(", 1).get_slice("\nfunc ", 0).contains("\n\t" + line), "main.gd: " + line)

	check(src.get_slice("\nfunc _redraw_all(", 1).get_slice("\nfunc ", 0).contains("n.called = h.called"), "one called in creator mode is still that when it is drawn again at another size")

	# A whole scene by pairs.gd says so; one cut short does not.
	var said := []
	var pairs := Pairs.new()
	pairs.logs = false
	pairs.seen.connect(func(n, _a, _b, _p): said.append(n))
	for whole in [false, true]:
		var p := Pairs.Pair.new()
		p.name = "sniff"
		p.a = kit
		p.b = rab
		p.stage = "act"
		p.length = 1.0
		p.t = 1.0 if whole else 0.5
		pairs.active.append(p)
		pairs._finish(p)
	check(said == ["sniff"], "only a scene played to its end is told of: %s" % [said])

	# "You missed a bit" needs somebody to wash.
	var washes := {}
	for two in [["turtle", "unicorn"], ["turtle", "kitten"]]:
		for i in 600:
			var pick := pairs._pick(two[0], two[1], Species.row(two[0])["idles"], Species.row(two[1])["idles"])
			if not pick.is_empty() and pick[0] == "mutual_groom":
				washes[two[1]] = true
	check(washes.keys() == ["kitten"], "a turtle and a unicorn never wash side by side: %s" % [washes])

	# Telling the player: the first page at once, then gathered.
	var b := Main.new()
	var v := Watch.new()
	v.main = b
	root.add_child(b)
	v._process(0.1)
	check(b.toasts.said.is_empty(), "nothing to tell")
	v.hold = 5.0
	v.keep("move:stretch", [kit])
	v._process(4.0)
	check(b.toasts.said.is_empty(), "a new player's first critters have their own note to themselves")
	v._process(1.0)
	check(b.toasts.said == [["move:stretch"]], "after that the first page ever is told of at once")
	v.keep("move:yawn", [kit])
	v.keep("move:nap", [kit])
	v._process(60.0)
	check(b.toasts.said.size() == 1, "the next ones wait")
	v._process(Watch.GAP)
	check(b.toasts.said.size() == 2 and b.toasts.said[1] == ["move:yawn", "move:nap"], "and come as one note")
	v.keep("move:prance", [uni])
	v._process(0.1)
	check(b.toasts.said.size() == 3, "a Legendary page is told of at once")
	v.keep("move:yawn", [host("kitten", "rare")])
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 3, "a Rare stamp over a Common one waits in the book")
	v.keep("move:yawn", [snow])
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 4, "an Epic one is told of")
	b.paused = true
	v.waiting = ["move:nap"]
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 4 and v.waiting.size() == 1, "nothing is told while paused, and nothing is lost")
	b.paused = false
	b.settings.notes = "off"
	v._process(0.1)
	check(b.toasts.said.size() == 4 and v.waiting.is_empty(), "with notes off nothing is told")

	# Nobody there: the note waits for them. Few notes asked for: few come.
	b.settings.notes = "rare"
	v.waiting = ["move:nap"]
	b.presence.away = true
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 4 and v.waiting.size() == 1, "no note to an empty chair, and it is not lost")
	b.presence.away = false
	b.economy.book["move:nap"].new = false
	v._process(0.1)
	check(b.toasts.said.size() == 4 and v.waiting.is_empty(), "nor of a page read in the book meanwhile")
	b.settings.notes = "legendary"
	v.keep("move:groom", [kit])
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 4 and b.economy.book.has("move:groom"), "Legendary notes only: a Common page is kept, not told of")
	var few := Main.new()
	var v2 := Watch.new()
	v2.main = few
	root.add_child(few)
	few.settings.notes = "legendary"
	v2.keep("move:groom", [kit])
	v2._process(0.1)
	check(few.toasts.said.size() == 1, "but the first ever is told of")
	v2.keep("move:prance", [host("unicorn", "common", "sky")])   # Rarity tiers off calls everyone Common
	v2._process(0.1)
	check(few.toasts.said.size() == 2 and few.economy.book["move:prance"].cast == ["unicorn:legendary:sky"], "a visitor is Legendary with Rarity tiers off, and told of")

	b.settings.notes = "rare"
	v.waiting = ["move:nap"]
	b.economy.book.clear()
	v._process(Watch.GAP * 2.0)
	check(b.toasts.said.size() == 4 and v.waiting.is_empty(), "started over: nothing is told of a page it no longer has")

	# A note can wait half an hour more, for the player to be free (main.gd
	# note_when_free): what is no longer new by then is not told of.
	v.waiting = []
	b.busy = true
	v.keep("move:stretch", [kit])
	v.keep("move:nap", [kit])
	v._process(Watch.GAP * 2.0)
	b.economy.book["move:stretch"].new = false
	b.kept_back.pop_back().call()
	check(b.toasts.said.size() == 5 and b.toasts.said[4] == ["move:nap"], "read while its note waited: only the other page is told of: %s" % [b.toasts.said])
	for how in ["read", "started over", "switched off"]:
		b.economy.book.clear()
		v.keep("move:stretch", [kit])
		v._process(Watch.GAP * 2.0)
		if how == "read":
			b.economy.book["move:stretch"].new = false
		elif how == "started over":
			b.economy.book = {}
		else:
			b.settings.notes = "off"
		b.kept_back.pop_back().call()
		check(b.toasts.said.size() == 5, "%s while its note waited: no note" % how)
	b.settings.notes = "rare"
	b.busy = false

	# The words.
	check(Toasts.pages_text(["move:stretch"], {"move:stretch": {"count": 1, "best": 0}})[0] == "New in the Behaviour Book", "a new page's note")
	check(Toasts.pages_text(["move:stretch"], {"move:stretch": {"count": 4, "best": 2}}, ["move:stretch"])[2].contains("Epic"), "a better stamp's note names its tier")
	check(Toasts.pages_text(["move:stretch"], {"move:stretch": {"count": 4, "best": 2}})[0] == "New in the Behaviour Book", "a new page done again before its note is still new")
	var three := {"move:stretch": {"count": 1, "best": 0}, "move:nap": {"count": 1, "best": 3}, "move:yawn": {"count": 1, "best": 1}}
	var told: Array = Toasts.pages_text(["move:stretch", "move:nap", "move:yawn"], three)
	check(told == ["New in the Behaviour Book", "The nap", "Asleep in a work area during working hours. No action taken. Click for this and 2 more."], "three: the best of them leads (%s)" % [told])
	told = Toasts.pages_text(["move:stretch", "move:yawn"], three)
	check(told == ["New in the Behaviour Book", "A very big yawn", "Bigger than the beast it came out of. We have measured both. Click for this and 1 more."], "two: %s" % [told])
	var chase := {"pair:near_miss": {"count": 1, "best": 1, "cast": ["kitten:rare", "rabbit:common"]}}
	check(Toasts.pages_text(["pair:near_miss"], chase)[2] == Book.page("pair:near_miss").line + " Click to see it.", "in the page's own words")
	check(Book.pages().all(func(p): return p.line != "" and p.line.length() <= 110), "every page has its words, and they fit a note: %s" % [Book.pages().filter(func(p): return p.line == "" or p.line.length() > 110).map(func(p): return p.id)])
	check(Toasts.pages_text(["pair:near_miss"], chase, ["pair:near_miss"])[2] == "Now Rare, thanks to a Calico kitten and a rabbit. Click to see its page.", "and who bettered a stamp")
	check(Toasts.who_text(["griffin:epic"]) == "a griffin" or Toasts.who_text(["griffin:epic"]).contains("riffin"), "a kind this version has not does no harm")
	clean()
	print("book_watch_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
