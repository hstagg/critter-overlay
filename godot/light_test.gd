extends SceneTree
## Headless check of the light a critter stands in and the shadow of one not
## yet met (gui/light.gd), the half of the 3.5.0 look that is drawn rather
## than coloured:
##   - the light's picture is brightest where the critter stands and has
##     faded to its panel's colour by the corners, in both themes;
##   - its shape keeps inside its panel, rounded where the panel is;
##   - put() paints the panel and goes in behind what the panel holds;
##   - a shadow is one flat colour a person can tell from its tile, and the
##     pages use it (no black tint, which only darkens: on a dark tile the
##     Collection of a new player looked empty);
##   - Home stands its critters large when few are out and still fits seven,
##     and nothing on it repeats the sidebar's card.
## Run: godot --headless --path godot --script res://light_test.gd

const Light := preload("res://gui/light.gd")
const Palette := preload("res://gui/palette.gd")
const Pages := preload("res://gui/settings_pages.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _init() -> void:
	for dark in [true, false]:
		var theme := "dark" if dark else "light"
		for kind in Light.KINDS:
			var k: Dictionary = Light.KINDS[kind]
			var tex := Light.picture(kind, dark)
			check(tex == Light.picture(kind, dark), "%s %s: the picture is made once" % [theme, kind])
			var img := tex.get_image()
			var at := Vector2i(clampi(int(k.centre.x * Light.SIZE), 0, Light.SIZE - 1), clampi(int(k.centre.y * Light.SIZE), 0, Light.SIZE - 1))
			var middle := img.get_pixelv(at)
			var corner := img.get_pixel(0, 0)
			check(corner.is_equal_approx(Light.edge(kind, dark)), "%s %s: it has faded to its panel's colour by the top corner" % [theme, kind])
			check(Palette.contrast(middle, corner) >= 1.25, "%s %s: the light can be seen (%.2f)" % [theme, kind, Palette.contrast(middle, corner)])
			if dark:
				check(middle.get_luminance() > corner.get_luminance(), "dark %s: brightest where the critter stands" % kind)
		# A critter drawn nearly black (a homemade one can be) must show
		# where it stands: the light's middle and the ring round it.
		var stops: Array = Light.KINDS.tile["dark" if dark else "light"]
		for h in stops.slice(0, 2):
			check(Palette.contrast(Color("#1E1A1A"), Color(h)) >= 2.0, "%s: a critter drawn nearly black shows on %s (%.2f)" % [theme, h, Palette.contrast(Color("#1E1A1A"), Color(h))])
		var c := Palette.colours(dark)
		check(Palette.contrast(c.sil, c.ph_bg) >= 1.2, "%s: a shadow can be told from its tile" % theme)
		for t in Palette.TIERS:
			check(Palette.contrast(Palette.tier(t, dark).ink, c.tag_bg) >= 4.5, "%s: a %s critter's name reads on its tag" % [theme, t])

	check(Light.colour_at(0.0, [Color.RED, Color.GREEN, Color.BLUE], 0.5) == Color.RED
		and Light.colour_at(0.5, [Color.RED, Color.GREEN, Color.BLUE], 0.5) == Color.GREEN
		and Light.colour_at(3.0, [Color.RED, Color.GREEN, Color.BLUE], 0.5) == Color.BLUE, "the light runs through its three colours, middle to edge")

	# Its shape.
	var size := Vector2(120, 80)
	var pts := Light.outline(size, [16.0, 16.0, 0.0, 0.0])
	check(pts.size() == 2 * (Light.CORNER_STEPS + 1) + 2, "rounded at the top, square at the bottom: %d points" % pts.size())
	var inside := true
	for p in pts:
		inside = inside and Rect2(Vector2.ZERO, size).grow(0.01).has_point(p)
	check(inside, "and every point is inside its panel")
	check(pts[0].is_equal_approx(Vector2(0, 16)) and pts[Light.CORNER_STEPS].is_equal_approx(Vector2(16, 0)), "the top left corner turns from the left side to the top")
	check(Light.outline(Vector2(20, 20), [50.0, 50.0, 50.0, 50.0]).size() == 4 * (Light.CORNER_STEPS + 1), "a radius too big for its panel is cut to fit")

	# In a panel.
	var panel := PanelContainer.new()
	var held := Control.new()
	panel.add_child(held)
	Light.put(panel, true, 16, true)
	var box: StyleBoxFlat = panel.get_theme_stylebox("panel")
	check(panel.get_child(0) is Light and panel.get_child(1) == held, "the light goes in behind what its panel holds")
	check(box.bg_color.is_equal_approx(Light.edge("tile", true)) and box.corner_radius_top_left == 16 and box.corner_radius_bottom_left == 0,
		"and the panel is painted in the colour the light fades to, rounded where it is")
	check(panel.get_child(0).mouse_filter == Control.MOUSE_FILTER_IGNORE, "it takes no clicks")
	panel.free()

	# The shadow.
	var m := Light.shadow(Color("#43366F"))
	check(m == Light.shadow(Color("#43366F")) and m != Light.shadow(Color("#CDBFE8")), "one shadow material for each colour")
	check((m.get_shader_parameter("tint") as Color).is_equal_approx(Color("#43366F")), "in the colour asked for")
	check(Light.SHADOW.contains("texture(TEXTURE, UV).a") and not Light.SHADOW.contains("texture(TEXTURE, UV).rgb"), "it keeps the critter's shape and none of its colours")
	var pages := FileAccess.get_file_as_string("res://gui/settings_pages.gd")
	var collection := FileAccess.get_file_as_string("res://gui/collection.gd")
	check(not pages.contains("Color(0, 0, 0, 0.") and not collection.contains("Color(0, 0, 0, 0."), "no page darkens a critter to make its shadow")
	check(pages.count("Light.shadow(c.sil)") == 2 and collection.count("Light.shadow(c.sil)") == 1, "a critter's page, its version tiles and its Collection card use the shadow")

	# Home.
	check(Pages.desk_cell(1)[0] > Pages.desk_cell(4)[0] and Pages.desk_cell(4)[0] > Pages.desk_cell(7)[0], "the fewer are out, the larger each stands")
	for n in range(1, 8):
		var cell: Array = Pages.desk_cell(n)
		check(n * cell[0] + (n - 1) * Pages.DESK_GAP <= Pages.DESK_ROOM, "%d out fit the strip" % n)
		check(cell[1] + 40 <= Pages.STAGE_H, "%d out, with their names, fit the stage's height" % n)
	var home := pages.replace("\r\n", "\n").get_slice("\nfunc _home(body: VBoxContainer) -> void:", 1).get_slice("\nfunc ", 0)
	check(not home.contains("Focused for") and not home.contains("\"On your desk\"") and not home.contains("h_focus"), "Home does not say again what the sidebar's card says")
	check(home.find("On your desk now") < home.find("Rare luck") and home.contains("Light.put(scene, w.dark, 16, false, \"stage\")"), "the desk comes first, in its light")
	var side := FileAccess.get_file_as_string("res://gui/settings_window.gd")
	check(side.contains("live[\"faces\"]") and side.contains("Pages.desk_key(s)"), "the sidebar's card pictures the critters out, and follows who is out")

	print("LIGHT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
