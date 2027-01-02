extends VBoxContainer
## The Collection page of the Settings window (design: "Collection (Seen
## Log)" artboard): everyone you have met, by species and tier, and a diary of
## the rare ones. Each card shows the real critter, idling, and opens that
## critter's page (design/ui-3.5, layout C; settings_pages.gd _critter).

const Palette := preload("res://gui/palette.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Light := preload("res://gui/light.gd")
const K := preload("res://gui/controls.gd")

const TIERS := ["common", "rare", "epic", "legendary"]
const COLUMNS := 3
const CARD_W := 248
const WELL_H := 112
const LIVE_CAP := 12           # homemade cards drawn live; the rest wake when hovered (H1)

var economy: Node
var filter := "all"            # all | found | missing
var _dark := false
var _previews := []            # critters ticking in the cards
var cards := {}                # species -> its card
var focus := ""                # a species to outline (opened from a toast)
var open_my := Callable()      # opens My critters (Settings); the Homemade shelf links across
var open_critter := Callable() # opens one critter's page, given its species; without it the cards are not buttons
var open_homemade := Callable()   # and one of your own, in My critters, given its id
var off := []                  # species switched off from visiting: their cards say so
var full := true               # the full edition: false shows full-only kinds locked (split step 4)


class Floor extends Node:
	## Just enough world for a critter that sits in a card.
	var floor_y := 0.0
	var left_x := -INF
	var right_x := INF
	func mouse_local() -> Vector2:
		return Vector2(-9999, -9999)


func _init() -> void:
	add_theme_constant_override("separation", 18)


var tabs := Callable()              # makes its title and the Behaviour Book's tab (book_page.gd tabs)


func setup(e: Node) -> void:
	economy = e
	_dark = Palette.is_dark()
	_build()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	for c in _previews:
		if is_instance_valid(c):
			c.tick(delta)


static func species_name(id: String) -> String:
	var n := id.replace("_", " ")
	return n[0].to_upper() + n.substr(1)


static func variant_name(v: String) -> String:
	return species_name(v) if v != "" else ""


static func critter_name(id: String, tier: String, version := "") -> String:
	# What a critter is called. A Rare or Epic one goes by its own name, then
	# its kind: "Calico kitten", not "Rare kitten". Every critter is its own
	# thing with its own name, and its kind is the group it belongs to (the
	# developer, 2026-12-06). The own name is its version's (species.gd
	# "versions") until it is given another. One with no version keeps its
	# tier ("Legendary unicorn"); an everyday one is its kind ("Kitten").
	# `version`: the critter's own where it is known, else its tier's.
	var kind := species_name(id)
	if version == "" and tier in ["", "common"]:
		return kind
	if version == "" and Species.has(id):   # (a kind this version has not would get a kitten's)
		version = Species.version_for(id, tier)
	if version != "":
		return "%s %s" % [species_name(version), kind.to_lower()]
	return "%s %s" % [tier.capitalize(), kind.to_lower()]


static func a_critter(id: String, tier: String, version := "") -> String:
	# The same for the middle of a sentence: "a Calico kitten", "an Albino
	# hedgehog", "a Legendary unicorn", "an otter".
	var n := critter_name(id, tier, version)
	if n == species_name(id):
		n = n.to_lower()
	return "%s %s" % ["an" if n[0].to_lower() in "aeiou" else "a", n]


func _built_species(special: bool) -> Array:
	var out := []
	for sp in Species.DATA:
		if bool(Species.row(sp).get("special", false)) == special:
			out.append(sp)
	return out


static func slots_of(e: Node, sp: String) -> Array:
	# What there is to find of a species: [tier, variant] pairs. An everyday
	# critter has its Common, Rare and Epic; a Legendary visitor has a slot
	# per colour variant, a secret until met.
	# Until a visitor is first met it is one "?": how many colours it has
	# stays a secret too.
	if Species.is_special(sp):
		if seen_of(e, sp) == 0:
			return [["legendary", "?"]]
		return Species.variants(sp).map(func(v): return ["legendary", v])
	var out := []
	for i in TIERS.find(Species.row(sp).get("rarity_max", "epic")) + 1:
		out.append([TIERS[i], ""])
	return out


static func count_of(e: Node, sp: String, tier: String, variant := "") -> int:
	var k := "%s:%s" % [sp, tier] if variant == "" else "%s:%s:%s" % [sp, tier, variant]
	return int(e.collection[k]["count"]) if e.collection.has(k) else 0


static func seen_of(e: Node, sp: String) -> int:
	var n := 0
	for t in TIERS:
		n += count_of(e, sp, t)
	return n


func _slots(sp: String) -> Array:
	return slots_of(economy, sp)


func _count(sp: String, tier: String, variant := "") -> int:
	return count_of(economy, sp, tier, variant)


# --- Building ------------------------------------------------------------------

func _build() -> void:
	for c in get_children():
		c.queue_free()
	_previews.clear()
	cards.clear()
	var c := Palette.colours(_dark)
	var col := self

	# Title and filter.
	var head := HBoxContainer.new()
	var titles := VBoxContainer.new()
	titles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titles.add_theme_constant_override("separation", 6)
	titles.add_child(tabs.call() if tabs.is_valid() else UI.label("Collection", 32, c.ink, 600, true))
	titles.add_child(UI.label("Everyone you have met so far. Click a critter to open its page." if open_critter.is_valid()
		else "Everyone you have met so far. Stay focused to meet the rare ones.", 15, c.ink2, 400))
	head.add_child(titles)
	head.add_child(_filter_bar(c))
	col.add_child(head)

	col.add_child(_progress(c))

	var regular := _built_species(false)
	col.add_child(UI.label("Critters", 19, c.ink, 600, true))
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	for sp in regular:
		var seen := _seen_total(sp)
		var complete: bool = economy.row_complete(sp)
		if filter == "found" and seen == 0:
			continue
		if filter == "missing" and complete:
			continue
		var card := _card(sp, c)
		cards[sp] = card
		grid.add_child(card)
	col.add_child(grid)

	var specials := _built_species(true)
	if not specials.is_empty():
		col.add_child(UI.label("Legendary visitors", 19, c.ink, 600, true))
		var sg := GridContainer.new()
		sg.columns = COLUMNS
		sg.add_theme_constant_override("h_separation", 14)
		for sp in specials:
			var card := _card(sp, c)
			cards[sp] = card   # so a page can scroll to a visitor too
			sg.add_child(card)
		col.add_child(sg)

	# Homemade critters (customs.gd): a shelf of their own, outside the tiers,
	# the counts above and the diary.
	var homemade := Customs.ids()
	if not homemade.is_empty() and filter != "missing":
		var hh := HBoxContainer.new()
		hh.add_theme_constant_override("separation", 12)
		var ht := UI.label("Homemade", 19, c.ink, 600, true)
		ht.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hh.add_child(ht)
		if open_my.is_valid():
			var link := LinkButton.new()
			link.text = "Go to Make your own"
			link.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
			link.add_theme_color_override("font_color", c.acc_ink)
			link.add_theme_color_override("font_hover_color", c.acc_ink)
			link.add_theme_font_override("font", UI.font(800))
			link.add_theme_font_size_override("font_size", 13)
			link.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			link.pressed.connect(open_my)
			hh.add_child(link)
		col.add_child(hh)
		var hg := GridContainer.new()
		hg.columns = COLUMNS
		hg.add_theme_constant_override("h_separation", 14)
		hg.add_theme_constant_override("v_separation", 14)
		for i in homemade.size():
			hg.add_child(_homemade_card(homemade[i], c, i < LIVE_CAP))
		col.add_child(hg)

	var dh := HBoxContainer.new()
	dh.add_theme_constant_override("separation", 10)
	dh.add_child(UI.label("Sightings diary", 19, c.ink, 600, true))
	var hint := UI.label("Rare and better, newest first", 13, c.ink2, 600)
	hint.size_flags_vertical = Control.SIZE_SHRINK_END
	dh.add_child(hint)
	col.add_child(dh)
	col.add_child(_diary(c))


func _homemade_card(id: String, c: Dictionary, live := true) -> Control:
	# The picture idling in its well, its name and how often it has visited.
	# Past LIVE_CAP cards (H1) the well shows thumb.png and the critter only
	# comes to life when the pointer is over it.
	var d: Dictionary = Customs.all[id]
	var card := PanelContainer.new()
	card.custom_minimum_size.x = CARD_W
	card.add_theme_stylebox_override("panel", UI.box(c.surface, 18, c.line, 2))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	card.add_child(col)
	var well := PanelContainer.new()
	var ws := UI.box(c.track, 0)
	ws.corner_radius_top_left = 16
	ws.corner_radius_top_right = 16
	well.add_theme_stylebox_override("panel", ws)
	well.custom_minimum_size = Vector2(CARD_W - 4, WELL_H)
	if live:
		well.add_child(_homemade_view(id))
	else:
		# Drawn once at the live view's size and place (critter_view.gd's
		# still: it swaps itself for a picture), so the card doesn't jump
		# when it wakes; thumb.png is drawn to fill and cut the ears off.
		well.add_child(CritterView.make(id, CARD_W - 4, WELL_H, 1.0, "sit", false, -1, [], true))
		well.mouse_filter = Control.MOUSE_FILTER_STOP
		well.mouse_entered.connect(func():
			for ch in well.get_children():
				ch.queue_free()
			well.add_child(_homemade_view(id)), CONNECT_ONE_SHOT)
	col.add_child(well)
	_homemade_body(id, d, c, col)
	if open_homemade.is_valid():
		var b := _opens(card, c, str(d.get("name", "Homemade critter")), func(): open_homemade.call(id))
		if not live:
			# The button lies over the well, so it is the one the pointer enters.
			b.mouse_entered.connect(func(): well.mouse_entered.emit(), CONNECT_ONE_SHOT)
	return card


func _opens(card: PanelContainer, c: Dictionary, says: String, on_press: Callable) -> Button:
	# Makes the whole of a card a button, known by the critter's name: one
	# lies over it, see-through, so a click anywhere on the card, or Enter
	# with the keyboard on it, opens what the card is of. What the card's
	# parts said when pointed at (a pip's tier, the bond) is said in words
	# on the page it opens.
	var b := Button.new()
	b.accessibility_name = says   # not a tooltip: that said the name again, over the card
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	b.add_theme_stylebox_override("pressed", StyleBoxEmpty.new())
	b.add_theme_stylebox_override("hover", UI.box(Color(c.outline, 0.05), 18, c.outline, 2))
	b.add_theme_stylebox_override("focus", UI.box(Color.TRANSPARENT, 18, c.acc_ink, 2))
	b.pressed.connect(on_press)
	card.add_child(b)
	return b


func _homemade_view(id: String) -> SubViewportContainer:
	var view := SubViewportContainer.new()
	view.stretch = true
	view.custom_minimum_size = Vector2(CARD_W - 4, WELL_H)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vp := SubViewport.new()
	vp.transparent_bg = true
	vp.size = Vector2i(CARD_W - 4, WELL_H)
	view.add_child(vp)
	var floor := Floor.new()
	floor.floor_y = WELL_H - 6        # as critter_view.gd's, so a still card matches
	vp.add_child(floor)
	var critter = Species.script_for(id, "").new()
	critter.idles = Species.row(id)["idles"]
	critter.species = id
	var holder := Node2D.new()   # scaled down if the picture would not fit the well
	vp.add_child(holder)
	holder.add_child(critter)
	critter.setup(floor, (CARD_W - 4) * 0.5, -1, "sit")
	critter.mode_left = INF
	critter.tick(1.0 / 30.0)
	CritterView.fit(critter, holder, floor, CARD_W - 4, WELL_H)
	_previews.append(critter)
	return view


func _homemade_body(id: String, d: Dictionary, c: Dictionary, col: VBoxContainer) -> void:
	var body := MarginContainer.new()
	for side in ["left", "right"]:
		body.add_theme_constant_override("margin_" + side, 12)
	body.add_theme_constant_override("margin_top", 8)
	body.add_theme_constant_override("margin_bottom", 12)
	var bc := VBoxContainer.new()
	bc.add_theme_constant_override("separation", 6)
	body.add_child(bc)
	var nr := HBoxContainer.new()
	var nm := UI.label(str(d.get("name", "Homemade critter")), 18, c.ink, 600, true)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nm.clip_text = true
	nr.add_child(nm)
	nr.add_child(UI.label("Seen %d" % int(d.get("seen", {}).get("count", 0)), 12, c.ink2, 700))
	bc.add_child(nr)
	bc.add_child(UI.label("Yours · " + Customs.badge(d), 12, c.ink3, 700))
	col.add_child(body)
	return


func _filter_bar(c: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var wrapper := PanelContainer.new()
	wrapper.add_theme_stylebox_override("panel", UI.box(c.track, 14, Color.TRANSPARENT, 0, 4))
	wrapper.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	wrapper.add_child(row)
	for f in [["all", "All"], ["found", "Found"], ["missing", "Missing"]]:
		var b := Button.new()
		b.text = f[1]
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(76, 32)
		var on: bool = filter == f[0]
		b.add_theme_stylebox_override("normal", UI.box(c.seg_on if on else Color.TRANSPARENT, 11))
		b.add_theme_stylebox_override("hover", UI.box(c.seg_on if on else c.nav_h, 11))
		b.add_theme_stylebox_override("pressed", UI.box(c.seg_on, 11))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		b.add_theme_font_override("font", UI.font(800))
		b.add_theme_font_size_override("font_size", 13)
		for k in ["font_color", "font_hover_color", "font_pressed_color"]:
			b.add_theme_color_override(k, c.ink if on else c.ink2)
		var key: String = f[0]
		b.pressed.connect(func():
			filter = key
			_build())
		row.add_child(b)
	return wrapper


func met_variant(sp: String) -> String:
	# The first colour of a Legendary visitor that has been met, or "".
	if not Species.is_special(sp):
		return ""
	for v in Species.variants(sp):
		if _count(sp, "legendary", v) > 0:
			return v
	return ""


func met_version(sp: String) -> String:
	# The look its card shows: the most everyday one that has been met, so that
	# somebody who has only met the calico sees the calico, not a ginger kitten
	# that never came. "" is the everyday one, and the shadow of a kind not met.
	for t in TIERS:
		if _count(sp, t) > 0:
			return Species.version_for(sp, t)
	return ""


func _seen_total(sp: String) -> int:
	return seen_of(economy, sp)


func _progress(c: Dictionary) -> Control:
	var found := 0
	var total := 0
	var per := {}
	for t in TIERS:
		per[t] = [0, 0]
	for sp in Species.meetable(Species.DATA.keys(), full):   # as main.gd collection_counts()
		for slot in _slots(sp):
			total += 1
			per[slot[0]][1] += 1
			if _count(sp, slot[0], slot[1]) > 0:
				found += 1
				per[slot[0]][0] += 1

	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UI.box(c.surface, 20, c.line, 2, 22))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	card.add_child(row)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 8)
	left.add_child(UI.label("%d of %d found" % [found, total], 28, c.ink, 600, true))
	left.add_child(UI.bar(float(found) / maxf(total, 1), c.track, c.accent, 12))
	# Wrapped: unwrapped, "Nothing rare yet..." set the card's width past the
	# page's, cutting off the filter chips and the card's right.
	var newest := UI.label(_newest_line(), 13, c.ink2, 600)
	newest.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	newest.custom_minimum_size.x = 220
	left.add_child(newest)
	row.add_child(left)
	for t in TIERS:
		var tc := Palette.tier(t, _dark)
		var cell := VBoxContainer.new()
		cell.custom_minimum_size.x = 70
		cell.alignment = BoxContainer.ALIGNMENT_CENTER
		cell.add_theme_constant_override("separation", 2)
		var b := UI.icon(Icons.badge(t, 26, tc.fill, c.badge_line))
		cell.add_child(b)
		var name := UI.label(t.capitalize(), 12, tc.ink, 800)
		name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.add_child(name)
		var n := UI.label("%d/%d" % per[t], 15, c.ink, 600, true)
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.add_child(n)
		row.add_child(cell)
	return card


func _newest_line() -> String:
	if economy.sightings.is_empty():
		return "Nothing rare yet. Rare visitors get likelier the longer you stay focused."
	var s: Dictionary = economy.sightings[-1]
	return "Newest rare find: %s, %s." % [a_critter(s.species, s.tier), _when(int(s.t), true)]


func _when(unix: int, lower := false) -> String:
	# "today at 14:02", "3 Oct, 21:18".
	var local := unix + int(Time.get_time_zone_from_system().get("bias", 0)) * 60
	var d := Time.get_datetime_dict_from_unix_time(local)
	var now := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + int(Time.get_time_zone_from_system().get("bias", 0)) * 60)
	var hm := "%02d:%02d" % [d.hour, d.minute]
	if d.year == now.year and d.month == now.month and d.day == now.day:
		return ("today at " if lower else "Today, ") + hm
	var months := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
	return "%d %s, %s" % [d.day, months[d.month - 1], hm]


func _card(sp: String, c: Dictionary) -> Control:
	var seen := _seen_total(sp)
	var card := PanelContainer.new()
	card.custom_minimum_size.x = CARD_W
	# A completed row: a gold frame and a title (economy design, section 8).
	var done: bool = economy.row_complete(sp)
	var edge: Color = Color("#E3A72F") if done else (c.outline if sp == focus else c.thing)
	var cs := UI.box(c.thing, 18, edge, 3 if (done or sp == focus) else 2)
	card.add_theme_stylebox_override("panel", cs)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	card.add_child(col)

	# The well, with the critter idling in it (a silhouette until met).
	var well := PanelContainer.new()
	if seen > 0:
		Light.put(well, _dark, 16, true)   # met: it stands in its light
	else:
		var ws := UI.box(c.ph_bg, 0)
		ws.corner_radius_top_left = 16
		ws.corner_radius_top_right = 16
		well.add_theme_stylebox_override("panel", ws)
	well.custom_minimum_size = Vector2(CARD_W - 4, WELL_H)
	var view := SubViewportContainer.new()
	view.stretch = true
	view.custom_minimum_size = Vector2(CARD_W - 4, WELL_H)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vp := SubViewport.new()
	vp.transparent_bg = true
	vp.size = Vector2i(CARD_W - 4, WELL_H)
	view.add_child(vp)
	var floor := Floor.new()
	floor.floor_y = WELL_H - 8
	vp.add_child(floor)
	var look := met_version(sp)
	var critter = Species.script_for(sp, look).new()
	critter.idles = Species.row(sp)["idles"]
	critter.version = look
	if met_variant(sp) != "":
		critter.set_variant(met_variant(sp))   # a colour met, never one still secret
	elif critter.has_method("set_variant"):
		critter.set_variant(Species.variants(sp)[0])   # always the same shadow, not another colour's art each time
	var holder := Node2D.new()   # scaled down if the critter would not fit the well
	vp.add_child(holder)
	holder.add_child(critter)
	critter.setup(floor, (CARD_W - 4) * 0.5, -1, "sit")
	critter.mode_left = INF
	critter.tick(1.0 / 30.0)
	CritterView.fit(critter, holder, floor, CARD_W - 4, WELL_H - 2)
	if seen == 0:
		view.material = Light.shadow(c.sil)   # a shadow: its shape, with none of its colours
	_previews.append(critter)
	well.add_child(view)
	if sp in off:
		well.modulate.a = 0.45
	col.add_child(well)

	# Name, count, and a pip per tier. The name shows before the critter is
	# met: its card is where it is switched off or slowed down, and the
	# welcome and the Critters page always named everyone. The picture and
	# the versions are what stay unseen.
	var body := MarginContainer.new()
	for side in ["left", "right"]:
		body.add_theme_constant_override("margin_" + side, 12)
	body.add_theme_constant_override("margin_top", 8)
	body.add_theme_constant_override("margin_bottom", 12)
	var bc := VBoxContainer.new()
	bc.add_theme_constant_override("separation", 8)
	body.add_child(bc)
	var nr := HBoxContainer.new()
	nr.add_theme_constant_override("separation", 8)
	# A full-only kind, as free: its name in full ink and the lock chip where
	# "Not yet met" would be, so it reads as one to get, not one to find.
	var locked: bool = not full and Species.full_only(sp)
	var nm := UI.label(species_name(sp), 18, c.ink if seen > 0 or locked else c.ink3, 600, true)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nr.add_child(nm)
	if sp in off:
		nr.add_child(UI.label("Off", 12, c.ink3, 700))
	if locked:
		nr.add_child(K.lock_chip_in(c))
	else:
		nr.add_child(UI.label("Seen %d" % seen if seen > 0 else "Not yet met", 12, c.ink2 if seen > 0 else c.ink3, 700))
	bc.add_child(nr)
	if done:
		var t := Palette.tier("legendary", _dark)
		bc.add_child(UI.chip("%s keeper" % species_name(sp), t.ink, t.tint))
	# Bond: a heart per level reached, outlines for the rest.
	var hearts := HBoxContainer.new()
	hearts.add_theme_constant_override("separation", 4)
	var lv: int = economy.bond_level(sp)
	for i in economy.BOND_LEVELS.size():
		hearts.add_child(UI.icon(Icons.line("heart", 16, Color("#E07BA0") if i < lv else c.dash)))
	hearts.add_child(UI.label("Bond", 11, c.ink3, 700))
	hearts.tooltip_text = "Dress them, give treats, play: bonded critters greet your pointer, then curl up beside it."
	hearts.mouse_filter = Control.MOUSE_FILTER_STOP
	bc.add_child(hearts)
	var pips := HBoxContainer.new()
	pips.alignment = BoxContainer.ALIGNMENT_CENTER
	var slots := _slots(sp)
	# Closer together where there are many: the unicorn's seven colours made its
	# card, and with it the page, wider than the others.
	pips.add_theme_constant_override("separation", mini(8, (CARD_W - 28 - slots.size() * 30) / maxi(1, slots.size() - 1)))
	for slot in slots:
		var t: String = slot[0]
		var tc := Palette.tier(t, _dark)
		var pip := VBoxContainer.new()
		pip.custom_minimum_size.x = 30
		pip.add_theme_constant_override("separation", 2)
		var under: Label
		var n := _count(sp, t, slot[1])
		if n == 0:
			pip.add_child(UI.icon(Icons.badge(t, 22, c.surface, c.dash, true)))
			under = UI.label("?", 11, c.ink3, 800)
			pip.tooltip_text = {"": "%s: not yet met" % t.capitalize(), "?": "A Legendary visitor, not yet met"}.get(slot[1], "A secret colour, not yet met")
		else:
			pip.add_child(UI.icon(Icons.badge(t, 22, tc.fill, c.badge_line)))
			under = UI.label("x%d" % n, 11, tc.ink, 800)
			pip.tooltip_text = variant_name(slot[1]) if slot[1] != "" else t.capitalize()
		pip.mouse_filter = Control.MOUSE_FILTER_STOP
		under.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		pip.add_child(under)
		pips.add_child(pip)
	bc.add_child(pips)
	col.add_child(body)
	if open_critter.is_valid():
		_opens(card, c, species_name(sp) + (", off" if sp in off else ""), func(): open_critter.call(sp))
	return card


func _diary(c: Dictionary) -> Control:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UI.box(c.surface, 20, c.line, 2, 6))
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 0)
	card.add_child(rows)
	if economy.sightings.is_empty():
		var empty := UI.label("No rare sightings yet. They will appear here, with the day and time.", 13, c.ink2, 600)
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # one line ran past the column at 1280 px
		var m := MarginContainer.new()
		m.add_theme_constant_override("margin_left", 16)
		m.add_theme_constant_override("margin_top", 10)
		m.add_theme_constant_override("margin_bottom", 10)
		m.add_child(empty)
		rows.add_child(m)
		return card
	var seen_first := {}
	# First finds, oldest first, so the note marks the right sighting.
	for s in economy.sightings:
		var k := "%s:%s:%s" % [s.species, s.tier, s.get("variant", "")]
		if not seen_first.has(k):
			seen_first[k] = s.t
	var list: Array = economy.sightings.duplicate()
	list.reverse()
	for i in mini(list.size(), 50):
		var s: Dictionary = list[i]
		var tc := Palette.tier(s.tier, _dark)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		row.custom_minimum_size.y = 40
		row.add_child(UI.icon(Icons.badge(s.tier, 22, tc.fill, c.badge_line)))
		var what := critter_name(s.species, s.tier)
		if s.get("variant", "") != "":
			what += " (%s)" % variant_name(s.variant).to_lower()
		var nm := UI.label(what, 14, tc.ink, 800)
		nm.custom_minimum_size.x = 190
		row.add_child(nm)
		var first: bool = seen_first.get("%s:%s:%s" % [s.species, s.tier, s.get("variant", "")], -1) == s.t
		var note := UI.label("First find" if first else "", 13, c.ink2, 600)
		note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(note)
		row.add_child(UI.label(_when(int(s.t)), 13, c.ink2, 600))
		var m := MarginContainer.new()
		m.add_theme_constant_override("margin_left", 14)
		m.add_theme_constant_override("margin_right", 14)
		m.add_child(row)
		if i > 0:
			var sep := Panel.new()
			sep.custom_minimum_size.y = 2
			sep.add_theme_stylebox_override("panel", UI.box(c.div, 0))
			rows.add_child(sep)
		rows.add_child(m)
	return card
