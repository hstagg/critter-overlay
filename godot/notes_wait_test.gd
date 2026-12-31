extends "res://first_minutes_test.gd"
## Notes that can wait do (main.gd note_when_free).
##
## Three test players of three, writing a report, had notes slide in over the
## line they were typing; three more had them land there whenever they stopped
## to think, and three more while they were reading. The game with no windows,
## and somebody at the desk whose hands are busy or still. Checks that:
##   - a gift, a visitor, Rare Hour and a full row wait while you type, think
##     and read;
##   - they come in the app's own window, and just back from a break, one at a
##     time, oldest first, a minute or more apart;
##   - with nobody there they keep;
##   - a Legendary, and what Spawn now brings, are told at once;
##   - on Settings' own tabs none comes, where people go to have fewer;
##   - a full-screen film or a pause holds them, and old news is dropped;
##   - Pause and hide takes away the one that is showing;
##   - Rare Hour is not told of once it is over, nor a visitor who has gone
##     home, unless it was the first of its kind ("came by");
##   - a new player's first gifts are never old news;
##   - with Epic or Legendary chosen no gift's comes, and with Off none at all;
##   - after Start over none comes from before it.
## Run: godot --headless --path godot --script res://notes_wait_test.gd


class AtDesk extends Desk:
	var app := false
	func _in_the_app() -> bool:
		return app
	func _arrive() -> void:   # who comes: a panda, and a present with it
		_announce("panda", "epic", false)
		_on_row_completed("panda", 500)
	func _update_tray() -> void:
		pass
	func _welcome() -> void:
		pass
	func _show_critters() -> void:
		pass
	func _pace_frames() -> void:
		pass


class Guest:   # somebody out on the desk
	var species := ""
	var tier := ""
	var state := "live"
	var leaving := false
	var critter := {"version": ""}
	func _init(sp: String, t: String) -> void:
		species = sp
		tier = t
	func cancel_nap() -> void:
		pass


func _initialize() -> void:
	var desk := AtDesk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://notes_wait_test.json"
	desk.economy.read_only = true
	desk.economy.rare_hour_start = Time.get_time_dict_from_system().hour
	desk.settings = Settings.new()
	desk.presence = Here.new()
	desk.hosts = [Guest.new("panda", "rare"), Guest.new("otter", "epic")]
	desk.toasts = Toasts.new()
	root.add_child(desk)
	desk.add_child(desk.toasts)
	await process_frame
	var up := func() -> Array: return desk.toasts.toasts.map(func(t): return words(t.win))
	var clear := func() -> void: desk.toasts.clear()
	var pass_time := func(s: float) -> void:
		for i in int(s):
			desk._tell_waiting(1.0)

	# --- Typing, thinking, reading: at work.
	desk.presence.idle_s = 0.0
	desk._on_gift(0, 15, "")
	desk._announce("panda", "rare", false)
	desk._on_rare_hour(true)
	desk._on_row_completed("kitten", 500)
	for i in 900:
		desk.presence.idle_s = float(i % 170)
		pass_time.call(1.0)
	check(up.call().is_empty() and desk.can_wait.size() == 4, "nothing comes while you type, think or read, for a quarter of an hour")

	# --- In the app's own window.
	desk.app = true
	pass_time.call(1.0)
	check(up.call().size() == 1 and "25 minutes" in up.call()[0], "in the app's own window one comes, the oldest: %s" % [up.call()])
	clear.call()
	pass_time.call(30.0)
	check(up.call().is_empty(), "never two in a row")
	pass_time.call(Main.NOTE_GAP)
	check(up.call().size() == 1 and "panda has arrived" in up.call()[0], "the next one a minute later: %s" % [up.call()])
	clear.call()
	desk.app = false
	pass_time.call(Main.NOTE_GAP * 2.0)
	check(up.call().is_empty() and desk.can_wait.size() == 2, "back at work, the rest wait")

	check(["home", "collection", "book", "shop"].all(Main._tells_on) and not Main.SettingsWindow.TABS.any(func(t): return Main._tells_on(t[0])),
		"none on Settings' own tabs, where people go to have fewer")

	# --- A break.
	desk.presence.away = true
	pass_time.call(Main.STALE + 1.0)
	check(up.call().is_empty() and desk.can_wait.size() == 2, "nobody there: they keep, however long")
	desk.presence.away = false
	desk.presence.idle_s = 0.0
	desk._on_came_back()
	pass_time.call(1.0)
	check(up.call().size() == 1 and "Rare Hour" in up.call()[0], "just back from a break one comes: %s" % [up.call()])
	clear.call()
	pass_time.call(Main.NOTE_GAP * 2.0)
	check(up.call().is_empty() and desk.can_wait.size() == 1, "... and one only")
	desk.can_wait = []

	# --- At once.
	desk._announce("unicorn", "legendary", false)
	check(up.call().size() == 1 and "egendary" in up.call()[0], "a Legendary is told at once: %s" % [up.call()])
	clear.call()
	desk.economy.berries = 100
	desk._on_gift(0, 15, "")
	desk.spawn_now()
	check(up.call().size() == 2 and "panda has arrived" in up.call()[0] and desk.can_wait.size() == 1, "and what Spawn now brings: %s" % [up.call()])
	clear.call()
	desk.can_wait = []

	# --- A film, a pause, old news.
	desk.app = true
	desk.screen_busy = true
	desk._on_early_gift(0, 1500)
	pass_time.call(300.0)
	check(up.call().is_empty() and desk.can_wait.size() == 1, "nothing over a film")
	desk.screen_busy = false
	pass_time.call(1.0)
	check(up.call().size() == 1 and "1,500 berries" in up.call()[0], "the gift is told after it")
	clear.call()
	desk.paused = true
	desk._on_gift(1, 30, "")
	pass_time.call(Main.STALE + 1.0)
	desk.paused = false
	pass_time.call(5.0)
	check(up.call().is_empty() and desk.can_wait.is_empty(), "old news is dropped")
	desk._on_rare_hour(true)
	desk.economy.rare_hour_start = posmod(desk.economy.rare_hour_start + 5, 24)
	pass_time.call(5.0)
	check(up.call().is_empty() and desk.can_wait.is_empty(), "Rare Hour is not told of once it is over")

	desk._announce("unicorn", "legendary", false)
	var showing: int = up.call().size()
	desk._set_paused(true)
	check(showing == 1 and up.call().is_empty(), "Pause and hide takes away the note that is showing")
	desk._set_paused(false)

	# --- A visitor who has gone home, and a new player's first gifts.
	pass_time.call(Main.NOTE_GAP)
	desk.app = false
	desk._announce("otter", "epic", false)          # the first Epic otter
	desk._announce("otter", "epic", false)          # and the second
	desk._on_early_gift(1, 500)
	desk.hosts[1].leaving = true
	pass_time.call(60.0)
	desk.app = true
	pass_time.call(1.0)
	check(up.call().size() == 1 and "otter came by" in up.call()[0] and "Your first" in up.call()[0], "a first meeting is told after it has gone home: %s" % [up.call()])
	clear.call()
	desk.app = false
	pass_time.call(Main.STALE * 3.0)
	desk.app = true
	pass_time.call(1.0)
	check(up.call().size() == 1 and "500 berries" in up.call()[0], "a new player's first gifts are never old news: %s" % [up.call()])
	clear.call()
	desk._announce("otter", "epic", false)
	desk._on_gift(1, 30, "")
	pass_time.call(Main.NOTE_GAP)
	check(up.call().size() == 1 and "50 minutes" in up.call()[0] and desk.can_wait.is_empty(), "one who has gone says nothing, and the next is told instead: %s" % [up.call()])
	clear.call()

	# --- Fewer, and none.
	for notes in ["epic", "legendary", "off"]:
		desk.settings.data["world"]["notes"] = notes
		desk._on_gift(2, 60, "")
		desk._on_early_gift(1, 500)
		desk._on_row_completed("otter", 500)
		desk._on_rare_hour(true)
		desk._announce("otter", "epic", false)
		var visitors := 1 if notes == "epic" else 0
		check(desk.can_wait.size() == visitors, "%s: no gift's, and %d visitor's (%d wait)" % [notes, visitors, desk.can_wait.size()])
		desk.can_wait = []

	# --- Start over: nothing from before it, and the first hour is new again.
	const SAVE := "user://notes_wait_test.json"
	const PREFS := "user://notes_wait_test_settings.json"
	desk.economy.save_path = SAVE
	desk.settings.path = PREFS
	desk.settings.data["world"]["notes"] = "rare"
	desk._on_gift(1, 30, "")
	desk._on_early_gift(1, 500)
	desk._on_row_completed("otter", 500)
	desk.borrowed = 540.0
	desk.empties_told = 2
	check(desk.can_wait.size() == 3, "three notes wait as Start over is pressed: %d" % desk.can_wait.size())
	desk.hosts = []
	desk.start_over()
	pass_time.call(Main.NOTE_GAP * 4.0)
	check(up.call().is_empty() and desk.can_wait.is_empty(), "after Start over no note comes from before it: %s" % [up.call()])
	check(desk.borrowed == 0.0 and desk.empties_told == 0, "nobody new comes late for it, and an empty desk is explained again")
	desk._on_gift(1, 30, "")
	pass_time.call(1.0)
	check(up.call().size() == 1, "and the new save's own notes come: %s" % [up.call()])
	clear.call()
	for f in [SAVE, PREFS]:
		for end in ["", ".before-start-over", ".bak"]:
			if FileAccess.file_exists(f + end):
				DirAccess.remove_absolute(f + end)

	desk.economy.free()
	desk.presence.free()
	desk.settings.free()
	desk.free()
	print("NOTES WAIT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
