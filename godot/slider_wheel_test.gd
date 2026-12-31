extends SceneTree
## Headless check that the mouse wheel belongs to the page, not to a slider
## the pointer happens to be over (gui/controls.gd, slider()). Godot's sliders
## take the wheel unless told not to, and the page scrolls as well. So a
## player turning the wheel to read down a page moved every slider that
## passed under the pointer a step, with nothing to say so: an hour of the
## 3.5.0 test build on the test VM (tools/soak/vm/hour_run.ps1) left the
## kitten's speed at its fastest that way, and every release before it would
## have done the same.
##   - Godot's own slider does take the wheel here, so this test would see it;
##   - a slider from K.slider does not: the wheel over one scrolls the page
##     it is on and leaves the slider where it was;
##   - every slider in the game comes from K.slider;
##   - a game controller in use elsewhere doesn't reach the app. Godot hands
##     its stick to every open window, also with another program in front: a
##     game played with Settings left open ran the last slider used to its end.
## Run: godot --headless --path godot --script res://slider_wheel_test.gd

const K := preload("res://gui/controls.gd")
const Palette := preload("res://gui/palette.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func page_with(sl: Slider) -> ScrollContainer:
	# A page taller than its room, with the slider a little way down it.
	var page := ScrollContainer.new()
	page.size = Vector2(320, 200)
	var col := VBoxContainer.new()
	var above := Control.new()
	above.custom_minimum_size = Vector2(300, 60)
	var below := Control.new()
	below.custom_minimum_size = Vector2(300, 900)
	col.add_child(above)
	col.add_child(sl)
	col.add_child(below)
	page.add_child(col)
	root.add_child(page)
	return page


func wheel_down(at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_WHEEL_DOWN
	e.pressed = true
	e.factor = 1.0
	e.position = at
	e.global_position = at
	root.push_input(e)


func sources(dir: String, into: Array) -> Array:
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd") and not f.ends_with("_test.gd"):
			into.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			sources(dir.path_join(d), into)
	return into


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	root.size = Vector2i(400, 300)
	K.c = Palette.colours(true)
	K.dark = true

	var plain := HSlider.new()
	plain.min_value = 0
	plain.max_value = 5
	plain.step = 1
	plain.value = 3
	plain.custom_minimum_size = Vector2(200, 28)
	var page := page_with(plain)
	await process_frame
	await process_frame
	wheel_down(plain.get_global_rect().get_center())
	await process_frame
	check(plain.value < 3.0, "Godot's own slider takes the wheel (it is at %s)" % plain.value)
	page.free()

	var changes := [0]
	var sl := K.slider(3, 0, 5, 1, 200, func(_x): changes[0] += 1)
	check(not sl.scrollable, "a slider leaves the wheel to the page")
	page = page_with(sl)
	await process_frame
	await process_frame
	wheel_down(sl.get_global_rect().get_center())
	await process_frame
	check(is_equal_approx(sl.value, 3.0) and changes[0] == 0, "the wheel over a slider leaves it where it was (it is at %s)" % sl.value)
	check(page.scroll_vertical > 0, "and scrolls the page the slider is on")
	page.free()

	check(Input.ignore_joypad_on_unfocused_application, "a controller used in another program leaves it alone")

	# Every slider is made in one place, so none can be left taking the wheel.
	var made := 0
	for path in sources("res://", []):
		var n := FileAccess.get_file_as_string(path).count("Slider.new(")
		if path == "res://gui/controls.gd":
			made = n
		else:
			check(n == 0, "%s makes a slider by itself: use K.slider, which leaves the wheel to the page" % path)
	check(made == 1, "controls.gd makes sliders in one place (%d)" % made)

	print("slider_wheel_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
