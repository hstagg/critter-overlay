extends SceneTree
## What someone new is told in their first ten minutes, and that it fits.
##
## First-time players were shown pictures of 3.5.0 (24 December 2026). All
## four took the first pop for killing the critter, and the empty desk after
## it for a crash; they read "0 critters out", "costs 30" and "Pause" and did
## not know what any of them meant; and a gift's note lay over the tray panel
## and led nowhere. The words are held here because they are the fix.
##
## Run: godot --headless --path godot --script res://first_minutes_test.gd

const Main := preload("res://main.gd")
const Tray := preload("res://gui/tray.gd")
const Toasts := preload("res://gui/toast.gd")
const Onboarding := preload("res://gui/onboarding.gd")
const Settings := preload("res://settings.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Economy := preload("res://economy.gd")
const Wear := preload("res://wear.gd")
const Species := preload("res://species.gd")

var fails := 0
var checks := 0


class Came extends Node:
	# One on the desk, as much of host.gd as coming back needs.
	var species := "kitten"
	var tier := "rare"
	var version := "calico"
	var variant := ""
	var stay_left := 700.0
	var state := "live"
	var leaving := false
	var at := Vector2(900, 600)
	var critter := Node2D.new()
	func _init() -> void:
		add_child(critter)
	func feet_on_screen() -> Vector2:
		return at
	func leave() -> void:
		leaving = true


class Walker extends Node2D:
	var facing := -1
	var want_facing := -1
	var cruise := 50.0
	var vx := 0.0
	var entering := false
	var paired := false
	var mode_left := 4.0
	var did := ""
	func start_behaviour(what: String, _d: float) -> void:
		did = what


class Desk extends "res://main.gd":
	# The game with no windows: who it was asked to put on the desk.
	var asked := []
	var meets := []          # who each newcomer is, as [species, tier]: then it is met, as for real
	func _ready() -> void:
		pass
	func _process(_delta: float) -> void:
		pass
	func _notification(_what: int) -> void:
		pass
	func _spawn(kind: String, start_mode: String, at := Vector2(-1, -1), sp := "", keep_tier := "", version := "", variant := ""):
		asked.append([kind, start_mode, at, sp, keep_tier, version, variant])
		var h := Came.new()
		h.critter = Walker.new()
		h.critter.position.x = at.x
		h.add_child(h.critter)
		add_child(h)
		hosts.append(h)
		if not meets.is_empty():
			var who: Array = meets.pop_front()
			_announce(who[0], who[1], who[1] == "rare")
		return h


class Here extends Node:
	# Somebody at the desk (presence.gd).
	var away := false
	var idle_s := 0.0
	var idle_before := 0.0
	var hidden_s := 0.0


class Stub extends Node:
	# As much of main.gd as the welcome asks for.
	var settings: Node
	func is_startup() -> bool:
		return true


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func words(n: Node) -> String:
	var out := []
	for l in n.find_children("*", "Label", true, false):
		if not l.is_queued_for_deletion():
			out.append(l.text)
	for b in n.find_children("*", "Button", true, false):
		out.append(b.text)
	return " | ".join(out)


func _notes() -> void:
	var t: Array = Main.pop_note("duckling")
	check(t[1] == "The duckling will be right back" and "click sends one home" in t[2] and "rub your pointer" in t[2], "the first popped is coming back, and what to do instead: %s" % [t])
	var u: Array = Main.pop_note("duckling", true)
	check(u[1] == "The duckling has gone home" and "visit again" in u[2] and not "back" in " ".join(u) and "without clicking" in u[2], "the second is not: %s" % [u])
	check(t[0] != u[0] and t[1] != u[1], "and its bold line says so")
	t = Main.empty_note("Next critter in 9 min")
	check(t[2].begins_with("Next critter in 9 min") and "Shop" in t[2] and "arrow" in t[2], "an empty desk says who is next, and what the kitten is for: %s" % [t])
	t = Main.sighting_text("duckling", "common", true, false, false, 1)
	check(t == ["New friend", "A duckling has arrived", "Your first duckling. Added to your Collection."], "the first of an everyday critter: %s" % [t])


func _pops() -> void:
	# The first pop of a new player's session and the second each say their
	# own thing, and the third nothing. The last one out leaves that to the
	# empty desk's note.
	var desk := Desk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://first_minutes_test.json"
	desk.settings = Settings.new()
	desk.toasts = Toasts.new()
	root.add_child(desk)
	desk.add_child(desk.toasts)
	await process_frame
	for i in 3:
		desk.hosts.append(Came.new())
	var said := []
	for h in desk.hosts:
		var before: int = desk.toasts.toasts.size()
		desk.note_pop(h)
		said.append(words(desk.toasts.toasts[-1].win) if desk.toasts.toasts.size() > before else "")
	check("right back" in said[0] and "visit again" in said[1] and said[2] == "", "each pop's note: %s" % [said])
	desk.pops = 1
	var alone: Node = desk.hosts[0]
	for h in desk.hosts:
		if h != alone:
			h.free()
	desk.hosts = [alone]
	var n: int = desk.toasts.toasts.size()
	desk.note_pop(alone)
	check(desk.toasts.toasts.size() == n, "the last one out: the empty desk's note says it")
	alone.free()
	desk.hosts = []
	desk.paused = true   # the first one doesn't come back into a test that is over
	await create_timer(Main.BACK_AFTER + 0.2).timeout
	desk.economy.free()
	desk.settings.free()
	desk.free()


func _greeted() -> void:
	# The first two of all: on the screen before any note, clear of where the
	# notes come, and then one note, about the rarer. One popped before that
	# has no note, and somebody who isn't new has no greeting.
	var desk := Desk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://first_minutes_test.json"
	desk.settings = Settings.new()
	desk.toasts = Toasts.new()
	root.add_child(desk)
	desk.add_child(desk.toasts)
	await process_frame
	var said := func() -> Array: return desk.toasts.toasts.map(func(t): return words(t.win))
	desk.meets = [["otter", "rare"], ["duckling", "common"]]
	desk._first_critters()
	check(desk.hosts.size() == 2 and desk.toasts.toasts.is_empty(), "nobody new is told anything before the first two are there")
	check(desk.book_watch.hold > Main.GREET_AFTER + Toasts.LIFE, "and the Behaviour Book lets their note go first")
	await create_timer(Main.GREET_AFTER + 0.2).timeout
	check(desk.toasts.toasts.size() == 1 and "otter has arrived" in said.call()[0], "then one note, about the rarer: %s" % [said.call()])
	for i in 40:
		desk._first_critters(false)
	check(desk.asked.all(func(a): return a[2].x > 0.0 and a[2].x <= 1280.0 - 360.0 - 100.0 and a[2].y == Main.Host.ANYWHERE), "none of them stands where the notes come")
	var n: int = desk.toasts.toasts.size()
	desk.meets = [["kitten", "common"], ["turtle", "common"]]
	desk._first_critters(true)
	for h in desk.hosts.slice(-2):
		h.state = "popping"
	await create_timer(Main.GREET_AFTER + 0.2).timeout
	check(desk.toasts.toasts.size() == n, "one that was popped first has no note")
	desk.meets = [["rabbit", "common"], ["panda", "common"]]
	desk._first_critters(false)
	check(desk.toasts.toasts.size() == n and desk.can_wait.size() == 2, "somebody who has been here an hour is told when their hands are still (notes_wait_test.gd)")
	desk.economy.free()
	desk.settings.free()
	desk.free()


func _sooner() -> void:
	# A new player's empty desk fills again in a minute. The time is borrowed,
	# not given, and paid back a little at a time.
	var desk := Desk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.settings = Settings.new()
	desk.presence = Here.new()
	root.add_child(desk)
	await process_frame
	var every: float = desk._gather_every()
	desk.focus_s = 100.0
	desk.next_arrival = 700.0
	desk.next_solo = INF
	desk._next_sooner()
	check(desk.next_arrival == 160.0 and desk.next_visit()[0] == "Next critter in 1 min", "the next one comes in a minute: %s" % desk.next_visit()[0])
	desk.next_arrival = 160.0000001
	check(desk.next_visit()[0] == "Next critter in 1 min", "a minute and a hair is a minute: %s" % desk.next_visit()[0])
	desk.next_arrival = 160.0
	desk._arrivals(60.0)
	check(desk.asked.size() == 1 and is_equal_approx(desk.next_arrival, 160.0 + every), "the one after it comes after the usual wait: at %.0f s" % desk.next_arrival)
	desk._arrivals(every)
	check(is_equal_approx(desk.next_arrival, 160.0 + every * 2.5), "the next waits half as long again at most: at %.0f s" % desk.next_arrival)
	desk._arrivals(every * 1.5)
	desk._arrivals(desk.next_arrival - desk.focus_s)
	check(desk.asked.size() == 4 and is_equal_approx(desk.focus_s, 700.0 + every * 3.0) and desk.borrowed == 0.0, "and the fourth comes when it would have: at %.0f s" % desk.focus_s)
	# Somebody who pops each one after 15 s, as the first test players did.
	desk.asked.clear()
	desk.hosts.clear()
	desk.focus_s = 0.0
	desk.next_arrival = every
	var emptied := 0
	var last := 0.0
	var longest := 0.0
	var ahead := 0
	while desk.focus_s < 7200.0:
		var n: int = desk.asked.size()
		if emptied < 2 and is_equal_approx(desk.focus_s - last, 15.0):
			emptied += 1
			desk._next_sooner()
		desk._arrivals(1.0)
		if desk.asked.size() > n:
			desk.hosts.clear()
			longest = maxf(longest, desk.focus_s - last)
			last = desk.focus_s
	ahead = desk.asked.size() - int(7200.0 / every)
	check(emptied == 2 and longest <= every * 1.5 + 1.0, "emptied twice, the longest wait is %.0f s" % longest)
	check(ahead <= 0, "and in two hours nobody has met more: %d" % ahead)
	for i in 30:
		desk._walk_in()
	check(desk.asked.all(func(a): return a[2].x < 0.0 or a[2].y <= 752.0 - 320.0), "whoever comes in from the right is above the notes")
	desk.next_arrival = desk.focus_s + 30.0
	desk._next_sooner()
	check(desk.next_arrival == desk.focus_s + 30.0 and desk.borrowed == 0.0, "one that is nearly here is left alone")
	desk.presence.free()
	desk.settings.free()
	desk.free()


func _thanks() -> void:
	# The dragon that comes after paying, as the game sends it: the note says
	# the berries that were really added, and only the first time.
	var desk := Desk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://first_minutes_test.json"
	desk.economy.infinite_flag = "user://first_minutes_no_infinite_flag"
	desk.settings = Settings.new()
	desk.toasts = Toasts.new()
	root.add_child(desk)
	desk.add_child(desk.toasts)
	await process_frame
	desk.dragon_colour = "imperial"
	check(desk.send_dragon() and desk.economy.berries == 300, "the first dragon brings its berries: %d" % desk.economy.berries)
	var in_at: Array = desk.asked[-1]
	check(in_at[2].x > 1280.0 and in_at[2].y <= 752.0 - 320.0, "it comes in on the side its note is on, above it: %s" % in_at[2])
	check(in_at[3] == "dragon" and in_at[4] == "legendary" and in_at[6] == "imperial", "in the colour that the note after paying showed: %s" % [in_at])
	var said := words(desk.toasts.toasts[-1].win)
	check("A Legendary dragon" in said and "thank you" in said and "300 berries" in said, "and its note says so: " + said)
	desk.economy.free()
	desk.settings.free()
	desk.free()


func _paid() -> void:
	var t: Array = Main.full_note(true)
	check("dragon" in t[1] and "Thank you" in t[2] and "right edge" in t[2], "after paying, the dragon is said to be coming: %s" % [t])
	t = Main.full_note(false)
	check(not "dragon" in t[1] + t[2] and "thank you" in t[1], "and only when it is: %s" % [t])
	check("thank you" in Main.dragon_says(300) and "300 berries" in Main.dragon_says(300) and not "berries" in Main.dragon_says(0), "it says why it came, and what it brought: " + Main.dragon_says(300))


class Updated extends Desk:
	# What the note after an update says, with the drawings as the test has them.
	var says := []
	func say_updated(v: String, news: bool) -> void:
		says.append(updated_note(v, news)[1])


func _redrawn() -> void:
	# Once, on the first start with everyone redrawn, and never to somebody new.
	var main := Updated.new()
	main.settings = Settings.new()
	main.settings.path = "user://first_minutes_test.json"
	root.add_child(main)
	main.add_child(main.settings)
	await process_frame
	Species.row("kitten")   # a build that has the new drawings puts them in at the first question
	var was: Dictionary = Species.swapped.duplicate()
	Species.swapped.clear()
	check(not Main.redrawn(), "today's critters are not the redrawn ones")
	main.settings.set_value("system.onboarded", true)
	main._after_update({"result": "updated", "version": "3.6.1"})
	main._after_update({})
	check(not main.settings.value("system.redrawn_told"), "with today's critters nobody is told")
	Species.swapped["kitten"] = Species.DATA["kitten"].merged({"script": load("res://critters/kitten_drawn.gd")}, true)
	check(Main.redrawn(), "the new kitten is")
	main._after_update({})
	check(main.settings.value("system.redrawn_told"), "installed by hand: told on the first start")
	main._after_update({"result": "updated", "version": "3.7.1"})
	main.settings.reset_all()
	main._after_update({"result": "updated", "version": "3.7.2"})
	main.settings.start_over()
	check(main.settings.value("system.redrawn_told"), "starting over does not bring it back")
	main.settings.set_value("system.redrawn_told", false)
	main._after_update({})   # start_over: the welcome is still to come, as for somebody new
	await create_timer(4.3).timeout
	check(main.says == ["Updated to 3.6.1", "Everyone has been redrawn", "Updated to 3.7.1", "Updated to 3.7.2"], "said once, and then the usual note: %s" % [main.says])
	Species.swapped = was
	main.free()


func _comes_back() -> void:
	# The first one popped comes straight back: the same critter, on the same
	# visit, from the left, and it stops to say hello.
	var desk := Desk.new()
	root.add_child(desk)
	await process_frame
	desk.area = Rect2(0, 0, 1280, 752)
	var gone := Came.new()
	desk.come_back(gone)
	check(desk.coming_back, "until it is back, the desk is not said to be empty")
	gone.free()   # it is thrown away long before the other one comes
	await create_timer(Main.BACK_AFTER + 0.2).timeout
	check(not desk.coming_back and desk.asked == [["roam", "walk", Vector2(-80, 600), "kitten", "rare", "calico", ""]], "the same critter, off the left edge: %s" % [desk.asked])
	if desk.hosts.is_empty():
		desk.free()
		return
	var b: Came = desk.hosts[0]
	var k: Walker = b.critter
	check(b.stay_left == 700.0, "on the visit it was on: %.0f s left" % b.stay_left)
	check(k.paired, "nobody asks it to do anything else on the way")
	check(k.facing == 1 and k.vx > 0.0 and k.cruise > 100.0 and k.did == "", "in a hurry, to the right: %.0f px a second" % k.vx)
	k.position.x = 400.0
	await process_frame
	await process_frame
	check(k.cruise == 50.0 and not k.paired and k.did == "hello" and k.mode_left < 10.0, "then its own pace again, and a hello: %s" % k.did)
	# Popped again on the way, or the app paused meanwhile: nobody comes.
	desk.paused = true
	var second := Came.new()
	desk.come_back(second)
	second.free()
	await create_timer(Main.BACK_AFTER + 0.2).timeout
	check(desk.asked.size() == 1 and not desk.coming_back, "nobody walks in while the app is paused")
	desk.free()


func _tray() -> void:
	var tray := Tray.new()
	root.add_child(tray)
	await process_frame
	var base := {"mode": "running", "out": 0, "next": "Next critter in 9 min", "focus_min": 11.0, "gift_min": 9.0,
		"gift_progress": 0.5, "spawn_price": 30, "pause_key": "Ctrl+Shift+P", "desktop_ok": true, "creator": true, "berries": 66}
	tray.update(base)
	check(tray._status_text() == "Nobody out · next in 9 min", "nobody out: %s" % tray._status_text())
	check(tray._tooltip().ends_with("Nobody out · next in 9 min"), "and on the icon: %s" % tray._tooltip())
	tray.update({"next": "Next group in 4 min"})
	check(tray._status_text() == "Nobody out · next group in 4 min", "on a timer: %s" % tray._status_text())
	tray.update({"out": 1, "next": ""})
	check(tray._status_text() == "Gathering · 1 critter out", "one out: %s" % tray._status_text())
	# The panel is a fixed width: words too long for it push it out of its
	# window and are cut off. The longest of each, in every state.
	for s in [{"focus_min": 611.0, "gift_min": 48.0, "out": 0, "next": "Next group in 14 min"}, {"mode": "paused"}, {"mode": "napping", "out": 8}]:
		tray.update(s)
		tray.open()
		tray._build()
		var card: Control
		for ch in tray.panel.get_children():
			if not ch.is_queued_for_deletion():
				card = ch
		check(card.get_combined_minimum_size().x <= Tray.PANEL_W, "the panel fits its window, %s: %d px of %d" % [s, card.get_combined_minimum_size().x, Tray.PANEL_W])
		check("Quit" in words(card), "and is all there")
		check("Collection | " in words(card) and "Shop" in words(card), "with a way to the Shop, which was a page inside a page")
	tray.close()
	check(tray.covers() == Rect2i(), "a closed panel covers nothing")
	tray.free()


func _shop() -> void:
	var order := Pages.shop_order()
	var prices := order.map(func(id): return Wear.price(id)).filter(func(n): return n > 0)
	var up := prices.duplicate()
	up.sort()
	check(order.size() == Wear.ITEMS.size() and prices == up, "the Shop starts with the cheapest: %s..." % [prices.slice(0, 4)])
	check(Wear.price(order[-1]) == 0 and Wear.price(order[0]) > 0, "and what a pack gave comes after what is sold")
	check(prices.filter(func(n): return n <= 168).size() >= 9, "a first screen of it can be bought with a first day's berries: %d" % prices.filter(func(n): return n <= 168).size())


func _to_dress() -> void:
	# The Shop opens on somebody the player has met.
	var desk := Desk.new()
	desk.economy = Economy.new()
	check(desk._who_to_dress() == "kitten" and not desk._met("kitten"), "with nobody met yet, the kitten")
	desk.economy.collection = {"turtle:common": {"first": 100, "count": 2}, "otter:epic": {"first": 300, "count": 1}, "dragon:legendary": {"first": 400, "count": 1}}
	check(desk._who_to_dress() == "otter", "the last one met that wears clothes: %s" % desk._who_to_dress())
	var h := Came.new()
	h.species = "turtle"
	desk.hosts.append(h)
	check(desk._who_to_dress() == "turtle", "but whoever is out comes before it: %s" % desk._who_to_dress())
	h.free()
	desk.economy.free()
	desk.free()


func _gift() -> void:
	var toasts := Toasts.new()
	toasts.screen = Rect2i(0, 0, 1280, 752)   # the test VM's
	root.add_child(toasts)
	await process_frame
	var panel := [Rect2i()]
	toasts.beside = func(): return panel[0]
	toasts.show_note(null, "A gift", "Your first 20 minutes", "1,500 berries.", "", func(): pass)
	var t = toasts.toasts[0]
	check(t.click.is_valid(), "a note can lead somewhere")
	toasts._place(t, 1.0)
	var corner: int = t.right
	# The panel opens where the note is.
	panel[0] = Rect2i(corner - 200, int(t.y) - 300, 320, 480)
	toasts._place(t, 1.0)
	check(t.right == panel[0].position.x - Toasts.GAP, "it stands beside the open panel: right edge %d, panel from %d" % [t.right, panel[0].position.x])
	panel[0] = Rect2i()
	toasts._place(t, 1.0)
	check(t.right < corner, "and stays there when the panel closes, not back under the pointer")
	# The click that closed the panel was meant for the note.
	var opened := [0]
	t.click = func(): opened[0] += 1
	toasts.click_under(Vector2i(5, 5))
	check(opened[0] == 0 and t in toasts.toasts, "a click elsewhere leaves the note be")
	toasts.click_under(t.win.position + Vector2i(t.win.size.x / 2, t.win.size.y / 2))
	check(opened[0] == 1 and not t in toasts.toasts, "a click on the note that closed the panel does what the note says")
	toasts.show_note(null, "A gift", "Your first hour", "500 berries.", "", func(): opened[0] += 1)
	t = toasts.toasts[0]
	toasts._place(t, 1.0)
	await process_frame
	toasts.click_under(t.win.position + Vector2i(t.cross.get_global_rect().get_center()))
	check(opened[0] == 1 and not t in toasts.toasts, "and one on its cross only puts it away")
	toasts.clear()
	toasts.free()


func _welcome() -> void:
	var stub := Stub.new()
	stub.settings = Settings.new()
	stub.settings.path = "user://first_minutes_test.json"   # never the player's own
	root.add_child(stub)
	stub.add_child(stub.settings)
	var w := Onboarding.new()
	root.add_child(w)
	w.main = stub
	var all := ""
	for i in 4:
		w._go(i)
		var card: Control
		for ch in w.get_children():
			if not ch.is_queued_for_deletion():
				card = ch
		var need := card.get_combined_minimum_size()
		# The card has 4 px on its left in a window 8 px wider than W.
		check(need.x <= Onboarding.W + 4 and need.y <= Onboarding.H, "step %d fits its card: %s of %d x %d" % [i + 1, need, Onboarding.W, Onboarding.H])
		all += words(card)
		check(i == 0 or "Back" in words(card), "step %d has a way back" % (i + 1))
	for word in ["visit again", "Collection", "berries", "hides everyone", "little arrow", "arrive in updates"]:
		check(word in all, "the welcome says: %s" % word)
	w.free()
	stub.free()


func _initialize() -> void:
	_notes()
	await _pops()
	await _greeted()
	await _sooner()
	await _thanks()
	_paid()
	await _redrawn()
	await _comes_back()
	await _tray()
	_shop()
	_to_dress()
	await _gift()
	_welcome()
	print("FIRST MINUTES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
