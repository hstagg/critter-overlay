extends "res://first_minutes_test.gd"
## Notes that can wait do (main.gd note_when_free).
##
## Three test players of three, writing a report, had notes slide in over the
## line they were typing; three more had them land there whenever they stopped
## to think. The game with no windows, and somebody at the desk whose hands
## are busy or still. Checks that:
##   - a gift, a visitor, Rare Hour and a full row wait while you type and
##     while you think, and come after half a minute of still hands;
##   - one at a time, oldest first, a minute or more apart;
##   - also in the app's own window, and just back from a break;
##   - with nobody there they keep;
##   - a Legendary, and what Spawn now brings, are told at once;
##   - a full-screen film or a pause holds them, and old news is dropped;
##   - Rare Hour is not told of once it is over;
##   - with Epic or Legendary chosen no gift's comes, and with Off none at all.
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


func _initialize() -> void:
	var desk := AtDesk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://notes_wait_test.json"
	desk.economy.read_only = true
	desk.economy.rare_hour_start = Time.get_time_dict_from_system().hour
	desk.settings = Settings.new()
	desk.presence = Here.new()
	desk.toasts = Toasts.new()
	root.add_child(desk)
	desk.add_child(desk.toasts)
	await process_frame
	var up := func() -> Array: return desk.toasts.toasts.map(func(t): return words(t.win))
	var clear := func() -> void: desk.toasts.clear()
	var pass_time := func(s: float) -> void:
		for i in int(s):
			desk._tell_waiting(1.0)

	# --- Typing, thinking, reading.
	desk.presence.idle_s = 0.0
	desk._on_gift(0, 15, "")
	desk._announce("panda", "rare", false)
	desk._on_rare_hour(true)
	desk._on_row_completed("kitten", 500)
	pass_time.call(600.0)
	check(up.call().is_empty() and desk.can_wait.size() == 4, "nothing comes while you type, for ten minutes")
	for i in 20:
		desk.presence.idle_s = float(i)
		pass_time.call(1.0)
	check(up.call().is_empty(), "nor when you stop to think")
	desk.presence.idle_s = Main.STILL
	pass_time.call(5.0)
	check(up.call().size() == 1 and "25 minutes" in up.call()[0], "still for half a minute: one note, the oldest: %s" % [up.call()])
	clear.call()
	pass_time.call(30.0)
	check(up.call().is_empty(), "never two in a row")
	desk.presence.idle_s = 0.0
	pass_time.call(60.0)
	check(up.call().is_empty() and desk.can_wait.size() == 3, "typing again, the rest wait")
	desk.presence.idle_s = Main.STILL
	pass_time.call(1.0)
	check(up.call().size() == 1 and "panda has arrived" in up.call()[0], "the next one the next time: %s" % [up.call()])
	clear.call()

	# --- The app's own window, and nobody there.
	desk.presence.idle_s = 0.0
	pass_time.call(Main.NOTE_GAP)
	desk.app = true
	pass_time.call(1.0)
	check(up.call().size() == 1, "in the app's own window it comes at once: %s" % [up.call()])
	clear.call()
	desk.app = false
	desk.presence.idle_s = Main.GONE
	pass_time.call(Main.STALE + 1.0)
	desk.presence.away = true
	pass_time.call(Main.STALE + 1.0)
	check(up.call().is_empty() and desk.can_wait.size() == 1, "nobody there: it keeps, however long")
	desk.presence.away = false
	desk.presence.idle_s = 0.0
	pass_time.call(1.0)
	check(up.call().is_empty(), "somebody there, typing: it waits")
	desk._on_came_back()
	pass_time.call(1.0)
	check(up.call().size() == 1 and "Every kitten met" in up.call()[0], "just back from a break: it comes: %s" % [up.call()])
	clear.call()
	pass_time.call(100.0)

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
	desk.screen_busy = true
	desk.presence.idle_s = 50.0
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

	desk.economy.free()
	desk.presence.free()
	desk.settings.free()
	desk.free()
	print("NOTES WAIT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
