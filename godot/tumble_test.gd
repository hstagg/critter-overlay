extends SceneTree
## A thrown critter tumbles inside its window.
##
## A thrown or sliding critter turns (host.gd: critter.rotation). It turned
## about its feet, which sit FOOT_DROP below the middle of its window with
## 70 px of room under them, so upside down it went out of the bottom of the
## window and was cut off: the panda by 35 px for 145 degrees of every turn,
## the otter by 26, the rabbit by 25, and every critter but the hedgehog and
## the turtle by something (seen by the developer, 2026-12-10). It now turns
## about the middle of its window (Host.tumble_shift), where there is the
## same room on every side.
##
## Placed as host.gd places a critter, and turned right round. Checks:
##   - the shift is nothing for a critter standing up, and leaves the middle
##     of the window where it was at every angle;
##   - the measure sees the fault: turned about its feet, the panda leaves;
##   - every critter, bare and in each thing it can wear, stays inside its
##     window all the way round;
##   - host.gd places a critter with the shift, and takes it off the box a
##     click must land in, so a sliding critter is caught where it is drawn.
## Run: godot --headless --path godot --script res://tumble_test.gd

const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")
const Host := preload("res://host.gd")
const Wear := preload("res://wear.gd")

const STEP := 10             # degrees between the angles measured

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func tumble(sp: String, wear: Array, about_feet := false) -> Dictionary:
	# The critter as held by a throw, turned right round in a window as
	# host.gd's: the most it leaves the window by (px, under 0 when inside),
	# and the angle.
	var spin := Node2D.new()
	spin.position = Vector2(Host.WINDOW, Host.WINDOW) * 0.5
	var track := Node2D.new()
	spin.add_child(track)
	var world := CritterView.Floor.new()
	spin.add_child(world)
	var c = Species.row(sp)["script"].new()
	c.idles = Species.row(sp)["idles"]
	c.species = sp
	track.add_child(c)
	c.setup(world, 0.0, 1, "sit")
	c.mode_left = INF
	c.tick(1.0 / 60.0)
	if not wear.is_empty():
		c.wear(wear, {})
	c.held = true
	for i in 4:
		c.tick(1.0 / 60.0)
	var most := -INF
	var at := 0
	var degs: Array = range(0, 360, STEP) if c.tumbles else [0]   # the dragon flies upright (host.gd leaves it unturned)
	for deg in degs:
		c.rotation = deg_to_rad(deg)
		track.position = Vector2(-c.position.x, Host.FOOT_DROP)
		if not about_feet:
			track.position += Host.tumble_shift(Host.FOOT_DROP, c.rotation)
		var r: Rect2 = CritterView.drawn_rect(c)
		var out := maxf(maxf(-r.position.x, r.end.x - Host.WINDOW), maxf(-r.position.y, r.end.y - Host.WINDOW))
		if out > most:
			most = out
			at = deg
	spin.free()
	return {"out": most, "at": at}


func _initialize() -> void:
	# The shift itself.
	check(Host.tumble_shift(Host.FOOT_DROP, 0.0).is_zero_approx(), "a critter standing up is not moved")
	var fixed := true
	for deg in range(0, 360, 15):
		# Its feet, from the middle of the window; the middle is FOOT_DROP
		# above them along the critter's own up.
		var feet: Vector2 = Vector2(0, Host.FOOT_DROP) + Host.tumble_shift(Host.FOOT_DROP, deg_to_rad(deg))
		var middle := feet + Vector2(0, -Host.FOOT_DROP).rotated(deg_to_rad(deg))
		fixed = fixed and middle.length() < 0.001
	check(fixed, "the middle of the window stays put as it turns")
	var over: Vector2 = Host.tumble_shift(Host.FOOT_DROP, PI)
	check(over.is_equal_approx(Vector2(0, -2.0 * Host.FOOT_DROP)), "upside down, its feet are as far above the middle as they were below: %s" % over)

	# The measure sees the fault.
	var old := tumble("panda", [], true)
	check(old.out > 20.0, "turned about its feet, the panda leaves its window by %.0f px (at %d degrees)" % [old.out, old.at])

	# Every critter, bare and in each thing it can wear.
	var items: Array = Wear._load().keys().filter(func(i): return not str(i).begins_with("prop:"))
	check(items.size() >= 60, "the clothes are read: %d" % items.size())
	var turns := 0
	var most := -INF
	var most_of := ""
	for sp in Species.DATA.keys():
		for item in [""] + items.filter(func(i): return Wear.fits(i, sp)):
			var m := tumble(sp, [] if item == "" else [item])
			turns += 1
			if m.out > most:
				most = m.out
				most_of = "%s%s" % [sp, " in the " + Wear.item_name(item).to_lower() if item != "" else ""]
			if m.out > 0.0:
				check(false, "the %s%s leaves its window by %.1f px, at %d degrees" % [sp, " in the " + Wear.item_name(item).to_lower() if item != "" else "", m.out, m.at])
	check(turns > 300, "every critter was turned in everything it can wear: %d" % turns)
	check(most <= 0.0, "the nearest to an edge is the %s, %.0f px inside" % [most_of, -most])

	# host.gd uses it.
	var src := FileAccess.get_file_as_string("res://host.gd")
	check(src.count("+ tumble_shift(foot_drop, critter.rotation)") == 1, "host.gd places a critter with the shift")
	check(src.count("-= tumble_shift(foot_drop, critter.rotation)") == 1, "and takes it off the box a click must land in")
	print("%d turns; about its feet the panda left by %.0f px; now the nearest to an edge is the %s, %.0f px inside" % [turns, old.out, most_of, -most])
	print("TUMBLE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
