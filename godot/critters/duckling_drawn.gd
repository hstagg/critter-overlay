extends "res://critters/sword_drawn.gd"
## The duckling, drawn: design/studio/duckling_*.py. Its clips are in art/drawn/duckling. The brown duckling and the cygnet are colourings of it.

const ALWAYS := {"": ["puddle"]}   # of splash_play: under it, in that scene alone
const DREAMS := 0.08                # of the breaths it takes asleep, this many turn into a dream of swimming: about one a minute


func _define() -> void:
	species = "duckling"
	speed_range = Vector2(36.0, 52.0)
	super()


func _begin(b: String, duration: float) -> void:
	# A round of its dance is four seconds long: four seconds of dancing is one round, not two.
	super(b, duration - 0.1)


func _next() -> String:
	var to := super()
	if cur == "nap" and to == "nap" and has_clip("nap_dream") and rng.randf() < DREAMS:
		return "nap_dream"
	return to


func _dress(w: Dictionary, c: Dictionary, f: int) -> void:
	# The puddle is only looked up in its own scene.
	if w.id == "puddle" and cur != "splash_play-b":
		w.node.visible = false
		return
	super(w, c, f)


func made_up(clip: String, t_: float, length: float) -> float:
	# It has to be exactly there when it lands on the dragon's tail (duckling_dragon.py): made up in the hop.
	return smoothstep(2.14, 2.62, t_) if clip == "dragon_surf-a" else super(clip, t_, length)
