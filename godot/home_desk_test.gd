extends SceneTree
## Home's pictures of who is out follow the desk (settings_pages.gd desk_key
## and refresh): godot --headless --path godot -s res://home_desk_test.gd
##
## The desk strip is built with the page (so, until 3.5.0, were the heads under "On your desk").
## Nothing built the page again when a critter was popped, left or arrived, so
## popped critters stayed in Settings until Spawn now or Pause rebuilt it.

const Pages := preload("res://gui/settings_pages.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubWin extends Window:
	# What settings_pages.gd asks of settings_window.gd.
	var main = null
	var pages: RefCounted
	var selected_species := "kitten"
	var dark := false
	var rebuilds := 0
	func rebuild(_keep := true) -> void:
		rebuilds += 1


func out(list: Array) -> Dictionary:
	# main.gd status(), as far as Home's pictures go: [species, tier, napping].
	var desk := []
	var species := []
	for e in list:
		desk.append({"species": e[0], "tier": e[1], "napping": e[2]})
		species.append(e[0])
	return {"desk": desk, "species_out": species}


func _init() -> void:
	K.c = Palette.colours(false)
	var three := out([["kitten", "common", false], ["panda", "rare", false], ["otter", "common", true]])
	var key := Pages.desk_key(three)
	check(key == Pages.desk_key(three.duplicate(true)), "the same critters out: the same pictures")
	check(key != Pages.desk_key(out([["kitten", "common", false], ["otter", "common", true]])), "one popped: not the same")
	check(key != Pages.desk_key(out([["kitten", "common", false], ["panda", "rare", false], ["otter", "common", true], ["kitten", "common", false]])), "one more arrived: not the same")
	check(key != Pages.desk_key(out([["kitten", "common", false], ["panda", "rare", false], ["otter", "common", false]])), "one woke up: not the same")
	check(key != Pages.desk_key(out([["kitten", "common", false], ["panda", "epic", false], ["otter", "common", true]])), "another tier: not the same")
	check(Pages.desk_key({}) == "" and Pages.desk_key(out([])) == "", "nobody out")

	# Rare Hour is on the day it says: [the hour it starts, the time now in
	# minutes, the day]. Once today's has been, the next is tomorrow's.
	for r in [[15, 9 * 60, "today"], [15, 22 * 60 + 28, "tomorrow"], [15, 16 * 60, "tomorrow"], [21, 9 * 60, "tonight"], [21, 22 * 60 + 30, "tomorrow"], [0, 60, "tomorrow"]]:
		var got := Pages._rare_day({"start_h": r[0], "starts_in_min": posmod(r[0] * 60 - r[1], 1440)})
		check(got == r[2], "Rare Hour at %d:00, asked at %d:%02d: %s, not %s" % [r[0], r[1] / 60, r[1] % 60, r[2], got])

	var win := StubWin.new()
	win.pages = Pages.new(win)
	win.pages.desk_shown = key
	win.pages.refresh({"h_luck": null}, out([["kitten", "common", false]]))
	check(win.rebuilds == 1, "Home open and two popped: the page is built again")
	win.pages.refresh({}, out([["kitten", "common", false]]))
	check(win.rebuilds == 1, "on another page nothing is rebuilt for it")
	# _home notes who it was built for, so the rebuilt page is not rebuilt again.
	var src := FileAccess.get_file_as_string("res://gui/settings_pages.gd").replace("\r\n", "\n")
	var home := src.get_slice("\nfunc _home(body: VBoxContainer) -> void:", 1).get_slice("\nfunc ", 0)
	check(home.contains("var s: Dictionary = w.main.status()\n\tdesk_shown = desk_key(s)"), "the Home page notes who its pictures were built for")

	win.pages = null
	win.free()
	print("HOME DESK TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
