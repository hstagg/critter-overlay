extends SceneTree
## The Settings pages built hidden soon after start (main.gd _warm_pages,
## gui/settings_window.gd warm), so a page's first opening is not slow: warm
## builds the page asked for, shows nothing, leaves the page the window
## opens on as it was, and does nothing while the window is showing.
## The real pages need the whole game behind them, so rebuild is a stand-in
## here that notes what it was asked to build; the VM's timed run checks the
## real ones.
## Run: godot --headless --path godot --script res://warm_pages_test.gd

const SettingsWindow := preload("res://gui/settings_window.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class Win extends SettingsWindow:
	var built := []
	func rebuild(_keep_scroll := true) -> void:
		built.append([page, visible])


func _init() -> void:
	var w := Win.new()
	root.add_child(w)
	var main := Node.new()
	w.page = "home"
	w.warm(main, "shop")
	check(w.built == [["shop", false]], "warm builds the Shop while hidden (%s)" % [w.built])
	check(w.page == "home", "the window still opens on its own page (%s)" % w.page)
	check(not w.visible, "warm shows nothing")
	check(w.pages != null, "warm makes the pages it builds with")
	w.warm(main, "critters")
	check(w.built[-1] == ["collection", false], "an old page name is built as its page now")
	# Showing: the pages load as they are shown, and warm leaves it alone.
	w.visible = true
	var n := w.built.size()
	w.warm(main, "collection")
	check(w.built.size() == n, "warm does nothing while the window is showing")
	var warmed: Array = load("res://main.gd").WARM_PAGES
	check(SettingsWindow.NAV.all(func(x): return x[0] in warmed),
		"main.gd warms every page in the sidebar (%s)" % [warmed])
	w.free()
	main.free()
	print("WARM PAGES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails > 0 else 0)
