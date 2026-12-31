extends SceneTree
## Headless checks of presence.gd's hidden time, which keeps a full-screen
## film from counting towards Settings > Desk > Tidy up after a long break: time spent
## hidden builds up, never exceeds the idle time, and goes when input comes
## back. Presence runs on --idle-sim's fake cycle here, so no input is read.
## And of a PC put to sleep while in use: that is a break of its full length.
## Run: godot --headless --path godot --script res://presence_test.gd

const Presence := preload("res://presence.gd")
const Economy := preload("res://economy.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func run(p: Node, seconds: float) -> void:
	# Whole seconds of frames, as the game would tick it.
	for i in int(seconds):
		p._process(1.0)


func _initialize() -> void:
	var p: Node = Presence.new()
	p.away_after = 10.0
	p.sim = PackedFloat32Array([5.0, 10000.0])   # 5 s present, then away

	run(p, 4)
	check(p.idle_s == 0.0 and p.hidden_s == 0.0, "nothing counts while present")
	run(p, 20)
	check(p.away and p.hidden_s == 0.0, "an ordinary break has no hidden time")
	var before: float = p.idle_s
	p.hidden = true
	run(p, 30)
	check(is_equal_approx(p.hidden_s, 30.0), "time behind a full-screen app builds up")
	check(is_equal_approx(p.idle_s - p.hidden_s, before), "so the break the tidy-up sees stands still")
	p.hidden = false
	run(p, 7)
	check(is_equal_approx(p.idle_s - p.hidden_s, before + 7.0), "and counts on once the app closes")
	p.hidden = true
	p._process(3600.0)
	check(is_equal_approx(p.hidden_s, 31.0), "a long frame (a sleep) counts a second at most")

	p.hidden = true
	p._sim_t = 10004.0   # the cycle comes round: input again
	run(p, 1)
	check(p.idle_s == 0.0 and p.hidden_s == 0.0, "input clears it, even while still hidden")
	run(p, 3)
	check(p.hidden_s == 0.0, "hidden while in use counts nothing (it never exceeds the idle time)")
	p.free()

	# Without the sim, idle time is Windows' clock, so hidden time is too:
	# Godot's delta runs slow at the 5 fps kept while hidden.
	var q: Node = Presence.new()
	q._last_mouse = DisplayServer.mouse_get_position()
	q._mouse_idle = 1000.0   # long idle, by the mouse fallback
	q.hidden = true
	q._process(0.01)
	q.hidden_s = 0.0
	OS.delay_msec(300)
	q._process(0.01)
	check(q.hidden_s > 0.25 and q.hidden_s < 1.0, "outside the sim it counts real time, not delta (%.2f s)" % q.hidden_s)
	q.free()

	# The native layer: input with no device handle (a precision touchpad, a
	# pen) still counts, through Windows' own last-input time (F13).
	var r: Node = Presence.new()
	r.away_after = 180.0
	var fake := FakeNative.new()
	r.native = fake
	fake.real = 600000   # no device input for 10 minutes
	fake.any = 2000      # but the touchpad was used 2 s ago
	r._process(0.1)
	check(is_equal_approx(r.idle_s, 2.0) and not r.away, "touchpad input keeps you here (idle %.1f s)" % r.idle_s)
	fake.any = 600000
	r._process(0.1)
	check(r.away, "and with no input at all you are away")
	fake.real = 1000
	r._process(0.1)
	check(not r.away and is_equal_approx(r.idle_s, 1.0), "a real mouse brings you back")
	r.free()

	# A lid closed while working. The game sleeps too, so the first it knows of
	# it is one frame on waking: Windows' idle time is then hours long already
	# or, if a key woke the PC, new, and only the clock says how long it was.
	for key_first in [false, true]:
		var how := "woken by a key" if key_first else "woken, a key a minute later"
		var e: Node = _worked_all_day()
		var s: Node = Presence.new()
		s.away_after = 180.0
		s.native = FakeNative.new()
		s.went_away.connect(e.went_away)
		s.came_back.connect(func(): e.came_back(s.idle_before))   # as main.gd does
		s._process(0.1)
		clock += 9 * 3600.0
		s._last_ms -= 9 * 3600 * 1000
		if not key_first:
			s.native.real = 9 * 3600 * 1000
			s.native.any = 9 * 3600 * 1000
			s._process(0.1)
			check(s.away and e.session_min > 150.0, "%s: away, and nothing is settled until they are back" % how)
			clock += 60.0
			s.native.real = 0
		s._process(0.1)
		s._process(0.1)
		check(not s.away and e.session_min == 0.0 and e.next_gift == 0, "%s: a night asleep is a night away (session %.0f min, next gift %d)" % [how, e.session_min, e.next_gift])
		s.free()
		e.free()
	# Ten minutes asleep, with "Nap after" at five: one welcome-back, not two.
	var e2: Node = _worked_all_day()
	var s2: Node = Presence.new()
	s2.away_after = 300.0
	s2.native = FakeNative.new()
	s2.went_away.connect(e2.went_away)
	s2.came_back.connect(func(): e2.came_back(s2.idle_before))
	s2._process(0.1)
	var purse: int = e2.berries
	clock += 600.0
	s2.native.real = 600000
	s2.native.any = 600000
	s2._process(0.1)
	clock += 5.0
	s2.native.real = 0
	s2._process(0.1)
	check(e2.berries == purse + e2.WELCOME_BERRIES and e2.session_min > 150.0, "ten minutes asleep is one welcome-back (%d berries)" % (e2.berries - purse))
	# An ordinary break is as it was: marked away as the idle time gets there.
	s2.native.any = 300000
	s2.native.real = 300000
	s2._process(0.1)
	check(is_equal_approx(s2.idle_before, 300.0), "marked away in time, the idle time before is the setting's (%.0f s)" % s2.idle_before)
	s2.free()
	e2.free()
	# Ten minutes with the welcome open and nobody there is no break: a new
	# player's first note was "Welcome back". The same ten minutes later on is.
	for in_welcome in [true, false]:
		var m = load("res://main.gd").new()   # never in the tree: its functions only
		var e3: Node = _worked_all_day()
		var s3: Node = Presence.new()
		s3.away_after = 300.0
		s3.native = FakeNative.new()
		m.economy = e3
		m.presence = s3
		m.waiting_welcome = in_welcome
		s3.went_away.connect(m._on_went_away)
		s3.came_back.connect(m._on_came_back)
		var notes := [0]
		e3.welcome_back.connect(func(_berries): notes[0] += 1)
		s3._process(0.1)
		clock += 600.0
		s3.native.real = 600000
		s3.native.any = 600000
		s3._process(0.1)
		check(s3.away, "ten minutes without a touch is away")
		s3.native.real = 0
		s3._process(0.1)
		check(notes[0] == (0 if in_welcome else 1), "%s: %d welcome-back notes" % ["the welcome left open" if in_welcome else "the welcome over", notes[0]])
		s3.free()
		e3.free()
		m.free()
	var main := FileAccess.get_file_as_string("res://main.gd")
	check(main.contains("economy.came_back(presence.idle_before)"), "main.gd tells the economy how long they had been gone")

	print("presence_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)


var clock := 1_790_000_000.0


func _worked_all_day() -> Node:
	# The economy after a long session: every gift opened, full luck.
	var e: Node = Economy.new()
	e.save_path = "user://presence_test_economy.json"
	e.infinite_flag = "user://presence_test_no_infinite_flag"
	e.now_fn = func() -> float: return clock
	e.session_min = 160.0
	e.next_gift = e.GIFTS.size()
	return e


class FakeNative extends RefCounted:
	## The two idle clocks the native layer gives, set by the test.
	var real := 0
	var any := 0
	func real_input_age_ms() -> int:
		return real
	func idle_ms() -> int:
		return any
