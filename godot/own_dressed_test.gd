extends SceneTree
## One of your own critters, dressed in the Shop, in the running game
## (main.gd): what it wears is kept and goes when it is deleted, the bond
## note has its name, and a pack's clothes come and go on it too. The Shop
## itself is in ui_kept_test.gd.
## Run: godot --headless --path godot --script res://own_dressed_test.gd

const Customs := preload("res://customs.gd")
const Economy := preload("res://economy.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")

const ROOT := "user://own_dressed_test"

var fails := 0
var checks := 0


class Notes extends Node:
	var said := []
	func show_note(_icon: Texture2D, _kicker: String, title: String, _sub: String, _accent := "") -> void:
		said.append(title)


class Dressed extends Node:
	var worn := []
	func wear(items: Array, _dyes := {}) -> void:
		worn = items


class Out extends Node:
	# A critter on the desk, as far as dressing it goes.
	var species := ""
	var state := "live"
	var leaving := false
	var critter := Dressed.new()
	func leave(_now := false) -> void:
		leaving = true


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func economy() -> Node:
	var e = Economy.new()
	e.save_path = ROOT + "/economy.json"
	e.infinite_flag = ROOT + "/no_infinite_flag"
	return e


func clear_dir(path: String) -> void:
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func _init() -> void:
	clear_dir(ROOT)
	Customs.dir = ROOT + "/custom"
	DirAccess.make_dir_recursive_absolute(Customs.dir)
	Customs.all_ways_on()
	var id := Customs.add_folder(Fixtures.kitten_kit(ROOT + "/src"))
	Customs.all[id]["name"] = "Lilac"
	var main = load("res://main.gd").new()   # never in the tree: its functions only
	main.economy = economy()
	main.toasts = Notes.new()
	var out := Out.new()
	out.species = id
	main.hosts.append(out)

	main.economy.owned = ["lucky_charm"]
	main.set_worn(id, ["lucky_charm"])
	check(out.critter.worn == ["lucky_charm"], "dressed in the Shop, the one on the desk puts it on: %s" % [out.critter.worn])
	var again := economy()
	again.load_save()
	check(again.outfit(id) == ["lucky_charm"], "and it is still on after a restart: %s" % [again.worn])
	again.free()
	check(main._charm_luck() == 1.5, "its lucky charm brings luck")

	main._on_bond_grew(id, 1)
	main._on_bond_grew("kitten", 1)
	check(main.toasts.said == ["Lilac likes you", "Your kittens like you"], "the bond note has its name: %s" % [main.toasts.said])

	out.critter.worn = []
	main.codes_changed()
	check(out.critter.worn == ["lucky_charm"], "a pack come or gone dresses it again as it does the cast")

	main.remove_homemade(id)
	check(not Customs.all.has(id) and out.leaving, "deleted, it leaves (the test's own ground)")
	check(main._charm_luck() == 1.0, "and its charm's luck goes with it: %s" % main._charm_luck())

	out.critter.free()
	out.free()
	main.toasts.free()
	main.economy.free()
	main.free()
	clear_dir(ROOT)
	print("OWN DRESSED TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
