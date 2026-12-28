extends "res://first_minutes_test.gd"
## Notes that can wait do (main.gd note_when_still).
##
## Three test players of three, writing a report, had notes slide in over the
## line they were typing. The game with no windows, and somebody at the desk
## whose hands are busy or still. Checks that:
##   - a gift, a visitor, Rare Hour and a full row wait for still hands, and come
##     one at a time, oldest first;
##   - hands that never rest are told after two minutes all the same;
##   - a Legendary is told at once;
##   - a full-screen film or a pause holds them, and old news is dropped;
##   - with notes off there are none, gifts' included.
## Run: godot --headless --path godot --script res://notes_wait_test.gd


func _initialize() -> void:
	var desk := Desk.new()
	desk.area = Rect2(0, 0, 1280, 752)
	desk.economy = Economy.new()
	desk.economy.save_path = "user://notes_wait_test.json"
	desk.economy.read_only = true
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

	desk.presence.idle_s = 0.0
	desk._on_gift(0, 15, "")
	desk._announce("panda", "rare", false)
	desk._on_rare_hour(true)
	desk._on_row_completed("kitten", 500)
	pass_time.call(60.0)
	check(up.call().is_empty() and desk.can_wait.size() == 4, "nothing comes while you type")
	desk.presence.idle_s = Main.STILL + 0.1
	pass_time.call(5.0)
	check(up.call().size() == 1 and "25 minutes" in up.call()[0], "still for a moment: one note, the oldest: %s" % [up.call()])
	clear.call()
	pass_time.call(1.0)
	check(up.call().size() == 1 and "panda has arrived" in up.call()[0], "the next once it has gone: %s" % [up.call()])
	clear.call()
	desk.presence.idle_s = 0.0
	pass_time.call(20.0)
	check(up.call().is_empty() and desk.can_wait.size() == 2, "typing again, the rest wait")
	pass_time.call(Main.STILL_AT_MOST)
	check(up.call().size() == 1 and desk.can_wait.size() == 1, "but two minutes at most")
	clear.call()
	desk.can_wait = []

	desk._announce("unicorn", "legendary", false)
	check(up.call().size() == 1 and "egendary" in up.call()[0], "a Legendary is told at once: %s" % [up.call()])
	clear.call()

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

	desk.settings.data["world"]["notes"] = "off"
	desk._on_gift(2, 60, "")
	desk._on_early_gift(1, 500)
	desk._on_row_completed("otter", 500)
	desk._on_rare_hour(true)
	desk._announce("otter", "epic", false)
	pass_time.call(5.0)
	check(up.call().is_empty() and desk.can_wait.is_empty(), "notes off: none, not even a gift's")

	desk.economy.free()
	desk.presence.free()
	desk.settings.free()
	desk.free()
	print("NOTES WAIT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
