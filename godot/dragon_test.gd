extends SceneTree
## Headless checks for the dragon (critters/dragon.gd, docs/split-build-plan.md
## step 7): it is a full-only Legendary visitor in four secret colours, each
## colour's atlas has every clip clips.json promises inside its picture, each
## state plays its own clip, its walk keeps pace with its clouds, a preview
## draws the colour it is asked for, and on a wall it stays upright (the host
## turns and mirrors its spin node; the dragon undoes the turn) and comes
## down its spiral backwards.
## Run: godot --headless --path godot --script res://dragon_test.gd

const Species := preload("res://species.gd")
const Dragon := preload("res://critters/dragon.gd")
const CritterView := preload("res://gui/critter_view.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func upright(c: Node2D) -> bool:
	# No turn left on the screen, and not upside down (a mirror is allowed).
	# Multiplied out here: during _init nothing is in the tree yet, so cached global transforms go stale.
	var g := Transform2D.IDENTITY
	var n: Node = c
	while n is Node2D:
		g = (n as Node2D).transform * g
		n = n.get_parent()
	return absf(g.x.y) < 1e-3 and absf(g.y.x) < 1e-3 and g.y.y > 0.0


func _init() -> void:
	# The species table.
	var row: Dictionary = Species.row("dragon")
	check(Species.has("dragon") and row.rarity_max == "legendary" and Species.is_special("dragon"), "the dragon is a Legendary visitor")
	check(Species.full_only("dragon"), "and only the full edition meets it")
	check(Species.meetable(["kitten", "dragon"], false) == ["kitten"] and Species.meetable(["kitten", "dragon"], true) == ["kitten", "dragon"],
		"free never meets it, full does")
	check(Species.variants("dragon") == ["jade", "azure", "midnight", "imperial"], "four colours, commonest first: %s" % [Species.variants("dragon")])

	# Every colour's atlas: every clip, every frame inside the picture.
	var info := Dragon.info()
	for c in ["walk", "climb", "sit", "nap", "held", "thrown"]:
		check(info.clips.has(c), "clips.json has a %s clip" % c)
	for colour in Species.variants("dragon"):
		var a := Dragon.atlas_for(colour)
		var tex: Texture2D = a.texture
		check(tex != null, "%s: its atlas loads" % colour)
		if tex == null:
			continue
		var whole := Rect2(Vector2.ZERO, tex.get_size())
		var ok := true
		for c in info.clips:
			ok = ok and a.regions[c].size() == int(info.clips[c].frames)
			for r in a.regions[c]:
				ok = ok and whole.encloses(r)
			ok = ok and Rect2(0, 0, 300, 280).encloses(a.bounds[c])
		check(ok, "%s: every frame of every clip is in its %dx%d atlas" % [colour, whole.size.x, whole.size.y])

	# Each state plays its own clip.
	var world := World.new()
	get_root().add_child(world)
	var spin := Node2D.new()
	var track := Node2D.new()
	world.add_child(spin)
	spin.add_child(track)
	var d = Dragon.new()
	d.species = "dragon"
	d.idles = row.idles
	d.set_variant("midnight")
	track.add_child(d)
	d.setup(world, 600.0, -1, "walk")
	check(d.variant == "midnight" and d.art_key() == "dragon/midnight" and d.sheet.texture == Dragon.atlas_for("midnight").texture,
		"it arrives in the colour it is given")
	var seen := {}
	var x0: float = d.position.x
	for i in 120:
		d.tick(1.0 / 30.0)
		if d.clip == "walk":
			seen[d.sheet.region_rect] = true
	check(seen.size() > 16, "it walks through its walk frames (%d)" % seen.size())
	check(absf(d.cycle_px - float(info.stride_px) * d.px()) < 0.5, "a walk cycle carries it as far as its clouds move (%.1f vs %.1f)" % [d.cycle_px, float(info.stride_px) * d.px()])
	check(absf(d.position.x - x0) > 40.0, "and it gets somewhere")
	d._go_sit()
	d.tick(0.1)
	check(d.clip == "sit", "sitting plays sit")
	d._go_loaf(5.0)
	d.tick(0.1)
	check(d.clip == "nap", "napping plays nap")
	d.held = true
	d.tick(0.1)
	check(d.clip == "held", "held plays held")
	d.held = false
	d._go_walk()
	d.airborne = true
	d.air_y = 80.0
	d.air_vy = -200.0
	d.tick(0.01)
	check(d.clip == "thrown", "thrown plays thrown")
	d.airborne = false
	d.air_y = 0.0
	d.tick(0.01)
	check(upright(d) and d.rotation == 0.0, "on the floor it is upright")

	# Up the right wall: the host turns the spin node a quarter left.
	spin.rotation = -PI * 0.5
	d.climbing = true
	d.tick(0.01)
	check(d.clip == "climb", "climbing plays its spiral")
	check(upright(d), "and the dragon stays upright on the wall (rotation %.2f)" % d.rotation)
	var r0: Rect2 = d.sheet.region_rect
	d.tick(0.06)
	var regions: Array = Dragon.atlas_for("midnight").regions.climb
	var up_step: int = regions.find(d.sheet.region_rect) - regions.find(r0)
	# Down the left wall, mirrored by the host.
	spin.rotation = PI * 0.5
	spin.scale = Vector2(-1, 1)
	d.tick(0.01)
	check(upright(d), "upright going down the left wall too (rotation %.2f)" % d.rotation)
	r0 = d.sheet.region_rect
	d.tick(0.06)
	var down_step: int = regions.find(d.sheet.region_rect) - regions.find(r0)
	check(up_step > 0 and down_step < 0, "it spirals up the coil and comes down it backwards (%d, %d)" % [up_step, down_step])
	check(d.sheet.position.x != -d.base_pt.x * d.PART_SCALE, "set off the wall onto the screen")
	spin.rotation = 0.0
	spin.scale = Vector2.ONE
	d.climbing = false
	d.tick(0.01)
	check(upright(d) and d.rotation == 0.0 and d.sheet.position == -d.base_pt * d.PART_SCALE, "and back on the floor, as it was")

	# A preview draws the colour it is asked for.
	var v = CritterView.make("dragon", 104, 96, 0.9, "sit", false, -1, [], false, {}, "imperial")
	get_root().add_child(v)
	check(v.critter.variant == "imperial" and v.critter.sheet.texture == Dragon.atlas_for("imperial").texture, "a preview draws the colour asked for")

	print("DRAGON TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
