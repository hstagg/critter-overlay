extends Node
## The Admin page's hands (Settings > Admin, the developer's audit page):
## spawn exactly what is asked for, play every move of a species in turn,
## force a pair, try clothes on, and set off events. Only in the admin build
## (build-v3.ps1 -Admin); running from source, --admin.
##
## Nothing here touches the save except "Give berries" and, when asked,
## counting a spawn in the Collection. Dressing is for the look only: the
## Shop's outfit comes back with "Undress".

const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")
const Behaviours := preload("res://behaviours.gd")
const Pairs := preload("res://pairs.gd")
const Book := preload("res://book.gd")
const Wear := preload("res://wear.gd")
const Onboarding := preload("res://gui/onboarding.gd")
const Critter := preload("res://critters/critter.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const Codes := preload("res://codes.gd")

# The test key (number 15) and codes it signed (docs/codes-plan.md). Its
# private half was thrown away once these were made. Only this page and the
# tests trust it, so the player build, which leaves this file out, takes none
# of these codes. tools/codes/mint.py check reads them back.
const TEST_KEYS := {
	15: "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEFH02oCg8GJyjtz4chpWR//JhqY15xLYyKQE0fR828BnIe31JA0NkQlpuYF+eBNa+VjcU+5Qb6FsOK31qTBahlg==",
}
const TEST_CODES := {
	# kind 1, serials 1 and 2
	"supporter": "Y4000-0D73R-8YT59-AA09C-EQWJB-EPNQT-XEWSJ-8NJ2B-VXBTD-J1M9M-46PXM-FHRZ7-KR02Z-RTEPG-CFVRZ-C4J27-5069F-SEYH9-8V93D-FBKDD-82GVA-2YE8",
	"supporter_2": "Y4000-0QB18-SAM0A-RJ5RA-YDHVH-QWM9Q-8XYKM-ZX3H2-WFJHV-MW8CH-6921Z-F4S32-73GCV-A1NR8-BRY73-SJW7J-3V5QR-Z355J-100M6-SJ229-XB1G3-8GS4",
	# serial 1 signed a second time: different text, the same code
	"supporter_resigned": "Y4000-0EEKH-PNSCX-BTFZM-W06YR-B8XE9-D0H9G-1VX59-XG1NY-E8PPN-BZCG4-4M69E-3TR2N-47ZCN-0EFSQ-X6WGW-AQ5Y0-M4YY5-C9V5Y-76WG3-DZ707-0MXG",
	# kind 2, serials 1 and 2
	"creator": "Y8000-0E9Z8-F684H-8H70Q-AX3WD-31HHN-KR9TY-VYQ2S-2KYBC-MVAP5-W7DEC-PTJ77-QD26G-MDW6T-3DHV7-GA97G-0NTTM-EX8CC-XYQ4A-F3DY2-WB8VZ-ST0R",
	"creator_2": "Y8000-0Q077-M455V-XXWAK-2Y46X-J19DH-G5TM4-G1YN9-9T4VP-MVYCM-VBA94-HPSP2-989ZG-NE2V8-HPZS2-PKN8C-RJKD0-C72Q1-STWPY-84Z4V-BYWR0-SPGT",
	# kind 3, the full edition (a later kind for the "later version" check:
	# codes_test.gd and later_code() take kind 3 out of the store's grants)
	"full": "YC000-0DJJ7-Z3M5A-3REPR-JZ4A6-M85MQ-BAWRC-JC849-S5488-HY86A-MYQSX-1AS5Y-S91WF-A0CHK-X60C0-J38VN-289P1-XQNDB-SMRVX-GZ7WZ-4F50B-D6XY",
	# kind 15, the canary: grants nothing
	"canary": "ZW000-0CG89-54EVB-92XKR-J5FM2-DCGQ7-DAT5Q-5E82A-8A0PB-BQ6Y0-8FAF6-FJEZT-SFN0Q-03RK1-NHMH2-KHQET-Y1ZVE-FG2KQ-09BRJ-QCV65-K6HDB-J8WT",
}

const WALK_S := 4.0               # the walk at the start of a run of moves
const SIT_S := 1.5
const NAP_S := 5.0
const GAP_S := 0.7                # between moves

var main: Node
var hold := false                 # no arrivals and nobody leaves while auditing
var count_finds := false          # admin spawns count in the Collection

# A run of moves: one critter, each step in turn.
var seq_host = null
var seq: Array = []
var seq_i := -1
var now_playing := ""
var _left := 0.0
var _started := false


func _init(m: Node) -> void:
	main = m


static func versions(sp: String) -> Array:
	# The art folders of a species' Rare and Epic looks.
	if Species.is_special(sp):
		return []
	var out := Array(DirAccess.get_directories_at("res://art/%s" % sp))
	out.sort()
	return out


# --- Spawning -------------------------------------------------------------------

func spawn(sp: String, tier: String, version := "", variant := "", n := 1, mode := "walk") -> Array:
	# version "" is the tier's own look, "-" the Common look whatever the tier.
	var out := []
	for i in n:
		if main.hosts.size() >= main.HARD_MAX:
			break
		var at := Vector2(-1, -1)
		var h = main._spawn("roam", mode, at, sp, tier, version, variant)
		if h == null:
			break
		if count_finds and not Customs.is_custom(sp):
			main._announce(sp, h.tier, false, str(h.critter.get("variant")) if variant != "" or Species.is_special(sp) else "", h.critter.version)
		out.append(h)
	return out


func spawn_looks(sp: String) -> void:
	# A species in each look it has: Common, Rare, Epic (or every colour).
	if Species.is_special(sp):
		for v in Species.variants(sp):
			spawn(sp, "legendary", "", v)
		return
	for t in ["common", "rare", "epic"]:
		spawn(sp, t, "", "", 1, "sit")


func spawn_versions(sp: String) -> void:
	# Every version drawn for a species, picked or not, to compare.
	for v in versions(sp):
		spawn(sp, "rare", v, "", 1, "sit")


func clear_all() -> void:
	stop_moves()
	for h in main.hosts.duplicate():
		if h.state == "live" and not h.leaving:
			h.leave()


func climb(sp: String, down := false) -> void:
	var area: Rect2 = main.area
	var d := area.size.x + area.size.y * 0.3 if not down else 2.0 * area.size.x + area.size.y * 1.2
	var h = main._spawn("perimeter", "walk", Vector2(area.position.x + d, 0), sp, "common")
	if h != null:
		h.critter.mode_left = INF
		h.critter.activity = 0.0


# --- Every move in turn ---------------------------------------------------------------

func play_moves(sp: String, only := "") -> void:
	# One critter, near the left of the screen, through its walk, sit, each
	# of its moves, then a nap and waking. `only` plays a single move.
	stop_moves()
	var area: Rect2 = main.area
	var hs: Array = spawn(sp, "common", "", "", 1, "sit")
	if hs.is_empty():
		return
	seq_host = hs[0]
	seq_host.critter.mode_left = INF
	seq_host.critter.activity = 0.0
	if only != "":
		seq = [only]
	else:
		seq = ["walk", "sit"]
		for b in Species.row(sp)["idles"]:
			if not b in ["nap", "wake_up"]:
				seq.append(b)
		seq += ["nap", "wake_up"]
	seq_i = -1
	_left = 1.0
	_started = true
	now_playing = "getting ready"


func moves_of(sp: String) -> Array:
	return ["walk", "sit"] + Species.row(sp)["idles"].filter(func(b): return b != "wake_up")


func stop_moves() -> void:
	seq = []
	seq_i = -1
	now_playing = ""
	_started = false
	if seq_host != null and is_instance_valid(seq_host):
		seq_host.critter.activity = 1.0
		seq_host.critter.mode_left = 3.0
	seq_host = null


func _process(delta: float) -> void:
	for h in abreast:
		if is_instance_valid(h):
			h.vy = 0.0
	if timing:                    # after main.gd has set this frame's pace: as fast as it goes
		Engine.max_fps = 0
		for w in [get_tree().root] + main.hosts.map(func(h): return h.win):
			if w != null and DisplayServer.window_get_vsync_mode(w.get_window_id()) != DisplayServer.VSYNC_DISABLED:
				DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED, w.get_window_id())
	if seq.is_empty():
		return
	if seq_host == null or not is_instance_valid(seq_host) or seq_host.state == "popping":
		stop_moves()
		return
	var k = seq_host.critter
	k.mode_left = INF
	if _started:
		# The step under way: wait out its time, or for its move to end.
		_left -= delta
		var busy: bool = k.act != "" or k.act_pending != ""
		if _left > 0.0 or busy or k.airborne:
			return
	_started = true
	seq_i += 1
	if seq_i >= seq.size():
		now_playing = "done (%d moves)" % seq.size()
		seq = []
		return
	var b: String = seq[seq_i]
	now_playing = "%s (%d of %d)" % [b.replace("_", " "), seq_i + 1, seq.size()]
	print("ADMIN ", now_playing)
	match b:
		"walk":
			k._go_walk()
			_left = WALK_S
		"sit":
			k._go_sit()
			_left = SIT_S
		"nap":
			k.go_to_sleep()
			_left = NAP_S
		"wake_up":
			k.wake_up()
			_left = 2.0
		_:
			if not k.can_start_behaviour():
				# Not ready yet (landing, or still settling): try again shortly.
				seq_i -= 1
				_left = 0.3
				return
			k.start_behaviour(b, 0.0 if k.has_method("pair_act") else main.evaluator.duration_of(b, k))   # a drawn critter's lasts as long as it is drawn
			_left = GAP_S


# --- The audit's Run buttons ---------------------------------------------------------

func run(action: String, chosen := "kitten") -> void:
	# What a Run button on the audit does (gui/admin_page.gd checks()).
	var kind := action.get_slice(":", 0)
	var arg := action.substr(kind.length() + 1)
	match kind:
		"drawn":
			run_drawn(arg)
		"moves":
			play_moves(arg)
		"book":
			book(arg)
		"looks":
			spawn_looks(arg)
		"versions":
			spawn_versions(arg if arg != "" else chosen)
		"wear":
			var s := arg.get_slice(":", 0)
			var items := arg.get_slice(":", 1).split(",")
			spawn(s, "common", "", "", 1, "walk")
			spawn(s, "common", "", "", 1, "sit")
			dress(s, Array(items))
		"hoods":
			spawn("kitten", "common", "", "", 1, "sit")
			spawn("rabbit", "common", "", "", 1, "sit")
			spawn("hedgehog", "common", "", "", 1, "sit")
			dress("kitten", ["frog_hood"])
			dress("rabbit", ["bear_hood"])
			dress("hedgehog", ["dino_hood"])
		"pair":
			pair(arg)
		"tail_nip":
			Pairs.DragonPairs.force_nip = true   # the next ring ends in a nip
			pair("dragon_ring")
		"auras":
			for t in ["common", "rare", "epic"]:
				spawn("kitten", t, "", "", 1, "sit")
			spawn("unicorn", "legendary")
		"toasts":
			toasts()
		"windows":
			window_churn()
		"desktop":
			desktop_check()
		"screen_next":
			screen_next()
		"early_gift":
			early_gift()
		"first_two":
			first_two()
		"first_pop":
			first_pop()
		"empty_desk":
			empty_desk()
		"new_faces":
			new_faces()
		"aside":
			for sp in ["kitten", "panda", "dragon"]:
				var h = main._spawn("roam", "sit", main.area.get_center() + Vector2(randf_range(-300.0, 300.0), 150.0), sp, "legendary" if sp == "dragon" else "common", "", "")
				if h != null:
					h.stay_left = 180.0
			main.open_settings("home")
		"updated":
			main.say_updated(main.VERSION, false)
			main.say_updated(main.VERSION, true)
			now_playing = "The note after an update: the everyday one, and the one with the redrawn critters"
		"notes_wait":
			now_playing = "In five seconds three notes are waiting. Go to another app now"
			await main.get_tree().create_timer(5.0).timeout
			main._on_gift(0, 15, "")
			main._on_early_gift(0, 1500)
			main._on_rare_hour(true)
		"newcomer":
			newcomer()
		"present":
			present()
		"card_met":
			card_met()
		"climb":
			climb(chosen)
			climb(chosen, true)
		"throw":
			if main.hosts.size() < 2:
				spawn("kitten", "common", "", "", 2, "sit")
			get_tree().create_timer(1.0).timeout.connect(func(): throw())
		"put":
			spawn(chosen, "common", "", "", 2, "sit")
			await get_tree().create_timer(1.0).timeout
			put_one()
		"tickle":
			if main.hosts.is_empty():
				spawn(chosen, "common", "", "", 1, "sit")
			get_tree().create_timer(1.0).timeout.connect(func(): tickle_all())
		"nap":
			everyone_nap()
			get_tree().create_timer(10.0).timeout.connect(func(): everyone_wake())
		"rare_hour":
			rare_hour_now()
		"walk_in":
			for i in 6:
				get_tree().create_timer(i * 1.5).timeout.connect(func():
					main._walk_in(Species.DATA.keys().pick_random(), "common"))
		"eight":
			for i in 8:
				spawn(Species.DATA.keys().pick_random(), "common")
		"screen":
			# As if the display had changed: the next look (every 2 s) finds
			# the work area different, measures again and draws everyone again.
			if main.hosts.is_empty():
				for i in 3:
					spawn(Species.DATA.keys().pick_random(), "common")
			main.area = Rect2(main.area.position, main.area.size * 0.5)
		"welcome":
			welcome()
		"report_crash":
			# The crash report as the start after a crash shows it, on this run's log.
			main.open_report("crash", Report.read_end(Report.LOGS.path_join("godot.log")))
		"report_manual":
			main.open_report("manual")
		"report_send":
			report_send_test()
		"crash":
			main.crash_test = "now"
			main._crash_on_purpose()
		"homemade":
			homemade()
		"import_test":
			import_test()
		"carry_test":
			carry_test()
		"kit":
			kit_test(arg)
		"dress_pixelcat":
			dress_pixel_cat()
		"side_wear":
			side_wear()
		"share_code":
			share_code_test()
		"kit_import":
			kit_import_test(arg if arg != "" else "side")
		"drop":
			drop_test()
		"frames_import":
			frames_import_test()
		"share_file":
			share_file_test(arg if arg != "" else "kit")
		"own_sound":
			own_sound()
		"pop_sounds":
			pop_sounds()
		"colour_picker":
			colour_picker_test()
		"second_launch":
			second_launch_test()
		"settings_max":
			settings_max_test()
		"frame_rate":
			frame_rate_test()
		"kit_pair":
			kit_pair(arg)
		"dress_kit":
			dress_kit_all()
		"wear_sheet":
			wear_sheet()
		"code":
			# Settings > Edition and codes with a test code in the box (TEST_CODES), or a
			# Supporter code with one letter changed ("wrong").
			var text: String = TEST_CODES.get(arg, "")
			if arg == "wrong":
				text = TEST_CODES.supporter
				var i := 20
				text = text.left(i) + ("X" if text[i] != "X" else "Y") + text.substr(i + 1)
			open_codes(text)
		"forget":
			forget_codes()
			open_codes("")
		"code_later":
			later_code()
		"creator":
			creator_check()
		"gate":
			gate(arg)
		"fullonly":
			full_only_roll()
		"lock":
			lock(arg)
		"lockshots":
			lock_shots(arg)
		"edition":
			# The edition for this session, with About open to show it.
			set_edition(arg)
			main.open_settings("system")
		"steam":
			# The Steam build's updater for this session (updater.gd steam),
			# with Settings > App open on its Updates row.
			var u = main.updater
			u.steam = true
			if u.fetch != null:
				u.fetch.close()   # the .part stays, as Cancel leaves it
				u.fetch = null
			if u._verify_task >= 0:
				# A download being checked: let the check end and keep nothing
				# of it, so the .part is never made the installer.
				WorkerThreadPool.wait_for_task_completion(u._verify_task)
				u._verify_task = -1
			u._retry_in = -1.0
			u.state = "idle"
			main.open_settings("system")
		"open":
			main.open_settings(arg)
		"theme":
			# The look: the other theme, with Settings open on Home.
			main.settings.set_value("system.theme", "dark" if main.settings.value("system.theme") == "light" else "light")
			main.open_settings("home")
		"url":
			OS.shell_open(arg)
		"studio":
			studio_open(arg == "min", arg if arg in ["side", "front", "upright", "blob"] else "")
		"studio_script":
			studio_script()
		"studio_starters":
			studio_starters()
		"studio_save":
			studio_save()
		"studio_edit":
			studio_edit()
		"studio_quit":
			studio_quit()
		"imp_joints":
			kit_joints_test()
		"imp_head":
			kit_head_test()
		"imp_marks":
			frame_marks_test()
		"imp_sheet":
			sprite_sheet_test()
		"studio_tips":
			studio_tips_again()
		"homemade20":
			twenty_homemade()
		"picture_motion":
			picture_motion()
		"homemade_friend":
			homemade_friend()


func twenty_homemade() -> void:
	# H1: twenty test pictures, then the Collection: 12 cards move, the rest
	# show their picture until the pointer is over them.
	for i in 20:
		var img := test_picture(false)
		img.adjust_bcs(1.0, 1.0, 0.5 + i * 0.05)
		Customs.add("Test %d" % (i + 1), [img])
	main.open_settings("collection")


# --- Pairs, clothes, events ----------------------------------------------------------

func pair(name: String, sa := "", sb := "") -> void:
	var d: Array = Pairs.PAIRS[name]
	if sa == "":
		sa = d[3][0] if not d[3].is_empty() else "kitten"
	if sb == "":
		sb = d[4][0] if not d[4].is_empty() else "rabbit"
	var c: Vector2 = main.area.get_center() + Vector2(0, 120)
	# 120 px apart: any further and the walk over outlasts the 8 s approach
	# limit at the slower cruise speeds (pairs.gd APPROACH_LIMIT).
	# The mythical visitors come only as Legendary; the dragon's pairs start 200 px apart, where it has room to land.
	var tier_of := func(sp: String) -> String: return "legendary" if Species.is_special(sp) else "common"
	var apart := 100.0 if name.begins_with("dragon_") else 60.0
	var a = main._spawn("roam", "sit", c - Vector2(apart, 0), sa, tier_of.call(sa))
	var b = main._spawn("roam", "sit", c + Vector2(apart, 0), sb, tier_of.call(sb))
	if a == null or b == null:
		return
	get_tree().create_timer(1.0).timeout.connect(func():
		if is_instance_valid(a) and is_instance_valid(b):
			a.critter.paired = false
			b.critter.paired = false
			main.pairs.cool.clear()
			main.pairs._start(name, a, b, Critter.zoom))


func dress(sp: String, items: Array) -> void:
	for h in main.hosts:
		if h.species == sp and h.state != "popping":
			h.critter.wear(items, main.economy.dyed.get(sp, {}))


func side_wear() -> void:
	# Clothes on the side face (critter.gd _place_wear_on()): of each critter
	# that sits facing you, one walks in round glasses and a baseball cap and
	# one naps in heart glasses and a frog hood.
	for sp in ["hedgehog", "turtle", "squirrel", "otter", "unicorn"]:
		for look in [["walk", ["glasses", "baseball_cap"]], ["loaf", ["heart_glasses", "frog_hood"]]]:
			for h in spawn(sp, "legendary" if Species.is_special(sp) else "common", "", "", 1, look[0]):
				h.critter.wear(look[1], main.economy.dyed.get(sp, {}))


func undress(sp: String) -> void:
	main._redress(sp)


func toasts() -> void:
	main._run_toast_demo()


func new_faces() -> void:
	# Who a brand-new player's first six visitors would be, by the game's own
	# pick, on a stand-in save: the first four are four different kinds.
	var e: Node = preload("res://economy.gd").new()
	e.save_path = "user://admin_stand_in.json"   # never written: nothing here saves
	var came := []
	for i in 6:
		var sp: String = e.pick_species("common", e.new_faces(main._species_weights()))
		e.record_sighting(sp, "common")
		came.append(preload("res://gui/collection.gd").species_name(sp).to_lower())
	e.free()
	now_playing = "A new player's first six: %s" % ", ".join(came)
	print("ADMIN ", now_playing)


func newcomer() -> void:
	# What someone in their first hour is told: the first two pops, an empty
	# desk and the first of an everyday critter. Said here whoever you are.
	main.tell_pop("kitten")
	main.tell_pop("kitten", true)
	main.tell_empty()
	var t: Array = main.sighting_text("rabbit", "common", true, false, true, 1)
	main.toasts.show_sighting("rabbit", "common", t[0], t[1], t[2])
	now_playing = "What a new player is told"


func first_two() -> void:
	# The start of a new player's first session, whoever you are.
	clear_all()
	var n: int = main.hosts.size()
	if main._first_critters(true) == 0:   # you have met them: as if you hadn't
		var kept := []
		for h in main.hosts.slice(n):
			var t: Array = main.sighting_text(h.species, h.tier, true, false, true, 1, main.economy.odds, h.version)
			kept.append([h.tier, h, func(): main.toasts.show_sighting(h.species, h.tier, t[0], t[1], t[2], h.version, main._variant_of(h))])
		main._greet(kept)
	now_playing = "The first two, and then their note"


func first_pop() -> void:
	# A new player's first pop, whoever you are: the critter nearest the middle
	# goes, and comes straight back.
	var c: Vector2 = main.area.get_center()
	var live: Array = main.hosts.filter(func(h): return h.state == "live" and h.kind == "roam" and not h.leaving)
	if live.is_empty():
		live = spawn("kitten", "common", "", "", 1, "sit")
	live.sort_custom(func(a, b): return a.feet_on_screen().distance_to(c) < b.feet_on_screen().distance_to(c))
	main.pops += 1   # so that the real first pop's rule does not run as well
	live[0].pop()
	main.tell_pop(live[0].species, false, live[0].tier, live[0].version, main._variant_of(live[0]))
	main.come_back(live[0])
	now_playing = "A new player's first pop"


func empty_desk() -> void:
	# A new player's empty desk, whoever you are: everybody goes, the note, and
	# the next one in a minute.
	hold = false   # or nobody could come at all
	if main.hosts.is_empty():
		main._first_critters()   # somebody to go, and a next visit to bring forward (--admin-run starts with neither)
	clear_all()
	main.empties_told = 2   # so that the real rule does not run as well
	main._next_sooner()
	main.tell_empty()
	now_playing = "A new player's empty desk: the next one comes in a minute, and the one after it after the usual wait"


func early_gift() -> void:
	# The next early gift now (Economy.EARLY_GIFTS, D32): its note, and the
	# berries in the tray and the Shop. Once all four are paid, the ladder
	# starts again, as for a new player.
	var e = main.economy
	if e.early_done():
		e.early_paid = []
		e.early_min = 0.0
		e.early_days = 0
		e.early_day = ""
		e.save()
		now_playing = "Early gifts: back to the start, as for a new player"
		return
	for i in e.EARLY_GIFTS.size():
		if not i in e.early_paid:
			e.pay_early(i)
			now_playing = "Early gifts: %d of %d paid" % [e.early_paid.size(), e.EARLY_GIFTS.size()]
			return


func desktop_check() -> void:
	# Stay behind windows: switched on with critters out, then asks Windows
	# whether they are below this Settings window (an ordinary app window).
	if not main.desktop_ok():
		now_playing = "Stay behind windows: the Windows helper is missing or too old"
		return
	if main.hosts.is_empty():
		for i in 3:
			spawn(Species.DATA.keys().pick_random(), "common")
	main.settings.set_value("world.on_desktop", true)
	await get_tree().create_timer(1.5).timeout
	var sw = main.settings_win
	if sw == null or not sw.visible:
		now_playing = "Stay behind windows: on"
		return
	var hw := func(win: Window) -> int: return DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, win.get_window_id())
	var mine: int = main.native.window_z(hw.call(sw))
	var below: int = main.hosts.filter(func(h): return main.native.window_z(hw.call(h.win)) > mine).size()
	now_playing = "Stay behind windows: on; %d of %d critters behind this window. Turn it off in Settings > World or the tray." % [below, main.hosts.size()]
	print("ADMIN ", now_playing)


func window_churn(rounds := 10) -> void:
	# S2: rounds of pops and refills, a pause and a note each, then a note
	# with the window counts. With windows used again (win_pool.gd), the
	# number made stops near the most out at once instead of growing.
	var made_before: int = main.win_pool.made + main.toasts.pool.made
	for i in rounds:
		get_tree().create_timer(1.0 + i * 1.5).timeout.connect(func():
			for h in main.hosts.duplicate():
				if h.state == "live":
					h.pop()
			spawn(Species.DATA.keys().pick_random(), "common", "", "", 4)
			main._set_paused(true)
			main._set_paused(false)
			main.toasts.show_note(Icons.berry(40), "Admin", "Window churn %d of %d" % [i + 1, rounds], "Pops, refills, a pause and this note."))
	get_tree().create_timer(2.5 + rounds * 1.5).timeout.connect(func():
		var p = main.win_pool
		var tp = main.toasts.pool
		main.toasts.show_note(Icons.berry(40), "Admin", "Windows used again",
			"Critters: %d made, %d used again, %d spare. Notes: %d made, %d used again. Made during the run: %d." % [
				p.made, p.reused, p.spare.size(), tp.made, tp.reused, p.made + tp.made - made_before]))


# The Behaviour Book's layouts, to try one beside another. The player
# build carries only the one settings_pages.gd starts with.
const BOOK_LAYOUTS := [["Album", "res://gui/book_album.gd"], ["Open book", "res://gui/book_page.gd"], ["Picture cards", "res://gui/book_cards.gd"], ["Tick list", "res://gui/book_ticks.gd"]]


func book_layout() -> int:
	var now: String = main.settings_win.pages.book.get_script().resource_path
	return maxi(BOOK_LAYOUTS.map(func(l): return l[1]).find(now), 0)


func set_book_layout(i: int) -> void:
	main.settings_win.pages.book = load(BOOK_LAYOUTS[i][1]).new(main.settings_win)
	main.open_settings("book")


const BOOK_KEPT := "user://book_before_admin.json"   # the player's own Behaviour Book, before Admin touched it


func book(which: String, arg := "") -> void:
	# The Behaviour Book: "tick" one page (its cast each at its least) or
	# "best" (its rarest), "all", "clear", "back" (as it was before Admin
	# touched it), "note" (its pop-ups), "who" (pages done by some kinds and not others), "big" (400 pages, most of them seen, as
	# it may be one day), or "open" at a page.
	var eco = main.economy
	# A copy cut short by a crash is no copy: the book as it is now is taken again.
	var kept = JSON.parse_string(FileAccess.get_file_as_string(BOOK_KEPT)) if FileAccess.file_exists(BOOK_KEPT) else null
	if which in ["tick", "best", "all", "clear", "note", "check", "who", "big"] and not kept is Dictionary:
		var f := FileAccess.open(BOOK_KEPT, FileAccess.WRITE)   # a file, so it outlives a quit
		f.store_string(JSON.stringify(eco.book))
		f.close()
	match which:
		"tick":
			_book_tick(arg, false)
		"best":
			_book_tick(arg, true)
		"all":
			for p in Book.pages():
				_book_tick(p.id, false)
		"clear":
			eco.book.clear()
		"big":
			fill_book(400)
			eco.book.clear()
			for p in Book.pages():
				if int(p.n) % 3 != 0:
					_book_tick(p.id, int(p.n) % 5 == 0)
					eco.book[p.id].new = int(p.n) % 40 == 1
		"back":
			Book.rebuild()
			if kept is Dictionary:
				eco.book = kept
				DirAccess.remove_absolute(BOOK_KEPT)
		"note":
			_book_tick("pair:near_miss", false)
			_book_tick("pair:sniff", true)
			_book_tick("move:nap", false)
			main.toasts.show_pages(["pair:near_miss"], eco.book)
			main.toasts.show_pages(["pair:near_miss", "pair:sniff", "move:nap"], eco.book)
			return
		"check":
			eco.book.clear()
			_book_tick("pair:near_miss", false)
			_book_tick("pair:sniff", true)
			arg = "pair:near_miss"
		"who":
			# One page by three kinds, another by the hedgehog alone.
			eco.book.clear()
			for sp in ["kitten", "rabbit", "otter"]:
				eco.record_page("move:nap", [Book.cast_key(sp, "common")], 0)
			eco.record_page("move:sit_and_look", [Book.cast_key("hedgehog", "epic")], Book.POINTS.epic)
			arg = "move:nap"
		"way":
			main.open_settings("critter", "kitten")   # nothing written: its card leads into the Book
			return
	main.open_settings("book", arg)


func _book_tick(id: String, best: bool) -> void:
	var p := Book.page(id)
	var cast: Array = Book.default_cast(p)
	if best:
		cast = cast.map(func(k):
			var sp := str(k).get_slice(":", 0)
			return Book.cast_key(sp, str(Species.row(sp).get("rarity_max", "epic"))))
	main.economy.record_page(id, cast, Book.cast_points(cast))


const MADE_HOW := ["quiet", "loud", "second", "slow", "great", "early", "late", "long", "small", "last", "proper", "secret", "short", "grand", "sudden", "polite", "careful", "wobbly", "sleepy", "brave"]
const MADE_WHAT := ["inspection", "parade", "argument", "rescue", "snack", "bath", "lesson", "race", "visit", "tumble", "song", "wait", "mix-up", "picnic", "search", "swap", "climb", "bow"]


static func fill_book(size: int) -> void:
	# The Behaviour Book as it may be one day: its real pages, then made-up ones
	# copied from them (who, what they play, chapter and tier) under names of
	# their own, until Book.rebuild() (book_big_test.gd).
	Book.rebuild()
	var real: Array = Book.pages()
	var out := real.duplicate()
	for i in size - real.size():
		var p: Dictionary = real[(i * 7) % real.size()].duplicate(true)
		p.id = "made:%d" % i
		p.name = "The %s %s" % [MADE_HOW[i % MADE_HOW.size()], MADE_WHAT[(i / MADE_HOW.size() + i) % MADE_WHAT.size()]]
		p.erase("on")
		out.append(p)
	Book.lay_out(out)


func rare_hour_now() -> void:
	var e = main.economy
	e.rare_hour_enabled = true
	e.rare_hour_start = int(e._local_minute() / 60)


func everyone_nap() -> void:
	main._on_went_away()


func everyone_wake() -> void:
	main._on_came_back()


func throw() -> void:
	var live: Array = main.hosts.filter(func(h): return h.state == "live")
	if live.is_empty():
		return
	var a = live[0]
	a.foot = a.feet_on_screen()
	var to: Vector2 = live[1].body_centre() if live.size() > 1 else main.area.get_center() + Vector2(randf_range(-400, 400), -300)
	a.launch((to - a.body_centre()).normalized() * 1400.0)


func put_one() -> void:
	# As if the player had carried one to near the right edge and put it down there (host.gd "Where you put it").
	var live: Array = main.hosts.filter(func(h): return h.state == "live" and h.kind == "roam")
	if not live.is_empty():
		live[-1].put = main.area.position + main.area.size * Vector2(0.9, 0.55)
		now_playing = "The %s has a place of its own near the right edge" % live[-1].species


func tickle_all() -> void:
	# What a rub does (host.gd Rub), for every critter out.
	for h in main.hosts:
		if h.state == "live":
			h.critter.tickle()


func present() -> void:
	# A visitor arriving with a present: the look and the note, without
	# giving the item.
	var hs: Array = spawn(["kitten", "rabbit", "duckling", "hedgehog"].pick_random(), "rare")
	if hs.is_empty():
		return
	var h = hs[0]
	var item: String = Wear.ITEMS.keys().pick_random()
	h.critter.wear([item], {})
	main.toasts.show_sighting(h.species, h.tier, "A present", "A %s brought you something" % h.species.replace("_", " "),
		"The %s is yours. Find it in the Shop. (Admin: not really given.)" % Wear.item_name(item).to_lower(), h.critter.version, main._variant_of(h))


func welcome() -> void:
	var w := Onboarding.new()
	main.add_child(w)
	w.open(main)


# --- Homemade critters (customs.gd) ----------------------------------------------------

func homemade() -> void:
	# Each switched-on homemade critter walks in, and the first sits too; a
	# test one is made first if there are none.
	if Customs.ids(true).is_empty():
		Customs.add("Test critter", [test_picture(false)], {"faces": "left"})
	for id in Customs.ids(true):
		spawn(id, "common")
	spawn(Customs.ids(true)[0], "common", "", "", 1, "sit")


func picture_motion() -> void:
	# Use a picture's Waddle and Squash sliders: the same test picture at
	# none, as it always moved, and lots, walking in one after another.
	for k in [0.0, 1.0, 2.0]:
		var id := Customs.add("Waddle %d" % roundi(k * 50.0), [test_picture(false)], {"faces": "left", "waddle": k, "squash": k})
		spawn(id, "common")


func homemade_friend() -> void:
	# The Studio's Save with Bring a friend on: the first homemade critter
	# (a test one if there are none) walks on with a cast critter and they meet.
	if Customs.ids(true).is_empty():
		Customs.add("Test critter", [test_picture(false)], {"faces": "left"})
	main.spawn_homemade_with_friend(Customs.ids(true)[0])


func import_test() -> void:
	# The importer with a made-up photo: a critter on a plain grey background.
	var path := "user://admin_test_picture.png"
	test_picture(true).save_png(path)
	main.open_settings("my_critters")
	await get_tree().process_frame
	var pages = main.settings_win.pages if main.settings_win != null else null
	if pages != null and pages.get("my") != null:
		pages.my.importer.open_file(ProjectSettings.globalize_path(path))


func carry_test() -> void:
	# A made-up v2.0 folder (a still and a four-frame animation), carried over
	# as on an upgrade. Run twice: nothing more comes the second time.
	var root := "user://admin_v2_test"
	for spec in [["test-still-000001", 1, true, "Test still"], ["test-anim-000002", 4, false, "Test animation"]]:
		var folder: String = root.path_join(spec[0])
		DirAccess.make_dir_recursive_absolute(folder.path_join("frames"))
		for i in spec[1]:
			var img := test_picture(false)
			img.resize(120, 120 - i * 6)
			var can := Image.create(120, 120, false, Image.FORMAT_RGBA8)
			can.blit_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i(0, i * 6))
			can.save_png(folder.path_join("frames/frame_%d.png" % i))
		var f := FileAccess.open(folder.path_join("meta.json"), FileAccess.WRITE)
		f.store_string(JSON.stringify({"schema_version": 2, "name": spec[3], "frame_count": spec[1],
			"import_method": "static_png" if spec[2] else "animated_gif", "procedural_animation": spec[2]}))
		f.close()
	var n := Customs.carry_over(root, {})
	main.toasts.show_note(Icons.berry(40), "Admin", "v2.0 carry-over", "%d came over. Look in Make your own and the Collection." % n)
	main.open_settings("my_critters")


func _kitten_kit() -> String:
	# The kitten kit's id, made if needed; "" if it doesn't load.
	for k in Customs.ids():
		if Customs.all[k].get("name") == "Kitten kit":
			return k
	var Fixtures = load("res://critters/kit/fixtures.gd")
	return Customs.add_folder(Fixtures.kitten_kit("user://admin_kits/kitten"))


func kit_pair(name: String) -> void:
	# The kitten kit (made if needed) and a kitten do a generic pair.
	var id := _kitten_kit()
	if id != "":
		pair(name, id, "kitten")


# --- Clothes on homemade critters (F2) -------------------------------------------------

# Three heads no species has, in the head drawing's frame (the keys of
# design/wear/build.py SPECIES; side as kit_data.gd head_metrics() sets it).
const AWKWARD_HEADS := {
	"wide": {"cx": 150.0, "cy": 150.0, "rx": 135.0, "ry": 52.0, "eye_y": 154.0, "eye_dx": 62.0, "eye_r": 13.0, "chin": 202.0, "top": 98.0, "side": 1.0},
	"tall": {"cx": 150.0, "cy": 135.0, "rx": 42.0, "ry": 100.0, "eye_y": 120.0, "eye_dx": 17.0, "eye_r": 10.0, "chin": 235.0, "top": 35.0, "side": 0.8},
	"tiny": {"cx": 150.0, "cy": 205.0, "rx": 26.0, "ry": 22.0, "eye_y": 207.0, "eye_dx": 10.0, "eye_r": 5.0, "chin": 227.0, "top": 183.0, "side": 0.8},
}
const KITTEN_HEAD := {"cx": 150, "cy": 122, "rx": 92, "ry": 74, "eye_y": 124, "eye_dx": 38, "eye_r": 18, "chin": 196, "side": 1.0}
const SHEET_SCALE := 0.4       # each head 120 x 160 px
const SHEET_ACROSS := 5        # items to a row
const SHEET_PATH := "user://wear_contact_sheet.png"


func dress_kit_all() -> void:
	# The kitten kit (made if needed) sits and puts on every item homemade
	# critters can wear, one after another, then takes the last one off.
	var id := _kitten_kit()
	if id == "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Kitten kit", "It didn't load: see the log.")
		return
	var hs := spawn(id, "common", "", "", 1, "sit")
	if hs.is_empty():
		return
	var h = hs[0]
	h.critter.mode_left = INF   # sits still to be looked at, as main.gd's clothes sheet does
	h.critter.activity = 0.0
	var ids := kit_items()
	for i in ids.size() + 1:
		get_tree().create_timer(1.0 + 1.5 * i).timeout.connect(func():
			if is_instance_valid(h) and h.state != "popping":
				h.critter.wear([ids[i]] if i < ids.size() else []))


static func kit_items() -> Array:
	# Every item a homemade critter can wear, in the catalogue's order.
	return Wear.ITEMS.keys().filter(func(i): return Wear.for_kits(i))


static func _head_svg(m: Dictionary) -> String:
	# A plain head with eyes and a body below it, for the contact sheet.
	var body := '<ellipse cx="%f" cy="%f" rx="%f" ry="44" fill="#E9D3B8" stroke="#6B4A3A" stroke-width="4"/>' % [m.cx, m.chin + 36.0, m.rx * 0.8]
	var head := '<ellipse cx="%f" cy="%f" rx="%f" ry="%f" fill="#F6E3CC" stroke="#6B4A3A" stroke-width="4"/>' % [m.cx, m.cy, m.rx, m.ry]
	var eyes := ""
	for s in [-1, 1]:
		eyes += '<circle cx="%f" cy="%f" r="%f" fill="#2B2330"/>' % [m.cx + s * m.eye_dx, m.eye_y, m.eye_r]
	return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -120 300 400" width="300" height="400">%s%s%s</svg>' % [body, head, eyes]


static func contact_sheet() -> Image:
	# Every item kits can wear on the kitten's head (as it ships) and on the
	# three AWKWARD_HEADS, drawn by wear_draw.gd: four heads to an item,
	# SHEET_ACROSS items to a row, in kit_items() order (the .txt beside the
	# PNG lists them).
	var heads := [KITTEN_HEAD, AWKWARD_HEADS.wide, AWKWARD_HEADS.tall, AWKWARD_HEADS.tiny]
	var cw := int(300 * SHEET_SCALE)
	var ch := int(400 * SHEET_SCALE)
	var gap := 10
	var block := Vector2i(cw * heads.size() + gap, ch + gap)
	var ids := kit_items()
	var rows := ceili(float(ids.size()) / SHEET_ACROSS)
	var sheet := Image.create(block.x * SHEET_ACROSS + gap, block.y * rows + gap, false, Image.FORMAT_RGBA8)
	sheet.fill(Color.WHITE)
	var bare := []
	for m in heads:
		var img := Image.new()
		img.load_svg_from_string(_head_svg(m), SHEET_SCALE)
		img.convert(Image.FORMAT_RGBA8)
		bare.append(img)
	for n in ids.size():
		var at := Vector2i(gap + (n % SHEET_ACROSS) * block.x, gap + (n / SHEET_ACROSS) * block.y)
		var shade := Image.create(block.x - gap, ch, false, Image.FORMAT_RGBA8)
		shade.fill(Color(0.94, 0.95, 0.97) if (n + n / SHEET_ACROSS) % 2 == 0 else Color(0.98, 0.97, 0.93))
		sheet.blit_rect(shade, Rect2i(Vector2i.ZERO, shade.get_size()), at)
		for k in heads.size():
			var cell: Image = bare[k].duplicate()
			var item := Image.new()
			item.load_svg_from_string(Wear.svg_for_kit(ids[n], heads[k]), SHEET_SCALE)
			item.convert(Image.FORMAT_RGBA8)
			cell.blend_rect(item, Rect2i(Vector2i.ZERO, item.get_size()), Vector2i.ZERO)
			sheet.blend_rect(cell, Rect2i(Vector2i.ZERO, cell.get_size()), at + Vector2i(k * cw, 0))
	return sheet


func wear_sheet() -> void:
	# Writes the contact sheet and its index to user:// and opens it.
	var img := contact_sheet()
	img.save_png(SHEET_PATH)
	var ids := kit_items()
	var lines := ["Clothes contact sheet: each item on the kitten's head, then wide, tall and tiny heads.",
		"%d items, %d to a row, left to right:" % [ids.size(), SHEET_ACROSS]]
	for n in ids.size():
		lines.append("row %d, %d: %s (%s)" % [n / SHEET_ACROSS + 1, n % SHEET_ACROSS + 1, Wear.item_name(ids[n]), ids[n]])
	var f := FileAccess.open(SHEET_PATH.get_basename() + ".txt", FileAccess.WRITE)
	f.store_string("
".join(lines) + "
")
	f.close()
	OS.shell_open(ProjectSettings.globalize_path(SHEET_PATH))


func pop_sounds() -> void:
	# Every cast sound three times, a beat apart, at the set volume (as the
	# play buttons in Settings): each take is picked and nudged afresh.
	for sp in Species.DATA:
		for i in 3:
			main.preview_sound(sp)
			await get_tree().create_timer(0.45).timeout
		await get_tree().create_timer(0.4).timeout


func own_sound() -> void:
	# A made-up two-note chirp as a WAV, given to the first homemade critter
	# (a test one if there are none), played now; it walks in to be popped.
	if Customs.ids(true).is_empty():
		Customs.add("Test critter", [test_picture(false)], {"faces": "left"})
	var id: String = Customs.ids(true)[0]
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 22050
	var data := PackedByteArray()
	data.resize(22050)   # 0.5 s
	for i in 11025:
		var hz := 880.0 if i < 5500 else 1320.0
		data.encode_s16(i * 2, int(9000.0 * sin(i * TAU * hz / 22050.0) * (1.0 - float(i % 5500) / 5500.0)))
	w.data = data
	var path := "user://admin_test_sound.wav"
	w.save_to_wav(path)
	var why := Customs.set_sound(id, path)
	if why != "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Homemade sound", why)
		return
	main._play(id)
	spawn(id, "common")


const Report := preload("res://report.gd")


func report_send_test() -> void:
	# A report marked "test", through the relay, as Send would: says how it went.
	var url: String = main.report_url if main.report_url != "" else Report.URL
	var b := Report.bundle("test", "A test report from the Admin page.", main.VERSION, main.start_line(), main.settings.data, Report.read_end(Report.LOGS.path_join("godot.log")))
	Report.send(main, b, url, func(ok: bool, why: String):
		main.toasts.show_note(Icons.berry(40), "Admin", "Test report sent" if ok else "Test report not sent", "It should be in the reports inbox, marked test." if ok else why))


func settings_max_test() -> void:
	# Settings maximised on Home, said in a note, and put back after 4 s.
	main.open_settings("home")
	var w: Window = main.settings_win
	if w.maximised():
		w.toggle_maximise()
	var was := Rect2i(w.position, w.size)
	w.toggle_maximise()
	await main.get_tree().create_timer(4.0).timeout
	var filled: bool = w.maximised() and Rect2i(w.position, w.size) == w._work_area()
	var over: int = w.overflow()
	var scale: float = w.content_scale_factor
	w.toggle_maximise()
	await main.get_tree().create_timer(0.5).timeout
	var back := Rect2i(w.position, w.size) == was
	main.toasts.show_note(Icons.berry(40), "Admin", "Settings maximised: %s" % ("as it should" if filled and over == 0 and back else "NOT right"),
		"It filled its screen: %s, drawn at %d%%. The page fitted: %s. Back where it stood: %s." % [filled, roundi(scale * 100), over == 0, back])


func frame_rate_test() -> void:
	# How many frames a second the app draws with Settings open, and with it
	# closed again, said in a note beside what the screen shows. With one of
	# its own windows open the app takes its 30-a-second limit off (main.gd
	# _pace_frames) and leaves the pace to the one window that waits for the
	# screen; whether that always holds can only be seen on a real graphics
	# card (the test VM draws in software). Counted before the note goes up:
	# a note is one of its own windows too.
	main.open_settings("home")
	await main.get_tree().create_timer(1.0).timeout
	var open_fps: float = await _frames_a_second(5.0)
	main.settings_win.hide()
	await main.get_tree().create_timer(1.0).timeout
	var noted: bool = not main.toasts.toasts.is_empty()
	var closed_fps: float = await _frames_a_second(5.0)
	var hz := DisplayServer.screen_get_refresh_rate(DisplayServer.get_primary_screen())
	if hz <= 0.0:
		hz = 60.0
	var ok := open_fps <= hz * 1.15
	main.toasts.show_note(Icons.berry(40), "Admin", "Settings open: %d frames a second%s" % [roundi(open_fps), "" if ok else ", MORE than the screen shows"],
		"The screen shows %d a second. Settings closed: %d%s." % [roundi(hz), roundi(closed_fps),
			" (a note was up, so not limited)" if noted else " (30 with critters out; fewer with none, or all asleep)"])


func _frames_a_second(seconds: float) -> float:
	var frames := Engine.get_frames_drawn()
	var at := Time.get_ticks_usec()
	await main.get_tree().create_timer(seconds).timeout
	return (Engine.get_frames_drawn() - frames) / maxf((Time.get_ticks_usec() - at) / 1000000.0, 0.001)


func second_launch_test() -> void:
	# Settings closes and the note a second launch leaves is left
	# (second_launch.gd): within a second Settings should be back, on Home.
	# From source without the Windows helper nothing holds the one-copy lock,
	# so nothing answers: said in a note.
	if not main.only_copy:
		main.toasts.show_note(Icons.berry(40), "Admin", "No second-launch check here", "This copy holds no one-copy lock (a timed run, or no Windows helper).")
		return
	if main.settings_win != null:
		main.settings_win.hide()
	load("res://second_launch.gd").ask()


func screen_next() -> void:
	# Settings > World > Screen moved on to the next screen (after the last, back to the
	# main one); a second later a note says how many critters are on it.
	var n := DisplayServer.get_screen_count()
	if n < 2:
		main.toasts.show_note(Icons.berry(40), "Admin", "Only one screen here", "Settings > World > Screen shows with two or more; the critters stay on this one.")
		return
	var next := int(main.settings.value("world.screen")) + 1
	if next == DisplayServer.get_primary_screen():
		next += 1          # the main screen is -1
	if next >= n:
		next = -1
	main.settings.set_value("world.screen", next)
	await main.get_tree().create_timer(1.0).timeout
	var live := 0
	var here := 0
	for h in main.hosts:
		if h.state == "live":
			live += 1
			if Rect2(main.screen_rect).grow(4.0).has_point(h.feet_on_screen()):
				here += 1
	var sz: Vector2i = main.screen_rect.size
	main.toasts.show_note(Icons.berry(40), "Admin", "Critters on %s" % ("the main screen" if next == -1 else "the %d x %d screen" % [sz.x, sz.y]),
		"%d of %d are on it, drawn at %d%%. Run again for the next screen." % [here, live, roundi(main.ui_scale * 100)])


func colour_picker_test() -> void:
	# The picker (gui/colour_picker.gd) in a dialog over Settings; the colour
	# used comes back in a note, which should match the hex field.
	main.open_settings("my_critters")
	load("res://gui/colour_picker.gd").open(main.settings_win, "#F6C28F", func(hex):
		main.toasts.show_note(Icons.berry(40), "Admin", "Colour picker", "It returned %s." % hex))


func kit_test(which: String) -> void:
	# A test kit made from the cast's own art (critters/kit/fixtures.gd):
	# "kitten" or "otter" with every part, beside the real one; "bare" (side-on)
	# or "oneface" (faces you) with only the required parts; "hop". Each
	# walks in and another sits.
	var Fixtures = load("res://critters/kit/fixtures.gd")
	var src := "user://admin_kits/" + which
	if which == "pixelcat":
		Fixtures.pixel_cat(src)
	elif which in ["slime", "ghost", "snake"]:
		Fixtures.blob_kit(src, which)
	elif which in ["duckling", "upright"]:
		Fixtures.duckling_kit(src, which == "upright", "waddle" if which == "duckling" else "hop")
	elif which in ["otter", "oneface"]:
		Fixtures.otter_kit(src, which == "oneface", "slide" if which == "otter" else "plod")
	else:
		Fixtures.kitten_kit(src, which == "bare", "hop" if which == "hop" else "trot")
	var id: String = Customs.add_folder(src)
	if id == "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Test kit", "It didn't load: see the log.")
		return
	spawn(id, "common")
	spawn(id, "common", "", "", 1, "sit")
	if which in ["kitten", "otter", "duckling"]:
		spawn(which, "common")


func _my_critters():
	main.open_settings("my_critters")
	await get_tree().process_frame
	return main.settings_win.pages.my


func kit_import_test(plan: String) -> void:
	# C4: a body's template (a copy in user://) through Draw in your own app.
	# Four seconds later the copy is saved again, as a drawing app would:
	# the page brings it in again and says so (Reload).
	var dir := "user://admin_kit_import"
	DirAccess.make_dir_recursive_absolute(dir)
	var file := ProjectSettings.globalize_path(dir.path_join("%s-1.svg" % plan))
	var text := FileAccess.get_file_as_string("res://templates/%s-1.svg" % plan)
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(text)
	f.close()
	var my = await _my_critters()
	Customs.all_ways_on()
	my.kit_screen.start()
	my.kit_screen.open_file(file)
	await get_tree().create_timer(4.0).timeout
	f = FileAccess.open(file, FileAccess.WRITE)
	f.store_string(text + "
<!-- saved again -->
")
	f.close()


func frames_import_test() -> void:
	# E3: the pixel cat's frames through Bring an animation, with a fifth walk
	# frame that doesn't match the first, so the loop doesn't close.
	var src := "user://admin_frames_import"
	load("res://critters/kit/fixtures.gd").pixel_cat(src)
	var odd := Image.load_from_file(src.path_join("clips/walk/2.png"))
	odd.flip_y()
	odd.save_png(src.path_join("clips/walk/4.png"))
	var my = await _my_critters()
	Customs.all_ways_on()
	my.frames_screen.start()
	my.frames_screen.open_file(ProjectSettings.globalize_path(src.path_join("clips")))


func drop_test() -> void:
	# C5: the upright template, as if dropped on a critter window.
	var file := ProjectSettings.globalize_path("user://admin_drop_upright-1.svg")
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(FileAccess.get_file_as_string("res://templates/upright-1.svg"))
	f.close()
	Customs.all_ways_on()
	main.drop_files(PackedStringArray([file]))


func share_code_test() -> void:
	# G1: a test builder critter's code, pasted: the install view shows it
	# walking, with Add. The code is also on the clipboard to paste by hand.
	var code: String = load("res://share.gd").encode_code(load("res://critters/kit/fixtures.gd").LILAC, "Lilac")
	DisplayServer.clipboard_set(code)
	var my = await _my_critters()
	my.add_code(code)


func share_file_test(kind: String) -> void:
	# G2: a test critter of each kind (kit, frames, sticker) saved as a
	# .critter file and opened again: the install view, nothing written yet.
	var Fixtures = load("res://critters/kit/fixtures.gd")
	var src := "user://admin_share/" + kind
	var id := ""
	if kind == "sticker":
		id = Customs.add("Share test", [test_picture(false)])
	else:
		if kind == "frames":
			Fixtures.pixel_cat(src)
		else:
			Fixtures.kitten_kit(src)
		id = Customs.add_folder(src)
	var file := ProjectSettings.globalize_path("user://admin_share/%s.critter" % kind)
	var why: String = load("res://share.gd").export_critter(id, file, main.VERSION)
	Customs.remove(id)
	if why != "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Share test", why)
		return
	var my = await _my_critters()
	my.install_file(file)


func dress_pixel_cat() -> void:
	# F3: the pixel cat with its head marked walks and sits in a hat; the hat
	# follows its head, and goes while it waves (an unmarked clip).
	var src := "user://admin_kits/pixelcat_head"
	load("res://critters/kit/fixtures.gd").pixel_cat(src, true, true)
	var id: String = Customs.add_folder(src)
	if id == "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Pixel cat", "It didn't load: see the log.")
		return
	spawn(id, "common")
	spawn(id, "common", "", "", 1, "sit")
	var hat := ""
	for item in Wear.ITEMS:
		if Wear.slot(item) == "head" and Wear.fits(item, id):
			hat = item
			break
	dress(id, [hat])


static func test_picture(with_background: bool) -> Image:
	# A round critter with ears and eyes, on grey or on nothing.
	var w := 300
	var img := Image.create(w, w, false, Image.FORMAT_RGBA8)
	img.fill(Color("#DCD8D0") if with_background else Color(0, 0, 0, 0))
	var outline := Color("#4A3466")
	var fur := Color("#F2B27A")
	for y in w:
		for x in w:
			var body := Vector2((x - 150) / 100.0, (y - 175) / 105.0).length_squared() <= 1.0
			var ear := (absf(x - 95.0) + (y - 40.0) * 0.45 < 30.0 or absf(x - 205.0) + (y - 40.0) * 0.45 < 30.0) and y > 40 and y < 110
			var eye := Vector2(x - 115, y - 150).length() < 14.0 or Vector2(x - 185, y - 150).length() < 14.0
			if eye:
				img.set_pixel(x, y, outline)
			elif body or ear:
				var edge := Vector2((x - 150) / 106.0, (y - 175) / 111.0).length_squared() > 0.9 and body and not ear
				img.set_pixel(x, y, outline if edge else fur)
	return img

# --- Codes (codes.gd) ---------------------------------------------------------------

func set_pack(pack: String, on: bool) -> void:
	# A pack on or off for this session only, without a code.
	main.codes.set_session(pack, on)
	main.codes_changed()


func forget_codes() -> void:
	# codes.json set aside as codes.json.before-forget: nothing unlocked, and
	# the redeem flow can be tried again. Creator berries already paid stay
	# paid (economy.json), so a creator code pays no more.
	main.codes.forget()
	main.codes_changed()


# --- The edition (edition.gd) ---------------------------------------------------------

func set_edition(which: String) -> void:
	# "free", "full" or "founder" for this session only ("" for the one
	# saved); edition.json is not written.
	main.edition.session = which


func gate(which: String) -> void:
	# The step 3 audit rows: the Studio as free and as full, and free's 4th
	# homemade critter refused (docs/split-build-plan.md, step 3).
	match which:
		"studio_free", "studio_full":
			if main.studio_win != null:
				main.studio_win.hide()
			set_edition("free" if which == "studio_free" else "full")
			main.open_studio()
			var up: bool = main.studio_win != null and main.studio_win.visible
			main.toasts.show_note(Icons.berry(40), "Admin", "The Studio opened" if up else "The Studio stayed shut",
				"As %s." % main.edition.which())
		"fourth":
			set_edition("free")
			while Customs.all.size() < Customs.FREE_KEEPS:
				Customs.add("Test %d" % (Customs.all.size() + 1), [test_picture(false)])
			var id := Customs.add("One more", [test_picture(false)])
			main.toasts.show_note(Icons.berry(40), "Admin", "Refused" if id == "" else "Added (wrong)",
				Customs.refused if id == "" else "A 4th was kept as free.")


func lock(which: String) -> void:
	# The step 4 audit rows: each page as free.
	if which in ["creator", "codes"]:
		set_edition("free")
		if which == "creator":
			main.open_settings_at("system", "creator")
		else:
			main.open_settings("codes")
		return
	if which == "founder":
		main.founder_thanks()
		return
	if which == "dragon":
		# As the first time the full edition unlocks; edition.json is left as it is.
		main.send_dragon()
		return
	if which in ["collection", "kind", "shop"]:
		# No real kind or item is full-only until the dragon: mark the
		# unicorn and the first Shop item for this session only.
		Species.marked["unicorn"] = true
		var first: String = Wear.ITEMS.keys()[0]
		Wear.EDITIONS[first] = "full"
		Wear.EDITIONS[load("res://prop.gd").PROPS.keys()[0]] = "full"   # the rail's first tile, in view
		set_edition("free")
		if which == "shop":
			main.open_settings("shop", "kitten")
			main.settings_win.pages.shop_try = first   # tried on: the panel's button too
			main.settings_win.rebuild()
		else:
			main.open_settings({"collection": "collection", "kind": "critter"}[which], "unicorn")
		return
	var my = null
	if which == "edit":
		set_edition("full")
		var kid := ""
		for id in Customs.all:
			if FileAccess.file_exists(str(Customs.all[id]["_dir"]).path_join("kit.json")):
				kid = id
		if kid == "":
			kid = Customs.add_folder(load("res://critters/kit/fixtures.gd").kitten_kit("user://admin_kits/kitten"))
		set_edition("free")
		main.open_settings("my_critters")
		my = main.settings_win.pages.my
		my.view = "detail"
		my.selected = kid
	else:
		set_edition("free")
		if which == "room":
			set_edition("full")
			while Customs.all.size() < Customs.FREE_KEEPS:
				Customs.add("Test %d" % (Customs.all.size() + 1), [test_picture(false)])
			set_edition("free")
		main.open_settings("my_critters")
		my = main.settings_win.pages.my
		my.view = {"make": "make", "page": "lock", "room": "list"}[which]
		my.selected = "shapes" if which == "page" else ""
	main.settings_win.rebuild()


func lock_shots(dir: String) -> void:
	# --admin-run=lockshots:DIR: a picture of every lock page as the game
	# draws it (split step 4), dark then light, then the Founder thank-you.
	# Pictures for checking by eye: a run on the test VM, with throwaway saves.
	DirAccess.make_dir_recursive_absolute(dir)
	var shots := [["make", "lock:make"], ["lock-page", "lock:page"], ["keeps-3", "lock:room"], ["edit", "lock:edit"],
		["collection", "lock:collection"], ["kind-page", "lock:kind"], ["shop", "lock:shop"], ["creator", "lock:creator"],
		["codes-free", "lock:codes"], ["codes-full", "full"], ["codes-founder", "founder"]]
	for theme in ["dark", "light"]:
		main.settings.set_value("system.theme", theme)
		await get_tree().create_timer(1.0).timeout
		for i in shots.size():
			var act: String = shots[i][1]
			if act.begins_with("lock:"):
				run(act)
			else:
				set_edition(act)
				main.open_settings("codes")
			await get_tree().create_timer(1.5).timeout
			if shots[i][0] == "kind-page":
				main.settings_win._scroll.scroll_vertical = 0   # the Collection's scroll is kept: the lock is at the top
				await get_tree().create_timer(0.5).timeout
			main.settings_win.get_texture().get_image().save_png(dir.path_join("%s-%02d-%s.png" % [theme, i + 1, shots[i][0]]))
			print("LOCKSHOT ", theme, " ", shots[i][0])
		main.founder_thanks()
		await get_tree().create_timer(2.0).timeout
		if not main.toasts.toasts.is_empty():
			main.toasts.toasts[-1].win.get_texture().get_image().save_png(dir.path_join("%s-12-founder-thanks.png" % theme))
	set_edition("")
	print("LOCKSHOTS DONE")
	main.quit_app()


func full_only_roll() -> void:
	# The step 5 audit row: as free, a thousand picks of the next visitor
	# meet no full-only kind.
	set_edition("free")
	var kinds := Species.DATA.keys().filter(func(s): return Species.full_only(s))
	var met := 0
	for i in 1000:
		var sp: String = main._pick_special() if i % 2 else main.economy.pick_species("common", main._species_weights())
		if Species.full_only(sp):
			met += 1
	main.toasts.show_note(Icons.berry(40), "Admin", "None met" if met == 0 else "%d met (wrong)" % met,
		"1000 picks as free; %d full-only kinds in the table." % kinds.size())


func forget_edition() -> void:
	# edition.json set aside as edition.json.before-forget: the next start
	# decides again, from the saves it finds.
	main.edition.forget()


func later_code() -> void:
	# The audit's "A code for a later version": this session's codes forget
	# the full kind, as a version before 3.6.0 would, and the test full code
	# is pasted. The next start knows the kind again.
	var g: Dictionary = main.codes.grants.duplicate()
	g.erase(Codes.FULL)
	main.codes.grants = g
	main.codes.refresh()
	open_codes(TEST_CODES.full)


func card_met() -> void:
	# The Collection of somebody who has met a few critters only as rarer ones.
	# The page reads a stand-in, which is never saved and goes with the page.
	main.open_settings("collection")
	var eco = main.economy.get_script().new()
	for k in ["kitten:rare", "rabbit:epic", "otter:common", "otter:rare"]:
		eco.collection[k] = {"first": 1, "count": 1}
	for page in main.settings_win._body.find_children("*", "VBoxContainer", true, false):
		if page.get_script() == load("res://gui/collection.gd") and not page.is_queued_for_deletion():
			page.setup(eco)
			page.tree_exited.connect(eco.free)
			return
	eco.free()


func open_codes(text: String) -> void:
	main.open_settings("codes")
	var pages = main.settings_win.pages
	pages.code_text = text
	pages.code_note = ""
	main.settings_win.rebuild()


func creator_check() -> void:
	# The audit's Creator mode row: creator mode on (a session creator pack if
	# no code gave it), Settings > App > Creator open, and every everyday species
	# called in each look, through creator mode's own Call.
	if not main.codes.has_pack("creator"):
		set_pack("creator", true)
	if not main.full():                   # creator mode is the full edition's
		set_edition("full")
	main.settings.set_value("system.creator_mode", true)
	# Everyone else goes at once (as in Start over), so all 24 fit under the
	# cap of 25 rather than waiting for the others to walk off.
	stop_moves()
	main.pairs.active.clear()
	main.pairs.bolts.clear()
	main.pairs.afters.clear()
	for h in main.hosts.duplicate():
		main.hosts.erase(h)
		h.queue_free()
	for s in Species.DATA:
		if not Species.is_special(s):
			for t in ["common", "rare", "epic"]:
				main.call_critter(s, t)
	main.open_settings_at("system", "creator")


func set_infinite(on: bool) -> void:
	# The developer's own PC (Economy.INFINITE_FLAG): berries never run out.
	# A file in this PC's app data, never part of a build's defaults.
	if on:
		var f := FileAccess.open(main.economy.INFINITE_FLAG, FileAccess.WRITE)
		if f != null:
			f.store_string("berries never run out on this PC (Admin page)
")
	else:
		DirAccess.remove_absolute(main.economy.INFINITE_FLAG)
	main.economy.infinite = on
	main.economy._top_up()
	main.economy.berries_changed.emit(main.economy.berries)
	main.economy.save()


func give_berries(n: int) -> void:
	main.economy.berries += n
	main.economy.save()
	main._update_tray()


# --- The Critter Studio (D2, D3) ---------------------------------------------------------

func studio_open(at_min := false, plan := "") -> void:
	# D2: the Studio, as it was left (blank at first), or blank with a body
	# plan ("front" to try live symmetry). At its minimum size, it should fit
	# a 1366 x 768 screen with nothing cut off.
	Customs.all_ways_on()
	main.open_studio({"plan": plan} if plan != "" else {})
	if not at_min:
		return
	# A frame or two first: resized in the frame it was shown, the window
	# never drew again on the test VM (grey, under ANGLE).
	await main.get_tree().process_frame
	await main.get_tree().process_frame
	var st: Window = main.studio_win
	UI.set_mode(st, Window.MODE_WINDOWED)   # never st.mode on a showing window (ui.gd)
	st.size = st.min_size
	var usable := DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())
	st.position = usable.position + (usable.size - st.size) / 2
	main.toasts.show_note(Icons.berry(40), "Admin", "The Studio at its smallest",
		"%d x %d px, drawn at %d%%, on a %d x %d work area." % [st.size.x, st.size.y, roundi(st.content_scale_factor * 100.0), usable.size.x, usable.size.y])


func studio_script() -> void:
	# D3: the tools build the test critter in the Studio, a step every 0.3 s
	# (fixtures.gd studio_steps). studio_test.gd checks the doc it ends with
	# against test_data/studio/test_critter.json.
	Customs.all_ways_on()
	main.open_studio({"plan": "side"})
	var st: Window = main.studio_win
	for step in load("res://critters/kit/fixtures.gd").studio_steps():
		await get_tree().create_timer(0.3).timeout
		if not is_instance_valid(st) or not st.visible:
			return
		step.call(st.doc, st.hist)
		st.sel = []
		st.canvas.mark_all()
		st.changed_parts([])
	var n := 0
	for part in st.doc.layers:
		n += st.doc.layers[part].size()
	main.toasts.show_note(Icons.berry(40), "Admin", "Test critter built", "%d shapes on %d layers, by the tools." % [n, st.doc.layers.size()])


func studio_quit() -> void:
	# The test critter built and not saved, the Studio minimised, then Quit
	# as the tray's Quit does: the Studio should come back up and ask
	# (main.gd _studio_asks).
	await studio_script()
	var st: Window = main.studio_win
	if not is_instance_valid(st) or not st.visible:
		return
	st.minimise()
	await get_tree().create_timer(1.0).timeout
	main.quit_app()


# --- The Critter Studio (D5, D6) ------------------------------------------------------

const STUDIO_TEST_NAME := "Studio test"


func studio_starters() -> void:
	# D5: every starter saved as a kit (as Keep would) and sent onto the desk.
	# Each should arrive, walk its gait, sit and nap. They stay in My critters
	# (named after the starter) until removed there.
	Customs.all_ways_on()
	var SP = load("res://gui/studio/save_panel.gd")
	var Start = load("res://gui/studio/start_page.gd")
	var made := []
	var failed := []
	for s in Start.STARTERS:
		var st: Dictionary = Start.starter(s[0])
		var id: String = SP.keep(st.doc, st.name, st.gait, {"size": 1.0, "sound": "kitten"}) if not st.is_empty() else ""
		if id == "":
			failed.append(s[0])
			continue
		made.append(id)
		spawn(id, "common")
	main.toasts.show_note(Icons.berry(40), "Admin", "Every starter",
		"%d saved and sent out%s." % [made.size(), (", %s failed" % ", ".join(failed)) if not failed.is_empty() else ""])


func _studio_test_id() -> String:
	for id in Customs.ids():
		if str(Customs.all[id].get("name", "")) == STUDIO_TEST_NAME and Customs.badge(Customs.all[id]) == "Shapes":
			return id
	return ""


func studio_save() -> void:
	# D6: the scripted test critter (Build the test critter by script's doc,
	# test_critter.json) opened in the Studio and kept through the Save
	# dialog: it walks on, and a second one arrives asleep. Saving again
	# saves over the same critter.
	Customs.all_ways_on()
	var doc: Dictionary = load("res://gui/studio/tools.gd").blank("side")
	var hist: RefCounted = load("res://gui/studio/history.gd").new()
	for step in load("res://critters/kit/fixtures.gd").studio_steps():
		step.call(doc, hist)
	main.open_studio(doc, _studio_test_id())
	var st: Window = main.studio_win
	st.critter_name = STUDIO_TEST_NAME
	st.changed = true
	var sp = load("res://gui/studio/save_panel.gd").new(st)
	sp.send = true
	var id: String = sp.press_keep()
	if id == "":
		main.toasts.show_note(Icons.berry(40), "Admin", "Save the test critter", "It couldn't be saved: see the log.")
		return
	spawn(id, "common", "", "", 1, "loaf")


func studio_edit() -> void:
	# D6: the saved test critter (saved first if there is none) opened from
	# its shapes.json, its body and legs recoloured, and saved over: the ones
	# on the desk fade and come back in the new colour.
	if _studio_test_id() == "":
		studio_save()
	var id := _studio_test_id()
	if id == "":
		return
	if not main.hosts.any(func(h): return h.species == id):
		spawn(id, "common", "", "", 1, "sit")
	var j = JSON.parse_string(FileAccess.get_file_as_string(str(Customs.all[id]["_dir"]).path_join("shapes.json")))
	if typeof(j) != TYPE_DICTIONARY:
		return
	main.open_studio(j, id)
	var st: Window = main.studio_win
	var colours := ["#A9D99B", "#C9A0E8", "#F7A9A2", "#FFE07A"]
	var now := str(st.doc.layers.get("walk-body", [{}])[0].get("fill", ""))
	var next: String = colours[(colours.find(now) + 1) % colours.size()]
	for part in ["walk-body", "body", "leg-front", "leg-back"]:
		if st.doc.layers.has(part):
			st.hist.record(st.doc, [part])
			for s in st.doc.layers[part]:
				if not s.inside:
					s.fill = next
			st.changed_parts([part])
	var sp = load("res://gui/studio/save_panel.gd").new(st)
	sp.send = false
	sp.press_keep()
	main.toasts.show_note(Icons.berry(40), "Admin", "Edited and saved", "The test critter is now %s: the ones on the desk should change to it." % next)


# --- The importers' joints, heads and sheets (C4, E3, F1, F3) --------------------------

func kit_joints_test() -> void:
	# C4: the side-on template on the kit page with its back hip and tail
	# dragged by script, as a player would: the dots move, the critter beside
	# it walks with the new hip, and Put the joints back is offered.
	await kit_import_test("side")
	var ks = main.settings_win.pages.my.kit_screen
	if ks.staged.is_empty() or ks.rig.is_empty():
		return
	ks.drag_pin("hip-back", ks.pin_shown_at("hip-back") + Vector2(24, 6))
	ks.drag_pin("tail", ks.pin_shown_at("tail") + Vector2(-30, 20))


func kit_head_test() -> void:
	# F1: the side-on template's head ellipse moved up and made wider, with
	# the beanie on; Keep writes it to kit.json and the kept one wears it.
	Customs.all_ways_on()
	await kit_import_test("side")
	var ks = main.settings_win.pages.my.kit_screen
	if not ks.staged.has("head_measured"):
		return
	var m: Dictionary = ks.staged.head_measured.duplicate()
	m.cy = float(m.cy) - 10.0
	m.rx = float(m.rx) * 1.2
	ks.hat = "beanie"
	ks.set_head(m)


func frame_marks_test() -> void:
	# F3: the pixel cat's frames on the frames page with its head marked on
	# walk frames 1 and 3 and sit frame 1, Where's its head? on walk frame 2
	# (following along between the marks).
	Customs.all_ways_on()
	await frames_import_test()
	var fs = main.settings_win.pages.my.frames_screen
	if fs.staged.is_empty():
		return
	fs.mark("walk", 0, Vector3(125, 150, 42))
	fs.mark("walk", 2, Vector3(125, 154, 42))
	fs.mark("sit", 0, Vector3(125, 150, 42))
	fs.head_clip = "walk"
	fs.head_frame = 1
	fs.w.rebuild()


static func test_sheet(path: String) -> void:
	# The pixel cat's four walk frames twice over, seven of them, on a 4 x 2 grid.
	var Fixtures = load("res://critters/kit/fixtures.gd")
	var sheet := Image.create(1200, 560, false, Image.FORMAT_RGBA8)
	for i in 7:
		var cell: Image = Fixtures._cat_frame(i % 4)
		sheet.blit_rect(cell, Rect2i(Vector2i.ZERO, cell.get_size()), Vector2i((i % 4) * 300, int(i / 4.0) * 280))
	sheet.save_png(path)


func sprite_sheet_test() -> void:
	# E3: a 4 x 2 sprite sheet of seven frames cut into the walk, and the
	# same sheet again as a wave: the critter walks with seven frames and
	# waves with its own move.
	var path := ProjectSettings.globalize_path("user://admin_sheet/cat-sheet.png")
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	test_sheet(path)
	var my = await _my_critters()
	Customs.all_ways_on()
	var fs = my.frames_screen
	fs.start()
	fs.add_sheet(path)
	fs.set_sheet(0, "cols", 4)
	fs.set_sheet(0, "rows", 2)
	fs.set_sheet(0, "count", 7)
	fs.add_sheet(path, "act-wave")
# --- The Critter Studio (D7) ---------------------------------------------------------------

func studio_tips_again() -> void:
	# D7: settings.gd's studio.tips_seen back to false, and the first tip
	# shown: in the Studio as it is, or on the round cat if it isn't open.
	main.settings.set_value("studio.tips_seen", false)
	var st: Window = main.studio_win
	if st == null or not st.visible or st.starting:
		var cat: Dictionary = load("res://gui/studio/start_page.gd").starter("round-cat")
		if cat.is_empty():
			return
		main.open_studio(cat.doc)
		st = main.studio_win
	st.tip_i = -1
	st.build()
	main.toasts.show_note(Icons.berry(40), "Admin", "Studio tips again", "The eight-tip tour shows once more: Next tip through to Got it, or Skip all. Close and reopen the Studio: they don't come back.")


# --- The new drawings (critters/drawn.gd; docs/movement-in-game-plan.md, step 1) ---------------------
# In this build only, until they are approved. A species drawn anew is put in place of today's for the session, or for every
# start if that is ticked on the page; nothing of it reaches a player's build.

const DRAWN_SAVE := "user://admin_drawn.json"
var drawn_on := false             # every critter that comes, of a kind drawn anew, is a new one
var drawn_sp := "kitten"          # the kind the buttons are about
var timing := false               # time_drawn
var abreast := []                 # today's critter and the new one, walking side by side (beside)
var drawn_said := ""              # what the last timing found


func drawn_ready() -> bool:
	return not drawn_kinds().is_empty()


func drawn_kinds() -> Array:
	# The species that have a file for their new drawings, and the drawings.
	if _kinds.is_empty() and DirAccess.dir_exists_absolute("res://art/drawn"):
		for shape in DirAccess.get_directories_at("res://art/drawn"):
			if not _drawn().have(shape):
				continue
			var sp: String = _drawn().about(shape).species
			if not sp in _kinds and ResourceLoader.exists("res://critters/%s_drawn.gd" % sp) and _drawn().have(drawn_shape(sp)):
				_kinds.append(sp)
	return _kinds


var _kinds := []
var _colour := 0                  # the unicorn's next arrival's


func drawn_script(sp: String):
	return load("res://critters/%s_drawn.gd" % sp)


func drawn_shape(sp: String, version := "") -> String:
	# The folder a species' version is in.
	var shapes: Dictionary = drawn_script(sp).get_script_constant_map().get("SHAPES", {})
	return shapes.get(version, sp if DirAccess.dir_exists_absolute("res://art/drawn/" + sp) or shapes.is_empty() else shapes.values()[0])


func drawn_scenes(sp: String) -> Array:
	# The scenes it has a half of, and the dragon's with its kind.
	var clips: Dictionary = _drawn().about(drawn_shape(sp)).clips
	return Pairs.PAIRS.keys().filter(func(n): return sp in Pairs.PAIRS[n][3] if n.begins_with("dragon_") else ["-a", "-b", "-a-in", "-b-in"].any(func(e): return clips.has(n + e)))


func _drawn():
	return load("res://critters/drawn.gd")


func _enter_tree() -> void:
	if not drawn_ready():
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(DRAWN_SAVE)) if FileAccess.file_exists(DRAWN_SAVE) else null
	if d is Dictionary:
		if str(d.get("size", "")) in drawn_sizes():      # not one that this copy does not have: every critter would come as today's
			_drawn().size = str(d.size)
		if d.get("species", "") in drawn_kinds():
			drawn_sp = d.species
		set_drawn(bool(d.get("on", false)))


func _drawn_swap(on: bool) -> void:
	for sp in drawn_kinds():
		Species.swapped.erase(sp)
		if on:
			Species.swapped[sp] = Species.DATA[sp].merged({"script": drawn_script(sp), "undrawn": _undrawn(sp)}, true).merged(drawn_script(sp).get_script_constant_map().get("ROW", {}), true)


func _undrawn(sp: String) -> Array:
	# Its versions with no new drawings yet: neither a folder of their own, nor a colouring, nor a thing it is never without.
	var own: Dictionary = drawn_script(sp).get_script_constant_map()
	return Species.DATA[sp].get("versions", {}).values().filter(func(v):
		var folder: String = own.get("SHAPES", {}).get(v, "")
		return not _drawn().have(folder) if folder != "" else not (own.get("ALWAYS", {}).has(v) or v in _drawn().about(drawn_shape(sp)).looks))


func drawn_sizes() -> Array:
	# The sizes of picture this build has.
	return ["1.5", "2"].filter(func(s): return DirAccess.dir_exists_absolute("%s/kitten/x%s" % [_drawn().DIR, s]))


func set_drawn(on: bool) -> void:
	drawn_on = on
	_drawn_swap(on)
	_save_drawn()


func set_drawn_size(size: String) -> void:
	_drawn().size = size
	_save_drawn()


func _save_drawn() -> void:
	var f := FileAccess.open(DRAWN_SAVE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"on": drawn_on, "size": _drawn().size, "species": drawn_sp}))


func set_drawn_species(sp: String) -> void:
	drawn_sp = sp
	_save_drawn()


func new_one(at: Vector2, mode := "sit", is_new := true, sp := drawn_sp, tier := "common"):
	# One critter at a place, drawn anew or as today, whichever is ticked.
	_drawn_swap(is_new)
	var h = main._spawn("roam", mode, at, sp, tier)
	_drawn_swap(drawn_on)
	return h


func drawn_moves() -> Array:
	# Every clip but the ways between them and the scenes' halves, which play by themselves.
	var d = _drawn()
	var info: Dictionary = d.about(drawn_shape(drawn_sp))
	var scene := RegEx.create_from_string("-[ab](-|$)")
	return ["walk", "nap", "wake_up"] + info.clips.keys().filter(func(c): return not (c in d.JOINS + info.joins or c in info.rests.values() or scene.search(c) != null \
		or c.ends_with("-in") or c.ends_with("-out") or c in ["turn", "pickup", "wall-on", "wall-off", "climb-down", "nap"]))


func drawn_outfit(wear: Dictionary, n: int) -> Array:
	# Something of each kind drawn for it so far, the n-th of each.
	var out := []
	for kind in ["head", "neck", "face"]:
		var of: Array = wear.keys().filter(func(i): return wear[i].kind == kind)
		if not of.is_empty():
			out.append(of[n % of.size()])
	return out


func play_drawn(moves: Array) -> void:
	stop_moves()
	seq_host = new_one(main.area.get_center() + Vector2(0, 120))
	if seq_host == null:
		return
	seq_host.critter.mode_left = INF
	seq_host.critter.activity = 0.0
	seq = moves
	_left = 1.0
	_started = true
	now_playing = "getting ready"


func old_heads() -> bool:
	# A copy of its drawings from before the head kept its size as it turns, to compare (kit.py, KIT_HEADS).
	return DirAccess.dir_exists_absolute("res://art/drawn/%s_old_heads" % drawn_shape(drawn_sp))


func beside(move := "", old := false) -> void:
	# Today's critter and the new one, side by side, doing the same thing. old: the new one twice, on the left with its old head.
	var c: Vector2 = main.area.get_center() + Vector2(0, 120)
	abreast = []
	var shape := drawn_shape(drawn_sp)
	if old:
		_drawn().stand_in = {shape: shape + "_old_heads"}
	var left = new_one(c - Vector2(90, 0), "sit", old)
	_drawn().stand_in = {}
	var hs := [left, new_one(c + Vector2(90, 0))]
	if null in hs:
		return
	for h in hs:
		h.critter.facing = 1
		h.critter.want_facing = 1
		if "face_shown" in h.critter:
			h.critter.face_shown = 1
		h.critter.mode_left = INF
	get_tree().create_timer(2.0).timeout.connect(func():
		for h in hs:
			if not is_instance_valid(h) or h.state != "live":
				continue
			if move == "walk" or move == "":
				h.critter._go_walk()
				h.critter.cruise = 46.0
				abreast.append(h)           # level too, to compare them
			elif move == "nap":
				h.critter.go_to_sleep()
			elif h.critter.can_do(move) or "face_shown" in h.critter:
				h.critter.start_behaviour(move, main.evaluator.duration_of(move) if main.evaluator.entry(move).has("dur") else 2.0))


func drawn_scene(name: String) -> void:
	# The one the buttons are about, with another of its kind, or with the kind the scene is for.
	var c: Vector2 = main.area.get_center() + Vector2(0, 120)
	var d: Array = Pairs.PAIRS[name]
	var who := [drawn_sp, drawn_sp]
	var dragon := name.begins_with("dragon_")
	for i in 2:
		if dragon:
			who[i] = d[3 + i][0]
			continue
		var h: String = name + ["-a", "-b"][i]
		var clips: Dictionary = _drawn().about(drawn_shape(drawn_sp)).clips
		if not (clips.has(h) or clips.has(h + "-in")) or not (d[3 + i].is_empty() or drawn_sp in d[3 + i]):
			who[i] = d[3 + i][0] if not d[3 + i].is_empty() else "kitten" if drawn_sp != "kitten" else "rabbit"
	var a = new_one(c - Vector2(110, 0), "sit", true, who[0], "legendary" if Species.is_special(who[0]) else "common")
	var b = new_one(c + Vector2(110, 0), "sit", true, who[1], "legendary" if dragon else "common")
	if a == null or b == null:
		return
	a.critter.paired = true          # no chance meeting first
	b.critter.paired = true
	get_tree().create_timer(1.0).timeout.connect(func():
		if is_instance_valid(a) and is_instance_valid(b):
			a.critter.paired = false
			b.critter.paired = false
			main.pairs.cool.clear()
			main.pairs._start(name, a, b, Critter.zoom))


func run_drawn(what: String) -> void:
	if not drawn_ready():
		main.toasts.show_note(Icons.berry(40), "Admin", "New critters", "The new drawings are not in this build.")
		return
	if what.contains("@"):
		drawn_sp = what.get_slice("@", 1)      # "perks@rabbit": the same, of another kind
		what = what.get_slice("@", 0)
	var arg := what.substr(what.get_slice(":", 0).length() + 1)
	var c: Vector2 = main.area.get_center() + Vector2(0, 120)
	match what.get_slice(":", 0):
		"moves":
			play_drawn(drawn_moves() if arg == "" else [arg])
		"perks":
			play_drawn(["dance", "fly", "celebrate"])
		"beside":
			beside(arg)
		"scene":
			drawn_scene(arg)
		"heads":
			if not old_heads():
				main.toasts.show_note(Icons.berry(40), "Admin", "New critters", "The old heads are not in this build.")
				return
			main.toasts.show_note(Icons.berry(40), "Admin", "New critters", "Left: the old head. Right: the new one.")
			var j := 0
			for m in ["sit_and_look", "groom", "walk"]:
				get_tree().create_timer(9.0 * j + 0.1).timeout.connect(func():
					clear_all()
					beside(m, true))
				j += 1
		"scenes":
			var at := 0.1
			for n in drawn_scenes(drawn_sp):
				get_tree().create_timer(at).timeout.connect(func():
					clear_all()
					drawn_scene(n))
				at += 34.0 if n.begins_with("dragon_") else 26.0      # to the end, and what they do after it
		"arrival":
			var colours := Species.variants("unicorn")
			_drawn_swap(true)
			var u = main._spawn("roam", "sit", c, "unicorn", "legendary", "", colours[_colour % colours.size()])
			_drawn_swap(drawn_on)
			_colour += 1                     # the next colour each time
			if u != null and not (u.critter.has_method("make_entrance") and u.critter.make_entrance()):
				main.toasts.show_note(Icons.berry(40), "Admin", "New critters", "There is no room for its arrival on this screen, or its drawings are not in this build.")
		"looks":
			for i in 3:
				new_one(c + Vector2(140 * (i - 1), 0), "sit", true, drawn_sp, ["common", "rare", "epic"][i])
		"wear":
			for i in 3:
				var h = new_one(c + Vector2(140 * (i - 1), 0), ["sit", "walk", "loaf"][i], true, drawn_sp, ["common", "rare", "epic"][i])
				if h != null and h.critter.has_method("pair_act"):      # not a version that still comes as today's
					h.critter.wear([arg] if arg != "" else drawn_outfit(h.critter.info.wear, i))      # "wear:toy_sword": that alone
		"sword":
			var hs := []
			for i in 3:
				var h = new_one(c + Vector2(220 * (i - 1), 0), ["sit", "walk", "sit"][i])
				if h != null and h.critter.has_method("pair_act"):
					h.critter.wear(["toy_sword"])
					hs.append(h)
			if hs.size() == 3:                    # the third wants its paws for something else
				hs[2].critter.mode_left = INF
				get_tree().create_timer(4.0).timeout.connect(func():
					if is_instance_valid(hs[2]) and hs[2].state == "live" and not hs[2].critter.paired:
						hs[2].critter.start_behaviour(hs[2].critter.idles.filter(func(m): return m != "nap" and hs[2].critter.can_do(m))[0], 3.0))
		"flop":
			for i in 2:
				var h = new_one(c + Vector2(180 * i - 90, 0), "sit", true, drawn_sp)
				if h != null and "flopping" in h.critter and h.critter.has_clip("flop-rest"):
					get_tree().create_timer(1.0).timeout.connect(func():
						if is_instance_valid(h):
							h.critter.start_behaviour("nap", 10.0)
							h.critter.flopping = i == 1)
		"climb":
			_drawn_swap(true)
			climb(drawn_sp)
			climb(drawn_sp, true)
			_drawn_swap(drawn_on)
		"time":
			if arg != "":
				_drawn().size = arg          # "1.5" or "2", for this run
			time_drawn(10)


func time_drawn(n: int) -> void:
	# Ten of today's, then ten new ones, twice over, each drawn as fast as this PC can: how long a frame takes, and what the pictures hold. The
	# screen's own pace is turned off meanwhile, so the numbers are the work, not the wait.
	hold = true
	timing = true
	var got := {false: [], true: []}
	var card := {false: [], true: []}
	var held := []                # MB of textures as each round ends
	drawn_said = "timing ..."
	for round in 4:
		var is_new := round % 2 == 1
		for h in main.hosts.duplicate():
			h._close()
		await get_tree().create_timer(0.5).timeout
		var r: Rect2 = main.area
		for i in n:
			var h = new_one(Vector2(r.position.x + r.size.x * (0.1 + 0.8 * i / n), r.end.y - 60.0 - 160.0 * (i % 3)), "walk", is_new)
			if h != null:
				h.stay_left = INF
				RenderingServer.viewport_set_measure_render_time(h.win.get_viewport_rid(), true)
		var t0 := Time.get_ticks_msec()
		var last := 0
		while Time.get_ticks_msec() - t0 < 9000:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			if Time.get_ticks_msec() - t0 > 2000 and last > 0:
				got[is_new].append((now - last) / 1000.0)
				var g := 0.0
				for h in main.hosts:
					if h.win != null:
						g += RenderingServer.viewport_get_measured_render_time_gpu(h.win.get_viewport_rid())
				card[is_new].append(g)
			last = now
		held.append(snappedf(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1))
	for h in main.hosts:
		if h.win != null:
			RenderingServer.viewport_set_measure_render_time(h.win.get_viewport_rid(), false)
	var a: Dictionary = main._stats(got[false])
	var b: Dictionary = main._stats(got[true])
	drawn_said = "%d of a kind, ms a frame, usual and slowest twentieth: today's %.1f and %.1f, new %.1f and %.1f. On the graphics card: %.2f and %.2f, new %.2f and %.2f." % [
		n, a.median, a.p95, b.median, b.p95, main._stats(card[false]).median, main._stats(card[false]).p95, main._stats(card[true]).median, main._stats(card[true]).p95]
	drawn_said += " Textures, MB, old and new in turn: %s." % str(held)
	print("DRAWN ", drawn_said, " ", RenderingServer.get_video_adapter_name(), " ", _drawn().times(), " size ", _drawn().size)
	hold = false
	timing = false
	main._hand_on_vsync()
