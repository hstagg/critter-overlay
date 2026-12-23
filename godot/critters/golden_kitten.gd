extends "res://critters/kitten.gd"
## The golden kitten: a special visitor, Legendary only. It is the approved
## kitten rig in a polished gold coat with glitter (art/golden_kitten/, made by
## design/studio/golden_rig.py from the kitten's own parts), so it moves and
## behaves exactly as the kitten does. It comes in three secret tiers within
## Legendary, picked on arrival by VARIANTS' weights (commonest first):
## glitter; lynx (ear tufts, a ruff of cheek fur); royal (cheek ruff, a heart
## gem, star-shine eyes).

const VARIANTS := [["glitter", 60.0], ["lynx", 42.0], ["royal", 24.0]]   # flattened with the unicorn's (tools/economy_sim.py)

static var _variant_textures := {}

var variant := "glitter"


static func pick_variant() -> String:
	var total := 0.0
	for v in VARIANTS:
		total += v[1]
	var r := randf() * total
	for v in VARIANTS:
		r -= v[1]
		if r <= 0.0:
			return v[0]
	return VARIANTS[0][0]


func _define() -> void:
	super()
	species = "golden_kitten"
	if not has_meta("variant_set"):
		variant = pick_variant()
	speed_range = Vector2(48.0, 72.0)   # v2.0: 60 px/s


func set_variant(v: String) -> void:
	variant = v
	set_meta("variant_set", true)


func _load_textures() -> void:
	if _variant_textures.has(variant):
		return
	var tex := {}
	for part in pivots.keys():
		var img := Image.new()
		img.load_svg_from_string(FileAccess.get_file_as_string("res://art/golden_kitten/%s/%s.svg" % [variant, part]), PART_SCALE)
		tex[part] = part_texture(img)
	_variant_textures[variant] = tex


func _sprite(part: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = _variant_textures[variant][part]
	s.centered = false
	s.position = -pivots[part] * PART_SCALE
	s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_sprites.append(s)
	return s


# --- A lucky cat ----------------------------------------------------------------
# lucky_wave: one paw up, beckoning, as a lucky cat's does. Only the dragon
# gets it, for its hoard (dragon_pairs.gd): it isn't among its idles.

func can_do(b: String) -> bool:
	return b == "lucky_wave" or super(b)


func _behaviour_params(p: Dictionary) -> void:
	if act != "lucky_wave":
		super(p)
		return
	var up := _env(act_t, act_len, 0.3)
	var beckon := sin(act_t * TAU * 1.5)
	p.arm = true
	p.arm_dy = (1.0 - up) * 36.0 + 3.0 * beckon * up
	p.arm_rot = (4.0 + 17.0 * beckon) * up
	p.eyes_closed = up > 0.5
	p.blink = false
	p.head_rot += 3.0 * sin(act_t * TAU * 0.75) * up
	p.ear_l += 4.0 * up
	p.ear_r -= 4.0 * up
