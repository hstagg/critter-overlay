extends Window
## The crash report and Report a problem (report.gd): one small window.
##   crash   at the start after a crash: "closed unexpectedly", an optional
##           note, Don't send or Send report. Shown every time, never sent
##           without the press.
##   manual  Settings > System > Report a problem (and Admin): the player
##           says what went wrong; the same report goes with it.
## See what is sent shows the whole report, word for word, before anything
## goes. After Send: sent, or why not, with Try again and Copy the report.

const Palette := preload("res://gui/palette.gd")
const UI := preload("res://gui/ui.gd")
const K := preload("res://gui/controls.gd")
const Report := preload("res://report.gd")

const W := 520
const H := 540

var main: Node
var kind := "manual"
var crash_log := ""                # crash: the end of the log of the run that crashed
var note := ""
var state := "ask"                 # ask, peek, sending, sent, failed
var why := ""
var url := Report.URL
var _drag_from := Vector2i(-1, -1)
var _send_b: Button


func _init() -> void:
	title = "Critter Overlay report"
	borderless = true
	transparent = true
	transparent_bg = true
	unresizable = true
	always_on_top = true
	size = Vector2i(W + 8, H + 10)
	visible = false
	initial_position = Window.WINDOW_INITIAL_POSITION_ABSOLUTE
	close_requested.connect(close)


func open(main_ref: Node, which: String, log := "") -> void:
	main = main_ref
	kind = which
	crash_log = log
	note = ""
	state = "ask"
	if main.get("report_url") != null and main.report_url != "":
		url = main.report_url
	var f := UI.fit(Vector2(W + 8, H + 10))   # the display scale, or smaller to fit
	content_scale_factor = f
	size = Vector2i(Vector2(W + 8, H + 10) * f)
	build()
	if not visible:
		var usable := DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())
		position = usable.position + (usable.size - size) / 2
		show()
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED, get_window_id())
	grab_focus()


func close() -> void:
	if main != null and main.get("report_win") == self:
		main.report_win = null
	hide()
	queue_free()


func report() -> Dictionary:
	# What Send sends, and See what is sent shows.
	var log := crash_log if kind == "crash" else Report.read_end(Report.LOGS.path_join("godot.log"))
	return Report.bundle(kind, note, main.VERSION, main.start_line(), main.settings.data, log)


func send() -> void:
	state = "sending"
	build()
	Report.send(self, report(), url, func(ok: bool, reason: String):
		state = "sent" if ok else "failed"
		why = reason
		print("REPORT %s: %s%s" % [kind, "sent" if ok else "not sent", "" if ok else " (%s)" % reason])
		build())


func _go(to: String) -> void:
	state = to
	build()


func build() -> void:
	for ch in get_children():
		ch.queue_free()
	K.c = Palette.colours(Palette.is_dark())
	K.dark = Palette.is_dark()
	var c := K.c
	var card := PanelContainer.new()
	card.position = Vector2(4, 2)
	card.size = Vector2(W, H)
	var cs := K.box(c.surface, 28, c.outline, 2, c.lip, 5)
	cs.set_content_margin_all(2)
	card.add_theme_stylebox_override("panel", cs)
	add_child(card)
	var col := K.vbox(12)
	card.add_child(K.margins(col, 30, 26, 30, 24))

	var head := K.vbox(6)
	head.add_child(UI.label("CRASH REPORT" if kind == "crash" else "REPORT A PROBLEM", 12, c.acc_ink, 800))
	var titles := {
		"ask": "Critter Overlay closed unexpectedly" if kind == "crash" else "What went wrong?",
		"peek": "What is sent", "sending": "Sending...", "sent": "Sent. Thank you!", "failed": "It didn't send"}
	head.add_child(UI.label(titles[state], 26, c.ink, 600, true))
	col.add_child(head)
	_draggable(head)

	var foot := K.hbox(10)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	match state:
		"ask":
			col.add_child(_para("Sorry about that. A report helps get it fixed: it holds the app's log from when it closed, your settings and your screen sizes. No files, and your Windows user name is taken out. Nothing is sent unless you press Send." if kind == "crash" \
				else "Say what happened in your own words. The app's recent log, your settings and your screen sizes go with it, with your Windows user name taken out. Nothing is sent unless you press Send."))
			var box := _text_box(note, "What were you doing when it closed? (You can leave this empty.)" if kind == "crash" else "What happened, and what did you expect?", true)
			box.text_changed.connect(func():
				note = box.text
				if _send_b != null:
					_send_b.disabled = kind != "crash" and note.strip_edges() == "")
			col.add_child(box)
			foot.add_child(K.button("See what is sent", "bq", "", false, func(): _go("peek")))
			foot.add_child(gap)
			foot.add_child(K.button("Don't send" if kind == "crash" else "Cancel", "bs", "", false, close))
			_send_b = K.button("Send report", "bp", "check", false, send)
			_send_b.disabled = kind != "crash" and note.strip_edges() == ""
			foot.add_child(_send_b)
		"peek":
			col.add_child(_para("This is the whole report, word for word."))
			col.add_child(_text_box(Report.as_text(report()), "", false))
			foot.add_child(gap)
			foot.add_child(K.button("Back", "bp", "", false, func(): _go("ask")))
		"sending":
			col.add_child(_para("One moment."))
			foot.add_child(gap)
		"sent":
			col.add_child(_para("Your report is on its way to the developer. It helps a lot."))
			foot.add_child(gap)
			foot.add_child(K.button("Close", "bp", "", false, close))
		"failed":
			col.add_child(_para(why))
			col.add_child(_para("You can also copy the report and send it yourself, by email or on the project's page."))
			foot.add_child(K.button("Copy the report", "bq", "", false, func(): DisplayServer.clipboard_set(Report.as_text(report()))))
			foot.add_child(gap)
			foot.add_child(K.button("Close", "bs", "", false, close))
			foot.add_child(K.button("Try again", "bp", "", false, send))
	if state in ["sending", "sent", "failed"]:
		var fill := Control.new()
		fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
		col.add_child(fill)
	col.add_child(foot)


func _para(text: String) -> Label:
	var l := UI.label(text, 14, K.c.ink_body, 400)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = W - 64
	return l


func _text_box(text: String, placeholder: String, editable: bool) -> TextEdit:
	# A many-line text box in the look of controls.gd text_field.
	var c := K.c
	var box := TextEdit.new()
	box.text = text
	box.placeholder_text = placeholder
	box.editable = editable
	box.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.custom_minimum_size.y = 120
	box.add_theme_font_override("font", UI.font(500))
	box.add_theme_font_size_override("font_size", 13 if editable else 11)
	var fs := K.box(c.surface if editable else c.ground, 12, c.sec_line, 2)
	fs.set_content_margin_all(10)
	var ff := fs.duplicate()
	ff.border_color = c.acc_ink
	box.add_theme_stylebox_override("normal", fs)
	box.add_theme_stylebox_override("read_only", fs)
	box.add_theme_stylebox_override("focus", ff if editable else fs)
	box.add_theme_color_override("font_color", c.ink)
	box.add_theme_color_override("font_readonly_color", c.ink2)
	box.add_theme_color_override("font_placeholder_color", c.ink2)
	box.add_theme_color_override("caret_color", c.acc_ink)
	return box


func _draggable(node: Control) -> void:
	node.mouse_filter = Control.MOUSE_FILTER_STOP
	node.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			_drag_from = DisplayServer.mouse_get_position() - position if e.pressed else Vector2i(-1, -1)
		elif e is InputEventMouseMotion and _drag_from.x >= 0:
			position = DisplayServer.mouse_get_position() - _drag_from)
