extends SceneTree
## No move takes a critter far under the line it stands on, or out of its
## window.
##
## The panda's roll turned it about its middle, so its head swung 39 px under
## its floor line, and more in a tall hat. Critters stand on the bottom of
## the work area. Over a taskbar the dip showed; on a screen with no taskbar
## under them that line is the screen's own bottom edge, and the roll was cut
## off (seen by the developer, 2026-12-10). The roll is now lifted by as far
## as it would dip (critters/panda.gd _apply_extras).
##
## Measured as host.gd places a critter: a window WINDOW px square, the feet
## FOOT_DROP below its middle. Checks:
##   - the panda's roll stays on the floor, bare and in every head item, in
##     each of its versions, and rises and settles without a jump;
##   - no move of any critter dips more than DIP px under its floor line (a
##     tail or a stretched leg hangs a little: the otter's tail, 17 px, is
##     the most today);
##   - no move takes a bare critter outside its window, nor the roll in a hat.
## Run: godot --headless --path godot --script res://floor_test.gd

const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")
const Behaviours := preload("res://behaviours.gd")
const Host := preload("res://host.gd")
const Wear := preload("res://wear.gd")
const Critter := preload("res://critters/critter.gd")

const DIP := 20.0            # px at full size any move may reach under the floor line
const TAIL_DIP := 27.0       # and a move that is no critter's own: the otter's tail in a tickle, 26
const ROLL_DIP := 4.0        # and the panda's roll: what it reaches sitting, and a pixel
const HANG := {"dragon": 46.0}   # resting on its cloud, the dragon's tail hangs below it (the developer, 2026-12-20): it may reach this far
const STEP := 9.0            # px a 60th of a second may lift or lower a rolling panda: bare 5
                             # (its head comes round that fast), 8 in the wizard hat, the tallest

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func play(sp: String, version: String, b: String, wear: Array) -> Dictionary:
	# The move from start to end in a window as host.gd's: what it drew in
	# all (window pixels), and the most its height changed in one step.
	var spin := Node2D.new()
	spin.position = Vector2(Host.WINDOW, Host.WINDOW) * 0.5
	var track := Node2D.new()
	spin.add_child(track)
	var world := CritterView.Floor.new()
	spin.add_child(world)
	var c = Species.row(sp)["script"].new()
	c.idles = Species.row(sp)["idles"]
	c.species = sp
	c.version = version
	track.add_child(c)
	c.setup(world, 0.0, 1, "sit")
	c.mode_left = INF
	c.tick(1.0 / 60.0)
	if not wear.is_empty():
		c.wear(wear, {})
	var dur: float = Behaviours.REGISTRY[b].dur[1]
	c.start_behaviour(b, dur)
	var all := Rect2()
	var any := false
	var step := 0.0
	var t := 0.0
	while t < dur + 0.5:
		var y: float = c.position.y
		c.tick(1.0 / 60.0)
		step = maxf(step, absf(c.position.y - y))
		track.position = Vector2(-c.position.x, Host.FOOT_DROP)
		var r: Rect2 = CritterView.drawn_rect(c)
		if r.size.x > 0.0:
			all = r if not any else all.merge(r)
			any = true
		t += 1.0 / 60.0
	spin.free()
	return {"rect": all, "step": step, "dip": all.end.y - (Host.WINDOW * 0.5 + Host.FOOT_DROP)}


func outside(r: Rect2) -> float:
	return maxf(maxf(-r.position.x, r.end.x - Host.WINDOW), maxf(-r.position.y, r.end.y - Host.WINDOW))


func _initialize() -> void:
	# The panda's roll, whatever it wears.
	Species.redraw(false)      # the old drawings: homemade critters are made the same way, and they are what comes if the new ones are damaged
	var hats: Array = Wear._load().keys().filter(func(i):
		return not str(i).begins_with("prop:") and Wear.slot(i) == "head" and Wear.fits(i, "panda"))
	check(hats.size() >= 10 and "wizard_hat" in hats, "the panda's head items are read: %d" % hats.size())
	var versions: Array = [""] + Species.DATA["panda"].get("versions", {}).values()
	var rolls := 0
	for version in versions:
		for item in [""] + hats:
			var m := play("panda", version, "panda_roll", [] if item == "" else [item])
			var who := "the %spanda's roll%s" % [version + " " if version != "" else "", " in the " + Wear.item_name(item).to_lower() if item != "" else ""]
			rolls += 1
			if m.dip > ROLL_DIP or outside(m.rect) > 0.0 or m.step > STEP:
				check(false, "%s: %.1f px under its floor line, %.1f px outside its window, %.1f px in one step" % [who, m.dip, outside(m.rect), m.step])
	check(rolls == versions.size() * (hats.size() + 1) and rolls > 30, "every roll was played: %d" % rolls)
	var bare := play("panda", "", "panda_roll", [])
	check(bare.rect.size.x > 100.0 and bare.step > 0.5 and bare.step < 7.0,
		"and it is a roll: %.0f px wide, lifted smoothly as it turns (%.1f px a step at most)" % [bare.rect.size.x, bare.step])
	check(bare.dip <= ROLL_DIP and bare.dip > 0.0, "the bare roll reaches %.1f px under the floor line, as sitting does" % bare.dip)

	# Every critter, every move: near the floor line and inside the window.
	var moves := 0
	var most := 0.0
	var most_of := ""
	for sp in Species.DATA.keys():
		for b in Species.DATA[sp]["idles"]:
			if b in ["nap", "wake_up"] or not Behaviours.REGISTRY.has(b):
				continue   # a nap is its own pose, started another way
			var m := play(sp, "", b, [])
			moves += 1
			if m.dip > most:
				most = m.dip
				most_of = "%s %s" % [sp, b]
			if m.dip > DIP or outside(m.rect) > 0.0:
				check(false, "%s %s: %.1f px under its floor line (%d at most), %.1f px outside its window" % [sp, b, m.dip, int(DIP), outside(m.rect)])
	check(moves > 100, "every move of every critter was played: %d" % moves)
	check(most <= DIP, "the furthest under its floor line is %s, %.1f px" % [most_of, most])

	# The moves that are no critter's own: a wave, dizzy after a throw, a
	# tickle, and the three that clothes give, in those clothes. The jump of
	# a celebration took a panda and an otter in the confetti crown over
	# 20 px out of the top of their windows; it now goes as high as fits.
	check(is_equal_approx(Critter.HEADROOM, Host.WINDOW * 0.5 + Host.FOOT_DROP), "critter.gd knows the room over its feet in host.gd's window")
	var perk := {"dance": "disco_headphones", "fly": "aviator_cap", "celebrate": "confetti_crown"}
	var extra := 0
	var jump := {}
	for sp in Species.DATA.keys():
		for b in ["hello", "dizzy", "tickle", "dance", "fly", "celebrate"]:
			if perk.has(b) and not Wear.fits(perk[b], sp):
				continue
			var m := play(sp, "", b, [perk[b]] if perk.has(b) else [])
			extra += 1
			if b == "celebrate":
				jump[sp] = m.rect.size.y
			var most_dip: float = HANG.get(sp, TAIL_DIP)
			if m.dip > most_dip or outside(m.rect) > 0.0:
				check(false, "%s %s: %.1f px under its floor line (%d at most), %.1f px outside its window" % [sp, b, m.dip, int(most_dip), outside(m.rect)])
	check(extra >= 6 * 8, "the moves that are no critter's own were played: %d" % extra)
	# And it is still a jump: a kitten has the room for all of it.
	var sat := play("kitten", "", "sit_and_look", ["confetti_crown"])
	check(jump.get("kitten", 0.0) > sat.rect.size.y + 60.0, "a kitten celebrating still jumps its full height: %.0f px drawn, %.0f sitting" % [jump.get("kitten", 0.0), sat.rect.size.y])
	check(jump.get("panda", 0.0) > play("panda", "", "sit_and_look", ["confetti_crown"]).rect.size.y + 25.0, "and a panda jumps as high as its window has room for")
	print("FLOOR TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
