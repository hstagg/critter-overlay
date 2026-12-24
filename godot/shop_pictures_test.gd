extends SceneTree
## The Shop's pictures are drawn a few at a time (gui/critter_view.gd
## picture(), AT_ONCE).
##
## Each tile shows the critter wearing the item, drawn by a critter and a
## viewport of its own that are let go once their picture is taken. The Shop
## asks for about 70. All drawn at once, the first look at a critter's clothes
## held the game still for 0.6 to 1.5 s while 70 critters were built, and its
## memory jumped by about 420 MB (the test VM, 2026-12-24).
##   - no more than AT_ONCE are being drawn, in the page's order;
##   - every one gets its turn, and has its size before it;
##   - no turn is ever kept, or every later picture would stay blank: not by
##     a page thrown away half drawn, a critter that is gone, or a view whose
##     viewport goes while it draws.
## Headless, nothing is drawn: the test says each frame was (drawn()), and
## there is no picture to read back (Godot says so, "t" is null, for each), so
## a view done with stays as it is.
## Run: godot --headless --path godot --script res://shop_pictures_test.gd

const CritterView := preload("res://gui/critter_view.gd")
const Wear := preload("res://wear.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func page(species: String, n: int) -> Control:
	var grid := GridContainer.new()
	var items := Wear.ITEMS.keys().filter(func(i): return Wear.fits(i, "kitten"))
	for i in n:
		grid.add_child(CritterView.picture(species, 120, 84, 0.62, [items[i]]))
	root.add_child(grid)
	return grid


func built(grid: Control) -> Array:
	var out := []
	for i in grid.get_child_count():
		if grid.get_child(i).critter != null:
			out.append(i)
	return out


func drawn() -> void:
	await process_frame
	RenderingServer.frame_post_draw.emit()


func _initialize() -> void:
	await process_frame
	var most := CritterView.AT_ONCE
	var n := most * 3 + 2
	var a := page("kitten", n)
	check(built(a) == range(most), "the first %d on the page are drawn first: %s" % [most, built(a)])
	check(a.get_children().all(func(v): return v.custom_minimum_size == Vector2(120, 84)), "the others have their size while they wait, so no tile jumps")
	var peak := 0
	var in_order := true
	for i in 60:
		await drawn()
		peak = maxi(peak, CritterView._drawing)
		in_order = in_order and built(a) == range(built(a).size())
		if built(a).size() == n:
			break
	check(peak == most, "never more than %d at a time: %d" % [most, peak])
	check(in_order, "the rest follow in the page's order")
	check(built(a).size() == n, "and every one gets its turn: %d of %d" % [built(a).size(), n])
	for i in 6:
		await drawn()
	check(CritterView._drawing == 0, "drawn, each gives its turn back: %d kept" % CritterView._drawing)
	a.free()

	# Another critter picked while the pictures are still being drawn.
	var b := page("kitten", n)
	check(CritterView._drawing == most and built(b).size() == most, "a new page, half drawn")
	b.free()
	check(CritterView._drawing == 0, "thrown away, it keeps no turn: %d kept" % CritterView._drawing)
	var c := page("panda", 3)
	check(built(c).size() == 3, "and the next page is drawn at once")
	c.free()

	# A homemade critter deleted before its turn has nothing to draw.
	var d := page("custom:gone", most + 1)
	check(CritterView._drawing == 0 and built(d).is_empty(), "a critter that is gone takes no turn: %d kept" % CritterView._drawing)
	d.free()

	# Their viewports gone while they draw: they end there, and the rest go on.
	var e := page("kitten", n)
	for i in most:
		e.get_child(i)._vp.free()
	for i in 60:
		await drawn()
	check(CritterView._drawing == 0 and built(e) == range(most, n), "views that cannot finish give their turns back: %d kept, %d of the other %d drawn" % [CritterView._drawing, built(e).size(), n - most])
	e.free()

	# Drawn to the end, thrown away part way through its second dozen, and
	# drawn again, over and over: the count comes back to nothing.
	for round in 5:
		for frames in [60, 4, 60]:
			var p := page("kitten", n)
			for i in frames:
				await drawn()
			check(frames == 4 or built(p).size() == n, "round %d: all drawn" % round)
			check(frames != 4 or (CritterView._drawing > 0 and built(p).size() > most and built(p).size() < n), "round %d: thrown away part way (%d built)" % [round, built(p).size()])
			p.free()
	check(CritterView._drawing == 0, "drawn, thrown away and drawn again, no turn is kept: %d" % CritterView._drawing)

	print("SHOP PICTURES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
