extends "res://critters/drawn.gd"
## A drawn critter that can hold the toy sword in both paws, in front, point up (design/studio/ottsq_sword.py): the files of those that do
## stand on this one. Without the sword it is drawn.gd and nothing else.
##
## Holding it is a way of being, so it stands and sits in poses of its own (`guard`, `guard-sit`) and walks upright (`march`). For anything
## else it needs its paws, and the joins between the poses put the sword down and pick it up:
##   sitting, it lays it on the ground in front (`sword-down`), and picks it up when it is done (`sword-up`);
##   on all fours, on a wall, in the hand or in the air it has it at its side or on its back (`sword-away`, `sword-out`).
## Where the sword is in each picture is the exporter's to say, as for anything worn.

const HOLDING := {"stand-rest": "guard-rest", "sit-rest": "guard-sit-rest"}


func armed() -> bool:
	return "toy_sword" in worn and has_clip("guard-rest")


func choose_pace() -> String:
	# To meet somebody it goes as it always does, with the sword on its back, and has its paws free when it gets there.
	return "march" if armed() and not paired and wall.is_empty() else super()


func _aim() -> String:
	var a := super()
	return HOLDING.get(a, a) if armed() and not paired and scene == "" and goal == INF and wall.is_empty() else a


func _mind_the_ends() -> void:
	# No floor ahead for what it wants to do (the kitten's hunt): it sees that before it puts its sword away for it, not after.
	if armed() and act != "" and cur != act and wall.is_empty() and _pose_now() == "guard" and info.clips[act].way.x > 0.0 and not _room_for(act):
		act = ""
		_go_sit()
		standing = true
	super()


func _next() -> String:
	var n := super()
	if not armed():
		return n
	match n:
		"sword-away":
			if face_shown != facing and wall.is_empty():
				return "guard-turn"        # it turns round without putting it away
			if _start_of("lie-down") == "sit" and _start_of(todo[0] if not todo.is_empty() else _aim()) == "loaf":
				return "guard-down"        # to lie down it sits and lays the sword beside it first
		"stand-up":
			return "sword-up"              # it does not leave without it
		"sit-down":
			return "sword-out"
		"flop":
			return "sword-out" if _start_of(n) == "stand" else n      # nor lie on it. (The rabbit's flop is from lying down, with the sword on the ground)
		"get-up":
			return "loaf-up"
	return n


func poke() -> void:
	if armed() and cur == "march":
		_go_sit()                          # walked into: it stops, and does not drop on to all fours for it
		standing = true
		return
	super()
