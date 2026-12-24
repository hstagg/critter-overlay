extends "res://critters/kitten.gd"
## The golden kitten: a special visitor, Legendary only. It is the approved
## kitten rig in a polished gold coat with glitter (art/golden_kitten/, made by
## design/studio/golden_rig.py from the kitten's own parts), so it moves and
## behaves exactly as the kitten does. It comes in three secret tiers within
## Legendary, picked on arrival by VARIANTS' weights (commonest first):
## glitter; lynx (ear tufts, a ruff of cheek fur); royal (cheek ruff, a heart
## gem, star-shine eyes).

const VARIANTS := [["glitter", 60.0], ["lynx", 42.0], ["royal", 24.0]]   # flattened with the unicorn's (tools/economy_sim.py)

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


func art_key() -> String:
	# Each colour is a set of its own, in art/golden_kitten/<variant>/.
	return "golden_kitten/" + variant
