extends RefCounted
## Use a picture and Change picture, on My critters (gui/my_critters.gd;
## docs/sticker-critters-beta-plan.md): a file picker, then the picture with
## its background taken out, walking in a preview, with a name, which way it
## faces and a size. Nothing is saved until Keep (customs.gd does the work).
##
## my_critters.gd keeps one of these, so the half-made critter survives the
## page being rebuilt after each choice.

const Customs := preload("res://customs.gd")
const K := preload("res://gui/controls.gd")
const UI := preload("res://gui/ui.gd")
const CritterView := preload("res://gui/critter_view.gd")

const CUTS := [["As it is", -1], ["Gentle", 15], ["Normal", 30], ["Strong", 60]]   # flood-fill tolerance
const SIZES := [["Small", 0.8], ["Normal", 1.0], ["Big", 1.3]]
const PREVIEW_SIZE := Vector2i(220, 170)
const PREVIEW_SCALE := 1.4

var w: Window                      # settings_window.gd
var editing := ""                  # "" | "new" | the id of a kept critter being edited
var source: Image                  # the picked picture, fitted to 512 px
var picture: Image                 # source after the cut-out, as it would be kept
var cut := 2
var faces := "right"
var size_i := 1
var waddle := 1.0                  # how much it rocks and swings its legs, 0 to 2
var squash := 1.0                  # how much each step squashes it, 0 to 2
var name := ""
var error := ""


func editor() -> Control:
	# The picture being made or changed, in a card, with any error above it.
	var c := K.c
	var rows := []
	if error != "":
		rows.append(K.margins(UI.label(error, 13, c.dng_ink, 700), 20, 14, 20, 0))
	rows.append(K.margins(_editor(c), 0, 12, 0, 0))
	return K.card(rows)


func _editor(c: Dictionary) -> Control:
	var h := K.hbox(18)
	var well := PanelContainer.new()
	well.add_theme_stylebox_override("panel", K.box(c.track, 16))
	well.custom_minimum_size = Vector2(PREVIEW_SIZE)
	well.size_flags_vertical = Control.SIZE_SHRINK_BEGIN   # not as tall as the choices beside it, with the critter up in its corner
	var view = CritterView.make(Customs.PREVIEW, PREVIEW_SIZE.x, PREVIEW_SIZE.y, PREVIEW_SCALE, "walk")
	if view.critter != null:
		# Walks to and fro inside the well.
		view.critter.world.left_x = PREVIEW_SIZE.x * 0.3 / PREVIEW_SCALE
		view.critter.world.right_x = PREVIEW_SIZE.x * 0.7 / PREVIEW_SCALE
	well.add_child(view)
	h.add_child(well)

	var form := K.vbox(10)
	form.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	form.add_child(K.text_field(name, "Its name", 40, func(t): name = t))
	if editing == "new":
		form.add_child(_choice("Background", K.seg(CUTS.map(func(x): return x[0]), cut, func(i):
			cut = i
			_refresh()), c))
	form.add_child(_choice("Faces", K.seg(["Left", "Right"], 1 if faces == "right" else 0, func(i):
		faces = "right" if i == 1 else "left"
		_refresh()), c))
	form.add_child(_choice("Size", K.seg(SIZES.map(func(x): return x[0]), size_i, func(i):
		size_i = i
		_refresh()), c))
	# How it moves (design review: a picture that only slides looks poor).
	form.add_child(_choice("Waddle", _motion_slider(waddle, "How much it rocks and swings its legs as it walks", func(x): waddle = x), c))
	form.add_child(_choice("Squash", _motion_slider(squash, "How much each step squashes and bounces it", func(x): squash = x), c))
	var buttons := K.hbox(10)
	buttons.add_child(K.button("Keep" if editing == "new" else "Save", "bp", "check", true, keep))
	buttons.add_child(K.button("Cancel", "bq", "", true, cancel))
	form.add_child(buttons)
	var parts := K.more_info("picture-parts", "Want its legs to move?", [
		"A picture moves as one piece. To give it legs that walk and a tail that swishes, split it into parts in a drawing app:",
		"Get a template from Draw in your own app and open it. Put your picture on a layer underneath, then cut out (or trace) the head, the body and each leg onto the template's layers of the same names.",
		"Save it and bring it in with Draw in your own app. Inkscape is free and works for this.",
	], 300)
	if w.main is Node and not w.main.full():
		# Said before it is opened: every free test player guessed that this
		# was the part that costs, and one called it sly not to say so.
		var ask := K.hbox(4)
		ask.add_child(parts)
		var chip := K.lock_chip()
		chip.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		ask.add_child(K.margins(chip, 0, 3, 0, 0))
		form.add_child(ask)
	else:
		form.add_child(parts)
	h.add_child(form)
	return K.margins(h, 20, 6, 20, 16)


func _motion_slider(value: float, tip: String, set_it: Callable) -> Control:
	# 0 to 2, 1 as it always moved; the preview catches up when it's let go.
	var sl := K.slider(value, 0.0, 2.0, 0.1, 200, set_it)
	sl.tooltip_text = tip
	sl.drag_ended.connect(func(_c): _restyle())
	return K.slider_row_control(sl, "None", "Lots", null)


func _restyle() -> void:
	# New motion on the preview without cutting the background out again.
	if picture != null:
		Customs.set_preview(picture, faces, SIZES[size_i][1], waddle, squash)
		w.rebuild()


func _choice(label: String, control: Control, c: Dictionary) -> Control:
	var r := K.hbox(12)
	var l := UI.label(label, 13, c.ink2, 700)
	l.custom_minimum_size.x = 86
	r.add_child(l)
	r.add_child(control)
	return r


# --- Actions ------------------------------------------------------------------

func pick() -> void:
	var fd := FileDialog.new()
	fd.use_native_dialog = true
	fd.access = FileDialog.ACCESS_FILESYSTEM
	fd.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	fd.filters = PackedStringArray(["*.png, *.jpg, *.jpeg, *.webp ; Pictures"])
	fd.title = "Pick a picture"
	UI.start_in(fd, OS.SYSTEM_DIR_PICTURES)
	fd.file_selected.connect(func(path):
		open_file(path)
		fd.queue_free())
	fd.canceled.connect(fd.queue_free)
	w.add_child(fd)
	fd.popup_centered_ratio(0.6)


func open_file(path: String) -> void:
	# A picked (or, for the Admin page and tests, given) picture into the editor.
	error = Customs.check_file(path)
	var img: Image = Customs.load_picture(path) if error == "" else null
	if img == null:
		if error == "":
			error = "That picture can't be opened, or is over 4096 pixels a side."
		w.rebuild()
		return
	error = ""
	source = img
	cut = 0 if Customs.has_transparency(img) else 2
	faces = "right"
	size_i = 1
	waddle = 1.0
	squash = 1.0
	name = Customs.name_from_path(path)
	editing = "new"
	_refresh()


func edit(id: String) -> void:
	var d: Dictionary = Customs.all[id]
	var img := Image.load_from_file(str(d["_dir"]).path_join("image.png"))
	if img == null or img.is_empty():
		return
	source = img
	cut = 0
	faces = str(d.get("faces", "right"))
	size_i = 0 if float(d.get("size", 1.0)) < 0.9 else (2 if float(d.get("size", 1.0)) > 1.15 else 1)
	waddle = float(d.get("waddle", 1.0))
	squash = float(d.get("squash", 1.0))
	name = str(d.get("name", ""))
	editing = id
	_refresh()


func _refresh() -> void:
	picture = source if CUTS[cut][1] < 0 else Customs.remove_background(source, CUTS[cut][1])
	picture = Customs.trim(picture)
	Customs.set_preview(picture, faces, SIZES[size_i][1], waddle, squash)
	w.rebuild()


func keep() -> void:
	var n := name.strip_edges()
	if n == "":
		n = "My critter"
	var new_id := ""
	if editing == "new":
		new_id = Customs.add(n, [picture], {"faces": faces, "size": SIZES[size_i][1], "waddle": waddle, "squash": squash})
	elif Customs.all.has(editing):
		Customs.all[editing]["name"] = n
		Customs.all[editing]["faces"] = faces
		Customs.all[editing]["size"] = SIZES[size_i][1]
		Customs.all[editing]["waddle"] = waddle
		Customs.all[editing]["squash"] = squash
		Customs.save(editing)
	cancel()
	w.pages.my.came(new_id)


func cancel() -> void:
	editing = ""
	source = null
	picture = null
	error = ""
	Customs.clear_preview()
	w.rebuild()
