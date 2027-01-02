extends Node2D
## Critter Overlay v3: critters anywhere on the desktop, each in its own small
## transparent, always-on-top window (host.gd) that moves with it.
##
## This file owns the screen, arrivals, the behaviour evaluator, the presence
## layer and sound. Each critter's window, place on screen, drag, throw and
## pop live in host.gd; its rig, walking and behaviours in critters/ (the
## shared rig in critter.gd, each species in its own file, listed in species.gd).
##
## As in v2.0, most critters roam the whole screen and some walk round its
## edges; a click pops one, a drag throws it. The focus layer is new: two
## kittens to start, another wanders in every few minutes while you keep
## working, up to a cap. Step away and they settle into loaves and doze; come
## back and they wake, most with a stretch.
##
## Flags (after `--`):
##   --seconds=N        quit after N seconds; with --report=PATH write timings
##   --report=PATH      timings as JSON; live positions stream on stdout
##   --species=NAME     which critter to spawn (default kitten; see species.gd),
##                      or custom:<id> for a homemade one (customs.gd)
##   --custom-dir=PATH  keep homemade critters in PATH instead of user://custom
##   --kit-dir=PATH     add the homemade kit folder at PATH (a copy) and spawn it
##                      (testing; needs --studio outside the admin build)
##   --studio           turn on every way of making a critter not yet released
##                      (docs/custom-critters-build-plan.md P20; the admin
##                      build always has them)
##   --custom-v2=PATH   carry v2.0 custom critters over from PATH (testing; a
##                      normal run reads v2.0's own folder)
##   --import=PATH      open Settings › System with PATH in the custom critter
##                      importer, as if picked (testing)
##   --kittens=N        a fixed number of roaming critters (no gathering)
##   --perimeter=N      and N more walking the screen's edges
##   --demo=NAME        one critter in the middle doing NAME on a loop: any
##                      behaviour, or walk, sit, loaf
##   --gather-every=S   seconds of focus per new visitor (default 720)
##   --away-after=S     seconds idle before they nap (default 180)
##   --idle-sim=P,A     fake presence: P seconds present, A away, repeating
##   --grab=PATH        save the first critter's window after two seconds; a
##                      PATH with %d saves a burst (--grab-start, --grab-frames,
##                      --grab-fps)
##   --zoom=Z           draw the critters Z times larger (for demo captures)
##   --film=DIR         every frame, save each critter and showpiece window and
##                      its place on screen to DIR (tools/film/compose.py turns
##                      them into a video); run Godot with --fixed-fps 30
##   --build-film=NAME  build a critter in the Studio with a scripted pointer,
##                      for the builder speed-run clip (build_film.gd); with
##                      --film the Studio, toasts and the pointer are filmed too;
##                      NAME file:PATH builds the plan in a JSON file
##   --pair-species=A,B with --pair-demo: which two species pair up
##   --dragon-tour[=PART]  everything the dragon does, one after another, then
##                      quit (dragon_tour.gd; film it with --film); PART is
##                      solo, pairs or ring for one part of it
##   --variant=NAME     a Legendary visitor arrives in this colour (testing)
##   --no-passthrough   leave the critter windows wholly clickable
##   --stay=S           visits last up to S seconds of focus (testing)
##   --save=PATH        the economy save (timed runs use a throwaway one)
##   --open=PAGE        open the window on PAGE at start (home, collection,
##                      my_critters, shop, or a Settings tab: focus, world,
##                      sound, system, codes), or on one critter's page
##                      (critter:SPECIES), or in the Behaviour Book (book, or
##                      book:PAGE, a page's id in book.gd)
##   --settings=PATH    the settings file (timed runs use a throwaway one)
##   --set=KEY:JSON     change a setting three seconds in, as Settings would
##                      (repeatable; testing live changes)
##   --edition-probe    three seconds in, log a PROBE line: what the edition
##                      holds back, asked of the Studio's door and tried in a
##                      scratch store; reports only (edition_probe.gd)
##   --redeem-file=PATH the code in PATH, as if pasted into Edition and codes
##                      and Redeem pressed; logs REDEEM with the result, never
##                      the code (edition_probe.gd)
##   --settings-tour=DIR open Settings and save every page, scrolled through,
##                      as PNGs in DIR; check each page, and Settings and the
##                      Studio after Minimise and Maximise, is on the screen
##                      as drawn (TOUR ok / TOUR FAIL lines); then quit. The
##                      last line is TOUR done, or TOUR FAIL with a count
##   --report-url=URL   send reports to URL, not the relay (testing)
##   --report-test=send when the crash report opens, press Send by itself;
##                      =manual opens Report a problem and sends it (testing)
##   --boot-fail        end start-up early (testing
##                      the start-up check, _boot_check: the app should say
##                      BOOT FAILED and close; no message box in this test)
##   --crash-test       crash on purpose six seconds in (testing the crash
##                      report: the next start should offer to send one).
##                      --crash-test=stack overflows the stack instead
##   --fault-test       make one script error on purpose, two seconds in: a
##                      check that looks for script errors must find this one
##                      (tools/soak/vm/reporting_copy.ps1)
##   --tier=NAME        every critter arrives at this rarity tier (testing)
##   --toast-demo       show one of each toast, a few seconds apart
##   --welcome          show the first-run welcome even if it has been seen
##   --welcome-tour=DIR save each step of the welcome as a PNG, then quit
##   --wear=A,B         every critter wears these (wear.gd ids; testing)
##   --wear-sheet=DIR   every clothing item on every critter, saved as
##                      DIR/<item>-<species>.png, then quit (--wear=A,B for some)
##   --throw-demo=SPEED throws the first critter at the second (px/s) after 1.5 s
##   --break-demo=SPEED a pool break for filming: a rack of critters, and one
##                      grabbed, drawn back and flicked into it (px/s), through
##                      the same drag and release as a hand's
##   --break-species=A,B,..  the thrown one, then the rack (--break-demo)
##   --break-aim=PX     how far below the rack's point it is aimed (default 7)
##   --break-flick=S    S seconds after the break, one more flicked off the screen
##   --cast=A,B,..      for filming: these critters, sitting spread along the
##                      bottom of the screen, in this order
##   --cast-gap=PX      with --cast: side by side PX apart (times --zoom),
##                      centred, rather than spread across the screen
##   --cast-y=F         with --cast: sitting F of the way down the screen
##                      (0 the top, 1 the bottom) rather than on the bottom edge
##   --cast-hand=A,B,.. with --cast: the pretend pointer visits each critter in
##                      turn and does one thing to it: tickle (a rub), pop (a
##                      click), point (rests on it) or skip (filming; the film
##                      log marks visitN and the act, tickleN or popN)
##   --poke-demo=A,B    for filming: the pointer comes in and tickles A (a rub,
##                      no button), then clicks B to pop it
##   --shop-demo=A,B    with --open=shop:SPECIES: tries on and buys each item
##                      in turn, then closes Settings (filming); the pretend
##                      pointer clicks each tile and its Buy button (marks
##                      tryN, buyN for the Nth item), then tickles the
##                      critter (mark thanks); --cast-y sets where it waits
##   --look-demo=SP,ITEM with --open=home: the pretend pointer tours the window
##                      (filming): rests on Home, clicks Collection, SP's card,
##                      Dress up, then tries ITEM on in the Shop (marks home,
##                      nav, card, dress, try). The common critters count as met
##   --dress=SP:A+B,..  each species wears its own outfit (filming)
##   --props=ID:X,..    these showpieces out on the taskbar, X across the
##                      screen (0-1), owned or not (filming)
##   --fake-pointer     a pretend pointer for the bond test: it circles the first
##                      critter for eight seconds, then rests
##   --pair-demo=NAME   two critters in the middle do pair interaction NAME
##                      (see pairs.gd), again every eight seconds
##   --update-url=URL   ask URL for the newest release instead of GitHub
##                      (testing updates against a local server)
##   --when-ready=WHAT  once an update is downloaded and checked, act as if
##                      Restart and update (install) or Quit (quit) was pressed
##   --selftest         check the click-through polygon and quit

const Critter := preload("res://critters/critter.gd")
const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")
const DragonArt := preload("res://critters/dragon.gd")
const EditionProbe := preload("res://edition_probe.gd")
const Behaviours := preload("res://behaviours.gd")
const Presence := preload("res://presence.gd")
const Fullscreen := preload("res://fullscreen.gd")
const Host := preload("res://host.gd")
const WinPool := preload("res://win_pool.gd")
const Region := preload("res://region.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Edition := preload("res://edition.gd")
const Tray := preload("res://gui/tray.gd")
const Collection := preload("res://gui/collection.gd")
const Toasts := preload("res://gui/toast.gd")
const Settings := preload("res://settings.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const StudioWindow := preload("res://gui/studio/studio_window.gd")
const Onboarding := preload("res://gui/onboarding.gd")
const Report := preload("res://report.gd")
const ReportWindow := preload("res://gui/report_window.gd")
const SecondLaunch := preload("res://second_launch.gd")
const Palette := preload("res://gui/palette.gd")
const Aura := preload("res://aura.gd")
const Trail := preload("res://trail.gd")
const TimeOfDay := preload("res://time_of_day.gd")
const Pairs := preload("res://pairs.gd")
const BookWatch := preload("res://book_watch.gd")
# The Admin page (admin.gd, gui/admin_page.gd) is only in the admin build:
# the player export leaves both files out (export_presets.cfg), so they are
# loaded by path, never preloaded.
const ADMIN_SCRIPT := "res://admin.gd"
const Wear := preload("res://wear.gd")
const Prop := preload("res://prop.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const Updater := preload("res://updater.gd")

const VERSION := "3.6.0"
const POP_PITCH := 1.09        # each pop up to about 1.5 semitones higher or lower
const POP_VOLUME_DB := 2.5     # and up to this much louder or quieter
const HARD_MAX := 25            # never more critters than this, whatever the settings
# What the player is told when start-up did not finish (_boot_check).
const BOOT_FAILED := "Critter Overlay could not start, so it has closed.\n\nPlease start it again. If this keeps happening, install the newest version over this one: your berries and Collection are kept."
const FRIEND_STAY := 40.0       # s a Studio friend stays (spawn_homemade_with_friend)
const STAY_MIN := 30.0 * 60.0   # a visit lasts 30 to 50 minutes of focus
const STAY_MAX := 50.0 * 60.0
const TRAY_EVERY := 0.5
const UPDATE_EVERY := 24 * 3600   # s between automatic checks

var area := Rect2()            # where critters live: their screen (critter_screen) less the taskbar
var screen_rect := Rect2i()
var ui_scale := 1.0           # that screen's display scale (ui.gd scale_of())
var screen_check := 2.0       # seconds to the next look for a display change
var on_desktop := false        # Stay on the desktop: critters and showpieces behind every app
var pin_check := 0.0           # seconds to the next _pin()
var vsync_taken := false       # host.gd: only the first window waits for vsync
var t := 0.0

var hosts := []
var win_pool := WinPool.new()   # the critters' windows, made once and used again
var evaluator := Behaviours.new()
var admin: Node = null            # admin.gd: the Admin page's hands; null in the player build
var admin_flag := false
var studio_flag := false         # --studio
var kit_dir := ""                 # --kit-dir
var custom_sweep := 10.0          # s to the next check for homemade textures to free
var cast_sweep := 600.0           # and for the cast's own art and clothes
var admin_run := ""               # --admin-run=ACTION: an audit Run button, for testing
var pairs := Pairs.new()
var book_watch := BookWatch.new()   # what they do, kept in the Behaviour Book
var presence: Node
var gather_flag := -1.0       # --gather-every, over the setting
var away_flag := -1.0         # --away-after, over the setting
var zoom_flag := false        # --zoom, over the size setting
var focus_s := 0.0            # focus seconds this run (gathering, solo walkers)
var next_arrival := 0.0
var borrowed := 0.0           # s that visits have come early, owed by the ones after (_next_sooner)
var just_borrowed := false    # and the next one to come pays nothing yet
var wall_s := 0.0             # seconds this run, not paused (timer arrivals)
var arrivals := 0             # this run, for the diagnostics
var next_group := 0.0
var next_solo := 0.0
var tidied := false           # everyone went home during a long break
var busy_hidden := false      # hidden while a full-screen app has the screen
var screen_busy := false      # a full-screen app has the screen (whatever the setting says)
var screen_why := [false, false]   # Windows' answer and the game's own look, as last logged
var fullscreen := Fullscreen.new()
var busy_check := 0.0
var settings: Node
var settings_win: Window
var studio_win: Window             # the Critter Studio (gui/studio/studio_window.gd), once opened
var pace := 1.0               # Settings > World > Day and night pacing: how lively now
var spawn_rate := 1.0         # and how often they arrive
var night_sleep := 0.0        # and how sleepy
var tod_in := 0.0
var settings_path := ""
var tour_dir := ""
var edition_probe := false         # --edition-probe
var redeem_file := ""              # --redeem-file=PATH
var tour_fails := 0           # the tour's checks that failed (not on screen as drawn, not painted)
var shop_try_flag := ""       # --shop-try=ITEM[:DYE]: the tour shows it being tried on
var late_sets := []           # --set: [key, value], applied at three seconds
var fixed_count := -1
var fixed_perimeter := 0
var species := Species.DEFAULT
var species_fixed := false
var custom_v2_dir := ""            # --custom-v2
var customs_back := 0              # v2.0 custom critters carried over this launch
var prop_dragging := false         # a showpiece is being dragged: full frame rate (prop.gd)
var economy: Node
var codes: RefCounted             # codes.gd: what this PC's codes unlock
var edition: RefCounted           # edition.gd: free, full or a Founder
const WEEKLY_AFTER := 300.0        # the dragon's weekly visit is not part of starting up
var dragon_wait := 10.0            # seconds you have been here, owed the dragon's thank-you visit
var dragon_colour := ""       # the colour it will come in, once a note has shown it
var tray: Node
var toasts: Node
var force_tier := ""
var toast_demo := false
var pair_demo := ""
var fake_pointer := false
var throw_demo := 0.0
var break_speed := 0.0         # --break-demo
var break_species := []        # --break-species
var break_aim := 7.0           # --break-aim
var break_flick := 0.0         # --break-flick
var shop_demo := []            # --shop-demo
var look_demo := []            # --look-demo
var poke_demo := []            # --poke-demo
var cast := []                 # --cast
var cast_gap := 0.0            # --cast-gap
var cast_y := -1.0             # --cast-y
var cast_hand := []            # --cast-hand
var dress_flag := {}           # --dress: species -> items
var props_flag := {}           # --props: showpiece -> x
var _paid_spawn := false       # the next arrival was bought with Spawn now: it always rolls
var wear_flag := []
var props := {}               # showpiece id -> prop.gd node on the desktop
var sheet_dir := ""
var stills_dir := ""
var welcome := ""             # --welcome: show | tour
var welcome_dir := ""
var save_note := ""           # how the save loaded, for the START line
var waiting_welcome := false  # nobody arrives until the welcome is closed
var paused := false
var stay_scale := 1.0           # --stay: shorter visits for testing
var updater: Node
var update_url := ""            # --update-url
var when_ready := ""            # --when-ready
var crash_test := ""            # --crash-test
var fault_test := false         # --fault-test
var booted := false             # _ready got as far as a working app (_boot_check)
var boot_fail := false          # --boot-fail
var report_url := ""            # --report-url: a stand-in for the relay (testing)
var report_test := ""           # --report-test
var report_win: Window          # the crash report or Report a problem, while it is open
var marked := false             # this run wrote the running mark (report.gd), and takes it away in _quit
var save_path := ""
var tray_in := 0.0
var open_on_start := ""
var import_on_start := ""         # --import
var native: RefCounted = null   # CritterNative (native/), when built
var only_copy := false          # this copy took the one-copy lock: it answers a second launch
var demo := ""
var demo_wait := 0.5
var queued := []             # [kitten, seconds left, "sleep" | "wake"]
var sounds := {}
var player: AudioStreamPlayer

var seconds := 0.0
var report_path := ""
var process_ms := PackedFloat32Array()   # packed: in a plain list, four hours of the three were 38 MB of a soak's memory
var fps := PackedFloat32Array()
var frame_gaps := PackedFloat32Array()   # ms between frames, for --report (tools/soak/perf.ps1)
var pops := 0
var coming_back := false      # the first popped is on its way back (come_back)
var empties_told := 0          # times a new player was told why the desk is empty (_tell_newcomer)
var throws := 0
var live_timer := 0.0
var no_passthrough := false
var grab_path := ""
var grab_count := 0
var grab_frames := 16
var grab_fps := 15.0
var grab_next := 2.0
var film_dir := ""            # --film
var film_log: FileAccess
var film_frame := 0
var film_every := 1           # save each window's picture every Nth frame (build_film.gd)
var film_extra := {}          # merged into each frame's line: the pointer, marks
var _film_last := {}          # window id -> [png, size] last saved
var build_film := ""          # --build-film
var dragon_tour := ""         # --dragon-tour: "all", or one part
var pair_species := []        # --pair-species
var variant_flag := ""        # --variant


func _ready() -> void:
	_boot_check.call_deferred()   # once _ready has ended, however it ended
	win_pool.close_request = close_requested_by_windows
	win_pool.drop = drop_files
	add_child(win_pool)
	presence = Presence.new()
	Customs.full_fn = full            # free keeps 3 homemade critters (step 3)
	# From source, or the admin build. Asked of the build too: an exported game
	# that has no res://admin.gd inside looks for one in the folder it runs in.
	if (OS.has_feature("admin") or not OS.has_feature("template")) and ResourceLoader.exists(ADMIN_SCRIPT):
		admin = load(ADMIN_SCRIPT).new(self)
		add_child(admin)
	var selftest := false
	for arg in OS.get_cmdline_user_args():
		var v := arg.get_slice("=", 1)
		if arg.begins_with("--seconds="):
			seconds = float(v)
		elif arg.begins_with("--report="):
			report_path = v
		elif arg.begins_with("--custom-dir="):
			Customs.dir = v
		elif arg.begins_with("--custom-v2="):
			custom_v2_dir = v
		elif arg.begins_with("--species="):
			if Species.has(v) or Customs.is_custom(v):   # a homemade id is checked once they load
				species = v
				species_fixed = true
			else:
				printerr("Unknown species '%s'; known: %s" % [v, ", ".join(Species.DATA.keys())])
		elif arg.begins_with("--kittens="):
			fixed_count = int(v)
		elif arg.begins_with("--perimeter="):
			fixed_perimeter = int(v)
		elif arg.begins_with("--demo="):
			demo = v
		elif arg.begins_with("--gather-every="):
			gather_flag = float(v)
		elif arg.begins_with("--away-after="):
			away_flag = float(v)
		elif arg.begins_with("--idle-sim="):
			presence.sim = PackedFloat32Array([float(v.get_slice(",", 0)), float(v.get_slice(",", 1))])
		elif arg.begins_with("--grab="):
			grab_path = v
		elif arg.begins_with("--grab-frames="):
			grab_frames = int(v)
		elif arg.begins_with("--grab-start="):
			grab_next = float(v)
		elif arg.begins_with("--grab-fps="):
			grab_fps = float(v)
		elif arg.begins_with("--film="):
			film_dir = v
		elif arg.begins_with("--build-film="):
			build_film = v
		elif arg == "--dragon-tour" or arg.begins_with("--dragon-tour="):
			dragon_tour = v if arg.contains("=") else "all"
		elif arg.begins_with("--variant="):
			variant_flag = v
		elif arg.begins_with("--pair-species="):
			pair_species = Array(v.split(","))
		elif arg.begins_with("--zoom="):
			Critter.zoom = float(v)
			zoom_flag = true
		elif arg == "--no-passthrough":
			no_passthrough = true
		elif arg.begins_with("--stay="):
			stay_scale = float(v) / STAY_MAX
		elif arg.begins_with("--save="):
			save_path = v
		elif arg.begins_with("--open="):
			open_on_start = v
		elif arg.begins_with("--import="):
			import_on_start = v
			open_on_start = "system"
		elif arg.begins_with("--settings="):
			settings_path = v
		elif arg.begins_with("--set="):
			var kv := arg.substr(6)
			late_sets.append([kv.get_slice(":", 0), JSON.parse_string(kv.substr(kv.find(":") + 1))])
		elif arg.begins_with("--shop-try="):
			shop_try_flag = v   # ITEM[:DYE], or prop:ID for a showpiece
		elif arg == "--edition-probe":
			edition_probe = true
		elif arg.begins_with("--redeem-file="):
			redeem_file = v
		elif arg.begins_with("--settings-tour="):
			tour_dir = v
		elif arg.begins_with("--tier="):
			if v in Economy.TIERS:
				force_tier = v
			else:
				printerr("Unknown tier '%s'; known: %s" % [v, ", ".join(Economy.TIERS)])
		elif arg == "--toast-demo":
			toast_demo = true
		elif arg == "--welcome":
			welcome = "show"
		elif arg.begins_with("--welcome-tour="):
			welcome = "tour"
			welcome_dir = v
		elif arg.begins_with("--wear="):
			wear_flag = Array(v.split(","))
		elif arg.begins_with("--wear-sheet="):
			sheet_dir = v
		elif arg.begins_with("--stills="):
			stills_dir = v
		elif arg == "--admin":
			admin_flag = true
		elif arg == "--studio":
			studio_flag = true
		elif arg.begins_with("--kit-dir="):
			kit_dir = v
		elif arg.begins_with("--admin-run="):
			admin_run = v
		elif arg.begins_with("--throw-demo="):
			throw_demo = float(arg.get_slice("=", 1))
		elif arg.begins_with("--break-demo="):
			break_speed = float(v)
		elif arg.begins_with("--break-flick="):
			break_flick = float(v)
		elif arg.begins_with("--break-aim="):
			break_aim = float(v)
		elif arg.begins_with("--break-species="):
			break_species = Array(v.split(","))
		elif arg.begins_with("--cast="):
			cast = Array(v.split(","))
		elif arg.begins_with("--cast-gap="):
			cast_gap = float(v)
		elif arg.begins_with("--cast-y="):
			cast_y = float(v)
		elif arg.begins_with("--cast-hand="):
			cast_hand = Array(v.split(","))
		elif arg.begins_with("--poke-demo="):
			poke_demo = Array(v.split(","))
		elif arg.begins_with("--shop-demo="):
			shop_demo = Array(v.split(","))
		elif arg.begins_with("--look-demo="):
			look_demo = Array(v.split(","))
		elif arg.begins_with("--props="):
			for part in v.split(","):
				props_flag[part.get_slice(":", 0)] = float(part.get_slice(":", 1)) if ":" in part else 0.5
		elif arg.begins_with("--dress="):
			for part in v.split(","):
				dress_flag[part.get_slice(":", 0)] = Array(part.get_slice(":", 1).split("+"))
		elif arg == "--fake-pointer":
			fake_pointer = true
		elif arg.begins_with("--pair-demo="):
			pair_demo = v
		elif arg.begins_with("--update-url="):
			update_url = arg.substr(13)
		elif arg.begins_with("--when-ready="):
			when_ready = v
		elif arg.begins_with("--report-url="):
			report_url = arg.substr(13)
		elif arg.begins_with("--report-test="):
			report_test = v
		elif arg == "--crash-test" or arg.begins_with("--crash-test="):
			crash_test = v if "=" in arg else "now"
		elif arg == "--fault-test":
			fault_test = true
		elif arg == "--boot-fail":
			boot_fail = true
		elif arg == "--selftest":
			selftest = true

	if boot_fail:
		return   # nothing built yet
	if selftest:
		booted = true   # its own way out
		presence.free()
		set_process(false)
		get_tree().quit(0 if Region.selftest() == 0 else 1)
		return

	# The Windows layer, when built: one copy at a time, the global pause
	# shortcut, no taskbar button, and idle time from real devices only.
	# Without it the game still runs, on the PowerShell idle poller.
	if ClassDB.class_exists("CritterNative"):
		native = ClassDB.instantiate("CritterNative")
	# The Steam copy takes over from a running itch copy (second_launch.gd):
	# here, so that everything below reads what that one saved as it quit.
	if OS.has_feature("steam") and native != null and seconds <= 0.0 and demo == "":
		var closed := SecondLaunch.take_over(native, Report.LOGS)
		if closed != 0:
			print("TAKE OVER ", "the copy that was running has saved and quit" if closed > 0 else "a running copy did not quit in time")

	# The edition, decided once, before anything below can write a save.
	_decide_edition()

	# Godot numbers the whole desktop from the top-left of all screens, so with
	# more than one monitor the primary does not start at (0, 0). The main
	# screen until the settings are read; then the one chosen in World.
	_measure_screen()

	# The project's own window carries nothing: shrink it out of the way. The
	# critters' windows are real desktop windows, not embedded in it.
	var main_win := get_window()
	main_win.gui_embed_subwindows = false
	main_win.size = Vector2i(1, 1)
	main_win.position = screen_rect.position + Vector2i(0, screen_rect.size.y - 1)

	# A close request (an installer, taskkill) goes through _quit, which saves
	# first; see _notification. Windows shutting down sends none (_announce).
	get_tree().set_auto_accept_quit(false)

	# Settings first: everything below reads them. A timed test run never
	# touches the real file.
	settings = Settings.new()
	if settings_path != "":
		settings.path = settings_path
	elif seconds > 0.0 or demo != "":
		# Each test run starts from the defaults.
		settings.path = OS.get_temp_dir().path_join("critter_test_settings.json")
		if FileAccess.file_exists(settings.path):
			DirAccess.remove_absolute(settings.path)
	add_child(settings)
	var real_run := settings_path == "" and seconds <= 0.0 and demo == ""
	# v2.0's choices come over once, when v3 has never saved settings here.
	# Not merely when settings.json is missing: a save cut short can leave
	# only its .tmp or .bak, which load_file reads, and v2.0's choices would
	# then be written over the player's own.
	var v2 := _v2_settings() if real_run and not settings.has_file() else {}
	settings.load_file()
	settings.tuning = admin_on()   # odds and tier ranges: the admin build only
	if not v2.is_empty():
		settings.import_v2(v2)
	if crash_test != "":
		get_tree().create_timer(6.0).timeout.connect(_crash_on_purpose)
	if fault_test:
		get_tree().create_timer(2.0).timeout.connect(_fault_on_purpose)
	Palette.theme = settings.value("system.theme")
	_measure_screen()   # Settings > World > Screen, now that it can be read

	var timed := seconds > 0.0 or demo != ""
	# One copy at a time: by the native layer's lock, or, where a virus scanner
	# has taken that file away, by whether a running copy answers.
	if not timed and (not native.single_instance("CritterOverlay.v3") if native != null else SecondLaunch.answered(Report.MARK)):
		print("Critter Overlay is already running")
		if native != null:
			SecondLaunch.ask()   # the running copy opens Settings (second_launch.gd)
		booted = true   # its own way out
		set_process(false)
		SecondLaunch.put_log_back(Report.LOGS)   # the log is the running copy's; last, nothing printed after it
		_quit(0)   # not get_tree().quit(): the Intel GL teardown crash
		return
	only_copy = not timed
	if only_copy:
		SecondLaunch.asked()   # a note left while nothing ran: dropped
	if native != null:
		var pk: Dictionary = settings.value("system.pause_key")
		native.start(int(pk.mods), int(pk.vk))
		get_tree().create_timer(0.3).timeout.connect(func():
			var sk: Dictionary = settings.value("system.spawn_key")
			if int(sk.vk) != 0:
				native.set_hotkey(1, int(sk.mods), int(sk.vk)))
		native.hide_from_taskbar(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, 0))
		presence.native = native
		WinPool.native = native
		if real_run:
			_heal_startup()

	randomize()
	player = AudioStreamPlayer.new()
	player.max_polyphony = 4   # a quick second pop lets the first finish instead of cutting it off
	add_child(player)
	_apply_audio_device()
	for sp in Species.DATA:
		_load_sound(Species.row(sp)["sound"])
	print("SOUNDS ", sounds.size(), " loaded")   # 0 meant a silent install (fixed 2026-10-26)

	# The economy. A timed test run never touches the real save.
	economy = Economy.new()
	economy.full_fn = full              # free never gets a full-only item (step 5)
	economy.save_path = _economy_path()
	var esave: String = economy.save_path
	var fresh_economy := not (FileAccess.file_exists(esave) or FileAccess.file_exists(esave + ".tmp") or FileAccess.file_exists(esave + ".bak"))
	add_child(economy)
	economy.load_save()
	# Codes (codes.gd): their own file. A run with its own economy save keeps
	# its codes beside it, away from the player's. A creator code's berries
	# are paid here, once per code, and again after Start over.
	codes = Codes.new()
	codes.path = _beside(esave, "codes")
	if admin != null:
		codes.trust(admin.TEST_KEYS)   # the test key: the admin build only
	codes.load_file()
	edition.codes = codes
	print("EDITION ", edition.which())   # only now: a code's full edition needs the codes
	economy.codes = codes
	economy.pay_purses(codes.purses())
	# v2.0's Seen Log comes over once, into a new Collection. It is not tied to
	# the settings import: settings may have been saved before the economy was.
	if real_run and fresh_economy and not settings.value("system.v2_seen_done", false):
		var seen = (v2 if not v2.is_empty() else _v2_settings()).get("rarity", {}).get("seen_log", {})
		if typeof(seen) == TYPE_DICTIONARY and not seen.is_empty():
			economy.import_v2_seen(seen)
			economy.save()   # now, before the flag below can be saved without it
			settings.set_value("system.v2_seen_done", true)
	# Homemade critters, and v2.0's carried over once each (customs.gd). A
	# timed or demo run keeps away from the player's own, unless given a folder.
	if (seconds > 0.0 or demo != "") and Customs.dir == "user://custom":
		Customs.dir = OS.get_temp_dir().path_join("critter_test_custom")
	# 3.3.0 releases every way at once (plan decision 18): the Studio, the
	# Part kit, frame critters, sharing and clothes. The switches stay for
	# tests, which turn them off to check a gated build.
	Customs.all_ways_on()
	Customs.load_all()
	if kit_dir != "":
		var kid := Customs.add_folder(kit_dir)
		if kid != "":
			species = kid
			species_fixed = true
	var from_v2 := custom_v2_dir if custom_v2_dir != "" else (Customs.v2_dir() if real_run else "")
	if from_v2 != "":
		customs_back = Customs.carry_over(from_v2, economy.v2_custom_seen)
	print("CUSTOMS ", Customs.all.size(), " (", customs_back, " from v2.0)")
	if species_fixed and Customs.is_custom(species) and not Customs.all.has(species):
		printerr("Unknown homemade critter '%s'; known: %s" % [species, ", ".join(Customs.all.keys())])
		species = Species.DEFAULT
		species_fixed = false
	economy.sighting.connect(func(sp, tier, first): print("SIGHTING ", sp, " ", tier, " first" if first else ""))
	economy.gift_opened.connect(_on_gift)
	pairs.nipped.connect(_on_tail_nip)
	economy.berries_changed.connect(func(_total): _update_tray())   # every change shows at once
	economy.welcome_back.connect(_on_welcome_back)
	economy.early_gift.connect(_on_early_gift)
	economy.row_completed.connect(_on_row_completed)
	economy.bond_grew.connect(_on_bond_grew)
	for sp in Species.DATA:
		economy.row_caps[sp] = Species.row(sp).get("rarity_max", "epic")
		if Species.row(sp).get("special", false):
			economy.row_variants[sp] = Species.variants(sp)
	economy.fold_old_tiers()
	economy.rare_hour_changed.connect(_on_rare_hour)

	save_note = "from a newer version, not saving" if economy.read_only else ("new" if fresh_economy else "loaded")
	print(start_line())

	toasts = Toasts.new()
	toasts.pool.close_request = close_requested_by_windows   # a note's window lies on top, so Windows asks it, not a critter's
	add_child(toasts)
	toasts.open_collection.connect(func(sp): open_settings("collection", sp))
	toasts.open_page.connect(func(id): open_settings("book", id))
	book_watch.main = self
	add_child(book_watch)
	pairs.seen.connect(book_watch.met)
	updater = Updater.new()
	updater.version = VERSION
	if update_url != "":
		updater.api_url = update_url
		updater.allow_http = update_url.begins_with("http://127.0.0.1")
	add_child(updater)
	updater.changed.connect(_on_update_changed)
	if real_run:
		# The mark that says a real run is going (report.gd): left behind by
		# the run before, that run never reached its end.
		var before := Report.ended_badly(Report.MARK)
		Report.mark(Report.MARK, VERSION)
		marked = true
		var beat := Timer.new()
		beat.wait_time = 60.0
		beat.timeout.connect(func(): Report.mark(Report.MARK, VERSION))
		add_child(beat)
		beat.start()
		if not before.is_empty() and reports_on():
			_crash_check(before)
		elif report_test == "manual":
			get_tree().create_timer(2.5).timeout.connect(func(): open_report("manual"))
	if seconds <= 0.0 and demo == "":
		_after_update(updater.on_launch())
		get_tree().create_timer(20.0).timeout.connect(_auto_update_check)
		var again := Timer.new()
		again.wait_time = 6 * 3600
		again.timeout.connect(_auto_update_check)
		add_child(again)
		again.start()
	if toast_demo:
		_run_toast_demo()
	if not shop_demo.is_empty():
		_run_shop_demo.call_deferred()
	if not look_demo.is_empty():
		_run_look_demo.call_deferred()

	tray = Tray.new()
	tray.native = native
	add_child(tray)
	toasts.beside = tray.covers
	tray.clicked_away.connect(toasts.click_under)
	tray.spawn_pressed.connect(spawn_now)
	tray.pause_pressed.connect(toggle_pause)
	tray.collection_pressed.connect(func(): open_settings("collection"))
	tray.shop_pressed.connect(_to_shop)
	tray.desktop_pressed.connect(toggle_on_desktop)
	tray.call_pressed.connect(func(): open_settings_at("system", "creator"))
	tray.settings_pressed.connect(func(): open_settings("settings"))   # not Home: "I clicked Settings and got Good evening"
	tray.app_pressed.connect(func(): open_settings("home"))
	tray.quit_pressed.connect(quit_app)
	if open_on_start != "":
		# --open=PAGE, or PAGE:SPECIES (the Collection scrolled to a critter,
		# a critter's own page, the Shop dressing it)
		# or the Behaviour Book open at a page (book:pair:sniff)
		open_settings.call_deferred(open_on_start.get_slice(":", 0), open_on_start.trim_prefix(open_on_start.get_slice(":", 0)).trim_prefix(":"))
	if import_on_start != "":
		_start_import.call_deferred()
	if tour_dir != "":
		_tour.call_deferred()
	# The release check's flags (edition_probe.gd says what each promises).
	if redeem_file != "":
		get_tree().create_timer(2.0).timeout.connect(func(): print(EditionProbe.redeem_from(self, redeem_file)))
	if edition_probe:
		get_tree().create_timer(3.0).timeout.connect(func(): print(EditionProbe.probe(self)))
	if not late_sets.is_empty():
		get_tree().create_timer(3.0).timeout.connect(func():
			for kv in late_sets:
				settings.set_value(kv[0], kv[1]))

	add_child(presence)
	presence.went_away.connect(_on_went_away)
	presence.came_back.connect(_on_came_back)
	_apply_all()
	settings.changed.connect(_on_setting)
	for pid in props_flag:
		if not economy.owns(pid):
			if Codes.pack_of(pid) != "" or not economy.sold(pid):
				continue   # a pack's or the full edition's: a flag doesn't put it in the save
			economy.owned.append(pid)
		economy.props_out[pid] = {"x": props_flag[pid], "y": 1.0}
	sync_props()
	booted = true   # the app is built: the tray, the windows, the save

	if demo in ["climb", "climb_down"]:
		# Up the right-hand wall, or down the left, for looking at the climb.
		var d := area.size.x + area.size.y * 0.3 if demo == "climb" else 2.0 * area.size.x + area.size.y * 1.2
		var h = _spawn("perimeter", "walk", Vector2(area.position.x + d, 0))
		h.critter.mode_left = INF
		h.critter.activity = 0.0
		return
	if demo != "":
		var h = _spawn("roam", "walk" if demo == "walk" else "sit", area.get_center() + Vector2(0, 40))
		h.critter.mode_left = INF
		return
	if admin_run != "" and admin != null:
		admin.hold = true
		get_tree().create_timer(1.0).timeout.connect(func(): admin.run(admin_run))
		return
	presence.start()
	if build_film != "":
		# Loaded by path: nothing else needs it.
		var bf: Node = load("res://build_film.gd").new()
		bf.main = self
		add_child(bf)
		bf.start.call_deferred(build_film)
		return
	if dragon_tour != "":
		var tour: Node = load("res://dragon_tour.gd").new()
		tour.main = self
		add_child(tour)
		tour.start.call_deferred(dragon_tour)
		return
	if pair_demo != "":
		_run_pair_demo()
		return
	if break_speed > 0.0:
		_run_break_demo()
		return
	if poke_demo.size() >= 2:
		_run_poke_demo()
		return
	if sheet_dir != "":
		_wear_sheet()
		return
	if stills_dir != "":
		_stills()
		return
	if not cast.is_empty():
		fixed_count = cast.size()
		var line := []
		for i in cast.size():
			var x := area.position.x + area.size.x * (i + 1.0) / (cast.size() + 1.0)
			if cast_gap > 0.0:
				x = area.get_center().x + (i - (cast.size() - 1) * 0.5) * cast_gap * Critter.zoom
			var y := area.end.y - 60.0 * Critter.zoom if cast_y < 0.0 else area.position.y + area.size.y * cast_y
			var h = _spawn("roam", "sit", Vector2(x, y), cast[i])
			h.critter.mode_left = INF
			line.append(h)
		if not cast_hand.is_empty():
			_run_cast_hand(line)
		return
	if fixed_count > 0 or fixed_perimeter > 0:
		for i in maxi(fixed_count, 0):
			_spawn("roam", ["sit", "walk", "walk", "loaf"].pick_random())
		for i in fixed_perimeter:
			_spawn("perimeter", "walk")
		return
	# The first run: the welcome first, then the critters.
	var test_run := seconds > 0.0 and welcome == ""
	if welcome != "" or (not test_run and not settings.value("system.onboarded")):
		_welcome()
		return
	_first_critters()
	_customs_note()
	_founder_note()


func _welcome() -> void:
	# The welcome first, then the critters (a first run, or Start over).
	waiting_welcome = true
	var w := Onboarding.new()
	add_child(w)
	w.finished.connect(func(open_settings_too):
		waiting_welcome = false
		_first_critters()
		_customs_note()
		_founder_note()
		if open_settings_too:
			open_settings("home"))
	w.open(self)
	if welcome == "tour":
		_welcome_tour(w)


func _founder_note() -> void:
	# After the welcome too: everybody coming straight from v2.0 gets that first.
	if edition != null and edition.fresh and edition.founder and seconds == 0.0 and demo == "":
		founder_thanks()


func founder_thanks() -> void:
	# A Founder's first 3.6.0 start (split step 4): once, since edition.json
	# is written on that start and read on every one after.
	toasts.show_note(Icons.line("heart", 40, Color("#C0548A")), "Founder",
		"Thank you for being here early",
		"You had Critter Overlay before it had a paid edition, so the full edition is yours, for good. Everything you had stays, and somebody new is on the way to say hello.")


func _dragon_visit() -> void:
	# Once a second while you are here. The first time this PC has the full
	# edition (a code, or a Founder's first start) the dragon visits, to say
	# thank you (edition.gd; docs/split-build-plan.md, step 7). After that it
	# comes by luck like any Legendary, and with the full edition about a week
	# after it was last here: nobody waits months for what they bought. It
	# waits until it can be seen: not while the welcome is up, critters are
	# hidden or the desktop is full. Kept as come only once it is here, so a
	# quit before that loses nothing.
	if edition == null or edition.path != "user://edition.json" or seconds > 0.0 or fixed_count > 0 or fixed_perimeter > 0:
		return    # a testing or filming run, with saves or critters of its own
	if build_film != "" or dragon_tour != "" or (admin != null and admin.hold):
		return
	edition.here(1.0)
	var thanks: bool = edition.owes_dragon()
	var weekly: bool = edition.dragon_due() and t >= WEEKLY_AFTER and settings.value("world.rarity")   # off: no Legendary comes
	if not (thanks or weekly) or not settings.sp("dragon", "enabled"):
		return
	if waiting_welcome or busy_hidden or _quiet() or hosts.size() >= HARD_MAX:
		return
	dragon_wait -= 1.0
	if dragon_wait > 0.0:
		return
	if send_dragon(thanks):
		edition.dragon_came()


func send_dragon(thanks := true) -> bool:
	# The dragon flies in, for a normal visit. It is a sighting like any other,
	# but takes no banked roll. From the right: its own note comes up there, and
	# test players who had just paid were looking at that while it came in
	# behind them.
	var h = _from_side(false, "dragon", "legendary", dragon_colour)
	dragon_colour = ""
	if h == null:
		return false
	h.stay_left = randf_range(STAY_MIN, STAY_MAX) * stay_scale
	_announce("dragon", "legendary", false, _variant_of(h), "", thanks)
	print("THANK-YOU DRAGON " if thanks else "WEEKLY DRAGON ", _variant_of(h))
	return true


static func dragon_says(brought: int) -> String:
	# On its note, in place of "Your first Legendary", which read as luck. The
	# berries are any first Legendary's, and nobody knew where they came from.
	return "It came to say thank you, and brought you %d berries." % brought if brought > 0 else "It came to say thank you. Take a moment."


func _customs_note() -> void:
	# After v2.0's custom critters have come over (customs.gd carry_over),
	# once, since each comes over only once.
	if customs_back == 0 or seconds > 0.0 or demo != "":
		return
	toasts.show_note(Icons.line("heart", 40, Color("#C0548A")), "From v2.0",
		"Your custom critters are back",
		"%s you made in v2.0 %s here, switched off for now. Turn %s on in Make your own." % [
			"The critter" if customs_back == 1 else "The %d critters" % customs_back,
			"is" if customs_back == 1 else "are", "it" if customs_back == 1 else "them"])


func sync_props() -> void:
	# The showpieces put out in the Shop, standing on the taskbar. A pack's
	# showpiece whose code is gone goes away, and comes back out with it.
	for pid in props.keys():
		if not economy.props_out.has(pid) or not economy.owns(pid):
			props[pid].release_all()
			props[pid].queue_free()
			props.erase(pid)
	for pid in economy.props_out:
		if props.has(pid) or not Prop.PROPS.has(pid) or not economy.owns(pid):
			continue
		var p = Prop.new()
		add_child(p)
		p.setup(self, pid, economy.props_out[pid], Critter.zoom)
		p.moved.connect(func(id, place):
			economy.props_out[id] = place
			economy.save())
		props[pid] = p


func put_out(pid: String, out: bool) -> void:
	if out:
		economy.props_out[pid] = economy.props_out.get(pid, {"x": randf_range(0.15, 0.85), "y": 1.0})
	else:
		economy.props_out.erase(pid)
	economy.save()
	sync_props()


func _economy_path() -> String:
	# The economy save: --save, a throwaway one for a timed test run, or the player's.
	if save_path != "":
		return save_path
	if seconds > 0.0:
		return OS.get_temp_dir().path_join("critter_test_economy.json")
	return "user://economy.json"


static func _beside(esave: String, what: String) -> String:
	# A run with its own economy save keeps its codes and edition beside it,
	# away from the player's.
	if esave == "user://economy.json":
		return "user://%s.json" % what
	return esave.get_basename() + "_%s.json" % what


func _decide_edition() -> void:
	# edition.gd: the first thing a start does once it has read its flags.
	# The player's edition looks at the player's own saves and v2.0's,
	# whatever saves this run uses, so a test run never marks a Founder's PC
	# free. A run with its own economy save looks only at the saves it was
	# given.
	edition = Edition.new()
	var esave := _economy_path()
	edition.path = _beside(esave, "edition")
	if edition.path == "user://edition.json":
		edition.decide(["user://settings.json", esave, "user://codes.json"], ["user://custom", Customs.v2_dir()],
			not _v2_settings().is_empty() or FileAccess.file_exists(_v2_file()), VERSION)   # damaged too, as with v3's
		if edition.steam:
			Edition.mark_steam()
	else:
		var saves := [esave, _beside(esave, "codes")]
		if settings_path != "":
			saves.append(settings_path)
		var dirs := [Customs.dir] if Customs.dir != "user://custom" else []
		if custom_v2_dir != "":
			dirs.append(custom_v2_dir)
		edition.decide(saves, dirs, false, VERSION)


static func _v2_settings() -> Dictionary:
	return Settings.read_v2(_v2_file())


static func _v2_file() -> String:
	# v2.0 kept its settings in %APPDATA%\CritterOverlay\settings.json.
	return OS.get_environment("APPDATA").path_join("CritterOverlay").path_join("settings.json")


const GREET_AFTER := 3.0      # s a new player has to see who came before a note says so
const CLEAR_OF_NOTES := 160.0   # px left of the notes, for the first few steps of one that walks
var greeting = null           # while the first ones come, a new player's notes, kept back: [tier, critter, note]

func _first_critters(new_here := _tell_newcomer()) -> int:
	# They stand clear of the corner where the notes come: one stood on the
	# note about the other. And somebody new saw two dark boxes before any
	# critter (two test players of three), so for them the critters come
	# first, and then one note, about the rarest. Says how many had a note.
	greeting = [] if new_here else null
	if new_here:
		book_watch.hold = GREET_AFTER + Toasts.LIFE * 3.0   # its first page can be the first ear that twitches
	var left := area.position.x + 60.0 * Critter.zoom
	var right := area.end.x - (Toasts.W + Toasts.EDGE + CLEAR_OF_NOTES) * ui_scale
	for i in mini(int(settings.value("focus.start_with")), _max_out()):
		_spawn("roam", ["sit", "walk", "walk", "loaf"].pick_random(), Vector2(randf_range(left, right) if right > left else Host.ANYWHERE, Host.ANYWHERE))
	var kept: Array = greeting if greeting != null else []
	greeting = null
	if not kept.is_empty():
		_greet(kept)
	next_arrival = focus_s + _gather_every()
	next_group = wall_s + _timer_every()
	next_solo = (wall_s if settings.value("focus.mode") == "timer" else focus_s) + _solo_every()
	return kept.size()


func _greet(kept: Array) -> void:
	await get_tree().create_timer(GREET_AFTER).timeout
	var best = null
	for k in kept:
		if is_instance_valid(k[1]) and k[1].state != "popping" and (best == null or Economy.TIERS.find(k[0]) > Economy.TIERS.find(best[0])):
			best = k
	if best != null and not _quiet():
		best[2].call()


func _welcome_tour(w: Window) -> void:
	# --welcome-tour: each step saved for checking by eye.
	for i in 4:
		w._go(i)
		await get_tree().create_timer(1.0).timeout
		w.get_texture().get_image().save_png(welcome_dir.path_join("welcome-%d.png" % i))
	w.startup = is_startup()   # leave the real startup entry as it is
	w._done(false)
	await get_tree().create_timer(1.0).timeout
	print("WELCOME closed: onboarded ", settings.value("system.onboarded"), ", critters out ", hosts.size())
	print("TOUR done")
	_quit(0)


func _spawn(kind: String, start_mode: String, at := Vector2(-1, -1), sp := "", keep_tier := "", version := "", variant := ""):
	# Every visitor rolls its rarity, with the session's luck, before it is
	# made: a Rare or Epic is a different version of the species, and a
	# Legendary is a special visitor. It goes in the Collection; a visit lasts
	# a while, then it leaves. A critter redrawn at a new size keeps its tier.
	var tier := keep_tier
	var bonus := false
	var rolled := false
	# A treat calls its critter to the desk (Shop > Treats): not one walking the
	# edges, and no homemade one comes in its place.
	var treat: String = economy.next_treat(_can_call) if sp == "" and keep_tier == "" and kind == "roam" and economy != null and demo == "" and not species_fixed else ""
	if treat != "":
		sp = treat
	var asked := sp
	var custom := Customs.is_custom(sp)
	if custom and tier == "":
		tier = "common"   # a homemade critter never rolls
	if tier == "" and economy != null and demo == "":
		var r: Array = _roll_visitor(sp)
		sp = r[0]
		tier = r[1]
		bonus = r[2]
		rolled = true
		custom = Customs.is_custom(sp)   # --species=custom:<id>
		if treat != "" and sp == treat:   # a Legendary visitor may come instead: the treat is for the next one
			economy.treat_came(treat)
		# A Common may be a homemade critter instead; a rarer roll never is.
		if asked == "" and tier == "common" and not species_fixed and sp != "":
			var c := Customs.pick(_species_weight(), Settings.VISITS, economy.rng)
			if c != "":
				sp = c
				custom = true
	elif sp == "":
		sp = _pick_species()
	if sp == "":
		return null   # every species is switched off
	if force_tier != "" and not custom:
		tier = force_tier
	if version == "" and tier != "":
		version = Species.version_for(sp, tier)
	if version == "-":
		version = ""   # the Admin page asking for the Common look at any tier
	if variant == "" and variant_flag in Species.variants(sp):
		variant = variant_flag
	var h = Host.new()
	h.version = version
	h.variant = variant
	add_child(h)
	h.setup(self, sp, Critter.zoom, kind, start_mode, at)
	h.gone.connect(_on_gone)
	book_watch.watch(h)
	hosts.append(h)
	_personalise(h)
	h.critter.wear(dress_flag.get(sp, wear_flag) if not wear_flag.is_empty() or dress_flag.has(sp) else economy.outfit(sp), economy.dyed.get(sp, {}))
	if tier != "":
		h.tier = tier
	if rolled and custom:
		Customs.record_visit(sp)   # its own count: no Collection key, no berries, no presents
	elif rolled:
		_announce(sp, h.tier, bonus and force_tier == "", _variant_of(h), h.critter.version)
		if sp == "dragon" and edition != null and not busy_hidden and not presence.away:
			edition.dragon_seen()   # by luck, and to be seen: the weekly one waits a week from here
		_maybe_bring(h)
		if fixed_count <= 0 and fixed_perimeter <= 0:
			h.stay_left = randf_range(STAY_MIN, STAY_MAX) * stay_scale
	_trail_for(h)
	if paused or busy_hidden:
		h.show_window(false)   # arrives parked; _show_critters brings it out
		h.process_mode = Node.PROCESS_MODE_DISABLED
	return h


func _roll_visitor(sp: String) -> Array:
	# [species, tier, whether it was the day's first-visitor bonus]. Rarity
	# first (game design rules, docs/v3-launch-plan.md): focus time banks
	# rolls, an arrival takes one if there is one, and a paid Spawn now always
	# rolls; without a roll it comes as a Common. Then the species (see
	# economy.pick_species). Everyday species top out at Epic; a Legendary
	# roll brings a special visitor instead, unless a species was asked for.
	var tier := "common"
	var bonus := false
	if sp != "" and Species.full_only(sp) and not full():
		sp = ""           # free never meets a full-only kind, even one asked for (step 5)
	var paid := _paid_spawn
	_paid_spawn = false
	if settings.value("world.rarity") and (paid or economy.take_roll()):
		var roll: Array = economy.roll_arrival("legendary", "common", _charm_luck())
		tier = roll[0]
		bonus = roll[1]
	if sp == "":
		sp = _pick_species(tier)
	if sp == "":
		return ["", "", false]
	if Species.is_special(sp):
		return [sp, "legendary", false]
	if tier == "legendary" and not species_fixed:
		var special := _pick_special()
		if special != "":
			return [special, "legendary", bonus]
	var row: Dictionary = settings.species(sp)
	var top: String = Species.row(sp).get("rarity_max", "epic")
	if Economy.TIERS.find(row.tier_max) >= 0 and Economy.TIERS.find(row.tier_max) < Economy.TIERS.find(top):
		top = row.tier_max
	if Economy.TIERS.find(tier) > Economy.TIERS.find(top):
		tier = top
	if Economy.TIERS.find(tier) < Economy.TIERS.find(row.tier_min):
		tier = row.tier_min
	return [sp, tier, bonus]


func _charm_luck() -> float:
	# A lucky charm worn by any critter: 1.5x luck on every roll, counted
	# once however many wear one.
	var best := 1.0
	for sp in economy.worn:
		best = maxf(best, Wear.luck_mult(economy.worn[sp]))
	return best


func _pick_special() -> String:
	var pool := Species.meetable(Species.DATA.keys().filter(func(s): return Species.is_special(s) and settings.sp(s, "enabled")), full())
	return pool.pick_random() if not pool.is_empty() else ""


func _on_gift(index: int, berries: int, item: String) -> void:
	# The focus gifts at 25, 50, 90 and 150 minutes (economy design).
	print("GIFT ", index, " +", berries, " ", item)
	var mins: int = Economy.GIFTS[index][0]
	var sub := "%d berries" % berries + (", and %s." % UI.a(Wear.item_name(item).to_lower()) if item != "" else ".")
	note_when_free(func(): toasts.show_note(Icons.berry(40), "A gift", "%d minutes at your desk" % mins, sub, "", _to_shop))


func _on_early_gift(index: int, berries: int) -> void:
	# A new player's first berries for the Shop (Economy.EARLY_GIFTS, D32).
	print("EARLY GIFT ", index, " +", berries)
	var lines := ["Your first 20 minutes", "Your first hour", "A second day with your critters", "A third day with your critters"]
	note_when_free(func(): toasts.show_note(Icons.berry(40), "A gift", lines[index] if index < lines.size() else "A gift",
		"%s berries. Click here to spend them in the Shop." % SettingsWindow._thousands(berries), "", _to_shop), false, true)


func _to_shop() -> void:
	open_settings("shop")


func _on_tail_nip(p) -> void:
	book_watch.moments(p, p.a, p.b)   # at the bite, as its berries are: the ring may yet be cut short
	# Two dragons in their ring, and one nipped the other's tail (dragon_pairs.gd): very rare.
	var berries: int = economy.tail_nip()
	print("TAIL NIP +", berries)
	if _quiet() or toasts == null:
		return
	toasts.show_note(Icons.berry(40), "A tail nip!", "One dragon nipped the other's tail",
		"%d berries for seeing it." % berries)


func _on_welcome_back(berries: int) -> void:
	print("WELCOME BACK +", berries)
	if _quiet() or toasts == null:
		return
	toasts.show_note(Icons.berry(40), "Welcome back", "The critters found something", "%d berries while you were away." % berries, "", _to_shop)


func _on_row_completed(sp: String, berries: int) -> void:
	print("ROW ", sp, " +", berries)
	var name := Collection.species_name(sp).to_lower()
	note_when_free(func(): toasts.show_note(Icons.line("star", 40, Color("#D9961A")), "Collection", "Every %s met" % name,
		"%d berries, and a gold frame for its card." % berries, "#E3A72F"))


func _on_bond_grew(sp: String, level: int) -> void:
	print("BOND ", sp, " ", level)
	if _quiet() or toasts == null:
		return
	var who := "Your %ss like you" % Collection.species_name(sp).to_lower()
	var what := "They say hello when your pointer comes near." if level == 1 else "One curls up beside your pointer when it rests."
	if Customs.is_custom(sp):   # one of your own goes by its name
		who = "%s likes you" % Customs.all.get(sp, {}).get("name", "It")
		what = "It says hello when your pointer comes near." if level == 1 else "It curls up beside your pointer when it rests."
	toasts.show_note(Icons.line("heart", 40, Color("#E07BA0")), "Bond", who, what, "#F590B4")


var _pointer_last := Vector2.ZERO
var _pointer_still := 0.0
var _snuggler = null


func _bond_tick() -> void:
	# Once a second. Level 1: a bonded critter near the pointer says hello.
	# Level 2: when the pointer rests, one walks over and curls up by it.
	var m := _pointer()
	var moved := m.distance_to(_pointer_last) > 6.0
	_pointer_last = m
	_pointer_still = 0.0 if moved else _pointer_still + 1.0
	if moved and _snuggler != null:
		if is_instance_valid(_snuggler):
			_snuggler.cancel_nap()
			_snuggler.critter.wake_up()
		_snuggler = null
	for h in hosts:
		if h.state != "live" or h.kind != "roam" or economy.bond_level(h.species) < 1:
			continue
		var k = h.critter
		if moved and h.feet_on_screen().distance_to(m) < 170.0 * Critter.zoom and k.can_start_behaviour() and not k.on_cooldown("hello"):
			k.cooldowns["hello"] = Behaviours.REGISTRY["hello"]["cool"]
			k.start_behaviour("hello", evaluator.duration_of("hello"))
	if _pointer_still >= 5.0 and _snuggler == null:
		var best = null
		var best_d := INF
		for h in hosts:
			if h.state == "live" and h.kind == "roam" and economy.bond_level(h.species) >= 2 and h.critter.can_start_behaviour():
				var d: float = h.feet_on_screen().distance_to(m)
				if d < best_d and d < 700.0 * Critter.zoom:
					best_d = d
					best = h
		if best != null:
			_snuggler = best
			best.nap_goal = Vector2(m.x + 50.0 * Critter.zoom, clampf(m.y + 60.0 * Critter.zoom, area.position.y + 200.0, area.end.y))


func _pointer() -> Vector2:
	if Host.hand != Vector2.INF:
		return Host.hand
	if fake_pointer and not hosts.is_empty():
		if t < 8.0:
			return hosts[0].feet_on_screen() + Vector2(cos(t * 3.0), sin(t * 3.0)) * 60.0 - Vector2(0, 60)
		return Vector2(area.get_center().x, area.end.y - 120.0)
	return Vector2(DisplayServer.mouse_get_position())


func note_play(sp: String) -> void:
	# A click to pop is play: a little bond.
	economy.add_bond(sp, 1)


func _maybe_bring(h) -> void:
	# Now and then a visitor arrives wearing a present; one not yet owned is
	# a free gift (wear.gd BRING_CHANCE).
	var item: String = economy.roll_brought_item(h.tier, h.species)
	if item == "":
		return
	var outfit: Array = economy.outfit(h.species).filter(func(x): return Wear.slot(x) != Wear.slot(item))
	h.critter.wear(outfit + [item], economy.dyed.get(h.species, {}))
	var got_it: bool = economy.receive_brought(item)
	if got_it:
		economy.add_bond(h.species, 2)
	if got_it:
		var who := Collection.a_critter(h.species, h.tier, h.critter.version)   # "a Calico kitten"
		var from := [h.species, h.tier, h.critter.version, _variant_of(h)]      # it may have gone by then
		note_when_free(func(): toasts.show_sighting(from[0], from[1], "A present", "%s brought you something" % (who[0].to_upper() + who.substr(1)),
			"The %s is yours. Find it in the Shop." % Wear.item_name(item).to_lower(), from[2], from[3]))
	print("BROUGHT ", h.species, " ", h.tier, " ", item)


func _personalise(h) -> void:
	# The species' Speed and Activity, the hour's pace, everyone's Opacity,
	# and the trail.
	var row: Dictionary = settings.species(h.species)
	var k = h.critter
	if not k.has_meta("base_cruise"):
		k.set_meta("base_cruise", k.cruise)
	k.cruise = k.get_meta("base_cruise") * Settings.SPEEDS[int(row.speed)]
	k.cruise *= pace
	k.activity = Settings.ACTIVITY[int(row.activity)]
	h.set_opacity(float(settings.value("critters.opacity")) / 100.0)
	_trail_for(h)


func _trail_for(h) -> void:
	# The species' chosen trail, in its own colours; otherwise, with rarity
	# tiers on, its tier's trail in the tier's colours (v2.0). None with
	# Animation detail set to Simple.
	var style: String = settings.sp(h.species, "trail")
	var palette: Array = Species.row(h.species)["pop"]
	if style == "none" and settings.value("world.rarity") and Trail.TIER_TRAIL.has(h.tier):
		style = Trail.TIER_TRAIL[h.tier]
		palette = Trail.TIER_COLOURS[h.tier]
	if settings.value("system.detail") == "simple":
		style = "none"
	h.set_trail(style, palette)


func _pick_species(tier := "common") -> String:
	# A built species that is switched on, unless one was asked for. A Common
	# follows how often each visits (Settings > Critters); a Rare or better
	# is any of them, evenly (economy.pick_species). "" when none are on.
	if species_fixed and not Species.meetable([species], full()).is_empty():
		return species
	return economy.pick_species(tier, economy.new_faces(_species_weights()))


func _can_call(sp: String) -> bool:
	return Species.has(sp) and settings.sp(sp, "enabled") and not Species.meetable([sp], full()).is_empty()


func _species_weights() -> Dictionary:
	# How often each switched-on everyday species visits (Settings > Critters).
	var weights := {}
	for sp in Species.meetable(Species.DATA.keys(), full()):
		if not Species.row(sp).get("special", false) and settings.sp(sp, "enabled"):
			weights[sp] = Settings.VISITS[int(settings.sp(sp, "visits"))]
	return weights


func _species_weight() -> float:
	var total := 0.0
	for w in _species_weights().values():
		total += float(w)
	return total


func _on_gone(h) -> void:
	hosts.erase(h)
	if h.has_vsync:
		_hand_on_vsync()
	if hosts.is_empty() and not coming_back and empties_told < 2 and not presence.away and _tell_newcomer():
		empties_told += 1
		_next_sooner()
		tell_empty()


const EMPTY_FOR := 60.0       # s of focus that a new player's empty desk stays empty

func _next_sooner() -> void:
	# Ten minutes of nothing is where every test player gave up. So in a
	# player's first hour, the first two times the desk empties, the next
	# visitor comes in a minute. The time is borrowed, and paid back over a few
	# visits (_arrivals), so in the end nobody meets more critters or earns
	# more for it, and no wait is more than five minutes longer. Not by the
	# very next wait: "1 min" and then "16 min" was the reason all three test
	# players gave for wandering off.
	var early := next_arrival - focus_s - EMPTY_FOR
	if early > 0.0 and gather_flag <= 0.0 and settings.value("focus.mode") != "timer":
		next_arrival -= early
		borrowed += early
		just_borrowed = true


const ASIDE_AFTER := 0.4      # s the pointer is in the app's own window before critters make way
const ASIDE_FOR := 1.5        # and s it is out of it before they come back
var aside_in := 0.0
var aside_out := 0.0

func _make_way(delta: float) -> void:
	# Critters keep out of the app's own window while the player is busy in it
	# (host.gd "Out of the way"). Not on the Admin page, which is for looking
	# at critters, nor when they are behind every window anyway.
	var busy := Rect2()
	if not presence.away and not on_desktop:
		var m := Vector2(DisplayServer.mouse_get_position())
		for w in [studio_win, settings_win]:
			if _on_screen(w) and w.has_focus() and w.get("page") != "admin" and Rect2(w.position, w.size).has_point(m):
				busy = Rect2(w.position, w.size)
	if busy.has_area():
		aside_in += delta
		aside_out = 0.0
		if aside_in < ASIDE_AFTER:
			return
	else:
		aside_out += delta
		if aside_out < ASIDE_FOR:
			return
		aside_in = 0.0
	for h in hosts:
		h.keep_clear(busy)


func _hand_on_vsync() -> void:
	# The window that paced the frame has gone: the next critter's does it,
	# or the next one to arrive.
	vsync_taken = false
	for o in hosts:
		if is_instance_valid(o) and o.win != null:
			o.has_vsync = true
			vsync_taken = true
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED, o.win.get_window_id())
			WinPool.draw(o.win, true)   # a parked one too: it paces the frame now
			return


func _pace_frames() -> void:
	# Each critter window is drawn and presented every frame, so CPU follows
	# the frame rate. Critters run at 30 fps: on Intel Iris Xe, 8 of them took
	# 41% of a core at 60 and 22% at 30 (developer's decision, 2026-10-21,
	# docs/v3-launch-plan.md Phase 5). Nothing on screen (paused, hidden for a
	# full-screen app, or nobody out) needs only enough for the tray and the
	# shortcuts; everyone asleep needs only the slow breathing (10 fps). Any of
	# the app's own windows open: full speed, so they feel smooth (asked every
	# frame, and at once when Settings, the Studio or a report opens). At 5 fps the
	# deltas add up to real time only because project.godot runs 10 physics
	# ticks a second, not 60 (see delta_test.gd).
	var ui_open: bool = waiting_welcome or prop_dragging or _on_screen(settings_win) or _on_screen(studio_win) or _on_screen(report_win) \
		or (tray != null and tray.panel != null and tray.panel.visible) or (toasts != null and not toasts.toasts.is_empty())
	var cap := 0 if ui_open else 30
	if not ui_open and (paused or busy_hidden or hosts.is_empty()):
		cap = 5
	elif not ui_open and presence != null and presence.away:
		cap = 10
	if Engine.max_fps != cap:
		Engine.max_fps = cap


static func _on_screen(w: Window) -> bool:
	# Open and not minimised: one sitting in the taskbar needs no frames.
	return w != null and w.visible and w.mode != Window.MODE_MINIMIZED


func _arrive() -> void:
	if hosts.size() >= HARD_MAX:
		# Whoever asks. Coming back from a long break did not check: in timer
		# mode groups keep arriving while you are away, up to the limit, and
		# the welcome-back arrivals then went over it.
		return
	arrivals += 1
	_walk_in()


func _walk_in(sp := "", tier := ""):
	# A newcomer: a roamer walks in from a side. Any visitor, or this one.
	return _from_side(randf() < 0.5, sp, tier)


func _from_side(from_left: bool, sp := "", tier := "", variant := ""):
	# From the right, above the notes: a new friend walked in behind the note
	# that said it had arrived.
	var x := area.position.x - 80.0 if from_left else area.end.x + 80.0
	var high := area.position.y + 260.0
	var low := area.end.y if from_left else maxf(high, area.end.y - 320.0 * ui_scale)
	var h = _spawn("roam", "walk", Vector2(x, randf_range(high, low)), sp, tier, "", variant)
	if h == null:
		return null
	var k = h.critter
	if k.has_method("make_entrance") and k.make_entrance():
		return   # the unicorn comes its own way (arrival.gd)
	k.facing = 1 if from_left else -1
	k.want_facing = k.facing
	if "face_shown" in k:
		k.face_shown = k.facing       # a drawn critter (drawn.gd): the picture too
	k.vx = k.facing * k.cruise
	k.entering = true
	k.mode_left = 6.0 + randf() * 4.0
	return h


func kittens() -> Array:
	# The critters free to act: not held, thrown or popping.
	var out := []
	for h in hosts:
		if h.state == "live":
			out.append(h.critter)
	return out


# --- Sound --------------------------------------------------------------------

func _load_sound(species: String) -> void:
	var st := load_sound(species)
	if st != null:
		sounds[species] = st


static func load_sound(name: String) -> AudioStream:
	# A cast sound: its takes (sounds/<name>_1.wav, _2, ...) in a randomizer
	# that picks one and nudges its pitch and level each play, so a row of
	# pops doesn't repeat (made by design/sounds/make_sounds.py). Through the
	# resource loader: an exported build has only the imported sound, not the
	# .wav, so a file check found nothing and every installed copy was silent
	# (developer's PC, 2026-10-26).
	var r := AudioStreamRandomizer.new()
	r.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
	r.random_pitch = POP_PITCH
	r.random_volume_offset_db = POP_VOLUME_DB
	var n := 1
	while ResourceLoader.exists("res://sounds/%s_%d.wav" % [name, n]):
		r.add_stream(-1, load("res://sounds/%s_%d.wav" % [name, n]))
		n += 1
	return r if r.streams_count > 0 else null


func play_sound(sound: String, sp := "") -> void:
	# Pops and throws: off with Settings > Sound > Pop sounds, or the species' own switch.
	if not settings.value("sound.pops") or (sp != "" and not settings.sp(sp, "sound")):
		return
	_play(sound)


func _apply_audio_device() -> void:
	# Settings > Sound > Play through: a named output, or Windows' default
	# (also when the named one has been unplugged).
	var want: String = settings.value("sound.device")
	AudioServer.output_device = want if want in AudioServer.get_output_device_list() else "Default"


func audio_line() -> String:
	return "Audio %s at %d Hz | %d sounds loaded | playing through %s | outputs: %s" % [AudioServer.get_driver_name(), int(AudioServer.get_mix_rate()),
		sounds.size(), AudioServer.output_device, ", ".join(AudioServer.get_output_device_list())]


func preview_sound(sp: String) -> void:
	# The play buttons in Settings: always heard, at the set volume.
	_play(Species.row(sp)["sound"])


func _play(sound: String) -> void:
	if not sounds.has(sound) and Customs.is_custom(sound):
		var own := Customs.sound_stream(sound)   # a homemade critter's own (plan B5)
		if own == null:
			return
		player.stream = own
		player.volume_db = linear_to_db(maxf(float(settings.value("sound.volume")) / 100.0, 0.0001))
		player.play()
		return
	if sounds.has(sound):
		player.stream = sounds[sound]
		player.volume_db = linear_to_db(maxf(float(settings.value("sound.volume")) / 100.0, 0.0001))
		player.play()


# --- Presence -------------------------------------------------------------------

func _on_went_away() -> void:
	# Settle down over the next few seconds, not all at once. Roamers near a
	# showpiece with room walk over and curl up in it.
	# Not a break yet while the welcome is up: whoever left it open came back
	# to "Welcome back", before the first critter had ever come.
	if economy != null and not waiting_welcome:
		economy.went_away()
	queued.clear()
	var sent := {}
	for h in hosts:
		if h.kind != "roam" or h.state != "live" or not h.critter.beds:
			continue
		var best = null
		var best_d := INF
		for pid in props:
			var p = props[pid]
			var spot: int = p.free_spot()
			if spot < 0:
				continue
			var d: float = absf(p.spot_feet(spot).x - h.critter.position.x)
			if d < best_d:
				best_d = d
				best = p
		if best != null:
			var spot: int = best.free_spot()
			best.sleepers[spot] = h   # held while it walks over
			h.go_nap_at(best, spot)
			sent[h] = true
	for h in hosts:
		if h.state == "live" and not sent.has(h):
			queued.append([h.critter, randf_range(0.0, 6.0), "sleep"])


func _on_came_back() -> void:
	_since_back = 0.0
	if economy != null:
		economy.came_back(presence.idle_before)
	queued.clear()
	for h in hosts:
		h.cancel_nap()
	for pid in props:
		props[pid].release_all()
	for k in kittens():
		queued.append([k, randf_range(0.3, 2.5), "wake"])
	if tidied:
		# Everyone went home during the break: gather again.
		tidied = false
		for i in mini(int(settings.value("focus.start_with")), _max_out()):
			_arrive()
		next_arrival = focus_s + _gather_every()
		borrowed = 0.0


func _run_queue(delta: float) -> void:
	for q in queued:
		q[1] -= delta
		if q[1] <= 0.0 and is_instance_valid(q[0]):
			if q[2] == "sleep":
				q[0].go_to_sleep()
			else:
				q[0].wake_up()
	queued = queued.filter(func(q): return q[1] > 0.0 and is_instance_valid(q[0]))


# --- Frame ----------------------------------------------------------------------

func _process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	if film_dir != "":
		_film()
	delta = minf(delta, Economy.MAX_TICK_S)   # after a sleep or a stall, not hours at once
	t += delta
	if Host.hand != Vector2.INF:
		Host.hand_t += delta   # the pretend pointer's clock (filming)
	if on_desktop:
		pin_check -= delta
		if pin_check <= 0.0:
			pin_check = 0.25
			_pin()

	if demo != "":
		_run_demo(delta)
	else:
		_run_queue(delta)
		economy.tick(delta, not presence.away)
		if fixed_count <= 0 and fixed_perimeter <= 0 and build_film == "" and dragon_tour == "":
			_arrivals(delta)
		_tell_waiting(delta)
		tod_in -= delta
		if tod_in <= 0.0:
			tod_in = 30.0
			_time_of_day()
		custom_sweep -= delta
		if custom_sweep <= 0.0:
			custom_sweep = 10.0
			Customs.sweep(Time.get_ticks_msec() / 1000.0)   # homemade textures none has drawn for a minute
			DragonArt.sweep(Time.get_ticks_msec() / 1000.0)   # and the dragon's clips
			if ResourceLoader.has_cached("res://critters/drawn.gd"):      # and the drawn critters', once there has been one
				load("res://critters/drawn.gd").sweep(Time.get_ticks_msec() / 1000.0)
		# The cast's, about 5 MB for each look (34 of them), was kept from its
		# first visit on, unless Settings was opened and closed. Every ten
		# minutes: one that comes back after that is drawn again, about 20 ms.
		cast_sweep -= delta
		if cast_sweep <= 0.0:
			cast_sweep = 600.0
			Critter.trim_art()
			Critter.trim_wear()
		var acting: bool = not presence.away and not paused and not busy_hidden
		if acting:
			evaluator.tick(delta, kittens(), maxf(presence.sleep_bias(), night_sleep))
		pairs.frequency = evaluator.frequency
		pairs.tick(delta, hosts, Critter.zoom, settings.value("world.pairs") and acting and break_speed <= 0.0 and poke_demo.is_empty() and cast_hand.is_empty())
		if native != null:
			if native.poll_hotkey() == 1:
				toggle_pause()
			if native.poll_hotkey_slot(1) == 1:
				spawn_now()
		screen_check -= delta
		if screen_check <= 0.0:
			screen_check = 2.0
			_check_screen()
		# Every frame, not once a second: one of the app's own windows (the
		# tray panel, a note, Settings brought back from the taskbar) gets
		# full speed on the frame after it opens. It used to draw at the
		# resting rate, 5 to 30 frames a second, for up to a second first.
		_pace_frames()
		busy_check -= delta
		if busy_check <= 0.0:
			busy_check = 1.0
			_check_busy()
			if not presence.away and not paused:
				_bond_tick()
				_dragon_visit()
		tray_in -= delta
		if tray_in <= 0.0:
			tray_in = TRAY_EVERY
			_update_tray()
			if only_copy and SecondLaunch.asked():
				_second_launch()

	if not paused and not busy_hidden:
		_make_way(delta)
		for h in hosts.duplicate():
			h.release_if_up()
			h.tick(delta)
		_bumps()
		if throw_demo > 0.0 and t > 1.5 and hosts.size() >= 2 and hosts[0].state == "live":
			var a = hosts[0]
			a.foot = a.feet_on_screen()
			a.launch((hosts[1].body_centre() - a.body_centre()).normalized() * throw_demo)
			print("THROWN ", a.state)
			throw_demo = 0.0
	if report_path != "":
		# Timings only for the report: kept every frame, they would grow
		# for as long as the app runs.
		process_ms.append((Time.get_ticks_usec() - t0) / 1000.0)
		fps.append(Engine.get_frames_per_second())
		frame_gaps.append(delta * 1000.0)
		live_timer -= delta
		if live_timer <= 0.0:
			live_timer = 0.5
			_write_live()
	if grab_path != "" and not toast_demo and t >= grab_next and not hosts.is_empty():
		_grab()
	if seconds > 0.0 and t >= seconds:
		_write_report()
		_quit(0)


func _run_demo(delta: float) -> void:
	if hosts.is_empty():
		return
	var k = hosts[0].critter
	match demo:
		"walk", "sit":
			k.mode_left = INF
			return
		"loaf":
			if not k.is_napping():
				k.go_to_sleep()
			return
	if Behaviours.REGISTRY.has(demo) and k.can_do(demo) and k.can_start_behaviour():
		demo_wait -= delta
		if demo_wait <= 0.0:
			demo_wait = 1.2 if Behaviours.REGISTRY[demo]["dur"][1] < 2.0 else 0.6
			k.start_behaviour(demo, evaluator.duration_of(demo))
	if k.mode == "sit":
		k.mode_left = INF   # stay sitting between repeats


func _film() -> void:
	# --film: runs before anything moves this frame, so each window's place
	# matches the picture it last drew. One JSON line per frame; the first line
	# gives the primary screen and the critters' area for the backdrop.
	if film_log == null:
		DirAccess.make_dir_recursive_absolute(film_dir)
		film_log = FileAccess.open(film_dir.path_join("frames.jsonl"), FileAccess.WRITE)
		film_log.store_line(JSON.stringify({
			"screen": [screen_rect.position.x, screen_rect.position.y, screen_rect.size.x, screen_rect.size.y],
			"area": [area.position.x, area.position.y, area.size.x, area.size.y]}))
	# Each critter also carries what it is doing, so the compose script can
	# time effects and sounds to the moment a move or a pair begins.
	var wins := []
	if build_film != "" and studio_win != null and studio_win.visible:
		wins.append([studio_win, {"ui": "studio"}])   # the critters are always on top of it
	if (open_on_start != "" or not shop_demo.is_empty()) and settings_win != null and settings_win.visible:
		wins.append([settings_win, {"ui": "settings"}])   # filmed when opened on a page (--open)
	for p in props.values():
		wins.append([p.win, {}])   # showpieces behind the critters
	for h in hosts:
		wins.append([h.win, {"id": h.get_instance_id(), "sp": h.species, "tier": h.tier,
			"mode": h.critter.mode, "act": h.critter.act, "state": h.state}])
	if build_film != "" or toast_demo or pair_demo != "":   # and the Behaviour Book's note about the scene
		for o in toasts.toasts:
			wins.append([o.win, {"ui": "toast"}])
	var shots := []
	for e in wins:
		var w: Window = e[0]
		if not is_instance_valid(w) or not w.visible:
			continue
		# Every film_every frames (a sped-up build needs no more): between
		# them a window's line names the picture it last saved.
		var last: Array = _film_last.get(w.get_instance_id(), [])
		var png := "%05d-%02d.png" % [film_frame, shots.size()]
		if film_frame % film_every == 0 or last.is_empty() or last[1] != w.size:
			w.get_texture().get_image().save_png(film_dir.path_join(png))
			_film_last[w.get_instance_id()] = [png, w.size]
		else:
			png = last[0]
		var shot: Dictionary = e[1].duplicate()
		shot.merge({"png": png, "x": w.position.x, "y": w.position.y})
		shots.append(shot)
	var paired := []
	for p in pairs.active:
		paired.append({"name": p.name, "stage": p.stage, "a": p.a.get_instance_id(), "b": p.b.get_instance_id()})
	var line := {"t": t, "wins": shots, "pairs": paired}
	if Host.hand != Vector2.INF:   # the pretend pointer, for edit.py to draw
		line["cursor"] = [snappedf(Host.hand.x, 0.1), snappedf(Host.hand.y, 0.1), Host.hand_down]
	line.merge(film_extra)
	film_extra.erase("mark")   # a mark is on one line only
	film_log.store_line(JSON.stringify(line))
	film_log.flush()   # _quit ends the process without tearing down
	film_frame += 1


func _grab() -> void:
	var img: Image = hosts[0].win.get_texture().get_image()
	if "%d" in grab_path:
		img.save_png(grab_path % grab_count)
		grab_count += 1
		grab_next = t + 1.0 / grab_fps if grab_count < grab_frames else INF
	else:
		img.save_png(grab_path)
		grab_next = INF


# --- Rarity notes ---------------------------------------------------------------

func _quiet() -> bool:
	# No toasts while paused, or while a full-screen app, game or
	# presentation has the screen.
	return paused or screen_busy


static func _variant_of(h) -> String:
	# A Legendary visitor's colour: the critter's own, which it may have
	# picked for itself. "" for everyone else.
	return str(h.critter.get("variant")) if "variant" in h.critter else ""


func _announce(sp: String, tier: String, bonus: bool, variant := "", version := "", thanks := false) -> void:
	# Records the sighting, then shows a toast if it is rare enough. The
	# toast shows the critter that came: its version and its colour. `thanks`:
	# the dragon that comes after paying, which says so.
	var had_legendary := false
	for key in economy.collection:
		if key.ends_with(":legendary"):
			had_legendary = true
	var had: int = economy.lifetime_berries
	var first: bool = economy.record_sighting(sp, tier, variant)
	if first or tier in Economy.LUCKY:
		# Now, not at the minute's save: when Windows shuts down it ends the app
		# with no chance to save, and a first panda was gone again (2026-12-26).
		economy.save()
	var notes: String = settings.value("world.notes")
	# Rare and up, and the first time you meet an everyday critter: they
	# joined the Collection without a word.
	var meeting: bool = first and notes == "rare"
	if notes == "off" or (Economy.TIERS.find(tier) < Economy.TIERS.find(notes) and not meeting) or _quiet():
		return
	var text := sighting_text(sp, tier, first, bonus, had_legendary,
		economy.collection.get("%s:%s" % [sp, tier], {}).get("count", 1), economy.odds, version)
	if thanks:
		text[2] = dragon_says(economy.lifetime_berries - had)
	var tell := func(): toasts.show_sighting(sp, tier, text[0], text[1], text[2], version, variant)
	if greeting != null:
		greeting.append([tier, hosts[-1], tell])
	elif tier == "legendary":
		tell.call()   # once in weeks: at once
	else:
		note_when_free(func():
			if not _out(sp, tier, version):   # it has gone home by now: only a first meeting is still news
				if not first:
					return
				text[1] = text[1].replace("has arrived", "came by")
			tell.call(), true)


func _out(sp: String, tier: String, version: String) -> bool:
	return hosts.any(func(h): return h.species == sp and h.tier == tier and h.critter.version == version and h.state != "popping" and not h.leaving)


static func sighting_text(sp: String, tier: String, first: bool, bonus: bool, had_legendary: bool, count: int, odds := Economy.BASE_ODDS, version := "") -> Array:
	# [kicker, title, line] for a sighting toast. The critter goes by its own
	# name (collection.gd critter_name): "A Calico kitten has arrived".
	var low := Collection.species_name(sp).to_lower()
	var tier_name := tier.capitalize()
	var a := Collection.a_critter(sp, tier, version)   # "a Calico kitten"
	var who: String = a.split(" ", true, 1)[1]         # "Calico kitten"
	var title := "A Legendary %s" % low if tier == "legendary" else "%s has arrived" % (a[0].to_upper() + a.substr(1))
	var line := ""
	if bonus:
		line = "The first visitor of each day is always Rare or better."
	elif tier == "legendary" and not had_legendary:
		line = "Your first Legendary. Take a moment."
	elif first:
		line = "Your first %s. Added to your Collection." % who
	elif tier == "legendary":
		line = "Seen once before." if count == 2 else "Seen %d times before." % (count - 1)
	else:
		line = "Only about 1 in %d critters is %s." % [int(round(1.0 / maxf(odds[tier], 0.00001))), tier_name]
	return ["New friend" if tier == "common" else tier_name, title, line]


func _on_rare_hour(on: bool) -> void:
	_update_tray()
	if on:
		note_when_free(func():
			if economy.in_rare_hour():   # or it is over by now
				toasts.show_rare_hour(economy.rare_hour_ends(), economy.rare_hour_boost))


# --- Notes that can wait -----------------------------------------------------------
# Three test players of three, writing a report, had a gift and a page of the
# Behaviour Book slide in over the line they were typing: "worth stopping
# for? no". Held until the hands had been still for three seconds, they came at
# the worst moment instead, for three more of three: "stopping typing isn't
# stopping work. Thinking is the work". After half a minute it came while
# three more were reading: "Reading is work". Still hands say nothing, so a
# note that answers nothing the player did waits until they open the app's own
# window, or come back from a break. They come one at a time and never two in
# a row.

const NOTE_GAP := 60.0     # s between two of them
const STALE := 1800.0      # s of work after which it is old news

var can_wait := []         # [what shows it, s it has waited], oldest first
var _since_note := INF
var _since_back := INF


func note_when_free(tell: Callable, special := false, keeps := false) -> void:
	# `special`: the notes the player chose by rarity (Settings > App). Gifts
	# and the like come with "All" only: with Epic or Legendary chosen, nobody
	# could say whether they would. `keeps`: never old news (a new player's
	# first gifts, which show the way to the Shop).
	if toasts != null and settings.value("world.notes") in (["rare", "epic", "legendary"] if special else ["rare"]):
		can_wait.append([tell, -INF if keeps else 0.0])


func _in_the_app() -> bool:
	return _on_screen(settings_win) and settings_win.has_focus() and _tells_on(settings_win.page)


static func _tells_on(page: String) -> bool:
	# Not on Settings' own tabs: three test players of three went there for
	# fewer notes, and got one over the very switch.
	return not SettingsWindow.is_tab(page)


func _tell_waiting(delta: float) -> void:
	_since_note += delta
	_since_back += delta
	if presence.away:
		return   # nobody there: they keep
	for w in can_wait:
		w[1] += delta
	can_wait = can_wait.filter(func(w): return w[1] < STALE)
	if can_wait.is_empty() or _quiet() or not toasts.toasts.is_empty() or _since_note < NOTE_GAP:
		return
	if _since_back < 20.0 or _in_the_app():
		_since_note = 0.0
		while not can_wait.is_empty() and toasts.toasts.is_empty():   # one that is no longer true says nothing: the next
			can_wait.pop_front()[0].call()


func _wear_sheet() -> void:
	# --wear-sheet: each item on each critter, grabbed from the game itself.
	fixed_count = 3
	var ids: Array = wear_flag.duplicate() if not wear_flag.is_empty() else Wear.ITEMS.keys()
	wear_flag = []
	var hs := []
	var i := 0
	for sp in Species.DATA.keys():
		var h = _spawn("roam", "sit", area.position + Vector2(300 + i * 520, 600), sp, "common")
		h.critter._go_sit()
		h.critter.mode_left = INF
		h.critter.activity = 0.0
		hs.append(h)
		i += 1
	await get_tree().create_timer(1.0).timeout
	for id in ids:
		for h in hs:
			h.critter.wear([id] if Wear.fits(id, h.species) else [])
		await get_tree().create_timer(0.35).timeout
		for h in hs:
			if Wear.fits(id, h.species):
				h.win.get_texture().get_image().save_png(sheet_dir.path_join("%s-%s.png" % [id, h.species]))
	print("SHEET done ", ids.size())
	_quit(0)


func _stills() -> void:
	# --stills: every built species sitting (front) and walking (side), grabbed
	# from the game itself, for the design boards.
	# Every version folder too (art/<species>/<version>/), named species@version.
	# The specials keep their colours in their own scripts, so they are grabbed
	# as they come.
	var jobs := []
	for sp in Species.DATA.keys():
		jobs.append([sp, ""])
		if Species.row(sp).get("special", false):
			continue
		for d in DirAccess.get_directories_at("res://art/%s" % sp):
			jobs.append([sp, d])
	fixed_count = jobs.size()
	var done := 0
	while done < jobs.size():
		# A batch at a time, so the windows fit along the screen.
		var batch: Array = jobs.slice(done, done + 4)
		var hs := []
		var i := 0
		for j in batch:
			var h = _spawn("roam", "sit", area.position + Vector2(300 + i * 420, 600), j[0], "common", j[1])
			h.critter._go_sit()
			h.critter.mode_left = INF
			h.critter.activity = 0.0
			hs.append([h, j[0] + ("@" + j[1] if j[1] != "" else "")])
			i += 1
		await get_tree().create_timer(1.5).timeout
		for e in hs:
			e[0].win.get_texture().get_image().save_png(stills_dir.path_join("%s-front.png" % e[1]))
		for e in hs:
			e[0].critter._go_walk()
			e[0].critter.mode_left = INF
		await get_tree().create_timer(1.2).timeout
		for e in hs:
			e[0].win.get_texture().get_image().save_png(stills_dir.path_join("%s-side.png" % e[1]))
			e[0].queue_free()
			hosts.erase(e[0])
		await get_tree().process_frame
		done += batch.size()
	print("STILLS done ", jobs.size())
	_quit(0)


func _run_pair_demo() -> void:
	# Two critters of the right species in the middle, the interaction
	# forced every eight seconds.
	fixed_count = 2
	var d: Array = Pairs.PAIRS[pair_demo]
	var sa: String = d[3][0] if not d[3].is_empty() else "kitten"
	var sb: String = d[4][0] if not d[4].is_empty() else "rabbit"
	if pair_species.size() == 2:
		sa = pair_species[0]
		sb = pair_species[1]
	var c := area.get_center() + Vector2(0, 120)
	# 120 px apart, inside the 8 s approach limit (see admin.gd pair()).
	var a = _spawn("roam", "sit", c - Vector2(60, 0), sa)
	var b = _spawn("roam", "sit", c + Vector2(60, 0), sb)
	var go := func():
		if is_instance_valid(a) and is_instance_valid(b) and pairs.active.is_empty():
			a.critter.paired = false
			b.critter.paired = false
			pairs.cool.clear()
			pairs._start(pair_demo, a, b, Critter.zoom)
	var timer := Timer.new()
	timer.wait_time = 8.0
	timer.timeout.connect(go)
	add_child(timer)
	timer.start()
	get_tree().create_timer(1.0).timeout.connect(go)


func _run_break_demo() -> void:
	# --break-demo: a pool break, for filming. The rack is a triangle on the
	# right, spaced so that no two critters touch while they wait; the first
	# critter is grabbed on the left and flicked at the rack's point. From there it is the game's own physics
	# (_bumps, host.gd's slides, edges and dizziness). No pairs start.
	var sps: Array = break_species if break_species.size() >= 2 else ["hedgehog", "panda", "turtle", "hedgehog", "duckling", "panda", "turtle"]
	fixed_count = sps.size()
	var z := Critter.zoom
	var gap := Vector2(112, 130) * z   # a column, a row: just wider and taller than any critter
	var apex := Vector2(area.get_center().x + 110 * z, area.position.y + area.size.y * 0.66)
	var rack := []
	var row := 0
	while rack.size() < sps.size() - 1:
		for j in row + 1:
			if rack.size() < sps.size() - 1:
				rack.append(apex + Vector2(row * gap.x, (j - row * 0.5) * gap.y))
		row += 1
	var hs := []
	for i in rack.size():
		var h = _spawn("roam", "sit", rack[i], sps[i + 1])
		h.critter.facing = -1
		h.critter.want_facing = -1
		h.critter.mode_left = INF
		hs.append(h)
	var cue = _spawn("roam", "sit", Vector2(area.position.x + 150 * z, apex.y), sps[0])
	cue.critter.mode_left = INF
	await get_tree().create_timer(0.8).timeout
	await _hand_to(cue.body_centre(), 0.7, Vector2(cue.body_centre().x - 260 * z, area.end.y + 60 * z))
	if not is_instance_valid(cue) or hs.is_empty() or not is_instance_valid(hs[0]):
		return
	var grab: Vector2 = cue.body_centre()
	await _hand_throw(cue, (hs[0].body_centre() + Vector2(0, break_aim * z) - grab).normalized(), break_speed, 0.5)
	print("BREAK thrown ", cue.state, " ", cue.throw_v.length())
	if break_flick <= 0.0:
		return
	# Then one more, flicked hard off the side of the screen: the critter
	# nearest a side that is up and not dizzy (picked again if it has gone
	# by the time the pointer gets there).
	await get_tree().create_timer(break_flick).timeout
	var best = null
	for tries in 4:
		best = null
		var best_d := INF
		for h in hosts:
			if h.state != "live" or h.leaving or h.critter.act == "dizzy":
				continue
			var x: float = h.body_centre().x
			var d := minf(x - area.position.x, area.end.x - x)
			if d < best_d:
				best_d = d
				best = h
		if best == null:
			Host.hand = Vector2.INF
			return
		await _hand_to(best.body_centre(), 0.5 if tries == 0 else 0.2)
		if is_instance_valid(best) and best.state == "live" and not best.leaving:
			break
		best = null
	if best == null:
		Host.hand = Vector2.INF
		return
	var out := -1.0 if best.body_centre().x < area.get_center().x else 1.0
	print("BREAK flicking ", best.species)
	await _hand_throw(best, Vector2(out, -0.3).normalized(), Host.MAX_THROW, 0.3)
	await _hand_to(Host.hand + Vector2(-out * 200 * Critter.zoom, 260 * Critter.zoom), 0.8)
	Host.hand = Vector2.INF


func _hand_frame() -> void:
	# One frame of the pretend pointer's game time (filming; _process keeps
	# its clock).
	await get_tree().process_frame


func _hand_to(p: Vector2, dur: float, from := Vector2.INF) -> void:
	# The pretend pointer glides to p, eased; from where it is, else from `from`.
	if Host.hand == Vector2.INF:
		Host.hand = from if from != Vector2.INF else p
	var a := Host.hand
	var t := 0.0
	while t < dur:
		await _hand_frame()
		t += get_process_delta_time()
		Host.hand = a.lerp(p, smoothstep(0.0, 1.0, minf(t / dur, 1.0)))


func _hand_button(h, down: bool) -> void:
	# The left button, pressed or let go over h, through its own input.
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.position = h._critter_box().get_center() if down else Host.hand - Vector2(h.at)
	Host.hand_down = down
	h._on_input(e)


func _hand_throw(h, dir: Vector2, speed: float, draw_back: float) -> void:
	# Thrown as a hand throws (filming): grabbed, drawn back, then flicked
	# and let go mid-flick, through host.gd's own grab, drag and release (its
	# speed is the pointer's over the last 0.12 s). The pointer is moved in
	# game time, so it films the same at any frame rate.
	var z := Critter.zoom
	var grab: Vector2 = h.body_centre()
	Host.hand = grab
	_hand_button(h, true)
	var back := grab - dir * 60 * z + Vector2(0, -25 * z)
	var t := 0.0
	var p := grab
	while h.state == "held":
		await _hand_frame()
		var dt := get_process_delta_time()
		t += dt
		if t < draw_back:
			p = grab.lerp(back, smoothstep(0.0, 1.0, t / draw_back))
		else:
			# Up to speed in 0.06 s, held there for 0.12 s, then let go.
			p += dir * speed * minf((t - draw_back) / 0.06, 1.0) * dt
			if t >= draw_back + 0.18:
				Host.hand = p
				_hand_button(h, false)
				break
		Host.hand = p
	# The hand follows through and slows, as a hand does after letting go.
	var v := dir * speed
	t = 0.0
	while t < 0.25:
		await _hand_frame()
		var dt := get_process_delta_time()
		t += dt
		v *= exp(-14.0 * dt)
		Host.hand += v * dt


func _run_poke_demo() -> void:
	# --poke-demo=A,B, for filming: two critters sit side by side; the
	# pointer comes in and rubs A (no button: host.gd's tickle), then clicks
	# B, which pops. All through the pretend pointer, so it is the real code.
	fixed_count = 2
	var z := Critter.zoom
	var y := area.position.y + area.size.y * 0.7
	var a = _spawn("roam", "sit", Vector2(area.get_center().x - 120 * z, y), poke_demo[0])
	var b = _spawn("roam", "sit", Vector2(area.get_center().x + 120 * z, y), poke_demo[1])
	for h in [a, b]:
		h.critter.mode_left = INF
	a.critter.facing = 1
	a.critter.want_facing = 1
	b.critter.facing = -1
	b.critter.want_facing = -1
	await get_tree().create_timer(1.0).timeout
	var c: Vector2 = a.body_centre()
	await _hand_to(c + Vector2(30 * z, 0), 0.7, Vector2(c.x - 200 * z, area.end.y + 60 * z))
	print("POKE rub")
	var t := 0.0
	while t < 2.2:
		await _hand_frame()
		t += get_process_delta_time()
		Host.hand = c + Vector2(30 * z * cos(t * TAU * 2.6), 6 * z * sin(t * TAU * 5.2))
	print("POKE tickled ", a.critter.act)
	await _hand_to(b.body_centre(), 0.6)
	for i in 10:
		await _hand_frame()
	_hand_button(b, true)
	for i in 6:
		await _hand_frame()
	_hand_button(b, false)
	print("POKE popped ", b.state)
	await _hand_to(Host.hand + Vector2(120 * z, 200 * z), 0.9)
	Host.hand = Vector2.INF


func _run_cast_hand(line: Array) -> void:
	# --cast-hand, for filming: the pretend pointer comes in from below and
	# visits the cast in order, doing to each what the list says, through
	# host.gd's own tickle and pop. Pairs don't start (as for --poke-demo).
	var z := Critter.zoom
	await get_tree().create_timer(1.2).timeout
	for i in mini(line.size(), cast_hand.size()):
		var h = line[i]
		var act: String = cast_hand[i]
		if act == "skip" or not is_instance_valid(h) or h.state != "live":
			continue
		var c: Vector2 = h.body_centre()
		await _hand_to(c + Vector2(0, 10 * z), 0.6, Vector2(c.x - 160 * z, area.end.y + 60 * z))
		film_extra["mark"] = "visit%d" % (i + 1)
		await _hand_frame()   # one mark a frame
		if act == "tickle":
			film_extra["mark"] = "tickle%d" % (i + 1)
			var t := 0.0
			while t < 2.0:
				await _hand_frame()
				t += get_process_delta_time()
				Host.hand = c + Vector2(30 * z * cos(t * TAU * 2.6), 6 * z * sin(t * TAU * 5.2))
		elif act == "pop":
			for k in 8:
				await _hand_frame()
			film_extra["mark"] = "pop%d" % (i + 1)
			_hand_button(h, true)
			for k in 6:
				await _hand_frame()
			_hand_button(h, false)
			await get_tree().create_timer(0.5).timeout
		else:   # point: rest on it, so it looks up at the pointer
			await get_tree().create_timer(1.4).timeout
	await _hand_to(Host.hand + Vector2(140 * z, 220 * z), 0.9)
	Host.hand = Vector2.INF


func _hand_click_ui(win: Window, b: Button, mark: String) -> void:
	# The pretend pointer glides to a button in a window and clicks it
	# (filming): pressed as a click would, with the pointer drawn on it.
	var r := b.get_global_rect()
	var at := Vector2(win.position) + r.get_center() * win.content_scale_factor
	await _hand_to(at, 0.6, at + Vector2(-140, 260) * Critter.zoom)
	for k in 6:
		await _hand_frame()
	Host.hand_down = true
	film_extra["mark"] = mark
	for k in 5:
		await _hand_frame()
	Host.hand_down = false
	if is_instance_valid(b):
		b.pressed.emit()


func _find_tooltip(n: Node, tip: String) -> Button:
	for c in n.get_children(true):
		if c is Button and tip in [c.tooltip_text, c.accessibility_name]:
			return c
		var f := _find_tooltip(c, tip)
		if f != null:
			return f
	return null


func _run_shop_demo() -> void:
	# --shop-demo=A,B with --open=shop:SPECIES, for filming: each item tried
	# on, then bought (so the critter out on the desktop wears it), then
	# Settings closes to show it. Enough berries are given for the lot.
	var need := 0
	for id in shop_demo:
		need += Wear.price(id)
	economy.berries = maxi(economy.berries, need + 40)
	if settings_win != null:
		settings_win.rebuild()
	await get_tree().create_timer(1.5).timeout
	if settings_win == null:
		return
	var sp: String = settings_win.selected_species
	# Out on the desktop, in the corner beside Settings rather than over it.
	for h in hosts:
		if h.species == sp and h.kind == "roam" and h.state == "live":
			h.critter.position.x = h.world.right_x
			h.y = area.end.y if cast_y < 0.0 else area.position.y + area.size.y * cast_y
			h.critter.facing = -1
			h.critter.want_facing = -1
			h.critter._go_sit()
			h.critter.mode_left = INF
	for n in shop_demo.size():
		var id: String = shop_demo[n]
		await get_tree().create_timer(1.2).timeout
		# The item's tile, scrolled into view and clicked by the pretend
		# pointer; failing that, tried on directly as before.
		var tile := _find_tooltip(settings_win, "Try on the %s" % Wear.item_name(id).to_lower())
		if tile != null:
			var rail = settings_win.live.get("shop_rail")
			if rail is ScrollContainer and is_instance_valid(rail):
				# The tile in the middle of the rail, not cut off at its edge.
				rail.scroll_vertical = int(tile.position.y + tile.size.y * 0.5 - rail.size.y * 0.5)
				await _hand_frame()
			await _hand_click_ui(settings_win, tile, "try%d" % (n + 1))
		else:
			settings_win.pages.shop_try = id
			settings_win.rebuild()
		await get_tree().create_timer(1.8).timeout
		var buy := _find_button(settings_win, "Buy for")
		if buy != null:
			await _hand_click_ui(settings_win, buy, "buy%d" % (n + 1))
		else:
			set_worn(sp, economy.outfit(sp) + [id])
		print("SHOP bought ", id, " ", buy != null)
	await get_tree().create_timer(2.0).timeout
	settings_win.hide()
	print("SHOP closed")
	# Then the pointer goes to the critter in its new clothes and tickles it.
	var z := Critter.zoom
	for h in hosts:
		if h.species == sp and h.kind == "roam" and h.state == "live" and Host.hand != Vector2.INF:
			await get_tree().create_timer(0.6).timeout
			var c: Vector2 = h.body_centre()
			await _hand_to(c + Vector2(0, 10 * z), 0.7)
			film_extra["mark"] = "thanks"
			var t := 0.0
			while t < 2.0:
				await _hand_frame()
				t += get_process_delta_time()
				Host.hand = c + Vector2(30 * z * cos(t * TAU * 2.6), 6 * z * sin(t * TAU * 5.2))
			break
	if Host.hand != Vector2.INF:
		await _hand_to(Host.hand + Vector2(-200, 240) * z, 0.8)
		Host.hand = Vector2.INF


func _run_look_demo() -> void:
	# --look-demo=SP,ITEM with --open=home, for filming the window: the
	# pretend pointer rests on Home, then clicks Collection, SP's card, its
	# Dress up and ITEM's tile in the Shop, each through _hand_click_ui. The
	# common critters count as met, as for a player a few days in, so the
	# Collection shows their pictures rather than a new player's shadows.
	var sp: String = look_demo[0]
	for s in Species.DATA:
		if not Species.is_special(s):
			economy.record_sighting(s, "common")
	if settings_win != null:
		settings_win.rebuild()
	await get_tree().create_timer(1.2).timeout
	if settings_win == null:
		return
	var w: Window = settings_win
	var z := Critter.zoom
	# The critters that are out wait in a column at the screen's right edge,
	# beside Settings rather than over it, as for --shop-demo.
	var n := 0
	for h in hosts:
		if h.kind == "roam" and h.state == "live":
			h.critter.position.x = h.world.right_x
			h.y = area.position.y + area.size.y * (0.3 + 0.25 * n)
			h.critter.facing = -1
			h.critter.want_facing = -1
			h.critter._go_sit()
			h.critter.mode_left = INF
			n += 1
	# Home: the pointer comes in over the critters in the light.
	var mid := Vector2(w.position) + Vector2(w.size) * Vector2(0.55, 0.36)
	await _hand_to(mid, 0.8, mid + Vector2(-140, 300) * z)
	film_extra["mark"] = "home"
	await _hand_to(mid + Vector2(120, 30), 1.4)
	var nav := _find_button(w, "Collection")
	if nav != null:
		await _hand_click_ui(w, nav, "nav")
	await get_tree().create_timer(1.3).timeout
	var card := _find_tooltip(w, Collection.species_name(sp))
	if card != null:
		var sc = w.get("_scroll")
		if sc is ScrollContainer:
			# The card in the upper middle of the page, not under its edge.
			var y: float = card.get_global_rect().position.y - sc.get_global_rect().position.y + sc.scroll_vertical
			sc.scroll_vertical = int(y - sc.size.y * 0.3)
			await _hand_frame()
			await _hand_frame()
		await _hand_click_ui(w, card, "card")
	await get_tree().create_timer(2.0).timeout
	var dress := _find_button(w, "Dress up")
	if dress != null:
		await _hand_click_ui(w, dress, "dress")
	await get_tree().create_timer(1.4).timeout
	if look_demo.size() > 1:
		var tile := _find_tooltip(w, "Try on the %s" % Wear.item_name(look_demo[1]).to_lower())
		if tile != null:
			var rail = w.live.get("shop_rail")
			if rail is ScrollContainer and is_instance_valid(rail):
				rail.scroll_vertical = int(tile.position.y + tile.size.y * 0.5 - rail.size.y * 0.5)
				await _hand_frame()
			await _hand_click_ui(w, tile, "try")
	print("LOOK done ", nav != null, " ", card != null, " ", dress != null)
	await get_tree().create_timer(1.5).timeout
	await _hand_to(Host.hand + Vector2(160, 220) * z, 0.8)
	Host.hand = Vector2.INF


func _find_button(n: Node, prefix: String) -> Button:
	for c in n.get_children(true):
		if c is Button and c.text.begins_with(prefix):
			return c
		var f := _find_button(c, prefix)
		if f != null:
			return f
	return null


func _run_toast_demo() -> void:
	var sight := func(sp: String, tier: String, first: bool) -> void:
		# In the words and with the picture a real arrival gets.
		var t := sighting_text(sp, tier, first, false, true, 2, economy.odds)
		toasts.show_sighting(sp, tier, t[0], t[1], t[2], Species.version_for(sp, tier))
	var steps := [
		func(): sight.call("rabbit", "rare", true),
		func(): sight.call("duckling", "epic", false),
		func(): toasts.show_sighting("kitten", "legendary", "Legendary", "A Legendary kitten", "Your first Legendary. Take a moment."),
		func(): toasts.show_rare_hour(economy.rare_hour_ends(), economy.rare_hour_boost),
		func(): toasts.show_note(Icons.berry(40), "A gift", "50 minutes at your desk", "30 berries, and a bobble beanie.", "", _to_shop),
		func(): toasts.show_note(Icons.berry(40), "Welcome back", "The critters found something", "5 berries while you were away."),
		func(): toasts.show_note(Icons.line("star", 40, Color("#D9961A")), "Collection", "Every kitten met", "500 berries, and a gold frame for its card.", "#E3A72F"),
	]
	for i in steps.size():
		get_tree().create_timer(1.0 + i * (3.0 if grab_path == "" else 1.2)).timeout.connect(steps[i])
	if grab_path != "":
		# --grab=PATH with %d: save each toast's window once all are up.
		get_tree().create_timer(6.0).timeout.connect(func():
			for i in toasts.toasts.size():
				toasts.toasts[i].win.get_texture().get_image().save_png(grab_path % i))


func _tour() -> void:
	# --settings-tour: every page, top to bottom, saved for checking by eye.
	await get_tree().create_timer(1.5).timeout
	var tour_pages: Array = SettingsWindow.NAV + SettingsWindow.TABS + ([["admin"]] if admin_on() else [])   # each of Settings' tabs is a page here
	# One critter's page, opened from the Collection: an everyday critter's,
	# then a Legendary visitor's.
	var after := tour_pages.find(SettingsWindow.NAV.filter(func(x): return x[0] == "collection")[0]) + 1
	for special in [true, false]:
		tour_pages.insert(after, ["critter:" + Species.DATA.keys().filter(func(s): return Species.is_special(s) == special)[0]])
	# The Behaviour Book: its front, a page any kitten fills and a full one's.
	for x in ["book:move:prance", "book:pair:near_miss"]:
		tour_pages.insert(after, [x])
	# My critters' other views (A2): Make a critter, then one critter of each kind.
	var at := tour_pages.find(SettingsWindow.NAV.filter(func(x): return x[0] == "my_critters")[0]) + 1
	var mine := ["my_critters:make"]
	var kinds := {}
	for id in Customs.ids():
		if not kinds.has(Customs.badge(Customs.all[id])):
			kinds[Customs.badge(Customs.all[id])] = true
			mine.append("my_critters:detail:" + id)
	for x in mine:
		tour_pages.insert(at, [x])
		at += 1
	for n in tour_pages:
		if n[0] == "shop" and shop_try_flag != "" and settings_win != null:
			var prop := shop_try_flag.begins_with("prop:")
			settings_win.pages.shop_try = shop_try_flag if prop else shop_try_flag.get_slice(":", 0)
			settings_win.pages.shop_dye = shop_try_flag.get_slice(":", 1) if ":" in shop_try_flag and not prop else ""
		var page_key: String = n[0]
		if page_key.begins_with("my_critters"):
			var view := page_key.get_slice(":", 1)
			settings_win_view(view if view != "" else "list", page_key.substr(("my_critters:%s:" % view).length()) if view == "detail" else "")
			page_key = page_key.replace(":", "-").replace("custom-", "")
		if page_key.begins_with("critter:"):
			open_settings("critter", page_key.get_slice(":", 1))
			page_key = page_key.replace(":", "-")
		elif page_key.begins_with("book:"):
			open_settings("book", page_key.trim_prefix("book:"))
			page_key = page_key.replace(":", "-")
		else:
			open_settings(n[0].get_slice(":", 0))
		await get_tree().create_timer(1.2).timeout
		var y := 0
		var i := 0
		while true:
			settings_win._scroll.scroll_vertical = y
			await get_tree().create_timer(0.4).timeout
			var sc: ScrollContainer = settings_win._scroll
			settings_win.get_texture().get_image().save_png(tour_dir.path_join("%s-%d.png" % [page_key, i]))
			if i == 0:
				await _tour_on_screen(settings_win, page_key)
				var over: int = settings_win.overflow()
				if over > 0:
					tour_fails += 1
					print("TOUR FAIL %s: the page wants %d px more width than it has, so its right side is cut off" % [page_key, over])
			var max_y := int(sc.get_v_scroll_bar().max_value - sc.size.y)
			if y >= max_y or i >= (14 if n[0] == "admin" else 5):
				break
			y = mini(y + 600, max_y)
			i += 1
	# The windows' own buttons, which once left a dead grey box (ui.gd
	# set_mode): Settings minimised and opened again, the Studio maximised,
	# put back, minimised and opened again.
	settings_win.minimise()
	await get_tree().create_timer(1.0).timeout
	_tour_painted(settings_win, "settings minimised")   # what its taskbar button brings back
	open_settings("home")
	await get_tree().create_timer(1.2).timeout
	await _tour_on_screen(settings_win, "settings after Minimise")
	settings_win.toggle_maximise()
	await get_tree().create_timer(1.5).timeout
	settings_win.get_texture().get_image().save_png(tour_dir.path_join("settings-maximised.png"))
	await _tour_on_screen(settings_win, "settings maximised")
	if not settings_win.maximised() or settings_win.overflow() > 0:
		tour_fails += 1
		print("TOUR FAIL settings maximised: maximised %s, the page %d px too wide" % [settings_win.maximised(), settings_win.overflow()])
	settings_win.toggle_maximise()
	await get_tree().create_timer(1.2).timeout
	await _tour_on_screen(settings_win, "settings back from maximised")
	settings_win.hide()
	open_studio()
	await get_tree().create_timer(2.0).timeout
	await _tour_on_screen(studio_win, "studio")
	studio_win.get_texture().get_image().save_png(tour_dir.path_join("studio.png"))   # its colours are the palette's: seen by eye with the rest
	studio_win.toggle_maximise()
	await get_tree().create_timer(1.5).timeout
	await _tour_on_screen(studio_win, "studio maximised")
	studio_win.toggle_maximise()
	await get_tree().create_timer(1.5).timeout
	await _tour_on_screen(studio_win, "studio back from maximised")
	studio_win.minimise()
	await get_tree().create_timer(1.0).timeout
	_tour_painted(studio_win, "studio minimised")
	open_studio()
	await get_tree().create_timer(1.5).timeout
	await _tour_on_screen(studio_win, "studio after Minimise")
	studio_win.hide()
	open_report("manual")
	await get_tree().create_timer(1.5).timeout
	await _tour_on_screen(report_win, "report a problem")
	report_win.get_texture().get_image().save_png(tour_dir.path_join("report-manual.png"))
	open_report("crash", "(the end of the log of the run that crashed)")
	await get_tree().create_timer(1.5).timeout
	await _tour_on_screen(report_win, "crash report")
	report_win.get_texture().get_image().save_png(tour_dir.path_join("report-crash.png"))
	report_win.close()
	# The last line says how it went: every exit is code 0 (_quit).
	print("TOUR done" if tour_fails == 0 else "TOUR FAIL: %d of the tour's checks failed" % tour_fails)
	_quit(0)


func _tour_on_screen(win: Window, what: String) -> void:
	# What is on the screen where a window stands, against what the window
	# drew. The tour's pictures are of what was drawn, so a window Windows no
	# longer shows (a dead grey box, hidden, left behind) looked fine in them.
	# Sampled on a grid; critters and notes may cover some of it. A failure
	# keeps both pictures, and says whether a second later it was the same.
	if win == settings_win or win == studio_win:
		_tour_painted(win, what)
	var r := await _screen_match(win)
	if r.is_empty():
		tour_fails += 1
		print("TOUR FAIL %s: the screen could not be read" % what)
		return
	var ok: bool = r.n > 0 and r.same >= r.n * 0.7
	print("TOUR %s %s: %d of %d points on screen as drawn" % ["ok" if ok else "FAIL", what, r.same, r.n])
	if ok:
		return
	tour_fails += 1
	var stem := tour_dir.path_join("FAIL-" + what.replace(" ", "-"))
	r.drawn.save_png(stem + "-drawn.png")
	r.screen.save_png(stem + "-screen.png")
	await get_tree().create_timer(1.0).timeout
	var again := await _screen_match(win)
	if not again.is_empty():
		print("TOUR note %s: a second later, %d of %d; the window is %s at %s, drawn %s" % [what, again.same, again.n, win.size, win.position, again.drawn.get_size()])


func _tour_painted(win: Window, what: String) -> void:
	# The Windows window that Settings or the Studio has now (a new one at
	# every show, a minimised one too) is painted by Windows in the window's
	# own colour until the game has drawn it (ui.gd keep_painted), so its
	# taskbar button does not bring back a black box. The native layer is
	# asked; without it there is nothing to ask. One "TOUR painted" line each
	# time: the release check counts them.
	if native == null or not native.has_method("window_paint"):
		return
	var ground: Color = Palette.colours(Palette.is_dark()).ground
	var want := (ground.r8 << 16) | (ground.g8 << 8) | ground.b8
	var has: int = native.window_paint(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, win.get_window_id()))
	if has == want:
		print("TOUR painted %s: Windows paints it #%06x until it is drawn" % [what, has])
		return
	tour_fails += 1
	print("TOUR FAIL %s: Windows paints it %s until it is drawn, not its own colour #%06x" % [what, "black" if has < 0 else "#%06x" % has, want])


func _screen_match(win: Window) -> Dictionary:
	# {same, n, drawn, screen}: how many of 144 points of the window are on
	# the screen as it drew them; {} if the screen cannot be read.
	await RenderingServer.frame_post_draw
	var drawn := win.get_texture().get_image()
	var screen := DisplayServer.screen_get_image_rect(Rect2i(win.position, win.size))
	if drawn == null or screen == null or screen.is_empty():
		return {}
	var same := 0
	var n := 0
	for gy in 9:
		for gx in 16:
			var p := Vector2i(int((gx + 0.5) * drawn.get_width() / 16.0), int((gy + 0.5) * drawn.get_height() / 9.0))
			if p.x >= screen.get_width() or p.y >= screen.get_height():
				continue
			n += 1
			var a := drawn.get_pixelv(p)
			var b := screen.get_pixelv(p)
			if absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.12:
				same += 1
	return {"same": same, "n": n, "drawn": drawn, "screen": screen}


func settings_win_view(view: String, id := "") -> void:
	# The tour's way to a My critters view before the page is built.
	if settings_win == null:
		open_settings("my_critters")
	settings_win.pages.my.view = view
	settings_win.pages.my.selected = id


func admin_on() -> bool:
	# The admin build always shows the Admin page; running from source, --admin.
	return admin != null and (OS.has_feature("admin") or admin_flag)


func _start_import() -> void:
	# --import=PATH: the picture into the importer, on My critters.
	open_settings("my_critters")
	await get_tree().process_frame
	if settings_win != null and settings_win.pages != null:
		settings_win.pages.my.importer.open_file(import_on_start)


func drop_files(files: PackedStringArray) -> void:
	# A file dropped on a critter or on Settings (plan C5): My critters opens
	# with the importer for its kind (my_critters.gd drop()). Off until the
	# kit way ships (R1), as dropping is part of it.
	if files.is_empty() or not Customs.way_on("kit"):
		return
	open_settings("my_critters")
	settings_win.pages.my.drop(files[0])


func _met(sp: String) -> bool:
	return economy.collection.keys().any(func(k): return str(k).begins_with(sp + ":"))


func _who_to_dress() -> String:
	# The Shop starts on a critter the player knows: one out now, else the one
	# met last. It used to be a kitten that no test player had met yet.
	var wears := func(sp: String) -> bool: return Species.DATA.has(sp) and Species.row(sp).get("wears", true)
	for h in hosts:
		if wears.call(h.species) and _met(h.species):
			return h.species
	var last := "kitten"
	var at := -1.0
	for k in economy.collection:
		var sp: String = str(k).get_slice(":", 0)
		if wears.call(sp) and float(economy.collection[k].get("first", 0)) > at:
			at = float(economy.collection[k].get("first", 0))
			last = sp
	return last


func open_settings(page := "", sp := "") -> void:
	if settings_win == null:
		settings_win = SettingsWindow.new()
		settings_win.files_dropped.connect(drop_files)
		add_child(settings_win)
	if Species.DATA.has(settings_win.selected_species) and not _met(settings_win.selected_species):
		settings_win.selected_species = _who_to_dress()
	settings_win.open(self, page, sp)
	_pace_frames()   # full speed from its first frame


func _crash_check(before: Dictionary) -> void:
	# The run before this one never reached its end. If Windows was shutting
	# down or signing out, that is no crash; the event log knows, and reading
	# it takes a second or two, so off the main thread.
	var log := Report.last_log()
	var th := Thread.new()
	th.start(func():
		var ended := Report.session_ended(int(before.alive) - Report.SLACK_S)
		_crash_checked.call_deferred(th, ended, log, before))


func _crash_checked(th: Thread, ended: int, log: String, before: Dictionary) -> void:
	th.wait_to_finish()
	print(Report.end_line(before, ended))
	if ended == 0:
		open_report("crash", log)


func reports_on() -> bool:
	# Whether reports have somewhere to go. Until the relay's address is in
	# report.gd, no build offers them.
	return report_url != "" or Report.URL != ""


func open_report(kind := "manual", log := "") -> void:
	# The crash report (at the start after a crash) or Report a problem
	# (gui/report_window.gd). One at a time: a new one takes the old one's place.
	if report_win != null:
		report_win.close()
	report_win = ReportWindow.new()
	add_child(report_win)
	report_win.open(self, kind, log)
	_pace_frames()
	if report_test != "":
		# The release check: a note typed and Send pressed, with no one there.
		get_tree().create_timer(2.0).timeout.connect(func():
			if report_win != null:
				report_win.note = "Sent by the release check."
				report_win.send())


func _second_launch() -> void:
	# The app was started again while this copy runs (second_launch.gd):
	# Settings comes up, so the player sees it is here. The welcome, when it
	# is showing, is answer enough.
	print("A second launch: opening Settings")
	if not waiting_welcome:
		open_settings("" if _on_screen(settings_win) else "home")


func full() -> bool:
	# The full edition (or Founder): the makers, creator mode and more than 3
	# homemade critters (docs/split-build-plan.md, step 3). Before the edition
	# is decided (tests that build main in parts) nothing is locked.
	return edition == null or edition.is_full()


func studio_allowed() -> bool:
	# The Studio's door (split step 3): the full edition's. open_studio asks
	# it, and --edition-probe asks the same without opening anything.
	return full()


func open_studio(shapes_doc := {}, editing_id := "") -> void:
	# The Critter Studio (plan D2), its own window: a shapes.json to build
	# from (a starter or a saved critter's, with its id), or {} to carry on
	# with what is open, or the Start page (D5) when nothing is. Free can't
	# open it; one already open (the edition changed under it) comes forward.
	if not studio_allowed() and (studio_win == null or not studio_win.visible):
		return
	if studio_win == null:
		studio_win = StudioWindow.new()
		add_child(studio_win)
	studio_win.open(self, shapes_doc, editing_id)
	_pace_frames()


func _set_paused(p: bool) -> void:
	# Paused: the critters hide and no one arrives or leaves. Focus time
	# keeps counting. A note that is showing goes with them: whoever hides
	# them because a colleague is coming wants that gone first.
	paused = p
	if paused and toasts != null:
		toasts.clear()
	_show_critters()
	_update_tray()
	_pace_frames()


func critter_screen() -> int:
	# The screen critters live on: the one chosen in Settings > World > Screen, else the
	# main one. Toasts, Settings and the Studio open on the main screen.
	var want := int(settings.value("world.screen")) if settings != null else -1
	return Settings.screen_choice(want, DisplayServer.get_screen_count(), DisplayServer.get_primary_screen())


func _measure_screen() -> bool:
	# Where critters live and the scale they are drawn at there. True if any
	# of it is new. Windows can say there is no screen at all for a moment
	# (seen on the test VM): the last one stands.
	if DisplayServer.get_screen_count() == 0:
		return false
	var scr := critter_screen()
	var rect := Rect2i(DisplayServer.screen_get_position(scr), DisplayServer.screen_get_size(scr))
	var usable := Rect2(DisplayServer.screen_get_usable_rect(scr))
	var f := UI.scale_of(scr)
	if rect == screen_rect and usable == area and is_equal_approx(f, ui_scale):
		return false
	screen_rect = rect
	area = usable
	ui_scale = f
	get_window().position = screen_rect.position + Vector2i(0, screen_rect.size.y - 1)
	return true


static func carried(feet: Vector2, from: Rect2, to: Rect2) -> Vector2:
	# A place on one work area, as far across and down another.
	if from.size.x <= 0.0 or from.size.y <= 0.0:
		return feet
	return to.position + (feet - from.position) / from.size * to.size


func _check_screen() -> void:
	# A new resolution, a dock or undock, the taskbar moved, a different
	# display scale, another screen chosen in World, or that screen
	# unplugged: measure the critters' screen again, and draw everyone again
	# inside it. On the same screen, where they stood or as near as fits; on
	# another, as far across and down it as they stood on the old one.
	var from := area
	var was := screen_rect.position
	if not _measure_screen():
		return
	print("SCREEN now %s, work area %s, scale %.2f" % [screen_rect, area, ui_scale])
	if not zoom_flag:
		Critter.zoom = settings.zoom() * ui_scale
	_redraw_all(from if screen_rect.position != was else Rect2())


func _show_critters() -> void:
	# Paused, or a full-screen app on top: critters and showpieces hide, and
	# stop working (auras and trails too) until they are back. A critter
	# asleep inside the cottage stays inside.
	var shown := not paused and not busy_hidden
	var inside := []
	for p in props.values():
		if p.hides():
			inside.append_array(p.sleepers)
	for h in hosts:
		h.show_window(shown and not h in inside)
		h.process_mode = Node.PROCESS_MODE_INHERIT if shown else Node.PROCESS_MODE_DISABLED
	for p in props.values():
		p.show_window(shown)


func _time_of_day() -> void:
	# Settings > World > Day and night pacing (v2.0 time_of_day.py): livelier in the
	# morning, sleepier at night. Only pace changes, never the colours.
	var was := pace
	if settings.value("world.day_night"):
		var st: Array = TimeOfDay.now()
		pace = st[0]
		spawn_rate = st[1]
		night_sleep = st[2]
	else:
		pace = 1.0
		spawn_rate = 1.0
		night_sleep = 0.0
	evaluator.frequency = float(settings.value("world.behaviour_freq")) * pace
	if not is_equal_approx(was, pace):
		for h in hosts:
			if h.state != "popping":
				_personalise(h)


func _check_busy() -> void:
	# Settings > Desk > Pause in full-screen apps: hide while a game, film or
	# presentation has the screen. Windows' own answer is for the main screen
	# only, so the game also looks at the screen the critters live on
	# (fullscreen.gd). The log says which of the two saw it.
	var windows: bool = native != null and native.user_busy()
	var own: bool = fullscreen.taken(native, Fullscreen.windows_rect(screen_rect))
	if [windows, own] != screen_why:   # said whenever either answer changes
		screen_why = [windows, own]
		print("FULLSCREEN on (Windows: %s, own look: %s)" % screen_why if windows or own else "FULLSCREEN off")
	if (windows or own) != screen_busy:
		screen_busy = windows or own
		if screen_busy and toasts != null:
			toasts.clear()   # the notes already showing go too
	var busy: bool = settings.value("focus.pause_fullscreen") and screen_busy
	presence.hidden = busy   # time behind it does not count towards the tidy-up
	if busy != busy_hidden:
		busy_hidden = busy
		_show_critters()


# --- Arrivals -------------------------------------------------------------------

func _max_out() -> int:
	return mini(int(settings.value("focus.max_out")), HARD_MAX)


func _gather_every() -> float:
	return gather_flag if gather_flag > 0.0 else float(settings.value("focus.gather_every_min")) * 60.0 / spawn_rate


func _timer_every() -> float:
	return float(settings.value("focus.timer_every_min")) * 60.0 / spawn_rate


func _solo_every() -> float:
	return float(settings.value("focus.solo_every_min")) * 60.0


func _arrivals(delta: float) -> void:
	# Who comes and goes. Gathering counts focus time; the timer counts
	# time whatever you are doing (arrivals while you are away nap at once).
	# Solo walkers come along the edges in either mode. Nobody comes or goes
	# while paused.
	if paused or waiting_welcome or (admin != null and admin.hold):
		return
	var present: bool = not presence.away
	var timer: bool = settings.value("focus.mode") == "timer"
	if present:
		focus_s += delta
	wall_s += delta
	if timer:
		if wall_s >= next_group:
			next_group = wall_s + _timer_every()
			_group()
	elif present and focus_s >= next_arrival:
		var pay := 0.0 if just_borrowed else minf(borrowed, minf(_gather_every() * 0.5, 300.0))   # a little at a time: all at once was 26 minutes of nothing
		just_borrowed = false
		next_arrival = focus_s + _gather_every() + pay
		borrowed -= pay
		if hosts.size() < _max_out():
			_arrive()
	var solo_clock := wall_s if timer else focus_s
	if settings.value("focus.solo") and (present or timer) and solo_clock >= next_solo:
		next_solo = solo_clock + _solo_every()
		if hosts.size() < (HARD_MAX if timer else _max_out()):
			var h = _spawn("perimeter", "walk")
			if h != null and not present:
				h.critter.go_to_sleep()
	if present:
		for h in hosts:
			if h.state == "live" and not h.leaving:
				h.stay_left -= delta
				if h.stay_left <= 0.0:
					h.leave()
	# Settings > Desk > Tidy up after a long break.
	var tidy: float = float(settings.value("focus.tidy_after_min")) * 60.0
	if not present and tidy > 0.0 and not tidied and presence.idle_s - presence.hidden_s >= tidy:
		tidied = true
		for h in hosts:
			if h.state == "live" and not h.leaving:
				h.leave(true)


func _group() -> void:
	# v2.0's timed spawn: a group of one species at random spots.
	var lo := int(settings.value("focus.timer_min"))
	var hi := maxi(lo, int(settings.value("focus.timer_max")))
	var treat: String = economy.next_treat(_can_call) if not species_fixed else ""
	var sp := treat if treat != "" else _pick_species()
	if sp == "":
		return
	for i in mini(randi_range(lo, hi), HARD_MAX - hosts.size()):
		var h = _spawn("roam", ["sit", "walk", "walk"].pick_random(), Vector2(-1, -1), sp)
		if h != null and treat != "" and h.species == treat:
			economy.treat_came(treat)
			treat = ""
		if h != null and presence.away:
			h.critter.go_to_sleep()


# --- What the tray and Settings ask for -------------------------------------------

func spawn_now() -> bool:
	# Spawn now (the tray, Settings, the spawn key) costs berries, and the
	# critter always rolls its rarity (game design rules, rule 2).
	if hosts.size() >= HARD_MAX:
		return false
	if not economy.pay_spawn():
		toasts.show_note(Icons.berry(40), "Spawn now", "Not enough berries",
			"A critter costs %d berries, and you have %d. You earn about one a minute at your computer." % [Economy.SPAWN_PRICE, economy.berries])
		return false
	if paused:
		_set_paused(false)
	_paid_spawn = true
	var waiting := can_wait.size()
	_arrive()
	_paid_spawn = false
	while can_wait.size() > waiting:   # what a click brings is told at once
		can_wait.pop_at(waiting)[0].call()
	_update_tray()
	return true


func remove_homemade(id: String) -> void:
	# My critters' Delete. The ones out on the desk go first: left out, they
	# walked on with no files behind them, and came back as a blank stand-in
	# at the next change of size or screen.
	for h in hosts.duplicate():
		if h.species != id:
			continue
		if h.state == "live" and not h.leaving:
			h.leave(true)
		elif not h.leaving:   # held or thrown: no fade to wait for
			hosts.erase(h)
			if h.has_vsync:
				_hand_on_vsync()
			h.release_window()
			h.queue_free()
	Customs.remove(id)
	economy.set_worn(id, [])   # or its lucky charm would work on without it (_charm_luck)
	_update_tray()


func spawn_homemade(id: String) -> bool:
	# My critters' Spawn one now: free, since a homemade critter sits outside
	# rarity and the economy and never rolls (decision 2026-11-26).
	if not Customs.all.has(id) or hosts.size() >= HARD_MAX:
		return false
	if paused:
		_set_paused(false)
	var h = _spawn("roam", "walk", Vector2(-1, -1), id)
	_update_tray()
	return h != null


func walk_in_homemade(id: String) -> bool:
	# One just kept walks in from the side, that once, for a normal visit: four
	# of six test players sat waiting for the one they had just made. Free and
	# outside rarity, as spawn_homemade is. Paused stays paused: nobody asked
	# for the others back.
	if not Customs.all.has(id) or paused or hosts.size() >= HARD_MAX:
		return false
	var h = _walk_in(id)
	if h == null:
		return false
	h.stay_left = randf_range(STAY_MIN, STAY_MAX) * stay_scale
	_update_tray()
	return true


func spawn_homemade_with_friend(id: String) -> bool:
	# The Studio's Save, Bring a friend: the new critter and a cast critter
	# the player has met walk on side by side and do a pair they both can.
	# The friend is given its tier, so it never rolls: no Collection, no
	# presents. It leaves after a short visit.
	if not Customs.all.has(id) or hosts.size() + 2 > HARD_MAX:
		return false
	if paused:
		_set_paused(false)
	var met := Species.DATA.keys().filter(func(sp): return not Species.is_special(sp) 		and economy.collection.keys().any(func(k): return str(k).begins_with(sp + ":")))
	var friend: String = met[randi() % met.size()] if not met.is_empty() else "kitten"
	var c: Vector2 = area.get_center() + Vector2(0, 120)
	var a = _spawn("roam", "sit", c - Vector2(60, 0), id)
	var b = _spawn("roam", "sit", c + Vector2(60, 0), friend, "common")
	_update_tray()
	if a == null or b == null:
		return a != null
	b.stay_left = FRIEND_STAY
	get_tree().create_timer(1.0).timeout.connect(func():
		if not is_instance_valid(a) or not is_instance_valid(b):
			return
		var pick := pairs._pick(a.species, b.species, a.critter.idles, b.critter.idles)
		if not pick.is_empty():
			a.critter.paired = false
			b.critter.paired = false
			if pick[1]:
				pairs._start(pick[0], b, a, Critter.zoom)
			else:
				pairs._start(pick[0], a, b, Critter.zoom))
	return true


func refresh_homemade(id: String) -> int:
	# Its art changed (the Studio saved over it, plan D6): each one out on
	# the desk fades where it is and comes straight back, drawn with the new
	# rev. A critter is built once, so this is how the change reaches it.
	# Returns how many were swapped.
	var n := 0
	for h in hosts.duplicate():
		if h.species != id or h.state != "live" or h.leaving:
			continue
		var at := Vector2(h.critter.position.x, h.y)
		var asleep: bool = h.critter.is_napping()
		h.leave(true)
		var again = _spawn("roam", "loaf" if asleep else "sit", at, id)
		if again != null:
			again.put = h.put
			n += 1
	return n


func toggle_pause() -> void:
	_set_paused(not paused)


# --- Stay on the desktop ----------------------------------------------------------
# Off: critters and showpieces are always on top, as since v1. On: they live on
# the desktop, behind every app window, walking behind apps rather than over
# them (D31). Godot can only put a window on top or not, so the native layer
# keeps them directly above the desktop's icons (pin_to_desktop). They stay
# clickable wherever they can be seen, Show desktop included; the switch is in
# the tray and Settings › World, so it can always be turned off again.

func desktop_ok() -> bool:
	# Needs the native layer, and one new enough to have the call.
	return native != null and native.has_method("pin_to_desktop") and native.has_method("float_on_top")


func toggle_on_desktop() -> void:
	settings.set_value("world.on_desktop", not bool(settings.value("world.on_desktop")))   # _on_setting applies it


func layer(win: Window) -> void:
	# A critter's or showpiece's window, just put out: on top (as made), or
	# on the desktop. Only ever through the native layer: changing Godot's
	# always-on-top flag on a window already shown made it stop drawing (the
	# VM, 2026-10-25; it is also how Send to back lost a showpiece).
	if on_desktop:
		_pin(win)   # now, while it is still held off the screen


func _desktop_windows() -> Array:
	var out := []
	for h in hosts:
		if is_instance_valid(h) and h.win != null and is_instance_valid(h.win) and h.win.visible:
			out.append(h.win)
	for pid in props:
		if is_instance_valid(props[pid]) and props[pid].win != null and is_instance_valid(props[pid].win):
			out.append(props[pid].win)
	return out


func _pin(extra: Window = null) -> void:
	# A few times a second: Windows lifts a window when an app opens or Show
	# desktop shuffles them, and this puts it back (a cheap check when nothing moved).
	if native == null:
		return
	var wins := _desktop_windows()
	if extra != null and not extra in wins:
		wins.append(extra)
	if not wins.is_empty():
		native.pin_to_desktop(_handles(wins))


func _handles(wins: Array) -> PackedInt64Array:
	var ids := PackedInt64Array()
	for w in wins:
		ids.append(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, w.get_window_id()))
	return ids


func _studio_asks(going: String, again: Callable) -> bool:
	# Quit and Restart and update close the app. With unsaved work in the
	# Critter Studio they used to take it with them, without a word: now the
	# Studio comes up and asks (Save, Don't save, Stay here), and calls
	# `again` once the work is saved or let go. True when it is asking.
	# Windows closing the app (_notification) does not wait for an answer.
	if studio_win == null or not studio_win.unsaved():
		return false
	open_studio()   # to the front, and up from the taskbar
	studio_win.leave(again, going)
	return true


func quit_app() -> void:
	if _studio_asks("quit", quit_app):
		return
	# A downloaded update goes in quietly on the way out, unless it would
	# need an admin prompt (an install for all users).
	if updater.state == "ready" and updater.per_user() and settings.value("system.updates") != "off":
		settings.save()
		updater.install(false)
	_quit(0)


func met_variant(sp: String) -> String:
	# The first colour of a Legendary visitor that has been met, or "".
	if not Species.is_special(sp):
		return ""
	for v in Species.variants(sp):
		if economy.collection.has("%s:legendary:%s" % [sp, v]):
			return v
	return ""


func collection_counts() -> Array:
	var total := 0
	var found := 0
	# The Collection's slots: Common, Rare and Epic of each everyday species,
	# and each colour variant of a Legendary visitor. Only the kinds this
	# edition can meet, so free's Collection can be completed.
	for sp in Species.meetable(Species.DATA.keys(), full()):
		var keys := []
		if Species.is_special(sp):
			keys = Species.variants(sp).map(func(v): return "%s:legendary:%s" % [sp, v])
			if not keys.any(func(k): return economy.collection.has(k)):
				keys = ["%s:legendary:?" % sp]   # unmet: one secret slot, not its colour count
		else:
			for i in Economy.TIERS.find(Species.row(sp).get("rarity_max", "epic")) + 1:
				keys.append("%s:%s" % [sp, Economy.TIERS[i]])
		total += keys.size()
		for k in keys:
			if economy.collection.has(k):
				found += 1
	return [found, total]


func next_visit() -> Array:
	# When someone comes next, in words, and how far along that is (0 to 1).
	if settings.value("focus.mode") == "timer":
		var left := maxf(0.0, next_group - wall_s)
		return ["Next group in %d min" % maxi(1, ceili(left / 60.0)), 1.0 - left / maxf(_timer_every(), 1.0)]
	if hosts.size() >= _max_out():
		return ["The desk is full", 1.0]
	var left := maxf(0.0, next_arrival - focus_s)
	return ["Next critter in %d min" % maxi(1, ceili(left / 60.0 - 0.01)), 1.0 - left / maxf(_gather_every(), 1.0)]


func status() -> Dictionary:
	# The live numbers the Settings sidebar and Home page show.
	var mode := "paused" if paused else ("napping" if presence.away else "running")
	var next := next_visit()
	var next_text: String = next[0]
	var progress: float = next[1]
	var desk := []
	var species_out := []
	for h in hosts:
		if h.state in ["live", "held", "sliding", "thrown"]:
			desk.append({"species": h.species, "tier": h.tier, "napping": h.critter.is_napping(),
				"version": h.critter.version, "variant": _variant_of(h)})   # as it is, for its pictures
			species_out.append(h.species)
	var boost: float = economy.rare_hour_boost
	var how: String = {1.5: "half as likely again", 2.0: "twice as likely", 3.0: "three times as likely"}.get(boost, "%.1f times as likely" % boost)
	var gift_min: float = _next_gift()[0]
	var now_min: int = economy._local_minute()
	var start: int = economy.rare_hour_start * 60
	return {"mode": mode, "focus_min": economy.session_min, "out": hosts.size(), "max_out": _max_out(),
		"next_text": next_text, "next_progress": clampf(progress, 0.0, 1.0), "luck": economy.luck(),
		"gift_text": "Next gift in %s" % Tray._mins(gift_min) if gift_min >= 0.0 else "",
		"desk": desk, "species_out": species_out,
		"rare_hour": {"enabled": economy.rare_hour_enabled, "on": economy.in_rare_hour(),
			"start": "%02d:00" % economy.rare_hour_start, "end": economy.rare_hour_ends(), "start_h": economy.rare_hour_start,
			"how": how, "starts_in_min": posmod(start - now_min, 1440),
			"ends_in_min": posmod(start + economy.rare_hour_min - now_min, 1440)}}


func is_startup() -> bool:
	return native != null and native.is_launch_at_startup()


func _heal_startup() -> void:
	# Start with Windows on, but the entry starts something else (a copy run
	# from source, an old install, a folder since deleted): it starts this
	# installed copy again. Only an exported build does this, so running from
	# the editor never takes the entry over.
	if not OS.has_feature("template") or not native.is_launch_at_startup():
		return
	var own := OS.get_executable_path().replace("\\", "/").to_lower()
	var cmd: String = native.startup_command().replace("\\", "/").to_lower()
	if not own in cmd:
		print("STARTUP entry pointed elsewhere (", native.startup_command(), "); now this copy")
		set_startup(true)


func set_startup(on: bool) -> void:
	# The Run entry starts this executable; from the editor's Godot it also
	# needs the project folder.
	if native == null:
		return
	var args := ""
	if not OS.has_feature("template"):
		args = '--path "%s"' % ProjectSettings.globalize_path("res://").trim_suffix("/")
	native.set_launch_at_startup(on, OS.get_executable_path(), args)


func shortcut_state(slot: int) -> int:
	return native.hotkey_state(slot) if native != null else 0


func set_shortcut(slot: int, k: Dictionary) -> void:
	# Registers the new keys; if another app already has them, the old ones
	# come back and Settings says so.
	var key := "system.pause_key" if slot == 0 else "system.spawn_key"
	var old: Dictionary = settings.value(key)
	settings.set_value(key, k)
	if native == null:
		return
	native.set_hotkey(slot, int(k.mods), int(k.vk))
	get_tree().create_timer(0.3).timeout.connect(func():
		if native.hotkey_state(slot) == -1:
			settings.set_value(key, old)
			native.set_hotkey(slot, int(old.mods), int(old.vk))
			if settings_win != null and settings_win.visible:
				settings_win.pages.shortcut_note = "Another app is using those keys, so the old shortcut is kept."
				settings_win.rebuild())


func reregister_shortcuts() -> void:
	# After Reset all: the keys Windows holds follow the settings again.
	if native == null:
		return
	for slot in 2:
		var k: Dictionary = settings.value("system.pause_key" if slot == 0 else "system.spawn_key")
		native.set_hotkey(slot, int(k.mods), int(k.vk))


func set_worn(sp: String, items: Array) -> void:
	# Shop > Dress up: everyone of that species out now changes straight away.
	economy.set_worn(sp, items)
	_redress(sp)


func set_dye(sp: String, item: String, dye: String) -> void:
	economy.set_dye(sp, item, dye)
	_redress(sp)


func _redress(sp: String) -> void:
	for h in hosts:
		if h.species == sp and h.state != "popping":
			h.critter.wear(economy.outfit(sp), economy.dyed.get(sp, {}))


# --- Codes (codes.gd, docs/codes-plan.md) ---------------------------------------------

func redeem_code(text: String) -> Dictionary:
	# Settings > Edition and codes > Redeem: what codes.redeem() says, after paying any
	# creator berries and showing the note. A Supporter code then opens the
	# Shop (settings_pages.gd does that).
	var r: Dictionary = codes.redeem(text)
	if r.result != "ok":
		return r
	var paid: int = economy.pay_purses(codes.purses())
	codes_changed()
	if r.kind == Codes.CREATOR:
		var gave := ["%s berries" % SettingsWindow._thousands(paid)] if paid > 0 else []
		gave.append("the %s" % Wear.item_name(Codes.PACKS.creator.clothes[0]).to_lower())
		gave.append("the Supporter Pack")
		gave.append("the full edition")
		gave.append("creator mode, in Settings > App")
		toasts.show_note(Icons.line("star", 40, Color("#D9961A")), "Creator code", "Thank you for showing your critters",
			"It gave you %s." % _and(gave), "#D9961A")
	elif r.kind == Codes.FULL:
		var coming: bool = edition != null and edition.owes_dragon() and settings.sp("dragon", "enabled")
		var says := full_note(coming)
		if coming:   # the note has its picture, in the colour that comes
			dragon_colour = DragonArt.pick_variant()
			toasts.show_sighting("dragon", "legendary", says[0], says[1], says[2], "", dragon_colour)
		else:
			toasts.show_note(Icons.line("star", 40, Color("#8A63D2")), says[0], says[1], says[2], "#8A63D2")
	elif r.kind == Codes.SUPPORTER:
		toasts.show_note(Icons.line("heart", 40, Color("#C0548A")), "Supporter Pack", "Thank you for supporting Critter Overlay",
			"Your starry clothes, the moon cradle and the Royal blue dye are in the Shop.", "#C0548A")
	return r


static func full_note(dragon: bool) -> Array:
	# The moment after paying. The dragon sets out ten seconds later
	# (_dragon_visit), and nothing said so: both test players who paid took
	# the note for a receipt and the dragon for luck. Not when it has been
	# already, or is switched off.
	if dragon:
		return ["Full edition", "The dragon is on its way", "Thank you! Watch the right edge of your screen: it's only seconds away."]
	return ["Full edition", "Full edition: thank you.", "Everything in the full edition is yours on this computer."]


static func _and(parts: Array) -> String:
	# "a, b and c".
	if parts.size() < 2:
		return "".join(parts)
	return ", ".join(parts.slice(0, -1)) + " and " + parts[-1]


func codes_changed() -> void:
	# A pack came or went (a code, or the Admin page): clothes it held come
	# back on (or off), its showpiece back out (or away), the tray follows.
	for sp in Species.DATA.keys() + Customs.ids():
		_redress(sp)
	sync_props()
	_update_tray()


func creator_on() -> bool:
	# Creator mode: the full edition (any full player, 2026-12-13, question 7),
	# and the switch in Settings > App > Creator on.
	return full() and settings != null and bool(settings.value("system.creator_mode"))


func call_critter(sp: String, tier: String) -> bool:
	# Creator mode's Call: an everyday critter in the look asked for, through
	# the same path as the Admin page's spawns. It wears the player's outfit
	# and stays for a normal visit, but takes no banked roll, records no
	# sighting, pays no first-find berries and doesn't count in the
	# Collection or the Behaviour Book. The Legendary visitors can't be called: they stay a
	# surprise. False when it can't come (the cap of 25 among them).
	if not creator_on() or not Species.has(sp) or Species.is_special(sp) or hosts.size() >= HARD_MAX:
		return false
	var top: String = Species.row(sp).get("rarity_max", "epic")
	if not tier in ["common", "rare", "epic"] or Economy.TIERS.find(tier) > Economy.TIERS.find(top):
		return false
	var h = _spawn("roam", "walk", Vector2(-1, -1), sp, tier)
	if h == null:
		return false
	h.called = true
	h.stay_left = randf_range(STAY_MIN, STAY_MAX) * stay_scale
	_update_tray()
	return true


func open_settings_at(page: String, section: String) -> void:
	# Settings on a page, scrolled to one of its sections (settings_pages.gd jump).
	open_settings(page)
	settings_win.pages.jump = section
	settings_win.rebuild()


func start_over() -> void:
	# Settings > App > Start over. Everyone leaves, the saves start again
	# (the old ones are kept beside them), and the welcome opens as on a
	# first run.
	pairs.active.clear()
	pairs.bolts.clear()
	pairs.afters.clear()
	for h in hosts.duplicate():
		hosts.erase(h)
		h.queue_free()
	vsync_taken = false   # the next critter's window paces the frame
	can_wait.clear()      # a note still waiting is about the save that goes
	borrowed = 0.0        # and a new player's first hour starts afresh
	empties_told = 0
	economy.start_over()
	settings.start_over()
	reregister_shortcuts()
	sync_props()
	if settings_win != null:
		settings_win.hide()
	_update_tray()
	_welcome()


# --- Updates (updater.gd does the work) ----------------------------------------------

var _update_told := ""   # the version an update note was shown for this run


func _auto_update_check() -> void:
	# Once a day, quietly. Stamped only when GitHub answered, so a check
	# made offline is tried again at the next six-hourly timer. Between
	# checks, carry on from what is known: finish a download, show the note.
	if settings.value("system.updates") == "off":
		return
	var now := int(Time.get_unix_time_from_system())
	if now - int(settings.value("system.update_checked")) < UPDATE_EVERY:
		updater.resume()
		_on_update_changed()
		return
	updater.check(false, func(ok):
		if ok:
			settings.set_value("system.update_checked", now))


func check_updates_now() -> void:
	# Settings > App > Updates > Check now.
	updater.check(true, func(ok):
		if ok:
			settings.set_value("system.update_checked", int(Time.get_unix_time_from_system())))


func install_update() -> void:
	# The update note or Settings: save, start the installer, and go. The
	# installer brings the new version up when it is done.
	if _studio_asks("update", install_update):
		return
	settings.save()
	var err: String = updater.install(true)
	if err == "":
		_quit(0)
	elif settings_win == null or not settings_win.visible:
		toasts.show_update("Update", "Could not update", err, func(): open_settings("system"))


func _on_update_changed() -> void:
	if when_ready != "" and updater.state == "ready":
		(install_update if when_ready == "install" else quit_app).call_deferred()
		when_ready = ""
		return
	if settings_win != null and settings_win.visible and settings_win.page == "system":
		settings_win.rebuild()
	# The note, once per version per run, and never for one closed before.
	var v := str(updater.release.get("version", ""))
	var mode: String = settings.value("system.updates")
	if v == "" or v == _update_told or v == settings.value("system.update_dismissed") or mode == "off":
		return
	if _quiet() or (settings_win != null and settings_win.visible):
		return
	var forget := func(): settings.set_value("system.update_dismissed", v)
	if updater.state == "ready":
		_update_told = v
		toasts.show_update("Update", "Version %s is ready" % v, "Click to restart and update. It takes a few seconds.",
			install_update, forget)
	elif updater.state == "available" and not updater.one_click():
		_update_told = v
		var page := str(updater.release.get("page", Updater.RELEASES_URL))
		toasts.show_update("Update", "Version %s is out" % v, "Click to see what is new and download it.",
			func(): OS.shell_open(page), forget)
	elif updater.state == "available" and mode == "tell":
		_update_told = v
		toasts.show_update("Update", "Version %s is out" % v, "Click to download and install it from Settings.",
			func(): open_settings("system"), forget)


static func redrawn() -> bool:
	# Whether the critters that come are the redrawn ones.
	return "_drawn" in str(Species.row("kitten")["script"].resource_path)


static func updated_note(v: String, news: bool) -> Array:
	# `news`: the first start with everyone redrawn. Players who know today's
	# critters all noticed, and wished somebody had said so.
	if news:
		return ["Updated", "Everyone has been redrawn", "They turn round and move for real now. Click to see what else is new."]
	return ["Updated", "Updated to %s" % v, "Click to see what is new."]


func say_updated(v: String, news: bool) -> void:
	var says := updated_note(v, news)
	toasts.show_update(says[0], says[1], says[2], func(): OS.shell_open(Updater.RELEASES_URL.replace("latest", "tag/v" + v)))


func _after_update(after: Dictionary) -> void:
	# The first launch after an install: say how it went. Once, however the
	# new version got here, that everyone has been redrawn; somebody new has
	# never seen them any other way.
	var news := false
	if redrawn() and not settings.value("system.redrawn_told"):
		news = settings.value("system.onboarded") and after.get("result", "") != "failed"
		settings.set_value("system.redrawn_told", true)
	if after.is_empty() and not news:
		return
	var v := str(after.get("version", VERSION))
	get_tree().create_timer(4.0).timeout.connect(func():
		if after.get("result", "updated") == "updated":
			say_updated(v, news)
		else:
			toasts.show_update("Update", "Could not update to %s" % v, "Your critters are fine. Click to try again from Settings.",
				func(): open_settings("system")))


# --- Applying settings ------------------------------------------------------------

func _apply_all() -> void:
	_on_setting("")


func _on_setting(key: String) -> void:
	# Called for every change. "" means everything (start-up and reset).
	var all := key == ""
	var under := func(prefix: String) -> bool: return all or key == prefix or key.begins_with(prefix + ".") or prefix.begins_with(key + ".")
	if under.call("system.theme"):
		var was: String = Palette.theme
		Palette.theme = settings.value("system.theme")
		if was != Palette.theme and settings_win != null and settings_win.visible:
			settings_win.rebuild()
	if under.call("system.detail"):
		Aura.simple = settings.value("system.detail") == "simple"
	if under.call("system.updates"):
		updater.auto_download = settings.value("system.updates") == "download"
		if updater.auto_download and updater.state == "available":
			updater.download()
	if under.call("system.seen_log"):
		economy.seen_log_enabled = settings.value("system.seen_log")
	if under.call("system.creator_mode") and tray != null:
		_update_tray()
	if under.call("world.on_desktop"):
		var was := on_desktop
		on_desktop = bool(settings.value("world.on_desktop")) and desktop_ok()
		if on_desktop:
			_pin()
		elif was:
			native.float_on_top(_handles(_desktop_windows()))
		if tray != null:
			_update_tray()
	if key == "world.screen":
		_check_screen()
	if under.call("world"):
		_time_of_day()
		economy.odds = settings.odds()
		economy.rare_hour_enabled = settings.value("world.rare_hour")
		economy.rare_hour_start = int(settings.value("world.rare_hour_start"))
		if key == "world.rarity" and not settings.value("world.rarity"):
			for h in hosts:
				h.tier = "common"
	if under.call("focus"):
		presence.away_after = away_flag if away_flag > 0.0 else float(settings.value("focus.nap_after_min")) * 60.0
		if key == "focus.gather_every_min":
			next_arrival = minf(next_arrival, focus_s + _gather_every())
			borrowed = 0.0
		if key == "focus.timer_every_min" or key == "focus.mode":
			next_group = minf(next_group, wall_s + _timer_every()) if key != "focus.mode" else wall_s + _timer_every()
		if key == "focus.solo_every_min":
			next_solo = minf(next_solo, (wall_s if settings.value("focus.mode") == "timer" else focus_s) + _solo_every())
		if key == "focus.pause_fullscreen":
			_check_busy()
	if under.call("sound.device"):
		# Its own block: inside the focus one above it never ran, and Sound >
		# Play through did nothing until the next start (on_setting_test.gd).
		_apply_audio_device()
	if under.call("critters.size") and not zoom_flag:
		var z: float = settings.zoom() * ui_scale
		if not is_equal_approx(z, Critter.zoom):
			Critter.zoom = z
			if not all:
				_redraw_all()
	if under.call("critters.opacity") or under.call("species") or key == "world.rarity" or under.call("system.detail"):
		for h in hosts:
			if h.state != "popping":
				_personalise(h)
	_update_tray()


func _redraw_all(from := Rect2()) -> void:
	# A new size: every critter is drawn again at the new size, where it
	# stood, keeping its species, tier, look (version or colour), what it is
	# wearing and how long it has left. The showpieces are drawn again too.
	# `from`: the work area they stood on, when they are moving to another
	# screen (_check_screen).
	for h in hosts.duplicate():
		if h.has_vsync:
			vsync_taken = false   # the new windows take it on
		if h.state != "live":
			continue
		var feet: Vector2 = h.feet_on_screen()
		var put: Vector2 = h.put
		if h.kind == "roam":
			feet = _inside(feet, from)
			if put.x != INF:
				put = _inside(put, from)
		var variant := str(h.critter.get("variant")) if "variant" in h.critter else ""
		var mode := "walk" if h.critter.mode == "walk" else "sit"
		var worn: Array = h.critter.worn
		var napping: bool = h.critter.is_napping()
		hosts.erase(h)
		h.release_window()   # first, so the new critter takes it
		h.queue_free()
		var n = _spawn(h.kind, mode, feet, h.species, h.tier, h.version, variant)
		if n != null:
			n.stay_left = h.stay_left
			n.called = h.called
			n.put = put
			n.critter.wear(worn, economy.dyed.get(h.species, {}))
			if napping:
				n.critter.go_to_sleep()
	for pid in props.keys():
		props[pid].release_all()
		props[pid].queue_free()
	props.clear()
	sync_props()
	_show_critters()


func _inside(feet: Vector2, from: Rect2) -> Vector2:
	# Inside the work area, which may have changed (_check_screen).
	feet = carried(feet, from, area)
	return Vector2(clampf(feet.x, area.position.x, area.end.x), clampf(feet.y, minf(area.position.y + 260.0, area.end.y), area.end.y))


func _next_gift() -> Array:
	# Focus minutes to the next gift (-1 with none to come) and how far
	# towards it, for the tray and the Settings sidebar alike.
	var gift_min := -1.0
	var gift_progress: float = economy.gift_progress()
	if economy.next_gift < Economy.GIFTS.size():
		gift_min = maxf(0.0, Economy.GIFTS[economy.next_gift][0] - economy.session_min)
	var early: Array = economy.early_next()
	if not early.is_empty() and (gift_min < 0.0 or early[0] < gift_min):
		gift_min = early[0]   # an early gift comes first (D32)
		gift_progress = early[1]
	return [gift_min, gift_progress]


func _update_tray() -> void:
	if tray == null or economy == null:
		return
	var mode := "paused" if paused else ("napping" if presence.away else "running")
	var gift := _next_gift()
	var gift_min: float = gift[0]
	var gift_progress: float = gift[1]
	var counts := collection_counts()
	tray.update({"version": updater.version_name(VERSION), "mode": mode, "out": hosts.size(), "focus_min": economy.session_min,
		"next": next_visit()[0] if hosts.is_empty() else "",
		"rare_hour_until": economy.rare_hour_ends() if economy.in_rare_hour() else "",
		"gift_min": gift_min, "gift_progress": gift_progress,
		"away_min": presence.idle_s / 60.0, "found": counts[0],
		"found_total": counts[1], "berries": economy.berries, "spawn_price": Economy.SPAWN_PRICE,
		"pause_key": "+".join(Settings.key_text(settings.value("system.pause_key"))),
		"desktop_ok": desktop_ok(), "on_desktop": on_desktop, "creator": creator_on()})


func note_pop(h) -> void:
	pops += 1
	if not _tell_newcomer():
		return
	if pops == 1:
		tell_pop(h.species, false, h.tier, h.version, _variant_of(h))
		come_back(h)
	elif pops == 2 and hosts.size() > 1:   # it is still among them; the last one gone has a note of its own
		tell_pop(h.species, true, h.tier, h.version, _variant_of(h))


# --- What a new player is told -----------------------------------------------------
# A pop is a puff and nothing there, and with both starting critters popped
# the screen is empty for ten minutes. First-time players took the first for
# killing it and the second for a crash. So for a player's first hour (until
# the first-hour gift) the first pop of a session says where the critter
# went, and an empty desk says who is next and where the kitten is.
# Only the first comes straight back, so its note says that and what to do
# instead of a click, and the second pop has a note as well: test players who
# saw one come back popped everybody, sure that they all would.

func _tell_newcomer() -> bool:
	return economy != null and toasts != null and demo == "" and not 1 in economy.early_paid \
		and settings.value("world.notes") != "off" and not _quiet()


func tell_pop(sp: String, stays := false, tier := "common", version := "", variant := "") -> void:
	var says := pop_note("critter" if Customs.is_custom(sp) else Collection.species_name(sp).to_lower(), stays)
	if not Customs.is_custom(sp):   # its own face, as on the note it came with
		toasts.show_sighting(sp, tier if tier != "" else "common", says[0], says[1], says[2], version, variant)
		return
	toasts.show_note(Icons.line("heart", 32, Color(Trail.TIER_COLOURS.epic[0])), says[0], says[1], says[2])


func tell_empty() -> void:
	var says := empty_note(next_visit()[0])
	toasts.show_note(Icons.tray("running", 40), says[0], says[1], says[2], "", Callable(), Toasts.LIFE * 2.0)


# The first one a new player pops comes straight back: words can be missed, a
# kitten trotting back in can't. It is the same critter on the same visit, so
# nothing is rolled or counted again, and it stays only as long as it would have.

const BACK_AFTER := 2.0      # s from the pop until it is at the edge of the screen
const BACK_IN := 170.0       # px in from that edge, at zoom 1, where it stops to say hello
const BACK_PACE := 3.2       # times its own walking speed: it is in a hurry

func come_back(h) -> void:
	var was := {"sp": h.species, "tier": h.tier, "version": h.version if h.version != "" else "-", "variant": h.variant, "stay": h.stay_left, "at": h.feet_on_screen()}
	coming_back = true
	await get_tree().create_timer(BACK_AFTER).timeout
	coming_back = false
	if hosts.size() >= HARD_MAX or paused or busy_hidden:
		return
	# From the left: the note about it stands at the right, and must stay readable.
	var stop := area.position.x + BACK_IN * Critter.zoom
	var b = _spawn("roam", "walk", Vector2(area.position.x - 80.0, was.at.y), was.sp, was.tier, was.version, was.variant)
	if b == null:
		return
	b.stay_left = was.stay
	var k = b.critter
	k.facing = 1
	k.want_facing = 1
	var pace: float = k.cruise
	k.cruise *= BACK_PACE
	k.vx = k.cruise
	k.entering = true
	k.mode_left = INF
	k.paired = true   # nobody asks it to do anything else until it has said hello (as arrival.gd)
	while is_instance_valid(b) and b.state == "live" and k.position.x < stop:
		await get_tree().process_frame
	if not is_instance_valid(b):
		return
	k.cruise = pace
	k.paired = false
	k.mode_left = 3.0
	if b.state == "live":
		k.start_behaviour("hello", evaluator.duration_of("hello"))


static func pop_note(who: String, stays := false) -> Array:
	# The bold line is all that many read. With the same one twice, all three
	# test players waited for the second one to come straight back too.
	if stays:
		return ["Gone for now", "The %s has gone home" % who, "It'll visit again another time. To stroke one, rub your pointer over it without clicking."]
	return ["It popped off home", "The %s will be right back" % who, "A click sends one home. To stroke it, rub your pointer over it instead."]


static func empty_note(next: String) -> Array:
	return ["All gone home", "Nobody out just now", "%s. For the Shop, click the kitten by the clock, behind the little arrow." % next]


const BUMP_BOUNCE := 0.9      # pool balls: a little speed lost in each knock


func _bumps() -> void:
	# A critter on the move knocks into others like pool balls: equal
	# weights, so they trade the push along the line between them, and a
	# standing one is sent sliding too.
	var movers := hosts.filter(func(h): return h.state in ["sliding", "thrown"] and h.can_bump())
	if movers.is_empty():
		return
	for a in movers:
		for b in hosts:
			if b == a or not b.can_bump():
				continue
			var d: Vector2 = b.body_centre() - a.body_centre()
			var reach: float = (a.BODY_R * a.zoom + b.BODY_R * b.zoom)
			var dist := d.length()
			if dist >= reach or dist < 0.5:
				continue
			var n := d / dist
			var vb: Vector2 = b.throw_v if b.state in ["sliding", "thrown"] else Vector2.ZERO
			var closing: float = (a.throw_v - vb).dot(n)
			if closing <= 0.0:
				continue
			var push: float = closing * (1.0 + BUMP_BOUNCE) * 0.5
			# Apart, so they do not catch again next frame.
			var gap := (reach - dist) * 0.5
			a.foot -= n * gap
			a.throw_v -= n * push
			if b.state == "live":
				b.knock(vb + n * push)
				b.foot += n * gap
			else:
				b.foot += n * gap
				b.throw_v = vb + n * push
			a.restate()
			b.restate()
			print("BUMP ", a.species, " ", b.species)
			if push > 120.0:
				play_sound(Species.row(b.species)["sound"], b.species)


func note_throw() -> void:
	throws += 1


func start_line() -> String:
	# One line for bug reports, at the top of the log and of the diagnostics:
	# which build, on what, how it started.
	var screens := PackedStringArray()
	for i in DisplayServer.get_screen_count():
		var z := DisplayServer.screen_get_size(i)
		screens.append("%dx%d %d dpi%s" % [z.x, z.y, DisplayServer.screen_get_dpi(i), " (primary)" if i == DisplayServer.get_primary_screen() else ""])
	return "START Critter Overlay %s%s | %s %s | %s | screens: %s | native layer %s | save %s" % [
		VERSION, " admin build" if OS.has_feature("admin") else (" Steam build" if OS.has_feature("steam") else ""), OS.get_name(), OS.get_version(),
		RenderingServer.get_video_adapter_name(), ", ".join(screens), "loaded" if native != null else "MISSING", save_note]


func diagnostics() -> String:
	# Settings > App > Copy diagnostics: what a bug report needs, for the
	# player to paste into a message. Nothing is sent anywhere.
	var counts := collection_counts()
	var out := PackedStringArray([start_line(), audio_line(),
		"Now %s, running %d min | %d critters out | %s | presence from %s | windows made %d, used again %d" % [Time.get_datetime_string_from_system(),
			int(t / 60.0), hosts.size(), "paused" if paused else ("hidden for a full-screen app" if busy_hidden else "running"), presence.source,
			win_pool.made + toasts.pool.made, win_pool.reused + toasts.pool.reused],
		"Berries %d (%d ever) | Collection %d of %d | focus today %d min, this session %d min | luck %.2f | rolls banked %.1f | arrivals %d (%.1f an hour)" % [economy.berries,
			economy.lifetime_berries, counts[0], counts[1], int(economy.day_focus_min), int(economy.session_min), economy.luck(), economy.rolls_banked,
			arrivals, arrivals / maxf(t / 3600.0, 1.0 / 60.0)],
		"", "Settings:", JSON.stringify(settings.data, " "), "", "Log, most recent last:"])
	var log := FileAccess.get_file_as_string("user://logs/godot.log").split("
")
	out.append("
".join(log.slice(maxi(0, log.size() - 150))))
	return "
".join(out)


func _boot_check() -> void:
	# Called once _ready has ended. One that ended too soon left a running app
	# with no tray icon, holding the "only copy" lock, so starting it again did
	# nothing either, for ever. If _ready did not get as far as a working app,
	# say so and end. Nothing is saved: what is in memory is half built.
	# A fault ends _ready in a run from source only. A player's build usually
	# goes on to the next line without a word (--fault-test shows it), so this
	# does not see one there: the release check's scripts row looks for them.
	if booted:
		return
	print("BOOT FAILED: start-up ended early; closing")
	if not boot_fail:
		OS.alert(BOOT_FAILED, "Critter Overlay")
	if tray != null and is_instance_valid(tray) and tray.indicator != null:
		tray.indicator.visible = false
	if OS.get_name() == "Windows":
		OS.kill(OS.get_process_id())   # as _quit: not the Intel GL teardown
	get_tree().quit(1)


func _fault_on_purpose() -> void:
	# --fault-test: the commonest fault there is, a call on something that
	# isn't there. Players' builds say nothing of it and go on to the next line.
	print("FAULT TEST: a script error on purpose")
	var nothing: Variant = null
	nothing.not_there()
	print("FAULT TEST: carried on")


func _crash_on_purpose() -> void:
	# --crash-test: the app dies as it would from a fault in the engine or a
	# driver, so the crash report can be tried.
	print("CRASH TEST: crashing on purpose (%s)" % crash_test)
	if crash_test == "stack":
		_crash_on_purpose_deeper(0)
	OS.crash("Crash test (--crash-test)")


func _crash_on_purpose_deeper(n: int) -> int:
	return _crash_on_purpose_deeper(n + 1) + 1


func _notification(what: int) -> void:
	# The main window asked to close (an installer, or another program
	# posting a close request): save and go, as Quit does. taskkill without
	# /f makes the app save and quit too, critters out or not (10 of 10 on
	# the built app, 2026-12-24). With the welcome or the report window up,
	# that window gets the request instead, and closes only itself.
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_quit(0)


func close_requested_by_windows() -> void:
	# A critter's or a prop's window was asked to close. No one can do that by
	# hand (no frame, never focused), so it is Windows or another program
	# asking the app to go: save and quit.
	_quit(0)


func _quit(code: int) -> void:
	# Intel's OpenGL driver (igxelpicd64.dll) crashes with 0xC0000005 while
	# Godot tears down the GL context, after window regions have changed:
	# about one exit in three. Nothing is left to do by then, so stop the
	# poller, then end the process without the teardown. Anything that must be
	# saved is saved before this.
	if economy != null and is_instance_valid(economy):
		economy.save()
	if settings != null and is_instance_valid(settings):
		settings.flush()
	if edition != null:
		edition.keep()
	if presence != null and is_instance_valid(presence):
		presence.stop()
	if marked:
		Report.unmark(Report.MARK)   # ended as it should: no crash report at the next start
	if tray != null and is_instance_valid(tray) and tray.indicator != null:
		# The tray icon goes now. Ended as below, the process never took it
		# down: Windows kept a dead icon until the pointer passed over it,
		# and after an update it sat beside the new copy's.
		tray.indicator.visible = false
	if OS.get_name() == "Windows":
		OS.kill(OS.get_process_id())
	get_tree().quit(code)


# --- Reporting ------------------------------------------------------------------

func _stats(xs) -> Dictionary:   # a list of numbers, packed or not
	var s = xs.duplicate()
	s.sort()
	if s.is_empty():
		return {}
	return {"median": snappedf(s[s.size() / 2], 0.01), "p95": snappedf(s[int(s.size() * 0.95)], 0.01), "n": s.size()}


func _write_live() -> void:
	# Streamed on stdout rather than written to a file, so a watcher sees it
	# while the run is going.
	var pts := []
	var states := []
	for h in hosts:
		var f: Vector2 = h.feet_on_screen()
		pts.append([snappedf(f.x, 0.1), snappedf(f.y, 0.1)])
		var k = h.critter
		states.append("%s:%s" % [h.kind, h.state if h.state != "live" else (k.act if k.act != "" else k.mode)])
	print("LIVE ", JSON.stringify({"t": snappedf(t, 0.01), "feet": pts, "states": states, "idle": presence.idle_s,
		"away": presence.away, "source": presence.source}))


func _write_report() -> void:
	if report_path == "":
		return
	var r := {
		"godot": Engine.get_version_info().string,
		"renderer": RenderingServer.get_video_adapter_name(),
		"screen": [screen_rect.size.x, screen_rect.size.y],
		"area": [area.position.x, area.position.y, area.size.x, area.size.y],
		"species": species,
		"critters": hosts.size(),
		"seconds": t,
		"fps": _stats(fps.slice(int(fps.size() * 0.2))),   # skip the warm-up
		"frame_ms": _stats(process_ms),
		"frame_gap_ms": _stats(frame_gaps.slice(int(frame_gaps.size() * 0.2))),
		# How the run ended, so a measuring script knows its scenario took.
		"paused": paused,
		"hidden": busy_hidden,
		"away": presence.away,
		"napping": hosts.filter(func(h): return h.critter.is_napping()).size(),
		"pops": pops,
		"berries": economy.berries if economy != null else 0,
		"collection": economy.collection.size() if economy != null else 0,
		"luck": snappedf(economy.luck(), 0.01) if economy != null else 1.0,
		"throws": throws,
		"presence_source": presence.source,
		"injected_events": native.injected_events() if native != null else -1,
		"zoom": Critter.zoom,
		"species_out": hosts.map(func(h): return h.species),
		"tiers": hosts.map(func(h): return h.tier),
		"opacity": hosts.map(func(h): return snappedf(h.spin.modulate.a, 0.01)),
		"window_px": hosts.map(func(h): return h.size),
		"cruise": hosts.map(func(h): return snappedf(h.critter.cruise, 0.1)),
	}
	var f := FileAccess.open(report_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(r, " "))
	f.close()
