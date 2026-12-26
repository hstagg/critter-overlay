extends SceneTree
## Headless checks for the light at the horn of the starry night and neon unicorns (critters/unicorn_drawn.gd): those two have it and no other
## colour does, and in every picture it is on the horn: as far from the middle of the head as the horn is (less as it nods), and never off by a jump.
##
## The drawings are not in git until they are approved. Without them it checks nothing, and says so.
## Run: godot --headless --path godot --script res://unicorn_horn_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	await process_frame
	if not FileAccess.file_exists("res://art/drawn/unicorn/clips.json"):
		print("unicorn_horn_test: NOTHING CHECKED. The new drawings (art/drawn) are not here. 0 checks")
		quit(0)
		return
	var Kit = load("res://drawn_test.gd")
	var Uni = load("res://critters/unicorn_drawn.gd")
	for v in Uni.VARIANTS:
		var h = Kit.Host.new()
		h.world = Kit.World.new()
		h.world.host = h
		get_root().add_child(h)
		h.add_child(h.world)
		var c = Uni.new()
		c.set_variant(v[0])
		h.add_child(c)
		h.critter = c
		c.setup(h.world, 900.0, 1, "sit")
		check(c.light.visible == (v[0] in Uni.LIT), "%s: the light is %s" % [v[0], c.light.visible])
		check(c.light.get_index() < c.pic.get_index(), "%s: the light is behind the pictures" % v[0])
		if v[0] == "starry_night":
			for clip in c.info.clips:
				var was := Vector2.INF
				var off := ""
				c.cur = clip
				var row: Dictionary = c.info.clips[clip]
				var t := 0.0
				for f in row.ticks.size():
					c.cur_t = t + 0.001
					c.look_at = Vector2i(f % 7, f / 7)
					c._show()
					var u: float = c.unit()
					var mid := Vector2(row.head[f * 7], -row.head[f * 7 + 1]) * u
					var far: float = (c.light.position - mid).length() / u
					if not is_equal_approx(c._frame(), f):
						off = "picture %d is shown as %d" % [f, c._frame()]
					elif far < 40.0 or far > 90.0 or (was != Vector2.INF and clip != c.LOOK and (c.light.position - mid - was).length() / u > 60.0):
						off = "picture %d: %.0f from the head's middle" % [f, far]
					was = c.light.position - mid
					t += row.ticks[f] / 30.0
				check(off == "", "%s: the light is at the horn (%s)" % [clip, off])
		h.free()
	print("unicorn_horn_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
