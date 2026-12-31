extends RefCounted
## The pages of the Settings window (My critters is in my_critters.gd), built to the design canvas
## (design/gui/pages1.py and pages2.py). Each control writes to settings.gd
## through set(); main.gd applies the change.

const Palette := preload("res://gui/palette.gd")
const Economy := preload("res://economy.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const K := preload("res://gui/controls.gd")
const Species := preload("res://species.gd")
const Settings := preload("res://settings.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Light := preload("res://gui/light.gd")
const Collection := preload("res://gui/collection.gd")
const Wear := preload("res://wear.gd")
const Prop := preload("res://prop.gd")
const MyCritters := preload("res://gui/my_critters.gd")
const BookPage := preload("res://gui/book_page.gd")
const Album := preload("res://gui/book_album.gd")
const Customs := preload("res://customs.gd")
const Codes := preload("res://codes.gd")
const Book := preload("res://book.gd")

const REPO := "https://github.com/hstagg/critter-overlay"   # the update pages (updater.gd); moves with the repo
const HOME := "https://critteroverlay.itch.io/critter-overlay"   # the public page: Help
const BUY := "https://critteroverlay.itch.io/full-edition"       # the page that sells the full edition's code
const PRICE := "$4.99"   # said in the app, and on the page BUY opens; "" says only that it is one payment
const TIER_NAMES := ["Common", "Rare", "Epic", "Legendary"]
const DESK_CELL := 80              # px across, a critter's place on Home's desk strip when the desk is full (desk_cell)
const STAGE_H := 240               # px high, the lit stage the desk strip stands on
const DESK_GAP := 18               # between two places
const DESK_ROOM := 716             # the strip: the page's 788 less its card's and its own margins (720), a little to spare

var w: Window                      # settings_window.gd
var desk_shown := ""               # Home: who its pictures were built for (desk_key)
var shortcut_note := ""
var admin_page: RefCounted
var book: RefCounted               # book_album.gd, kept for the page it is open at
var my: RefCounted                 # my_critters.gd, kept so its view and a half-made critter survive a rebuild


func _init(win: Window) -> void:
	w = win
	my = MyCritters.new(win)
	book = Album.new(win)


func S():
	return w.main.settings


func set_value(key: String, v, rebuild := false) -> void:
	S().set_value(key, v)
	if rebuild:
		w.rebuild()


func build(page: String, body: VBoxContainer) -> void:
	match page:
		"home": _home(body)
		"critter": _critter(body)
		"my_critters": my.build(body, header)
		"collection": _collection(body)
		"book": book.build(body)
		"shop": _shop(body)
		"focus", "world", "sound", "system", "codes": _settings(page, body)
		"admin":
			if admin_page == null:
				admin_page = load("res://gui/admin_page.gd").new(w)   # admin build only
			admin_page.build(body)


# Settings' tabs: the page's name, and the tab's words. Each of the first
# four was a page with its own row in the sidebar and keeps that page's name
# (its settings' prefix too), so whatever opened "system" still does: it is
# Settings on the App tab. "codes" is where a code is redeemed, and the one
# place anything locked sends the player: open_settings("codes") in main.gd,
# w.go("codes") from a page.
const TABS := [["focus", "Desk"], ["world", "World"], ["sound", "Sound"], ["system", "App"], ["codes", "Edition and codes"]]
# What each tab holds, said under the tabs.
const TAB_SAYS := {
	"focus": "Critters gather while you work and curl up for a nap when you step away.",
	"world": "How the living world behaves, and how rare things get.",
	"sound": "Little squeaks, peeps and bloops when you pop a critter.",
	"system": "Startup, shortcuts, updates and the small print.",
	"codes": "Which edition you have, and where to get the full one. You get a code when you buy the full edition or a pack; paste it in below.",
}


func _settings(tab: String, body: VBoxContainer) -> void:
	# One page with a tab for each page of settings there was (Desk was
	# Focus, App was System). Each tab is built by what built the page, so
	# every control is the one it was and writes what it wrote.
	var c := K.c
	var top := K.vbox(14)
	top.add_child(UI.label("Settings", 32, c.ink, 600, true))
	var keys: Array = TABS.map(func(t): return t[0])
	var tabs := K.seg(TABS.map(func(t): return t[1]), keys.find(tab), func(i): w.go(keys[i]))
	tabs.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	top.add_child(tabs)
	var says := UI.label(TAB_SAYS[tab], 15, c.ink2, 400)
	says.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	top.add_child(says)
	body.add_child(top)
	match tab:
		"focus": _focus(body)
		"world": _world(body)
		"sound": _sound(body)
		"system": _system(body)
		"codes":
			body.add_child(_edition_section())
			body.add_child(_codes_section())


func header(body: VBoxContainer, title: String, sub: String, right: Control = null) -> void:
	var c := K.c
	var h := K.hbox(20)
	var t := K.vbox(6)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.add_child(UI.label(title, 32, c.ink, 600, true))
	var s := UI.label(sub, 15, c.ink2, 400)
	s.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	s.custom_minimum_size.x = 400
	t.add_child(s)
	h.add_child(t)
	if right != null:
		right.size_flags_vertical = Control.SIZE_SHRINK_END
		h.add_child(right)
	body.add_child(h)


static func mins_text(m: float) -> String:
	if m >= 60.0 and fmod(m, 60.0) == 0.0:
		return "1 hour" if m == 60.0 else "%d hours" % int(m / 60.0)
	return "%d min" % int(m)


func _slider_row(title: String, desc: String, key: String, lo: float, hi: float, step: float,
		fmt: Callable, lo_text := "", hi_text := "", width := 260, rebuild := false, on_release := false) -> Control:
	# `on_release`: a drag sets the value once, when let go (a costly change,
	# like the size, which draws every critter again); keys still step it.
	var val := K.value_label(fmt.call(float(S().value(key))))
	var dragging := [false]
	var sl := K.slider(float(S().value(key)), lo, hi, step, width, func(x):
		val.text = fmt.call(x)
		if not dragging[0]:
			set_value(key, int(x) if step >= 1.0 else snappedf(x, step)))
	if on_release:
		sl.drag_started.connect(func(): dragging[0] = true)
		sl.drag_ended.connect(func(_changed):
			dragging[0] = false
			set_value(key, int(sl.value) if step >= 1.0 else snappedf(sl.value, step)))
	if rebuild:
		sl.drag_ended.connect(func(_changed): w.rebuild())
	return K.row(title, desc, K.slider_row_control(sl, lo_text, hi_text, val))


func _toggle_row(title: String, desc: String, key: String, pill: Control = null, rebuild := false) -> Control:
	return K.row(title, desc, K.toggle(bool(S().value(key)), title, func(on): set_value(key, on, rebuild)), "", pill)


# ============================================================ HOME

func _home(body: VBoxContainer) -> void:
	var c := K.c
	var hour: int = Time.get_datetime_dict_from_system().hour
	var greeting := "Good evening" if hour < 5 or hour >= 18 else ("Good morning" if hour < 12 else "Good afternoon")
	header(body, greeting, "Your critters have been gathering while you work.")
	var s: Dictionary = w.main.status()
	desk_shown = desk_key(s)

	# The desk comes first: who is out now, the real critters in the light
	# from the floor, napping if you are away. How long you have worked, how
	# many are out and when the next one comes are on the sidebar's card, on
	# every page: Home said them again in two boxes of its own until 3.5.0.
	var scene_head := K.hbox(8)
	var st := UI.label("On your desk now", 16, c.ink, 800)
	st.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scene_head.add_child(st)
	scene_head.add_child(K.button("Spawn now · %d" % Economy.SPAWN_PRICE + " berries", "bs", "sparkle", true, func():
		w.main.spawn_now()
		w.rebuild()))
	scene_head.add_child(K.button("Resume" if w.main.paused else "Pause and hide", "bs", "play" if w.main.paused else "pause", true, func():
		w.main.toggle_pause()
		w.rebuild()))
	var scene := PanelContainer.new()
	scene.custom_minimum_size.y = STAGE_H
	Light.put(scene, w.dark, 16, false, "stage")
	var strip := K.hbox(DESK_GAP)
	strip.alignment = BoxContainer.ALIGNMENT_CENTER
	strip.size_flags_vertical = Control.SIZE_SHRINK_END
	if s.desk.is_empty():
		# On a tag, like a name: words straight on the light are hard to read.
		var none := UI.chip("Nobody out yet. Keep working and someone will wander in.", c.ink, c.tag_bg, Color.TRANSPARENT, 13)
		none.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		strip.add_child(none)
	var on_strip: Array = s.desk.slice(0, 7)
	var labels := desk_labels(on_strip)
	var place := desk_cell(on_strip.size())
	for i in on_strip.size():
		var d: Dictionary = on_strip[i]
		var cell := K.vbox(4)
		cell.alignment = BoxContainer.ALIGNMENT_END
		cell.add_child(desk_view(d, place[0], place[1], place[2], d.napping))
		# Its name under it, a rarer one's in its rarity's colour. One with
		# no name keeps the room, so every critter's feet are level.
		var named: bool = labels[i] != ""
		var tag := UI.chip(labels[i] if named else " ", c.ink if d.tier == "common" else Palette.tier(d.tier, w.dark).ink, c.tag_bg if named else Color.TRANSPARENT)
		tag.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		cell.add_child(tag)
		strip.add_child(cell)
	scene.add_child(K.margins(strip, 12, 10, 12, 10))
	var sc := K.vbox(14)
	sc.add_child(scene_head)
	sc.add_child(scene)
	body.add_child(K.card([K.margins(sc, 20, 18, 20, 20)]))

	# Under the desk: your luck, Rare Hour and who came lately.
	var bottom := K.hbox(16)
	var luck := _stat("Rare luck", "sparkle")
	w.live["h_luck"] = luck[1]
	var pips := K.hbox(4)
	for i in 5:
		var p := Panel.new()
		p.custom_minimum_size = Vector2(0, 8)
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pips.add_child(p)
	w.live["h_pips"] = pips
	luck[2].add_child(pips)
	var grows := UI.label("Rare critters get likelier the longer you work", 13, c.ink2, 400)
	grows.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	grows.custom_minimum_size.x = 110
	luck[2].add_child(grows)
	bottom.add_child(luck[0])   # as narrow as it can be: the sightings' names want the room

	var rh := PanelContainer.new()
	var rs := K.box(c.rh_bg, 20, c.rh_line, 2)
	rs.set_content_margin_all(18)
	rh.add_theme_stylebox_override("panel", rs)
	var rr := K.hbox(14)
	var moon := PanelContainer.new()
	moon.custom_minimum_size = Vector2(48, 48)
	moon.add_theme_stylebox_override("panel", K.box(c.rh_moon, 16, c.rh_moon, 2))
	moon.add_child(UI.icon(Icons.line("moon", 24, c.rh_ink)))
	moon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rr.add_child(moon)
	var rt := K.vbox(3)
	rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var rh_title := UI.label("", 16, c.ink, 800)
	var rh_text := UI.label("", 13, c.rh_text, 400)
	rh_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rh_text.custom_minimum_size.x = 150
	var rh_when := UI.label("", 17, c.rh_ink, 600, true)
	w.live["h_rh_title"] = rh_title
	w.live["h_rh_text"] = rh_text
	w.live["h_rh_when"] = rh_when
	rt.add_child(rh_title)
	rt.add_child(rh_text)
	rt.add_child(rh_when)
	rr.add_child(rt)
	rh.add_child(rr)
	rh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rh.size_flags_stretch_ratio = 0.8
	bottom.add_child(rh)

	var recent := K.vbox(0)
	var rhd := K.hbox(8)
	var rl := UI.label("Recent rare visitors", 16, c.ink, 800)
	rl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rhd.add_child(rl)
	var open := LinkButton.new()
	open.text = "Open collection"
	open.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
	open.add_theme_color_override("font_color", c.acc_ink)
	open.add_theme_color_override("font_hover_color", c.acc_ink_h)
	open.add_theme_font_override("font", UI.font(800))
	open.add_theme_font_size_override("font_size", 13)
	open.pressed.connect(func(): w.go("collection"))
	rhd.add_child(open)
	recent.add_child(K.margins(rhd, 0, 0, 0, 4))
	var sightings: Array = w.main.economy.sightings.duplicate()
	sightings.reverse()
	if sightings.is_empty():
		recent.add_child(K.margins(UI.label("Rare visitors will show up here.", 13, c.ink2, 600), 0, 9, 0, 9))
	for i in mini(3, sightings.size()):
		var sg: Dictionary = sightings[i]
		var t := Palette.tier(sg.tier, w.dark)
		if i > 0:
			recent.add_child(K.divider())
		var line := K.hbox(10)
		line.custom_minimum_size.y = 38
		line.add_child(UI.icon(Icons.badge(sg.tier, 22, t.fill, c.badge_line)))
		var nm := UI.label(Collection.critter_name(sg.species, sg.tier), 14, t.ink, 800)
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nm.clip_text = true   # a long name gives way to when it came, not the other way round
		nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		line.add_child(nm)
		line.add_child(UI.label(_when(int(sg.t)), 13, c.ink2, 400))
		recent.add_child(line)
	var rc := K.card([K.margins(recent, 20, 14, 20, 12)])
	rc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rc.size_flags_stretch_ratio = 1.2
	bottom.add_child(rc)
	body.add_child(bottom)


func _stat(label: String, icon: String) -> Array:
	var c := K.c
	var v := K.vbox(10)
	var top := K.hbox(8)
	top.add_child(UI.icon(Icons.line(icon, 18, c.acc_ink)))
	top.add_child(UI.label(label, 13, c.ink2, 800))
	v.add_child(top)
	var big := UI.label("", 34, c.ink, 600, true)
	v.add_child(big)
	var foot := K.vbox(8)
	v.add_child(foot)
	return [K.card([K.margins(v, 20, 18, 20, 18)]), big, foot]


static func _when(unix: int) -> String:
	var bias := int(Time.get_time_zone_from_system().get("bias", 0)) * 60
	var d := Time.get_datetime_dict_from_unix_time(unix + bias)
	var now := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + bias)
	var hm := "%02d:%02d" % [d.hour, d.minute]
	if d.year == now.year and d.month == now.month and d.day == now.day:
		return "Today, " + hm
	var y := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + bias - 86400)
	if d.year == y.year and d.month == y.month and d.day == y.day:
		return "Yesterday, " + hm
	var months := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
	return "%d %s, %s" % [d.day, months[d.month - 1], hm]


static func desk_cell(n: int) -> Array:
	# A critter's place on Home's desk strip, by how many are out: px across,
	# px high and the scale it is drawn at. A few stand large in the light;
	# a full desk still fits the strip.
	if n <= 3:
		return [140, 168, 1.55]
	if n <= 5:
		return [112, 134, 1.25]
	return [DESK_CELL, 96, 0.9]


static func desk_name(d: Dictionary) -> String:
	# What a critter on the desk is called: a homemade one by the name it
	# was given (its id is "custom:maple-ea9ed2"), the cast by their own.
	if Customs.is_custom(d.species):
		return str(Customs.all.get(d.species, {}).get("name", "Homemade critter"))
	return Collection.critter_name(d.species, d.tier, d.get("version", ""))


static func desk_labels(desk: Array) -> Array:
	# The name under each critter on Home's desk strip: its own ("Sea
	# otter", "Kitten": collection.gd critter_name) while every place still
	# fits the strip. On a crowded desk the tier alone ("Rare"), and an
	# everyday critter unnamed (""). A label wider than its critter widens
	# its place, and seven of them made the page wider than the window.
	var cell: int = desk_cell(desk.size())[0]
	var font := UI.font(800)
	var names := desk.map(desk_name)
	var width := DESK_GAP * maxi(desk.size() - 1, 0)
	for text in names:
		width += maxi(cell, ceili(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x) + 14)
	if width <= DESK_ROOM:
		return names
	return desk.map(func(d): return "" if d.tier == "common" else d.tier.capitalize())


static func desk_view(d: Dictionary, w: int, h: int, scale: float, napping := false) -> SubViewportContainer:
	# The picture of a critter that is out (an entry of main.gd status()'s
	# desk), as it is: its Rare or Epic version, a Legendary visitor's own
	# colour. Home drew the Common one for all of them, and a visitor in a
	# colour picked at random.
	return CritterView.make(d.species, w, h, scale, "sit", napping, -1, [], false, {}, d.get("variant", ""), d.get("version", ""))


static func desk_key(s: Dictionary) -> String:
	# Who Home's desk strip and the faces on the sidebar's card show, with
	# who is napping.
	var out := PackedStringArray(s.get("species_out", []).slice(0, 6))
	for d in s.get("desk", []).slice(0, 7):
		out.append("%s:%s:%s:%s:%s" % [d.species, d.tier, d.napping, d.get("version", ""), d.get("variant", "")])
	return "|".join(out)


func refresh(live: Dictionary, s: Dictionary) -> void:
	# The Home page's live numbers, once a second; and an update's download.
	if live.has("h_luck") and desk_key(s) != desk_shown:
		# Who is out has changed: popped, left, arrived, fell asleep. The desk
		# strip is pictures built with the page, so the page is built again.
		# They used to stay until Spawn now or Pause rebuilt it.
		w.rebuild()
		return
	var c := K.c
	if live.has("u_bar"):
		live.u_desc.text = _download_text(w.main.updater)
		live.u_bar.value = _download_frac(w.main.updater)
	if live.has("h_luck"):
		live.h_luck.text = "x%.1f" % s.luck
		var filled := int(round((s.luck - 1.0) / 2.0 * 5.0))
		for i in 5:
			live.h_pips.get_child(i).add_theme_stylebox_override("panel", K.box(Palette.tier("rare", w.dark).fill if i < filled else c.track, 4))
		var rh: Dictionary = s.rare_hour
		if not rh.enabled:
			live.h_rh_title.text = "Rare Hour is off"
			live.h_rh_text.text = "Turn it on in Settings, World."
			live.h_rh_when.text = ""
		elif rh.on:
			live.h_rh_title.text = "Rare Hour is on"
			live.h_rh_text.text = "Until %s. Rare and better are %s." % [rh.end, rh.how]
			live.h_rh_when.text = "Ends in %s" % w._mins(rh.ends_in_min)
		else:
			live.h_rh_title.text = "Rare Hour " + _rare_day(rh)
			live.h_rh_text.text = "%s to %s. Rare and better are %s." % [rh.start, rh.end, rh.how]
			live.h_rh_when.text = "Starts in %s" % w._mins(rh.starts_in_min)


static func _rare_day(rh: Dictionary) -> String:
	# Which day the next one is on. Once today's has been it is tomorrow's: it
	# said "today, 15:00 to 16:00" at half past ten at night.
	if rh.start_h * 60 < rh.starts_in_min:
		return "tomorrow"
	return "tonight" if rh.start_h >= 17 else "today"


func _update_rows() -> Array:
	# Settings > App > Updates: where the newest version has got to, and what can
	# be done about it. main.gd rebuilds the page when the state changes;
	# the download's progress is refreshed once a second (refresh()).
	var u = w.main.updater
	if u.get("steam") == true:
		# The Steam build: Steam updates it, so there is nothing to check or press.
		return [K.row("Version %s" % u.version_name(w.main.VERSION), "Steam keeps Critter Overlay up to date.", null)]
	var mode: String = S().value("system.updates")
	var v := str(u.release.get("version", ""))
	var newer: bool = v != "" and u.newer(v, w.main.VERSION)
	var page := str(u.release.get("page", REPO + "/releases")) if newer else REPO + "/releases"
	var desc := ""
	var btns := K.hbox(8)
	btns.add_child(K.button("What is new", "bq", "", true, func(): OS.shell_open(page)))
	match u.state:
		"checking":
			desc = "Checking..."
		"current":
			desc = "You are up to date. " + u.note
		"offline":
			desc = "Could not reach GitHub. Try again later."
		"busy":
			desc = u.note
		"available":
			desc = "Version %s is out." % v
		"downloading":
			desc = _download_text(u)
		"verifying":
			desc = "Checking the download..."
		"ready":
			desc = "Version %s is ready. Critter Overlay closes, updates and opens again by itself." % v
		"installing":
			desc = "Starting the installer..."
		"failed":
			desc = u.note
		_:
			desc = "Checks GitHub once a day." if mode != "off" else "Press Check now to look for a newer version."
	match u.state:
		"available":
			if u.one_click():
				btns.add_child(K.button("Download", "bp", "update", true, func(): u.download()))
			else:
				btns.add_child(K.button("Get it", "bs", "update", true, func(): OS.shell_open(page)))
		"downloading":
			btns.add_child(K.button("Cancel", "bs", "", true, func(): u.cancel()))
		"ready":
			btns.add_child(K.button("Restart and update", "bp", "update", true, func(): w.main.install_update()))
		"failed":
			if newer and u.one_click():
				btns.add_child(K.button("Try again", "bs", "", true, func(): u.retry()))
			btns.add_child(K.button("Download it yourself", "bs", "update", true, func(): OS.shell_open(page)))
		"verifying", "installing":
			pass
		_:
			var b := K.button("Check now", "bs", "update", true, func(): w.main.check_updates_now())
			b.disabled = u.state == "checking"
			btns.add_child(b)
	var r := K.row("Version %s" % w.main.updater.version_name(w.main.VERSION), desc, btns)
	if u.state == "downloading":
		var text: VBoxContainer = r.get_child(0).get_child(0)   # K.row: margins > hbox > words
		w.live["u_desc"] = text.get_child(1)
		w.live["u_bar"] = UI.bar(_download_frac(u), K.c.track, K.c.accent, 8)
		text.add_child(w.live.u_bar)
	var modes := ["off", "tell", "download"]
	return [r, K.row("Automatic updates", "Download for me gets a new version ready in the background. It installs only when you say, or when you quit.",
		K.seg(["Off", "Tell me", "Download for me"], maxi(0, modes.find(mode)), func(i): set_value("system.updates", modes[i], true)))]


static func _download_frac(u) -> float:
	var p: Vector2i = u.progress()
	return float(p.x) / float(p.y) if p.y > 0 else 0.0


static func _download_text(u) -> String:
	var p: Vector2i = u.progress()
	var mb := [str(u.release.get("version", "")), p.x / 1048576.0, p.y / 1048576.0]
	if u.fetch == null:
		return "Downloading %s: waiting for the connection, %.1f of %.1f MB so far." % mb
	return "Downloading %s: %.1f of %.1f MB." % mb


# ============================================================ CRITTERS

# ============================================================ ONE CRITTER
# Design: design/ui-3.5, layout C. Everything about one kind of critter in
# one place, opened from its card in the Collection: who it is and the
# versions of it there are to meet, what it wears, a treat to call it, and
# how it behaves (every control the Critters page had for it, a row each).

var back_to := ""                  # the Collection scrolls to this critter's card, once (back from its page)


func _critter(body: VBoxContainer) -> void:
	var c := K.c
	var eco = w.main.economy
	# One of the game's own: a homemade critter's page is in My critters.
	var sp: String = w.selected_species if Species.DATA.has(w.selected_species) else _built(false)[0]
	var name := Collection.species_name(sp)
	var lower := name.to_lower()
	var met: bool = Collection.seen_of(eco, sp) > 0

	var back := K.button("Back to the Collection", "bs", "", true, func():
		back_to = sp
		w.go("collection"))
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	body.add_child(back)

	# Who it is: the critter (a shadow until met, as on its card), its name,
	# its bond and its versions.
	var head := K.hbox(28)
	var well := PanelContainer.new()
	well.custom_minimum_size = Vector2(220, 220)
	well.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	if met:
		Light.put(well, w.dark, 20)
	else:
		well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 20))
	var pic := CritterView.make(sp, 220, 208, 1.9, "sit", false, -1, [], false, {}, w.main.met_variant(sp))
	if not met:
		pic.material = Light.shadow(c.sil)   # not met yet: a shadow, with no colour showing through
	well.add_child(pic)
	var side := K.vbox(10)
	side.add_child(well)
	if met:
		var does := _does(sp)
		if does != null:
			side.add_child(does)
	head.add_child(side)
	var about := K.vbox(16)
	about.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var names := K.vbox(4)
	var title := K.hbox(10)
	title.add_child(UI.label(name, 32, c.ink, 600, true))
	if eco.row_complete(sp):
		# Every version met: the gold of its card in the Collection.
		var gold: Dictionary = Palette.tier("legendary", w.dark)
		var keeper := UI.chip("%s keeper" % name, gold.ink, gold.tint)
		keeper.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		title.add_child(keeper)
	names.add_child(title)
	names.add_child(UI.label("Walks with %s" % Species.row(sp).get("gait", "its own gait"), 15, c.ink2, 400))
	about.add_child(names)
	var locked: bool = not _full() and Species.full_only(sp)
	if locked:
		# A full-only kind, as free (split step 4): what it is, and the one button.
		var lock := K.vbox(10)
		var lt := K.hbox(8)
		lt.add_child(UI.label("In the full edition", 17, c.ink, 600, true))
		lt.add_child(K.lock_chip())
		lock.add_child(lt)
		var ld := UI.label("The %s comes to your desk once you have the full edition, with its own colours to find. Everything you have now stays." % lower, 13, c.ink2, 400)
		ld.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ld.custom_minimum_size.x = 280
		lock.add_child(ld)
		var gb := K.button("Get the full edition", "bp", "", true, func(): w.go("codes"))
		gb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		lock.add_child(gb)
		var lc := K.card([K.margins(lock, 20, 16, 20, 16)])
		lc.name = "KindLock"
		about.add_child(lc)
	if not locked:
		about.add_child(_bond(sp))
	about.add_child(_versions(sp))
	head.add_child(about)
	body.add_child(head)
	if locked:
		return   # nothing to dress, call or set for a critter that can't come yet

	# What it wears, and a treat to call it: both lead into the Shop's own.
	var worn: Array = eco.outfit(sp)
	var rows := [K.row("Wearing", ", ".join(worn.map(func(i): return Wear.item_name(i))) if not worn.is_empty() else "Nothing yet.",
		K.button("Dress up", "bs", "heart", true, func(): w.go("shop")))]   # the Shop dresses w.selected_species
	if not Species.row(sp).get("wears", true):
		rows = []   # no clothes are drawn for it: nothing to offer
	if not Species.is_special(sp):
		# Treats call an everyday critter (the Shop's Treats card).
		var on: bool = S().sp(sp, "enabled")
		var treat := K.button("Call %s" % UI.a(lower), "bs", "", true, func():
			eco.buy_treat(sp)
			w.rebuild())
		treat.disabled = eco.berries < Wear.TREAT_PRICE or not on
		var says := "Buy it a treat and %s is your next visitor%s. %d berries." % [UI.a(lower), _within(), Wear.TREAT_PRICE]
		if not on:
			says = "It does not visit your desk, so it cannot be called. Turn it on below."
		elif sp in eco.treats:
			says = "On its way: %s is your next visitor%s." % [UI.a(lower), _within()]
		rows.append(K.row("Treat", says, treat))
	if not rows.is_empty():
		body.add_child(K.section("Clothes and treats" if rows.size() > 1 else "Clothes", K.card(rows)))   # a visitor cannot be called

	body.add_child(K.section("How the %s behaves" % lower, _behaviour(sp)))
	var reset := K.button("Reset these settings", "bq", "reset", true, func():
		w.confirm("Reset these settings?", "The %s's visits, speed, activity, trail and sound go back to how they started. Its bond, its clothes and its versions stay." % lower, "Reset", func():
			S().reset_species(sp)
			w.rebuild()))
	reset.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	body.add_child(reset)


func _within() -> String:
	# How soon a treat brings its critter: the gap between arrivals, not the
	# minutes left, which would go stale on a page left open.
	if S().value("focus.mode") == "timer":
		return ", when the next group comes"
	return ", usually within %s" % mins_text(float(S().value("focus.gather_every_min")))


func _shop_says() -> String:
	# Where berries come from. "Berries come from working" had players asking
	# whose work, and whether it was watched. Someone new also hears about
	# the first gift: the things on show cost thousands, and they have fifty.
	var eco = w.main.economy
	var first := ""
	if not 0 in eco.early_paid:
		first = " Your first gift, %s of them, comes after %d minutes." % [_thousands(int(Economy.EARLY_GIFTS[0][2])), int(Economy.EARLY_GIFTS[0][1])]
	return "Pick something to try it on. You earn berries just by using your computer, about one a minute, with gifts on top.%s Nothing here costs money." % first


static func _times(n: int) -> String:
	return "Seen once" if n == 1 else ("Seen twice" if n == 2 else "Seen %d times" % n)


func _does(sp: String) -> Button:
	# Its own pages of the Behaviour Book, and how many of them it has done:
	# one click from the critter. Of 27 answers from test players, none had
	# found the Book by themselves. null when all its pages are locked.
	var c := K.c
	var got: Dictionary = book.seen()
	var mine := Book.find(got, {"critter": sp}).filter(func(p): return not book._beyond(p))
	if mine.is_empty():
		return null
	var done := mine.filter(func(p): return Book.did(got, p.id, sp)).size()
	var b := Button.new()
	b.name = "WhatItDoes"
	b.custom_minimum_size = Vector2(220, 98)
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.tooltip_text = "Open the Behaviour Book at its pages"
	var n := K.box(c.surface, 16, c.line, 2)
	var hv := n.duplicate()
	hv.border_color = c.outline
	for st in [["normal", n], ["hover", hv], ["pressed", n], ["focus", K.box(Color.TRANSPARENT, 16, c.acc_ink, 2)]]:
		b.add_theme_stylebox_override(st[0], st[1])
	var h := K.hbox(11)
	var cover := SmallBook.new()
	cover.board = book._board()
	cover.custom_minimum_size = Vector2(33, 42)
	cover.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(cover)
	var v := K.vbox(3)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(UI.label("What it does", 14, c.ink, 800))
	v.add_child(UI.label("%d of %d done" % [done, mine.size()], 13, c.ink2, 400))
	v.add_child(K.margins(UI.bar(float(done) / mine.size(), c.track, c.accent, 5), 0, 3, 0, 3))
	v.add_child(UI.label("In the Behaviour Book", 12, c.acc_ink, 800))
	h.add_child(v)
	book._lay(b, K.margins(h, 0, 13, 0, 0), 14)
	b.pressed.connect(func():
		w.page = "book"
		book.open_list({"critter": sp}))
	return b


class SmallBook extends Control:
	# The Book's cover (book_page.gd Cover), a few px of it: board, spine, ribbon.
	var board := Color.BLACK

	func _draw() -> void:
		draw_style_box(UI.box(board, 4), Rect2(Vector2.ZERO, size))
		var back := UI.box(board.darkened(0.26), 4)
		back.corner_radius_top_right = 0
		back.corner_radius_bottom_right = 0
		draw_style_box(back, Rect2(0, 0, 6, size.y))
		var x := size.x - 12.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 6, 0), Vector2(x + 6, 15), Vector2(x + 3, 12), Vector2(x, 15)]), Color("#F590B4"))


func _bond(sp: String) -> Control:
	# A heart per level reached, outlines for the rest, and what a bond is
	# for, in words: the Collection's card said it only when pointed at.
	var c := K.c
	var eco = w.main.economy
	var lv: int = eco.bond_level(sp)
	var h := K.hbox(6)
	for i in eco.BOND_LEVELS.size():
		var heart := UI.icon(Icons.line("heart", 18, Color("#E07BA0") if i < lv else c.dash))
		heart.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		h.add_child(heart)
	var ways := "Play with it"   # the dragon wears nothing, and no visitor can be called with a treat
	if not Species.is_special(sp):
		ways = "Dress it, give it treats and play with it"
	elif Species.row(sp).get("wears", true):
		ways = "Dress it and play with it"
	var says := UI.label("Bond. %s: a bonded critter greets your pointer, then curls up beside it." % ways, 13, c.ink2, 400)
	says.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	says.custom_minimum_size.x = 200
	says.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(says)
	return h


func _versions(sp: String) -> Control:
	# Each version of the critter there is to meet: its picture and its own
	# name once met, a shadow and its rarity until then. A Legendary
	# visitor's are its colours, which stay secret until met, as does how
	# many there are (collection.gd slots_of).
	var c := K.c
	var eco = w.main.economy
	var tiles := HFlowContainer.new()
	tiles.add_theme_constant_override("h_separation", 12)
	tiles.add_theme_constant_override("v_separation", 12)
	for slot in Collection.slots_of(eco, sp):
		var tier: String = slot[0]
		var variant: String = "" if slot[1] == "?" else slot[1]
		var n: int = 0 if slot[1] == "?" else Collection.count_of(eco, sp, tier, variant)
		var tc: Dictionary = Palette.tier(tier, w.dark)
		var v := K.vbox(4)
		var well := PanelContainer.new()
		well.custom_minimum_size = Vector2(104, 84)   # four tiles to a row beside the picture: a visitor has seven colours
		if n > 0:
			Light.put(well, w.dark, 10)
		else:
			well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 10))
		# Drawn once and left. Until it is met its own art stays unseen: the
		# shadow is the kind's everyday look, or a colour already met.
		var view := CritterView.make(sp, 104, 80, 0.75, "sit", false, -1, [], true, {},
			variant if n > 0 else w.main.met_variant(sp), Species.version_for(sp, tier) if n > 0 else "")
		if n == 0:
			view.material = Light.shadow(c.sil)
		well.add_child(view)
		v.add_child(well)
		var what := "Not yet met" if slot[1] in ["", "?"] else "Secret colour"
		if n > 0:
			what = Collection.variant_name(variant) if variant != "" else Collection.critter_name(sp, tier)
		var nm := UI.label(what, 13, c.ink if n > 0 else c.ink3, 800)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(nm)
		var rarity := K.hbox(4)
		rarity.alignment = BoxContainer.ALIGNMENT_CENTER
		rarity.add_child(UI.icon(Icons.badge(tier, 14, tc.fill, c.badge_line) if n > 0 else Icons.badge(tier, 14, c.surface, c.dash, true)))
		rarity.add_child(UI.label(tier.capitalize(), 12, tc.ink if n > 0 else c.ink3, 800))
		v.add_child(rarity)
		var seen := UI.label(_times(n) if n > 0 else " ", 12, c.ink2, 600)
		seen.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(seen)
		var tile := PanelContainer.new()
		var ts := K.box(c.thing, 16, c.thing, 2)
		ts.set_content_margin_all(8)
		tile.add_theme_stylebox_override("panel", ts)
		tile.add_child(v)
		tiles.add_child(tile)
	var out := K.vbox(8)
	out.add_child(UI.label("Its colours" if Species.is_special(sp) else "Its versions", 14, c.ink, 800))
	out.add_child(tiles)
	return out


func _behaviour(sp: String) -> Control:
	var c := K.c
	var row: Dictionary = S().species(sp)
	var name := Collection.species_name(sp)
	var lower := name.to_lower()
	# At least one everyday critter stays on, as in the welcome.
	var last: bool = not Species.is_special(sp) and row.enabled \
		and _built(false).filter(func(x): return x != sp and S().sp(x, "enabled")).is_empty()
	var visits: Control = UI.label("The last one on", 13, c.ink3, 700) if last \
		else K.toggle(row.enabled, "%s visits your desk" % name, func(on): set_value("species.%s.enabled" % sp, on, true))
	var speed_val := K.value_label(Settings.SPEED_NAMES[int(row.speed)], 110)
	var speed := K.stepped(Settings.SPEED_NAMES, int(row.speed), func(i):
		speed_val.text = Settings.SPEED_NAMES[i]
		set_value("species.%s.speed" % sp, i))
	var act_val := K.value_label(Settings.ACTIVITY_NAMES[int(row.activity)], 110)
	var act := K.stepped(Settings.ACTIVITY_NAMES, int(row.activity), func(i):
		act_val.text = Settings.ACTIVITY_NAMES[i]
		set_value("species.%s.activity" % sp, i))
	var chips := HFlowContainer.new()
	chips.alignment = FlowContainer.ALIGNMENT_END
	chips.custom_minimum_size.x = 500
	chips.add_theme_constant_override("h_separation", 8)
	chips.add_theme_constant_override("v_separation", 8)
	for tr in Settings.TRAILS:
		var trail: String = tr
		chips.add_child(K.chip(trail.capitalize(), row.trail == trail, func(): set_value("species.%s.trail" % sp, trail, true)))
	var sound := K.hbox(10)
	sound.add_child(K.icon_button("play", "Play %s sound" % lower, func(): w.main.preview_sound(sp)))
	sound.add_child(K.toggle(row.sound, "%s pop sound" % name, func(on): set_value("species.%s.sound" % sp, on)))
	var rows := [
		K.row("Visits your desk", "At least one everyday critter stays on." if last else "Turn it off and no %s comes." % lower, visits),
		K.row("Speed", "", _stepped_row(speed, speed_val)),
		K.row("Activity", "", _stepped_row(act, act_val),
			"How often this critter stops to groom, stretch or nap. Wired hardly stops. A dormouse naps all the time."),
		K.row("Trail", "", chips, "Only shows when rarity tiers are on."),
		K.row("Pop sound", "The little noise it makes when you click it.", sound),
	]
	# Not for a Legendary visitor: luck brings one, and any that is switched on
	# is as likely as the next (main.gd _spawn).
	if not Species.is_special(sp):
		rows.insert(1, K.row("How often it visits", "", K.seg(Settings.VISIT_NAMES, int(row.visits), func(i): set_value("species.%s.visits" % sp, i, true)),
			"How often this species is picked when critters arrive."))
	if S().tuning:
		rows.append(_tier_range(sp, row, name))   # the admin build only
	return K.card(rows)


static func _stepped_row(stops: Control, val: Label) -> Control:
	# A slider of named stops with its value to the right, for a row.
	var h := K.hbox(16)
	stops.custom_minimum_size.x = 340
	h.add_child(stops)
	h.add_child(val)
	return h


func _built(special: bool) -> Array:
	var out := []
	for sp in Species.DATA:
		if bool(Species.row(sp).get("special", false)) == special:
			out.append(sp)
	return out


func _tier_range(sp: String, row: Dictionary, name: String) -> Control:
	# Can appear as: from and to, within the species' own cap. Built only
	# when shown: a control that is never added to the page is never freed.
	var c := K.c
	var cap := Settings.TIERS.find(Species.row(sp).get("rarity_max", "legendary"))
	var tiers := Settings.TIERS.slice(0, cap + 1)
	var icons := []
	for t in tiers:
		icons.append(Icons.badge(t, 18, Palette.tier(t, w.dark).fill, c.badge_line))
	var names_t := []
	for t in tiers:
		names_t.append(t.capitalize())
	var lo := maxi(0, tiers.find(row.tier_min))
	var hi := tiers.find(row.tier_max)
	if hi < 0:
		hi = tiers.size() - 1
	var rng := K.hbox(10)
	rng.add_child(UI.label("From", 14, c.ink2, 700))
	rng.add_child(K.dropdown(names_t, lo, func(i):
		set_value("species.%s.tier_min" % sp, tiers[i])
		if i > tiers.find(S().sp(sp, "tier_max")):
			set_value("species.%s.tier_max" % sp, tiers[i], true), icons))
	rng.add_child(UI.label("to", 14, c.ink2, 700))
	rng.add_child(K.dropdown(names_t, hi, func(i):
		set_value("species.%s.tier_max" % sp, tiers[i])
		if i < tiers.find(S().sp(sp, "tier_min")):
			set_value("species.%s.tier_min" % sp, tiers[i], true), icons))
	var tip := "Limit the rarity tiers this critter can roll."
	if cap < 4:
		tip += " %ss stop at %s." % [name, tiers[-1].capitalize()]
	return K.row("Can appear as", "", rng, tip)


func _block(title: String, _value: String, ctl: Control, tip := "", value_label: Control = null, last := false) -> Control:
	var c := K.c
	var v := K.vbox(10)
	var top := K.hbox(6)
	var t := UI.label(title, 15, c.ink, 800)
	top.add_child(t)
	if tip != "":
		top.add_child(K.info(tip))
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(spacer)
	if value_label != null:
		top.add_child(value_label)
	v.add_child(top)
	ctl.size_flags_horizontal = Control.SIZE_FILL
	v.add_child(ctl)
	var out := K.vbox(0)
	out.add_child(K.margins(v, 0, 14, 0, 14))
	if not last:
		out.add_child(K.divider())
	return out


# ============================================================ FOCUS

func _focus(body: VBoxContainer) -> void:
	var c := K.c
	var every := int(S().value("focus.gather_every_min"))
	var most := int(S().value("focus.max_out"))
	var nap := int(S().value("focus.nap_after_min"))
	var timer: bool = S().value("focus.mode") == "timer"

	# The explainer: the three steps.
	var steps := K.hbox(14)
	var sp: Array = _built(false)
	var a: String = sp[0]
	var b: String = sp[1 % sp.size()]
	var d: String = sp[2 % sp.size()]
	var first_line := ("Critters gather. One more every %s, up to %d." % [mins_text(every), most]) if not timer \
		else ("A group arrives every %s." % mins_text(int(S().value("focus.timer_every_min"))))
	steps.add_child(_step("While you work", first_line, [[b, 0.62], [a, 0.72], [d, 0.6]]))
	steps.add_child(_arrow())
	steps.add_child(_step("When you step away", "After %s quiet they curl up and nap." % ("a minute" if nap == 1 else "%d minutes" % nap), [[a, 0.74, true]]))
	steps.add_child(_arrow())
	steps.add_child(_step("When you come back", "They wake with a stretch and carry on. Your luck keeps building.", [[a, 0.72], [b, 0.66]]))
	body.add_child(K.card([K.margins(steps, 20, 20, 20, 20)]))

	# Every critter's, so here and not on one critter's page (they sat above
	# the picker on the Critters page).
	body.add_child(K.section("Every critter", K.card([
		_slider_row("Size", "Applies to every critter.", "critters.size", 80, 200, 5, func(x): return "%d px" % int(x), "80 px", "200 px", 240, false, true),
		_slider_row("Opacity", "Lower it if they distract you.", "critters.opacity", 50, 100, 5, func(x): return "%d%%" % int(x), "50%", "100%", 240),
	])))

	# Each choice says what it does, so the two read differently.
	var mode_desc := ("Gather while I work: critters join you one at a time, only while you keep working (one more every %s). Step away and nobody new comes." % mins_text(every)) if not timer 		else ("On a timer: a group of one kind of critter arrives every %s, whether you are working or not, as in v2.0. Any that come while you are away arrive asleep." % mins_text(int(S().value("focus.timer_every_min"))))
	var mode_row := K.row("How critters arrive", mode_desc,
		K.seg(["Gather while I work", "On a timer"], 1 if timer else 0, func(i): set_value("focus.mode", "timer" if i == 1 else "gather", true)))
	var start: int = S().value("focus.start_with")
	var start_row := K.row("Start with", "How many come out when you sit down.", K.stepper("%d critter%s" % [start, "" if start == 1 else "s"],
		func(): set_value("focus.start_with", maxi(0, start - 1), true),
		func(): set_value("focus.start_with", mini(most, start + 1), true)))
	body.add_child(K.section("While you work", K.card([
		mode_row,
		start_row,
		_slider_row("One more every", "", "focus.gather_every_min", 1, 30, 1, func(x): return mins_text(x), "1 min", "30 min", 260, true),
		_slider_row("At most", "The desk never gets busier than this.", "focus.max_out", 1, 25, 1, func(x): return "%d critter%s" % [int(x), "" if int(x) == 1 else "s"], "1", "25", 260, true),
		_toggle_row("Pause in full-screen apps", "Hide critters during games, films and presentations.", "focus.pause_fullscreen", K.new_pill()),
	])))

	var tidy: int = S().value("focus.tidy_after_min")
	var tidy_opts := [0, 30, 60, 120]
	var privacy := PanelContainer.new()
	var ps := K.box(c.ground, 0)
	ps.corner_radius_bottom_left = 18
	ps.corner_radius_bottom_right = 18
	ps.content_margin_left = 20
	ps.content_margin_right = 20
	ps.content_margin_top = 12
	ps.content_margin_bottom = 12
	privacy.add_theme_stylebox_override("panel", ps)
	var pr := K.hbox(10)
	pr.add_child(UI.icon(Icons.line("lock", 18, c.outline)))
	pr.add_child(UI.label("Only the time since your last key press or mouse movement is checked. Nothing you type or click is recorded.", 13, c.ink2, 400))
	privacy.add_child(pr)
	body.add_child(K.section("When you step away", K.card([
		_slider_row("Nap after", "Counts from your last key press or mouse movement.", "focus.nap_after_min", 1, 30, 1, func(x): return mins_text(x), "1 min", "30 min", 260, true),
		K.row("Tidy up after a long break", "Critters head home if you are gone a long time, and gather again when you return.",
			K.seg(["Never", "30 min", "1 hour", "2 hours"], maxi(0, tidy_opts.find(tidy)), func(i): set_value("focus.tidy_after_min", tidy_opts[i], true)), "", K.new_pill()),
		privacy,
	])))

	var timer_card := K.card([
		_slider_row("New group every", "", "focus.timer_every_min", 1, 60, 1, func(x): return mins_text(x), "1 min", "60 min", 260, true),
		_slider_row("Smallest group", "", "focus.timer_min", 1, 15, 1, func(x): return str(int(x)), "1", "15", 260),
		_slider_row("Largest group", "", "focus.timer_max", 1, 25, 1, func(x): return str(int(x)), "1", "25", 260),
	])
	if not timer:
		timer_card.modulate.a = 0.55
	body.add_child(K.section("Timer arrivals", timer_card, "" if timer else "Only used when How critters arrive, above, is On a timer"))

	body.add_child(K.section("Solo walkers", K.card([
		_toggle_row("Solo walkers", "Now and then a lone critter strolls along the edge of your screen.", "focus.solo"),
		_slider_row("One every", "", "focus.solo_every_min", 1, 60, 1, func(x): return mins_text(x), "1 min", "60 min"),
	])))


func _step(title: String, text: String, critters: Array) -> Control:
	var c := K.c
	var v := K.vbox(10)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var art := PanelContainer.new()
	art.custom_minimum_size.y = 108
	Light.put(art, w.dark, 16)
	var row := K.hbox(4)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for cr in critters:
		var asleep: bool = cr.size() > 2 and cr[2]
		row.add_child(CritterView.make(cr[0], int(90 * cr[1]), 100, cr[1], "loaf" if asleep else "sit", asleep))
	art.add_child(row)
	v.add_child(art)
	v.add_child(UI.label(title, 15, c.ink, 800))
	var t := UI.label(text, 13, c.ink2, 400)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size.x = 150
	v.add_child(t)
	return v


func _arrow() -> Control:
	var a := UI.icon(Icons.line("arrow", 24, K.c.off_line))
	a.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	return K.margins(a, 0, 44, 0, 0)


# ============================================================ WORLD

func _desktop_row() -> Control:
	# world.on_desktop (main.gd): needs the native layer. "Stay on the
	# desktop" until 3.7: players took it for the way to bring critters back.
	var title := "Stay behind windows"
	var desc := "Critters and showpieces live on your desktop and walk behind your apps instead of over them. Turn it off here or from the kitten by the clock."
	if w.main.desktop_ok():
		return _toggle_row(title, desc, "world.on_desktop", null, true)
	return K.row(title, desc + " Not available on this PC: it needs Critter Overlay's Windows helper, which did not load.", UI.label("Off", 14, K.c.ink2, 700))


static func screen_options(rects: Array, primary: int) -> Array:
	# Settings > World > Screen's choices for these screens (their Rect2i, in Godot's
	# order): [label, world.screen value]. The main screen first, by that
	# name; each other by where it is from the main one, and its size.
	var out := [["Main screen", -1]]
	for i in rects.size():
		if i == primary:
			continue
		var d := Vector2(rects[i].get_center() - rects[primary].get_center())
		var where := ("on the left" if d.x < 0.0 else "on the right") if absf(d.x) >= absf(d.y) else ("above" if d.y < 0.0 else "below")
		out.append(["Screen %s (%d x %d)" % [where, rects[i].size.x, rects[i].size.y], i])
	return out


func _screen_row() -> Control:
	# Which screen the critters live on (main.gd critter_screen). Only with
	# more than one: with one there is nothing to choose.
	var rects := []
	for i in DisplayServer.get_screen_count():
		rects.append(Rect2i(DisplayServer.screen_get_position(i), DisplayServer.screen_get_size(i)))
	if rects.size() < 2:
		return null
	var opts := screen_options(rects, DisplayServer.get_primary_screen())
	var at := 0
	for i in opts.size():
		if opts[i][1] == int(S().value("world.screen")):
			at = i
	return K.row("Screen", "Which screen your critters live on. Notes, Settings and the Studio still open on the main screen.",
		K.dropdown(opts.map(func(o): return o[0]), at, func(i): set_value("world.screen", opts[i][1])))


func _world(body: VBoxContainer) -> void:
	var c := K.c
	var living := [
		_toggle_row("Day and night pacing", "Livelier in the morning, sleepier late at night. Only their pace changes, never the colours.", "world.day_night"),
		_slider_row("Behaviour frequency", "How often they stop to groom, stretch, play or nap.", "world.behaviour_freq", 0.3, 2.0, 0.1, func(x): return "%.1fx" % x, "Calm", "Lively"),
		_toggle_row("Pair interactions", "Two critters close together may sniff, follow, play or groom.", "world.pairs"),
		_desktop_row(),
	]
	var screen_row := _screen_row()
	if screen_row != null:
		living.append(screen_row)
	body.add_child(K.section("Living world", K.card(living)))

	# Rarity, with the odds (the admin build only).
	var rarity_rows := [_toggle_row("Rarity tiers", "Each critter rolls a tier when it arrives. Rarer ones glow softly and leave a trail.", "world.rarity")]
	if S().tuning:
		rarity_rows.append(_odds())
	body.add_child(K.section("Rarity", K.card(rarity_rows)))

	# Rare Hour.
	var band := PanelContainer.new()
	var bs := K.box(c.rh_bg, 0)
	bs.corner_radius_top_left = 18
	bs.corner_radius_top_right = 18
	bs.set_content_margin_all(18)
	band.add_theme_stylebox_override("panel", bs)
	var br := K.hbox(16)
	var moon := PanelContainer.new()
	moon.custom_minimum_size = Vector2(56, 56)
	moon.add_theme_stylebox_override("panel", K.box(c.rh_moon, 18, c.rh_moon, 2))
	moon.add_child(UI.icon(Icons.line("moon", 28, c.rh_ink)))
	br.add_child(moon)
	var bt := K.vbox(3)
	bt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bt.add_child(UI.label("Rare Hour", 16, c.ink, 800))
	bt.add_child(UI.label("Once a day, for an hour, Rare and better are twice as likely.", 13, c.rh_text, 400))
	br.add_child(bt)
	var tg := K.toggle(bool(S().value("world.rare_hour")), "Rare Hour", func(on): set_value("world.rare_hour", on))
	tg.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	br.add_child(tg)
	band.add_child(br)
	var hours := []
	for h in 24:
		hours.append("%02d:00" % h)
	var starts := K.dropdown(hours, int(S().value("world.rare_hour_start")), func(i): set_value("world.rare_hour_start", i),
		hours.map(func(_h): return Icons.line("clock", 18, c.acc_ink)))
	starts.custom_minimum_size.x = 120
	body.add_child(K.section("Rare Hour", K.card([
		band,
		K.row("Starts at", "Your local time. Pick an hour you are usually working.", starts),
	])))


const ODDS_POWER := 2.5            # the odds sliders stretch the low end


func _odds() -> Control:
	# Settings > World > Odds, the admin build only. Built only when shown: a control
	# that is never added to the page is never freed.
	var c := K.c
	var odds := K.vbox(0)
	var oh := K.hbox(6)
	oh.add_child(UI.label("Odds", 15, c.ink, 800))
	oh.add_child(K.info("These are relative weights, so they do not need to add up to 100."))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	oh.add_child(sp)
	oh.add_child(K.button("Reset odds", "bq", "reset", true, func():
		set_value("world.odds", Settings.DEFAULTS.world.odds.duplicate(), true)))
	odds.add_child(K.margins(oh, 0, 0, 0, 4))
	var w_odds: Dictionary = S().value("world.odds")
	var fr: Dictionary = S().odds()
	for i in Settings.TIERS.size():
		odds.add_child(_odds_row(Settings.TIERS[i], float(w_odds.get(Settings.TIERS[i], 0.0)), fr[Settings.TIERS[i]]))
	var foot := UI.label("Relative weights, so they do not need to add up to 100. The scale stretches at the low end so tiny odds are easy to set.", 12, c.ink2, 400)
	foot.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	odds.add_child(K.margins(foot, 0, 4, 0, 0))
	return K.margins(odds, 20, 14, 20, 16)


func _odds_row(tier: String, weight: float, frac: float) -> Control:
	var c := K.c
	var t := Palette.tier(tier, w.dark)
	var h := K.hbox(16)
	h.custom_minimum_size.y = 40
	var name := K.hbox(10)
	name.custom_minimum_size.x = 150
	name.add_child(UI.icon(Icons.badge(tier, 22, t.fill, c.badge_line)))
	name.add_child(UI.label(tier.capitalize(), 14, t.ink, 800))
	h.add_child(name)
	var pct := UI.label("", 16, c.acc_ink, 600, true)
	pct.custom_minimum_size.x = 70
	pct.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var hint := UI.label("", 13, c.ink2, 400)
	hint.custom_minimum_size.x = 90
	var show := func(wt: float, f: float):
		pct.text = ("%.1f%%" % wt) if wt < 10.0 else ("%d%%" % int(round(wt)))
		hint.text = "never" if f <= 0.0 else ("1 in %s" % _thousands(int(round(1.0 / f))) if f < 0.5 else "%d in 10" % int(round(f * 10.0)))
	show.call(weight, frac)
	var sl := K.slider(pow(weight / 100.0, 1.0 / ODDS_POWER) * 100.0, 0, 100, 0.1, 0, func(p):
		var wt := snappedf(100.0 * pow(p / 100.0, ODDS_POWER), 0.01)
		var odds: Dictionary = S().value("world.odds").duplicate()
		odds[tier] = wt
		set_value("world.odds", odds)
		show.call(wt, S().odds()[tier]))
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.drag_ended.connect(func(_c): w.rebuild())
	h.add_child(sl)
	h.add_child(pct)
	h.add_child(hint)
	return h


static func _thousands(n: int) -> String:
	var s := str(n)
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return s + out


# ============================================================ SOUND

static func _fit_pic(pic: TextureRect, box: Vector2) -> void:
	# Drawn to fit its frame, keeping its shape: smaller, never cropped.
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.custom_minimum_size = box
	pic.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pic.size_flags_vertical = Control.SIZE_EXPAND_FILL


func _device_row() -> Control:
	# Where the sounds go: Windows' default, or a named output.
	var outs := Array(AudioServer.get_output_device_list())
	var names := outs.map(func(d): return "Windows' default" if d == "Default" else d)
	var at := maxi(0, outs.find(S().value("sound.device")))
	var pick := K.dropdown(names, at, func(i): set_value("sound.device", outs[i]))
	pick.custom_minimum_size.x = 260
	return K.row("Play through", "If you hear nothing, pick your speakers or headphones by name, then let go of the volume slider: it plays a pop.", pick)


func _sound(body: VBoxContainer) -> void:
	var c := K.c
	var vol := K.hbox(12)
	vol.add_child(UI.icon(Icons.line("mute", 20, c.ink3)))
	var val := K.value_label("%d%%" % int(S().value("sound.volume")), 50)
	var sl := K.slider(float(S().value("sound.volume")), 0, 100, 5, 260, func(x):
		val.text = "%d%%" % int(x)
		set_value("sound.volume", int(x)))
	sl.drag_ended.connect(func(_c): w.main.preview_sound(w.selected_species))
	vol.add_child(sl)
	vol.add_child(UI.icon(Icons.line("sound", 20, c.ink3)))
	vol.add_child(val)
	# Each critter's own sound switch and play button are on its page (the
	# Collection), and only there: this page had a second list of them.
	body.add_child(K.section("Master", K.card([
		_toggle_row("Pop sounds", "Each critter makes its own little noise when you click to pop it.", "sound.pops"),
		K.row("Volume", "", vol),
		_device_row(),
	]), "A critter's own sound is on its page, in the Collection"))


# ============================================================ COLLECTION

func _collection(body: VBoxContainer) -> void:
	var page = Collection.new()
	page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	page.focus = w.focus_species
	page.open_my = func(): my.open()
	page.open_critter = func(sp):
		w.selected_species = sp
		w.go("critter")
	page.open_homemade = func(id): my.open("detail", id)
	page.tabs = func(): return BookPage.tabs(w, 0)
	page.off = (_built(false) + _built(true)).filter(func(sp): return not S().sp(sp, "enabled"))
	page.full = _full()
	body.add_child(page)
	page.setup(w.main.economy)
	var to: String = back_to if back_to != "" else w.focus_species
	back_to = ""
	if page.cards.has(to):
		w.scroll_to(page.cards[to])


# ============================================================ SHOP
# Design: "Critter Clothes" canvas, Shop B (dressing room), the design pick.
# The critter stays in view on the left; clicking an item tries it on; then
# buy it, wear it, or put it back.

var shop_slot := "all"
var shop_try := ""                 # the item being tried on, or ""
var shop_dye := ""                 # the colour being tried on it, "" its own


func _shop(body: VBoxContainer) -> void:
	var c := K.c
	var eco = w.main.economy
	var berries := K.hbox(8)
	var bp := PanelContainer.new()
	var bs := K.box(c.surface, 16, c.line, 2)
	bs.content_margin_left = 12
	bs.content_margin_right = 16
	bs.content_margin_top = 6
	bs.content_margin_bottom = 6
	bp.add_theme_stylebox_override("panel", bs)
	berries.add_child(UI.icon(Icons.berry(26)))
	berries.add_child(UI.label("%s berries" % _thousands(eco.berries), 18, c.ink, 600, true))
	bp.add_child(berries)
	var right := K.hbox(14)
	right.add_child(_link("Have a code?", func(): w.go("codes")))
	right.add_child(bp)
	header(body, "Shop", _shop_says(), right)

	# Your own critters come after the game's: clothes are drawn for their
	# heads (wear.gd fits()). Not the pictures, which can never wear any, nor
	# the dragon, until some are drawn for it.
	var who := (_built(false) + _built(true)).filter(func(s): return Species.row(s).get("wears", true)) + Customs.ids().filter(func(i): return Customs.kind(Customs.all[i]) != "sticker")
	var sp: String = w.selected_species if w.selected_species in who else who[0]
	var worn: Array = eco.outfit(sp)
	if shop_try != "" and not shop_try.begins_with("prop:") and not Wear.fits(shop_try, sp):
		shop_try = ""
	if shop_try == "":
		shop_dye = ""
	var item_try := "" if shop_try.begins_with("prop:") else shop_try
	var trying: Array = worn.filter(func(x): return item_try == "" or Wear.slot(x) != Wear.slot(item_try))
	if item_try != "":
		trying.append(item_try)

	var dyes: Dictionary = eco.dyed.get(sp, {}).duplicate()
	if shop_try != "":
		if shop_dye != "":
			dyes[shop_try] = shop_dye
		else:
			dyes.erase(shop_try)
	# Who to dress: its own row above the dressing room, wrapping, so more
	# species never run under the rail.
	var chips := HFlowContainer.new()
	chips.add_theme_constant_override("h_separation", 6)
	chips.add_theme_constant_override("v_separation", 6)
	for s in who:
		var spc: String = s
		var name: String = str(Customs.all[s].get("name", "Homemade critter")) if Customs.is_custom(s) else Collection.species_name(s)
		chips.add_child(K.chip(name, s == sp, func():
			w.selected_species = spc
			w.rebuild()))
	body.add_child(chips)

	var row := K.hbox(20)
	var left := K.vbox(16)
	if shop_try.begins_with("prop:"):
		left.add_child(_prop_panel(shop_try.substr(5)))
	else:
		left.add_child(_dressing_room(sp, worn, trying, dyes))
	left.add_child(_treats(sp))
	row.add_child(left)
	row.add_child(_rail(sp, worn))
	body.add_child(row)


func _dressing_room(sp: String, worn: Array, trying: Array, dyes: Dictionary) -> Control:
	var c := K.c
	var eco = w.main.economy
	var card := PanelContainer.new()
	card.custom_minimum_size.x = 320
	card.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var cs := K.box(c.surface, 20, c.line, 2)
	cs.set_content_margin_all(2)
	card.add_theme_stylebox_override("panel", cs)
	var v := K.vbox(0)
	card.add_child(v)

	# The stage, with the species to dress.
	var stage := PanelContainer.new()
	Light.put(stage, w.dark, 18, true)
	stage.custom_minimum_size = Vector2(316, 300)
	var layer := Control.new()
	stage.add_child(layer)
	var view := CritterView.make(sp, 316, 296, 2.0, "sit", false, -1, trying, false, dyes)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(view)
	v.add_child(stage)

	var info := K.vbox(10)
	if shop_try == "":
		info.add_child(UI.label("WEARING NOW", 12, c.acc_ink, 800))
		info.add_child(UI.label(", ".join(worn.map(func(x): return Wear.item_name(x))) if not worn.is_empty() else "Nothing yet", 20, c.ink, 600, true))
		var hint := UI.label("Pick something on the right to try it on.", 13, c.ink2, 400)
		hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		hint.custom_minimum_size.x = 280
		info.add_child(hint)
		if not worn.is_empty():
			var off := K.button("Take everything off", "bq", "close", true, func():
				w.main.set_worn(sp, [])
				w.rebuild())
			off.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			info.add_child(off)
	else:
		var id := shop_try
		var owned: bool = eco.owns(id)
		var on: bool = id in worn
		var price := Wear.price(id)
		info.add_child(UI.label("TRYING ON", 12, c.acc_ink, 800))
		var tr := K.hbox(8)
		var nm := UI.label(Wear.item_name(id), 22, c.ink, 600, true)
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tr.add_child(nm)
		var held: bool = not owned and _held(id)
		if held:
			tr.add_child(K.lock_chip())
		else:
			tr.add_child(UI.label(_yours(id) if owned else "%s berries" % _thousands(price), 15, Palette.tier("fresh", w.dark).ink if owned else c.ink, 800))
		info.add_child(tr)
		var btns := K.hbox(8)
		var main_btn: Button
		if on:
			main_btn = K.button("Take it off", "bs", "", false, func():
				w.main.set_worn(sp, worn.filter(func(x): return x != id))
				shop_try = ""
				w.rebuild())
		elif owned:
			main_btn = K.button("Wear it", "bp", "", false, func():
				w.main.set_worn(sp, worn.filter(func(x): return Wear.slot(x) != Wear.slot(id)) + [id])
				shop_try = ""
				w.rebuild())
		elif held:
			main_btn = K.button("Get the full edition", "bp", "", false, func(): w.go("codes"))
		elif eco.berries >= price:
			main_btn = K.button("Buy for %s" % _thousands(price), "bp", "", false, func():
				if eco.buy(id, price):
					w.main.set_worn(sp, worn.filter(func(x): return Wear.slot(x) != Wear.slot(id)) + [id])
					shop_try = ""
				w.rebuild())
		else:
			main_btn = K.button("%s more berries" % _thousands(price - eco.berries), "bs", "", false)
			main_btn.disabled = true
			main_btn.tooltip_text = "Berries come from time spent working: about one a minute, plus gifts."
		main_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btns.add_child(main_btn)
		btns.add_child(K.button("Put back", "bs", "", false, func():
			shop_try = ""
			w.rebuild()))
		info.add_child(btns)
		if owned and Wear.dyeable(id):
			info.add_child(_colours(sp, id, on))
		var now := K.divider()
		info.add_child(now)
		var wl := UI.label("Wearing now: " + (", ".join(worn.map(func(x): return Wear.item_name(x))) if not worn.is_empty() else "nothing"), 13, c.ink2, 700)
		wl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		wl.custom_minimum_size.x = 280
		info.add_child(wl)
		if Wear.PERKS.has(id):
			var perk := UI.label("Perk: " + Wear.PERKS[id].text + ".", 14, Palette.tier("legendary", w.dark).ink, 800)
			perk.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			perk.custom_minimum_size.x = 280
			info.add_child(perk)
		var note := UI.label("Trying on changes nothing until you buy or wear it. Every critter can wear everything.", 13, c.ink2, 400)
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.custom_minimum_size.x = 280
		info.add_child(note)
	v.add_child(K.margins(info, 18, 16, 18, 18))
	return card


func _colours(sp: String, id: String, on: bool) -> Control:
	# Dyes for an owned item: try a colour on, buy it once, use it.
	var c := K.c
	var eco = w.main.economy
	var v := K.vbox(8)
	v.add_child(UI.label("COLOUR", 12, c.acc_ink, 800))
	var sw := HFlowContainer.new()
	sw.add_theme_constant_override("h_separation", 6)
	sw.add_theme_constant_override("v_separation", 6)
	var opts := [["", "Its own", Wear.MAINS[id]]]
	for d in Wear.DYES:
		if Codes.pack_of(d) == "" or eco.owns_dye(id, d):   # a pack's dye only once owned
			opts.append([d, Wear.DYES[d][0], Wear.DYES[d][1]])
	for o in opts:
		var dye: String = o[0]
		var mine: bool = dye == "" or eco.owns_dye(id, dye)
		var sel: bool = dye == shop_dye
		var b := Button.new()
		b.custom_minimum_size = Vector2(30, 30)
		b.focus_mode = Control.FOCUS_ALL
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		b.tooltip_text = o[1] + ("" if mine else ", %d berries" % Wear.DYE_PRICE) + (", " + _yours(dye) if Codes.pack_of(dye) != "" else "")
		var st := K.box(Color(o[2]), 15, c.outline if sel else (c.line if mine else c.dash), 3 if sel else 2)
		b.add_theme_stylebox_override("normal", st)
		b.add_theme_stylebox_override("hover", st)
		b.add_theme_stylebox_override("pressed", st)
		b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 15, c.acc_ink, 2))
		if not mine:
			b.modulate.a = 0.7
		b.pressed.connect(func():
			shop_dye = dye
			w.rebuild())
		sw.add_child(b)
	v.add_child(sw)
	var current: String = eco.dyed.get(sp, {}).get(id, "")
	if shop_dye != "" and not eco.owns_dye(id, shop_dye):
		var name: String = Wear.DYES[shop_dye][0]
		var buy := K.button("Buy %s for %d" % [name, Wear.DYE_PRICE], "bp", "", true, func():
			if eco.buy_dye(id, shop_dye):
				if on:
					w.main.set_dye(sp, id, shop_dye)
			w.rebuild())
		buy.disabled = eco.berries < Wear.DYE_PRICE
		buy.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(buy)
	elif on and shop_dye != current:
		var use := K.button("Use this colour", "bs", "", true, func():
			w.main.set_dye(sp, id, shop_dye)
			w.rebuild())
		use.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(use)
	return v


func _treats(sp: String) -> Control:
	# Treats: call a chosen critter on the next visit.
	var c := K.c
	var eco = w.main.economy
	var v := K.vbox(10)
	var top := K.hbox(8)
	var t := UI.label("Treats", 16, c.ink, 800)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	top.add_child(UI.label("%d berries each" % Wear.TREAT_PRICE, 13, c.ink2, 700))
	v.add_child(top)
	var note := UI.label("Want a particular critter? Buy it a treat and it is your next visitor%s." % _within(), 13, c.ink2, 400)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size.x = 280
	v.add_child(note)
	var chips := HFlowContainer.new()
	chips.add_theme_constant_override("h_separation", 6)
	chips.add_theme_constant_override("v_separation", 6)
	for s in _built(false):
		var spc: String = s
		var b := K.button("Call %s" % UI.a(Collection.species_name(s).to_lower()), "bs", "", true, func():
			eco.buy_treat(spc)
			w.rebuild())
		b.disabled = eco.berries < Wear.TREAT_PRICE or not S().sp(s, "enabled")
		chips.add_child(b)
	v.add_child(chips)
	if not eco.treats.is_empty():
		v.add_child(UI.label("Coming next: " + ", ".join(eco.treats.map(func(x): return Collection.species_name(x).to_lower())), 13, c.acc_ink, 800))
	var card := PanelContainer.new()
	card.custom_minimum_size.x = 320
	var cs := K.box(c.surface, 20, c.line, 2)
	cs.set_content_margin_all(16)
	card.add_theme_stylebox_override("panel", cs)
	card.add_child(v)
	return card


static func shop_order() -> Array:
	# The clothes, cheapest first, so the first things a new player sees are
	# ones they can buy: it opened on 8,000 and 20,000 berries, and somebody
	# with 168 lost heart. The showpieces, dearer than nearly all of them, come
	# after. What a pack gave you has no price: last of the clothes.
	var ids := Wear.ITEMS.keys()
	var cost := func(id: String) -> int: return Wear.price(id) if Wear.price(id) > 0 else 1 << 30
	ids.sort_custom(func(a, b): return cost.call(a) < cost.call(b) or (cost.call(a) == cost.call(b) and a < b))
	return ids


func _rail(sp: String, worn: Array) -> Control:
	var c := K.c
	var eco = w.main.economy
	var col := K.vbox(12)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Mine: only what you own, so changing into it is not a hunt through
	# everything there is to buy.
	var filters := ["all", "mine", "head", "neck", "face", "showpiece"]
	var labels := ["All", "Mine", "Hats", "Neck", "Face", "Showpieces"]
	var mine := shop_slot == "mine"

	var seg := K.seg(labels, maxi(0, filters.find(shop_slot)), func(i):
		shop_slot = filters[i]
		w.rebuild())
	seg.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	col.add_child(seg)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	for id in shop_order():
		if shop_slot == "showpiece":
			break
		if not Wear.fits(id, sp) or not Wear.unlocked(id, eco.collection):
			continue
		if Codes.pack_of(id) != "" and not eco.owns(id):
			continue   # a pack's clothes stay out of the Shop until owned
		if mine and not eco.owns(id):
			continue
		if shop_slot == "showpiece" and Wear.ITEMS[id][2] != "showpiece":
			continue
		if shop_slot in ["head", "neck", "face"] and Wear.slot(id) != shop_slot:
			continue
		grid.add_child(_tile_item(id, sp, worn))
	if shop_slot in ["all", "mine", "showpiece"]:
		for pid in Prop.PROPS:
			if eco.owns(pid) or (not mine and Codes.pack_of(pid) == ""):   # a pack's showpiece only once owned
				grid.add_child(_tile_prop(pid))
	var bare := Customs.is_custom(sp) and not Wear.ITEMS.keys().any(func(i): return Wear.fits(i, sp))
	if shop_slot != "showpiece" and bare:
		# A homemade critter nothing fits (F3): say why, above the showpieces.
		var note := UI.label("Its head isn't marked, so clothes are off. Mark its head when you bring in its frames.", 13, K.c.ink2, 700)
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.custom_minimum_size.x = 280
		col.add_child(note)
	if mine and grid.get_child_count() == 0 and not bare:
		var none := UI.label("Nothing of yours yet. What you buy, or find in a gift, shows here.", 13, K.c.ink2, 700)
		none.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		none.custom_minimum_size.x = 280
		col.add_child(none)
	# The rail scrolls on its own, so the dressing room stays in view.
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size.y = 520
	sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(grid)
	col.add_child(sc)
	# The window keeps the rail's place through a rebuild while it shows the
	# same things: this critter's, under this filter (settings_window.gd).
	w.live["shop_rail"] = sc
	w.live["shop_rail_of"] = [sp, shop_slot]
	return col


static func _trim(l: Label) -> Label:
	# A tile's line: cut short with an ellipsis rather than run past the tile.
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return l


static var _prop_tex := {}


static func prop_texture(pid: String, px: float) -> Texture2D:
	var key := "%s@%d" % [pid, int(px)]
	if not _prop_tex.has(key):
		var img := Image.new()
		img.load_svg_from_string(FileAccess.get_file_as_string("res://art/props/%s.svg" % pid), px / Prop.ART)
		_prop_tex[key] = ImageTexture.create_from_image(img)
	return _prop_tex[key]


func _tile_prop(pid: String) -> Control:
	# A showpiece in the rail: picture, name, price or whether it is out.
	var c := K.c
	var eco = w.main.economy
	var picked := shop_try == "prop:" + pid
	var b := Button.new()
	b.custom_minimum_size = Vector2(128, 150)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var n := K.box(c.surface, 16, c.outline if picked else c.line, 3 if picked else 2, c.lip, 2 if picked else 0)
	b.add_theme_stylebox_override("normal", n)
	var hv := n.duplicate()
	hv.border_color = c.outline
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", n)
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 16, c.acc_ink, 2))
	var v := K.vbox(0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 3
	v.offset_right = -3
	v.offset_top = 3
	var well := PanelContainer.new()
	var ws := K.box(c.ground, 0)
	ws.corner_radius_top_left = 13
	ws.corner_radius_top_right = 13
	well.add_theme_stylebox_override("panel", ws)
	well.custom_minimum_size.y = 84
	well.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pic := UI.icon(prop_texture(pid, 160))
	_fit_pic(pic, Vector2(0, 72))   # a tall cottage or tent shrinks to the tile, never cut off
	well.add_child(K.margins(pic, 8, 8, 8, 4))   # with room above the peak and the chimney
	v.add_child(well)
	var t := K.vbox(2)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.add_child(_trim(UI.label(Prop.prop_name(pid), 13, c.ink, 800)))
	var owned: bool = eco.owns(pid)
	var line := "Out on your desk" if eco.props_out.has(pid) else (_yours(pid) if owned else "%s berries" % _thousands(Prop.PRICE))
	if not owned and _held(pid):
		t.add_child(K.lock_chip())   # a full-only showpiece, as free
	else:
		t.add_child(_trim(UI.label(line, 12, Palette.tier("fresh", w.dark).ink if owned else c.ink2, 700)))
	v.add_child(K.margins(t, 10, 8, 10, 8))
	b.add_child(v)
	b.pressed.connect(func():
		shop_try = "" if picked else "prop:" + pid
		w.rebuild())
	return b


func _prop_panel(pid: String) -> Control:
	# The dressing room, showing a showpiece instead of clothes.
	var c := K.c
	var eco = w.main.economy
	var card := PanelContainer.new()
	card.custom_minimum_size.x = 320
	card.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var cs := K.box(c.surface, 20, c.line, 2)
	cs.set_content_margin_all(2)
	card.add_theme_stylebox_override("panel", cs)
	var v := K.vbox(0)
	card.add_child(v)
	var stage := PanelContainer.new()
	var ss := K.box(c.ground, 0)
	ss.corner_radius_top_left = 18
	ss.corner_radius_top_right = 18
	stage.add_theme_stylebox_override("panel", ss)
	stage.custom_minimum_size = Vector2(316, 240)
	var pic := UI.icon(prop_texture(pid, 320))
	_fit_pic(pic, Vector2(0, 208))
	stage.add_child(K.margins(pic, 16, 16, 16, 8))
	v.add_child(stage)
	var info := K.vbox(10)
	info.add_child(UI.label("SHOWPIECE", 12, c.acc_ink, 800))
	var tr := K.hbox(8)
	var nm := UI.label(Prop.prop_name(pid), 22, c.ink, 600, true)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tr.add_child(nm)
	var owned: bool = eco.owns(pid)
	var held: bool = not owned and _held(pid)
	if held:
		tr.add_child(K.lock_chip())
	else:
		tr.add_child(UI.label(_yours(pid) if owned else "%s berries" % _thousands(Prop.PRICE), 15, Palette.tier("fresh", w.dark).ink if owned else c.ink, 800))
	info.add_child(tr)
	var what := UI.label("It stands on your taskbar; drag it where you like, or right-click it to put it away. When you step away, sleepy critters curl up in it." + (" They go inside the cottage." if Prop.PROPS[pid][3] else ""), 13, c.ink2, 400)
	what.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	what.custom_minimum_size.x = 280
	info.add_child(what)
	var btn: Button
	if owned:
		var out: bool = eco.props_out.has(pid)
		btn = K.button("Put it away" if out else "Put it out", "bs" if out else "bp", "", false, func():
			w.main.put_out(pid, not out)
			w.rebuild())
	elif held:
		btn = K.button("Get the full edition", "bp", "", false, func(): w.go("codes"))
	elif eco.berries >= Prop.PRICE:
		btn = K.button("Buy for %s" % _thousands(Prop.PRICE), "bp", "", false, func():
			w.confirm("Buy the %s?" % Prop.prop_name(pid).to_lower(), "%s berries. It goes straight onto your desktop." % _thousands(Prop.PRICE), "Buy it", func():
				if eco.buy(pid, Prop.PRICE):
					w.main.put_out(pid, true)
				w.rebuild()))
	else:
		btn = K.button("%s more berries" % _thousands(Prop.PRICE - eco.berries), "bs", "", false)
		btn.disabled = true
	info.add_child(btn)
	v.add_child(K.margins(info, 18, 16, 18, 18))
	return card


# Near enough to see what it is: a whole kitten on a tile wore a clip 8 px
# across, and no test player could tell one from another.
const TILE_CLOSE := 2.0


func _tile_item(id: String, sp: String, worn: Array) -> Control:
	var c := K.c
	var eco = w.main.economy
	var picked := id == shop_try
	var owned: bool = eco.owns(id)
	var b := Button.new()
	b.custom_minimum_size = Vector2(128, 150)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.accessibility_name = "Try on the %s" % Wear.item_name(id).to_lower()   # not a tooltip: that lay over the picture
	var n := K.box(c.surface, 16, c.outline if picked else c.line, 3 if picked else 2, c.lip, 2 if picked else 0)
	b.add_theme_stylebox_override("normal", n)
	var hv := n.duplicate()
	hv.border_color = c.outline
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", n)
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 16, c.acc_ink, 2))
	var v := K.vbox(0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 3
	v.offset_right = -3
	v.offset_top = 3
	var well := PanelContainer.new()
	Light.put(well, w.dark, 13, true)
	well.custom_minimum_size.y = 84
	well.mouse_filter = Control.MOUSE_FILTER_IGNORE
	well.add_child(CritterView.picture(sp, 120, 84, 0.62, [id], "", TILE_CLOSE))
	v.add_child(well)
	var t := K.vbox(2)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.add_child(_trim(UI.label(Wear.item_name(id), 13, c.ink, 800)))
	if Wear.only(id) != "":
		t.add_child(_trim(UI.label("Only for %ss" % Collection.species_name(sp).to_lower(), 11, c.acc_ink, 800)))
	if Wear.PERKS.has(id):
		t.add_child(_trim(UI.label(Wear.PERKS[id].text, 11, Palette.tier("legendary", w.dark).ink, 800)))
	var price_text := "Wearing" if id in worn else (_yours(id) if owned else "%s berries" % _thousands(Wear.price(id)))
	if not owned and _held(id):
		t.add_child(K.lock_chip())   # a full-only item, as free: the chip where the price would be
	else:
		t.add_child(_trim(UI.label(price_text, 12, Palette.tier("fresh", w.dark).ink if owned else c.ink2, 700)))
	v.add_child(K.margins(t, 10, 8, 10, 8))
	b.add_child(v)
	b.pressed.connect(func():
		shop_try = "" if picked else id
		w.rebuild())
	return b


func _full() -> bool:
	# The full edition (main.full()). A stand-in game with no edition is full.
	return not w.main.has_method("full") or w.main.full()


func _held(id: String) -> bool:
	# A full-only item or showpiece, as free (split step 5): the chip, not a price.
	var eco = w.main.economy
	return eco != null and eco.has_method("sold") and not eco.sold(id)


func _yours(id: String) -> String:
	# Where an owned thing's price would be: "Yours", or the pack it came in.
	var p := Codes.pack_of(id)
	return Codes.PACKS[p].name if p != "" else "Yours"


func _link(text: String, on_press: Callable) -> LinkButton:
	var c := K.c
	var lb := LinkButton.new()
	lb.text = text
	lb.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
	lb.add_theme_color_override("font_color", c.acc_ink)
	lb.add_theme_color_override("font_hover_color", c.acc_ink_h)
	lb.add_theme_font_override("font", UI.font(800))
	lb.add_theme_font_size_override("font_size", 13)
	lb.pressed.connect(on_press)
	lb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return lb


# ============================================================ SYSTEM

func _system(body: VBoxContainer) -> void:
	var c := K.c
	body.add_child(K.section("Startup", K.card([
		K.row("Start with Windows", "Your critters are ready when you log in." if w.main.native != null
				else "Unavailable: the Windows helper did not load, so start-up, the shortcuts and pausing for full-screen apps are off. Reinstalling usually fixes it.",
			K.toggle(w.main.is_startup(), "Start with Windows", func(on): w.main.set_startup(on)) if w.main.native != null
				else UI.label("Off", 13, c.ink3, 700)),
	])))

	# Here, by that name: three test players of three who wanted fewer of them
	# looked for "Notifications", under App, and would have given up before
	# they came to the foot of World.
	var notes_opts := ["off", "rare", "epic", "legendary"]
	body.add_child(K.section("Notifications", K.card([
		K.row("Notes in the corner", "They come when you open the app or are back from a break. All: special visitors, critters you have not met, gifts and new pages. Epic or Legendary: only those visitors. Off: only answers to what you click.",
			K.seg(["Off", "All", "Epic and up", "Legendary"], maxi(0, notes_opts.find(S().value("world.notes"))),
				func(i): set_value("world.notes", notes_opts[i], true))),
	])))

	var rows := []
	for slot in 2:
		var key: Dictionary = S().value("system.pause_key" if slot == 0 else "system.spawn_key")
		var ctl := K.hbox(14)
		if w.capturing == slot:
			ctl.add_child(UI.label("Press the new keys" + ("" if slot == 0 else ", or Backspace to clear") + ". Esc cancels.", 13, c.acc_ink, 800))
		else:
			var names := Settings.key_text(key)
			if names.is_empty():
				ctl.add_child(UI.label("Not set", 13, c.ink3, 700))
			else:
				ctl.add_child(K.keys(names))
			var s := slot
			ctl.add_child(K.button("Change" if not names.is_empty() else "Set", "bs", "", true, func():
				shortcut_note = ""
				w.capture(s)))
		var state: int = w.main.shortcut_state(slot)
		var desc := "Works from any app." if slot == 0 else "Optional."
		if state == -1:
			desc = "Another app is using these keys. Pick different ones."
		rows.append(K.row("Pause or resume" if slot == 0 else "Spawn a critter", desc, ctl, "", null if slot == 0 else K.new_pill()))
	if shortcut_note != "":
		rows.append(K.margins(UI.label(shortcut_note, 13, c.dng_ink, 700), 20, 10, 20, 12))
	body.add_child(K.section("Shortcuts", K.card(rows)))

	var themes := ["system", "light", "dark"]
	var details := ["detailed", "simple"]
	body.add_child(K.section("Display", K.card([
		K.row("Theme", "Dark to start with. Pick Light, or let it follow Windows.",
			K.seg(["Match Windows", "Light", "Dark"], maxi(0, themes.find(S().value("system.theme"))), func(i): set_value("system.theme", themes[i]))),
		K.row("Animation detail", "Simple uses fewer animation layers, for slower computers.",
			K.seg(["Detailed", "Simple"], maxi(0, details.find(S().value("system.detail"))), func(i): set_value("system.detail", details[i], true))),
	])))

	body.add_child(K.section("Collection", K.card([
		_toggle_row("Record what you meet", "Who you meet goes in your Collection, and what they do in its Behaviour Book. Off: nothing new is added.", "system.seen_log"),
	])))

	var creator: Control = _creator_section() if _full() else _creator_locked()
	if creator != null:
		body.add_child(creator)
		if jump == "creator":
			w.scroll_to(creator)
	jump = ""

	# Help: what a bug report needs, kept on this computer until the player
	# sends it.
	var copied := [null]
	var copy := K.button("Copy", "bs", "copy", true, func():
		DisplayServer.clipboard_set(w.main.diagnostics())
		K.copied(copied[0]))
	copied[0] = copy
	body.add_child(K.section("Help", K.card([
		K.row("Log files", "What the app has been doing, kept on this computer.",
			K.button("Open folder", "bs", "box", true, func(): OS.shell_open(ProjectSettings.globalize_path("user://logs")))),
		K.row("Copy diagnostics", "Your version, screens, settings and recent log, to paste into a bug report. Nothing is sent anywhere.", copy),
	] + ([K.row("Report a problem", "Tell the developer what went wrong. You see the whole report before anything is sent.",
			K.button("Report", "bs", "", true, func(): w.main.open_report("manual")))] if w.main.reports_on() else []))))

	body.add_child(K.section("Updates", K.card(_update_rows())))

	body.add_child(K.section("Reset and quit", K.card([
		K.row("Reset all critters", "Every critter's visits, speed, activity, trail and sound go back to how they started.",
			K.button("Reset", "bs", "reset", true, func():
				w.confirm("Reset all critters?", "Every critter's visits, speed, activity, trail and sound go back to how they started.", "Reset", func():
					S().reset_all_species()
					w.rebuild()))),
		K.row("Reset all settings", "Critters, odds and shortcuts go back to how they started. Your Collection is kept.",
			K.button("Reset", "bs", "reset", true, func():
				w.confirm("Reset all settings?", "Every setting goes back to how it started. Your Collection, berries and gifts are kept.", "Reset", func():
					S().reset_all()
					w.main.reregister_shortcuts()
					w.rebuild()))),
		K.row("Start over", "Your Collection, berries, clothes and settings go, and the welcome opens as on a first run. A copy of the old saves is kept.",
			K.button("Start over", "bd", "trash", true, func():
				w.confirm("Start over?", "Your Collection, berries, clothes, showpieces and settings all go back to the beginning.", "Start over", func():
					w.main.start_over()))),
		K.row("Quit Critter Overlay", "Closing this window keeps your critters running in the tray. Quit stops them completely.",
			K.button("Quit", "bd", "power", true, func(): w.main.quit_app())),
	])))

	var about := K.hbox(18)
	var av := PanelContainer.new()
	av.custom_minimum_size = Vector2(64, 64)
	Light.put(av, w.dark, 20)
	av.add_child(UI.icon(Icons.tray("running", 52)))
	about.add_child(av)
	var at := K.vbox(2)
	at.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	at.add_child(UI.label("Critter Overlay %s" % w.main.updater.version_name(w.main.VERSION), 20, c.ink, 600, true))
	at.add_child(UI.label("Small companions for long days.", 13, c.ink2, 400))
	at.add_child(UI.label({"free": "Free edition", "full": "Full edition", "founder": "Founder"}[w.main.edition.which()], 13, c.ink2, 600))
	if w.main.codes.has_pack("supporter"):
		at.add_child(UI.label("Supporter: thank you.", 13, c.acc_ink, 800))
	about.add_child(at)
	for l in [["Help", func(): OS.shell_open(HOME)],
			["Credits and licences", func(): w.notice("Credits and licences", _credits())],
			["Privacy", func(): w.notice("Privacy", privacy(w.main.updater.get("steam") == true))]]:
		about.add_child(_link(l[0], l[1]))
	body.add_child(K.section("About", K.margins(about, 4, 6, 4, 6)))


# --- Codes (codes.gd, docs/codes-plan.md) ------------------------------------------

var code_text := ""                # what is in the Redeem box, kept across rebuilds
var code_note := ""                # what the last Redeem said
var code_tone := ""                # "bad", or "" for a plain note
var jump := ""                     # the App tab's section to scroll to once built: "creator" (the tray's Call a critter)
var creator_sp := "kitten"         # creator mode: who to call
var creator_tier := 0              # and in which look (CREATOR_LOOKS)
var creator_note := ""

const CREATOR_LOOKS := [["Common", "common"], ["Rare", "rare"], ["Epic", "epic"]]


func _codes_section() -> Control:
	var c := K.c
	var store = w.main.codes
	var rows := []
	var h := K.hbox(14)
	var box := TextEdit.new()
	box.text = code_text
	box.placeholder_text = "Paste your code here"
	box.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	box.scroll_fit_content_height = true
	box.custom_minimum_size = Vector2(0, 60)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_font_override("font", UI.font(700))
	box.add_theme_font_size_override("font_size", 14)
	var fs := K.box(c.surface, 12, c.sec_line, 2)
	fs.set_content_margin_all(10)
	var ff := fs.duplicate()
	ff.border_color = c.acc_ink
	box.add_theme_stylebox_override("normal", fs)
	box.add_theme_stylebox_override("focus", ff)
	box.add_theme_color_override("font_color", c.ink)
	box.add_theme_color_override("font_placeholder_color", c.ink2)
	box.add_theme_color_override("caret_color", c.acc_ink)
	box.text_changed.connect(func(): code_text = box.text)
	if code_tone == "bad":   # refused: the next paste takes its place, not a place after it
		box.ready.connect(func():
			box.grab_focus()
			box.select_all())
	h.add_child(box)
	var redeem := K.button("Redeem", "bp", "check", true, _redeem)
	redeem.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(redeem)
	rows.append(K.margins(h, 20, 16, 20, 16))
	if code_note != "":
		var note := UI.label(code_note, 13, c.dng_ink if code_tone == "bad" else c.acc_ink, 700)
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.custom_minimum_size.x = 200
		rows.append(K.margins(note, 20, 14, 20, 14))
	for e in store.held():
		rows.append(_code_row(e))
	if not store.has_pack("supporter"):
		# The one place the app mentions the pack before it is owned. Last, and
		# as a thing of its own: right under the box, "A code unlocks the
		# Supporter Pack" read as what the full edition's code was for.
		var line := K.hbox(12)
		var l := UI.label("There's a Supporter Pack too, with a code of its own: starry clothes, a moon cradle and a new dye, for looks only. It's another way to support Critter Overlay.", 13, c.ink2, 400)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 200
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(l)
		line.add_child(_link("See the Supporter Pack", func(): OS.shell_open(Codes.PACK_PAGE)))
		rows.append(K.margins(line, 20, 14, 20, 16))
	return K.section("Codes", K.card(rows))


# What paying got, in words a player has met. "The Studio" and "Creator mode"
# by themselves meant nothing to either test player who had just paid.
const FULL_HAS := ["The dragon. It visits now and then, by luck, as every Legendary visitor does.",
	"Every way to make your own: build one from shapes, bring a drawing or an animation, and keep as many as you like.",
	"Creator mode: call any everyday critter in any of its looks, for filming. It's in Settings, under App."]


func _edition_section() -> Control:
	# The edition line (split step 4): which one, and for free where the full
	# one is (itch.io; Steam's comes later). The code box follows, as before.
	var c := K.c
	var which: String = w.main.edition.which() if w.main.get("edition") != null else "full"
	var row := K.hbox(12)
	var t := K.vbox(4)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var tl := K.hbox(8)
	tl.add_child(UI.label({"free": "Free edition", "full": "Full edition", "founder": "Founder"}[which], 17, c.ink, 600, true))
	t.add_child(tl)
	var d := UI.label({
		"free": "Ten kinds of critter, the whole Shop and pictures of your own. The full edition adds the dragon, the Studio, your own drawings and animations, as many of your own as you like, and Creator mode. One payment%s, yours for good.\nitch.io opens in your browser. You pay there and get a code to paste below." % (" of " + PRICE if PRICE != "" else ""),
		"full": "Thank you. It's yours for good, and this is what is in it.",
		"founder": "You had Critter Overlay before it had a paid edition, so the full edition is yours, for good. Thank you.",
	}[which], 13, c.ink2, 400)
	d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	d.custom_minimum_size.x = 280
	t.add_child(d)
	if which != "free":
		var list := K.vbox(6)
		for has in FULL_HAS:
			var r := K.hbox(8)
			var tick := UI.icon(Icons.line("check", 14, c.acc_ink))
			tick.size_flags_vertical = Control.SIZE_SHRINK_BEGIN   # by the first line, when there are two
			tick.custom_minimum_size.y = 19
			r.add_child(tick)
			var says := UI.wrap(has, 13, c.ink, 260)
			says.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			r.add_child(says)
			list.add_child(r)
		t.add_child(K.margins(list, 0, 6, 0, 0))
	row.add_child(t)
	if which == "free":
		var b := K.button("Buy it on itch.io", "bp", "", true, func(): OS.shell_open(BUY))
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(b)
	else:   # the way to most of what it names
		var b := K.button("Make your own", "bs", "", true, func(): w.go("my_critters"))
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(b)
	var s := K.section("Your edition", K.card([K.margins(row, 20, 16, 20, 16)]))
	s.name = "EditionLine"
	return s


func _creator_locked() -> Control:
	# Creator, as free (split step 4): there, bright, with the chip, and the
	# one button. Its switch is the full edition's.
	var c := K.c
	var row := K.hbox(12)
	var t := K.vbox(4)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var tl := K.hbox(8)
	tl.add_child(UI.label("Creator mode", 15, c.ink, 700))
	tl.add_child(K.lock_chip())
	t.add_child(tl)
	var d := UI.label("Call any everyday critter in its Common, Rare or Epic look, whenever you like, for filming or screenshots.", 13, c.ink2, 400)
	d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	d.custom_minimum_size.x = 280
	t.add_child(d)
	row.add_child(t)
	var b := K.button("Get the full edition", "bp", "", true, func(): w.go("codes"))
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(b)
	var s := K.section("Creator", K.card([K.margins(row, 20, 16, 20, 16)]))
	s.name = "CreatorLocked"
	return s


func _creator_section() -> Control:
	# Creator mode (a creator code): call any everyday critter in any look,
	# for filming. Not the Legendary visitors: they stay a surprise.
	var c := K.c
	var on: bool = S().value("system.creator_mode")
	var rows := [_toggle_row("Creator mode", "Call any everyday critter in its Common, Rare or Epic look, for filming. Called critters wear their outfits and stay a normal visit, and don't count in your Collection. Off: normal play, and the tray's Call a critter goes.", "system.creator_mode")]
	if on:
		var everyday: Array = Species.DATA.keys().filter(func(s): return not Species.is_special(s))
		if not creator_sp in everyday:
			creator_sp = everyday[0]
		var h := HFlowContainer.new()
		h.add_theme_constant_override("h_separation", 10)
		h.add_theme_constant_override("v_separation", 10)
		h.add_child(K.dropdown(everyday.map(func(s): return Collection.species_name(s)), everyday.find(creator_sp), func(i): creator_sp = everyday[i]))
		h.add_child(K.dropdown(CREATOR_LOOKS.map(func(l): return l[0]), creator_tier, func(i): creator_tier = i))
		h.add_child(K.button("Call", "bp", "paw", true, func():
			var ok: bool = w.main.call_critter(creator_sp, CREATOR_LOOKS[creator_tier][1])
			creator_note = "" if ok else "No more can come just now: %d critters is the most at once." % w.main.HARD_MAX
			w.rebuild()))
		rows.append(K.margins(h, 20, 14, 20, 14))
		if creator_note != "":
			rows.append(K.margins(UI.label(creator_note, 13, c.acc_ink, 700), 20, 0, 20, 14))
	return K.section("Creator", K.card(rows))


func _code_row(e: Dictionary) -> Control:
	# A code this PC holds, with a Copy button so it can be kept somewhere safe.
	var what: String = {Codes.SUPPORTER: "Supporter Pack", Codes.CREATOR: "Creator code", Codes.FULL: "Full edition"}.get(e.kind if e.known else 0, "For a newer version")
	var groups: PackedStringArray = str(e.code).split("-")
	var desc := "%s-%s-... Keep a copy: a new computer needs it too." % [groups[0], groups[1]]
	if not e.known:
		desc = "Kept here until you update Critter Overlay: this version doesn't have what it unlocks yet."
	var copy := K.button("Copy", "bs", "copy", true)
	copy.pressed.connect(func():
		DisplayServer.clipboard_set(e.code)
		K.copied(copy))
	return K.row(what, desc, copy)


func _redeem() -> void:
	var r: Dictionary = w.main.redeem_code(code_text)
	code_tone = "bad" if r.result in ["wrong", "revoked"] else ""
	match r.result:
		"ok":
			code_text = ""
			code_note = ""
			if r.kind == Codes.SUPPORTER:
				shop_slot = "all"
				shop_try = ""
				w.go("shop")
				return
			if r.kind == Codes.FULL:
				code_note = "Full edition: thank you."
		"later":
			code_text = ""
			code_note = "Thank you. That code is for something newer than this version: it's kept here and unlocks when you update."
		"again":
			code_note = "That code is already redeemed on this computer."
		"revoked":
			code_note = "That code can't be used any more."
		_:
			code_note = "That code doesn't look right. Copy it again, all of it."
	w.rebuild()


# What the updater does online: true of every build but the Steam one.
const PRIVACY_UPDATES := "It goes online once a day to ask GitHub for the newest version number and, when one is out, to download it. Under Updates you can have it only tell you, or not check at all."

const PRIVACY := """Critter Overlay keeps everything on this computer.

To know when you are working, it checks how long it has been since your last key press or mouse movement. It never records which keys you press, what you type or where you click.

Your Collection, berries and settings are saved in this computer's app data folder and nowhere else.

""" + PRIVACY_UPDATES + """

A report is sent only when you press Send: when the app offers one after closing unexpectedly, or from Report a problem in Help. It holds your version, your screens, your settings, the end of the app's log and anything you type, with your Windows user name taken out, and you can read all of it first.

Nothing else about you or your critters is sent."""


static func privacy(steam: bool) -> String:
	# The Steam build asks GitHub nothing (updater.gd steam).
	return PRIVACY.replace(PRIVACY_UPDATES, "Steam keeps it up to date, so it never looks for a new version itself.") if steam else PRIVACY


func _credits() -> String:
	var out := "Critter Overlay. Code and art by its author.\n\nFonts: Fredoka and Nunito, under the SIL Open Font License 1.1 (below).\n\nBuilt with the Godot Engine.\n\n"
	out += Engine.get_license_text() + "\n\nThird-party components in Godot:\n\n"
	var info := Engine.get_copyright_info()
	for comp in info:
		out += "%s\n" % comp.name
		for part in comp.parts:
			out += "  %s (%s)\n" % [", ".join(part.copyright), part.license]
	for f in ["Fredoka", "Nunito"]:
		out += "\n\n%s font\n\n%s" % [f, FileAccess.get_file_as_string("res://fonts/%s-OFL.txt" % f)]
	out += "\n\ngodot-cpp (in the Windows helper, critter_native.dll)\n\n%s" % FileAccess.get_file_as_string("res://licenses/godot-cpp.txt")
	return out
