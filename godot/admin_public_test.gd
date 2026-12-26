extends SceneTree
## Headless check of the card at the top of the Admin page (gui/admin_page.gd):
## what this copy is, and which version players have. The public version is
## only ever what the updater last heard from GitHub; until it has heard
## anything the card says so and names none.
## Run: godot --headless --path godot --script res://admin_public_test.gd

const Page := preload("res://gui/admin_page.gd")
const Updater := preload("res://updater.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubMain extends Node:
	const VERSION := "3.6.96"
	var updater: Node


class StubWin extends Window:
	var main = null


func words(n: Node) -> String:
	var out := (n as Label).text + "\n" if n is Label else ""
	for c in n.get_children():
		out += words(c)
	return out


func _init() -> void:
	# --- The words, by where this copy stands.
	var s := Page.standing("3.6.96", false, "3.5.0", "Today, 14:02")
	check(s.copy == "3.7 beta 7 · admin" and s.mark == "Not public", "a beta is named as a beta, and is not public")
	check(s.public == "3.5.0" and "Today, 14:02" in s.public_says, "with the public version and when GitHub was asked")
	check(Page.standing("3.6.0", false, "3.5.0", "").mark == "Not public", "a version not out yet is not public")
	s = Page.standing("3.6.0", false, "3.6.0", "")
	check(s.mark == "Public" and "same number" in s.copy_says, "the same number as players have says so")
	check(Page.standing("3.5.0", false, "3.6.0", "").mark == "Older than public", "and so does one that is behind")
	s = Page.standing("3.5.0", true, "3.5.0", "")
	check(s.mark == "Not public" and s.copy.begins_with("From source"), "the code run from source is never called public, whatever its number")
	s = Page.standing("3.6.96", false, "", "")
	check(s.public == "Not checked yet" and s.mark == "", "before GitHub has answered it names no public version, and does not judge this one")

	# --- The card, with a real updater that asks nobody.
	K.c = Palette.colours(true)
	K.dark = true
	var win := StubWin.new()
	win.main = StubMain.new()
	var u := Updater.new()
	u.dir = "user://admin_public_test"
	win.main.updater = u
	var page := Page.new(win)
	page._public = K.margins(page._public_card(), 0, 0, 0, 0)
	u.changed.connect(page._public_again)
	check("Not checked yet" in words(page._public), "a new copy's card says not checked yet")
	u.release = {"version": "3.6.0"}
	u._store.last_net = Time.get_unix_time_from_system()
	u._to("current")   # as after a check
	var t := words(page._public)
	check("3.6.0" in t and "Today" in t and not "Not checked yet" in t, "a check that ends while the page is open changes the card")
	check(page._public.get_child_count() == 1, "and leaves one card")
	page._public.free()
	u._to("idle")      # news once the page is gone
	check(u.get_child_count() == 0, "and nothing here asks GitHub")

	u.free()
	win.main.free()
	win.free()
	print("ADMIN PUBLIC TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
