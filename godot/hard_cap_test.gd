extends SceneTree
## main.gd's HARD_MAX: never more critters out than this, whatever the
## settings. Each way a critter arrives by itself has to keep to it. One did
## not: after a long break with Tidy up on, coming back brought the "start
## with" critters without looking, and in timer mode groups had kept arriving
## all through the break, up to the limit (found by reading, 2026-12-06).
##
## main.gd cannot be run headless, so this reads the functions.
## Run: godot --headless --path godot --script res://hard_cap_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func body_of(src: String, head: String) -> String:
	return src.get_slice("\n" + head, 1).get_slice("\nfunc ", 0)


func _init() -> void:
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	check(src.contains("\nconst HARD_MAX := 25 "), "the limit is 25")
	var arrive := body_of(src, "func _arrive() -> void:")
	check(arrive.strip_edges().begins_with("if hosts.size() >= HARD_MAX:") and arrive.find("return") < arrive.find("arrivals += 1"),
		"an arrival is refused at the limit, before anything else, whoever asks for it")
	check(body_of(src, "func _on_came_back() -> void:").contains("_arrive()"), "coming back from a break arrives through it")
	check(body_of(src, "func _group() -> void:").contains("HARD_MAX - hosts.size()"), "a timer group is cut to the room left")
	var spawn_now := body_of(src, "func spawn_now() -> bool:")
	check(spawn_now.find("if hosts.size() >= HARD_MAX:") >= 0 and spawn_now.find("if hosts.size() >= HARD_MAX:") < spawn_now.find("pay_spawn"),
		"Spawn now is refused at the limit before it costs anything")
	# A treat was paid for: only the critter it calls uses it up.
	var spawn := body_of(src, "func _spawn(")
	check(spawn.contains("next_treat(_can_call) if sp == \"\" and keep_tier == \"\" and kind == \"roam\"") and spawn.contains("if treat != \"\" and sp == treat:"),
		"a treat calls its critter to the desk, and waits if another comes")
	check(spawn.find("sp = treat") >= 0 and spawn.find("sp = treat") < spawn.find("var asked := sp") and spawn.contains("if asked == \"\" and tier == \"common\""),
		"no homemade critter comes in its place")
	check(not body_of(src, "func _pick_species(").contains("treat"), "nor is it spent on a walker along the edges")
	print("HARD CAP TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
