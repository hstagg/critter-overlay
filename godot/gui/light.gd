extends Control
## The purple light a critter stands in (the 3.5.0 look, "Dusk with lights",
## design/ui-3.5/look.md): brightest where the critter is, fading to the
## tile's own colour at its edge. A critter that has been met has its light
## on; one not yet met stands on a flat dark tile (Palette `ph_bg`) as a
## shadow (shadow() below).
##
## It goes in the panel the critter is in, behind it:
##
##     Light.put(well, dark, 16)
##
## The panel is painted in the colour the light fades to, with its corners
## rounded and smooth. Over that the light is one textured shape, a pixel in
## from the panel's edge so its own corners (which are not smoothed) fall on
## the panel's colour. The texture is small (SIZE px a side), made once for
## each kind of light and theme, and stretched: a light has no detail to
## lose. No shader and nothing clipped, so it costs what a flat panel costs
## (the Collection has thirty).

const UI := preload("res://gui/ui.gd")

const SIZE := 64                # the light's picture, px a side
const CORNER_STEPS := 6         # points round each rounded corner
const INSET := 1.0              # px the light stops short of its panel's edge

# Each light: its three colours from the middle out, where the middle one
# falls, the middle of the light and how far it reaches, the last two as
# shares of the tile (look_dark.py's `well` and `stage`).
const KINDS := {
	"tile": {"dark": ["#9E88E6", "#6A50B4", "#3A2C66"], "light": ["#BBA4EE", "#D6C7F5", "#EDE5FB"],
		"mid": 0.52, "centre": Vector2(0.5, 0.64), "reach": Vector2(0.72, 0.80)},
	# Home's desk: the light comes up from the floor.
	"stage": {"dark": ["#9A84E2", "#5E46A8", "#2A2046"], "light": ["#B49CEC", "#D3C3F4", "#EFE8FC"],
		"mid": 0.45, "centre": Vector2(0.5, 1.0), "reach": Vector2(0.46, 1.2)},
}

static var _textures := {}      # by kind and theme
static var _shadows := {}       # shadow(): a material for each colour asked for

var texture: Texture2D
var radii := [0.0, 0.0, 0.0, 0.0]   # top left, top right, bottom right, bottom left


static func put(panel: PanelContainer, dark: bool, radius := 0, top_only := false, kind := "tile") -> void:
	# Lights `panel`. `top_only`: square at the bottom, where the panel is
	# the top of a card. `kind`: "tile" behind one critter, "stage" for
	# Home's desk.
	var s := UI.box(edge(kind, dark), radius)
	if top_only:
		s.corner_radius_bottom_left = 0
		s.corner_radius_bottom_right = 0
	panel.add_theme_stylebox_override("panel", s)
	var l = load("res://gui/light.gd").new()
	l.texture = picture(kind, dark)
	l.radii = [radius, radius, 0.0 if top_only else radius, 0.0 if top_only else radius]
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(l)
	panel.move_child(l, 0)   # behind whatever the panel holds


static func edge(kind: String, dark: bool) -> Color:
	# The colour a light fades to: what the panel under it is painted.
	return Color(KINDS[kind]["dark" if dark else "light"][2])


static func picture(kind: String, dark: bool) -> Texture2D:
	var key := "%s:%s" % [kind, dark]
	if not _textures.has(key):
		var k: Dictionary = KINDS[kind]
		var stops: Array = k["dark" if dark else "light"].map(func(h): return Color(h))
		var img := Image.create(SIZE, SIZE, false, Image.FORMAT_RGBA8)
		for y in SIZE:
			for x in SIZE:
				var uv := Vector2(x + 0.5, y + 0.5) / SIZE
				img.set_pixel(x, y, colour_at(((uv - k.centre) / k.reach).length(), stops, k.mid))
		_textures[key] = ImageTexture.create_from_image(img)
	return _textures[key]


static func colour_at(d: float, stops: Array, mid: float) -> Color:
	# The light's colour `d` of the way out (0 its middle, 1 and past it the edge).
	if d >= 1.0:
		return stops[2]
	if d <= mid:
		return stops[0].lerp(stops[1], d / mid)
	return stops[1].lerp(stops[2], (d - mid) / (1.0 - mid))


static func outline(size: Vector2, radii: Array) -> PackedVector2Array:
	# The tile's shape: a rectangle with each corner rounded by its own radius.
	var pts := PackedVector2Array()
	var corners := [Vector2(0, 0), Vector2(size.x, 0), size, Vector2(0, size.y)]
	var inward := [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]
	for i in 4:
		var r: float = minf(radii[i], minf(size.x, size.y) * 0.5)
		if r <= 0.0:
			pts.append(corners[i])
			continue
		var mid: Vector2 = corners[i] + inward[i] * r
		var from := PI + i * PI * 0.5      # top left starts pointing left, and so on round
		for s in CORNER_STEPS + 1:
			var a := from + PI * 0.5 * s / CORNER_STEPS
			pts.append(mid + Vector2(cos(a), sin(a)) * r)
	return pts


func _draw() -> void:
	if texture == null or size.x <= 0.0 or size.y <= 0.0:
		return
	if size.x <= 2.0 * INSET or size.y <= 2.0 * INSET:
		return
	var pts := outline(size - Vector2(2.0 * INSET, 2.0 * INSET), radii.map(func(r): return maxf(r - INSET, 0.0)))
	var uvs := PackedVector2Array()
	for i in pts.size():
		pts[i] += Vector2(INSET, INSET)
		uvs.append(pts[i] / size)
	draw_polygon(pts, PackedColorArray([Color.WHITE]), uvs, texture)


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()


# --- A picture from a see-through viewport ---------------------------------------------

const STRAIGHT := "shader_type canvas_item;\nvoid fragment() {\n\tCOLOR.rgb /= max(texture(TEXTURE, UV).a, 0.004);\n}\n"
static var _straight: ShaderMaterial


static func straight() -> ShaderMaterial:
	# What is drawn in a see-through viewport comes out with its colours already
	# multiplied by how solid they are, and drawing that on the page multiplies
	# them again: whatever was half gone (confetti, a rain cloud, the dragon's
	# smoke) turned nearly black as it faded. This takes the first one out.
	# By the picture's own alpha, not COLOR.a: that has the node's fade in it
	# too (modulate), and a card fading in would flash too bright.
	if _straight == null:
		_straight = ShaderMaterial.new()
		_straight.shader = Shader.new()
		_straight.shader.code = STRAIGHT
	return _straight


# --- A critter not yet met -------------------------------------------------------------

const SHADOW := "shader_type canvas_item;\nuniform vec4 tint : source_color = vec4(1.0);\nvoid fragment() {\n\tCOLOR = vec4(tint.rgb, texture(TEXTURE, UV).a * tint.a);\n}\n"


static func shadow(colour: Color) -> ShaderMaterial:
	# What turns a critter's picture into its shadow: its shape in one flat
	# colour (Palette `sil`), with none of its own colours showing through.
	# For the view the critter is drawn in (a SubViewportContainer or the
	# TextureRect a still leaves), not the critter. It was a black `modulate`
	# on the critter, which can only darken: on a dark tile the shadow was
	# nearly the tile's colour and a new player's Collection looked empty.
	var key := colour.to_html()
	if not _shadows.has(key):
		var sh := Shader.new()
		sh.code = SHADOW
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("tint", colour)
		_shadows[key] = m
	return _shadows[key]
