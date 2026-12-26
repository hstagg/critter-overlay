extends SceneTree
## Headless checks for the Redeem box on the Edition and codes page, as a
## player who has just paid meets it:
##   - a code copied without its end is refused, and the next paste takes its
##     place. It used to go in after it, so the right code was refused too;
##   - with the full edition redeemed, the page still says where the Supporter
##     Pack is.
## Run: godot --headless --path godot --script res://code_box_test.gd

const Admin := preload("res://admin.gd")   # the test key and its codes
const Codes := preload("res://codes.gd")
const K := preload("res://gui/controls.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Palette := preload("res://gui/palette.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class Game extends Node:
	var codes := Codes.new()
	func redeem_code(text: String) -> Dictionary:
		return codes.redeem(text)


class Win extends Window:
	var main: Node
	var page := "home"                # as settings_window.gd has it: the Behaviour Book's page asks
	var pages: RefCounted
	var section: Control
	func rebuild(_keep := true) -> void:
		if section != null:
			section.free()
		section = pages._codes_section()
		add_child(section)
	func box() -> TextEdit:
		return section.find_children("*", "TextEdit", true, false)[0]
	func says(text: String) -> bool:
		return section.find_children("*", "Label", true, false).any(func(l): return text in l.text)


func _initialize() -> void:
	K.c = Palette.colours(true)
	var game := Game.new()
	game.codes.path = OS.get_temp_dir().path_join("critter_code_box_test.json")   # never the player's own codes
	for end in ["", ".tmp", ".bak"]:
		DirAccess.remove_absolute(game.codes.path + end)
	game.codes.trust(Admin.TEST_KEYS)
	var w := Win.new()
	w.main = game
	root.add_child(game)
	root.add_child(w)
	w.pages = Pages.new(w)
	w.rebuild()
	var code: String = Admin.TEST_CODES.full

	w.box().insert_text_at_caret(code.left(60))
	w.pages.code_text = w.box().text
	w.pages._redeem()
	await process_frame
	check(w.says("doesn't look right"), "a code without its end is refused")
	w.box().insert_text_at_caret(code)     # as a paste does: over what is picked out
	check(w.box().text == code, "and the next paste takes its place (%d characters, not %d)" % [w.box().text.length(), code.length()])
	w.pages.code_text = w.box().text
	w.pages._redeem()
	await process_frame
	check(game.codes.has_full(), "so the whole code opens the full edition")
	check(w.box().text == "", "and the box is empty again")
	check(w.says("Supporter Pack"), "somebody who bought the full edition still reads about the Supporter Pack")

	game.codes.redeem(Admin.TEST_CODES.supporter)
	w.rebuild()
	check(not w.says("A code unlocks the Supporter Pack"), "until they have it")

	for end in ["", ".tmp", ".bak"]:
		DirAccess.remove_absolute(game.codes.path + end)
	print("code_box_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
