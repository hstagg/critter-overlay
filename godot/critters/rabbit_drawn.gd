extends "res://critters/sword_drawn.gd"
## The rabbit, drawn: design/studio/rabbit_*.py. Its clips are in art/drawn/rabbit, and the lop's, whose ears hang and have
## ways of their own, in art/drawn/rabbit_lop.
##
## It hops. Startled out of near_miss it comes away already bounding, twice as fast, and goes on so until it has to stop or
## turn; nothing else makes it bound.
##
## One nap in four it does not lie down to: it throws itself on its side, as a contented rabbit does (rabbit_study.md, "Side flop").

const SHAPES := {"lop": "rabbit_lop"}
const SPEEDS := {"march": 0.65}       # upright, with the toy sword: 40 px a second
const FLOPS := 0.25               # of its naps

var flopping := false             # this nap is one of those


func _define() -> void:
	species = "rabbit"
	speed_range = Vector2(50.0, 74.0)
	super()


func choose_pace() -> String:
	return "bound" if _pose_now() == "bound" else super()


func _aim() -> String:
	if pace == "bound" and _pose_now() != "bound":
		_set_off()
	var to := super()
	return "flop-rest" if to == "nap" and flopping else to


func _go_loaf(duration: float) -> void:
	flopping = has_clip("flop-rest") and rng.randf() < FLOPS
	super(duration)
