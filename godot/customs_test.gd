extends SceneTree
## Headless checks for homemade critters: customs.gd's store, cut-out and
## v2.0 carry-over, the arrival pick, and critters/still.gd moving.
## Run: godot --headless --path godot --script res://customs_test.gd

const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const Updater := preload("res://updater.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class World extends Node:
	# What critter.gd reads from host.gd's World.
	var floor_y := 300.0
	var left_x := 0.0
	var right_x := 2000.0
	func mouse_local() -> Vector2:
		return Vector2(400, 200)


func blob(w: int, h: int, bg: Color, fg: Color) -> Image:
	# A filled ellipse on a plain background.
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(bg)
	for y in h:
		for x in w:
			var dx := (x - w * 0.5) / (w * 0.35)
			var dy := (y - h * 0.5) / (h * 0.35)
			if dx * dx + dy * dy <= 1.0:
				img.set_pixel(x, y, fg)
	return img


func clear_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func v2_critter(root: String, id: String, meta: Dictionary, frames: int, source := false, source_bg := Color(0, 0, 0, 0)) -> void:
	# A folder as v2.0's importer left it.
	var folder := root.path_join(id)
	DirAccess.make_dir_recursive_absolute(folder.path_join("frames"))
	for i in frames:
		var img := Image.create(120, 120, false, Image.FORMAT_RGBA8)
		img.fill(Color(0, 0, 0, 0))
		img.fill_rect(Rect2i(30, 20 + i, 60, 80), Color(0.8, 0.5, 0.3))   # each frame a little different
		img.save_png(folder.path_join("frames/frame_%d.png" % i))
	if source:
		var src := Image.create(400, 300, false, Image.FORMAT_RGBA8)
		src.fill(source_bg)
		src.fill_rect(Rect2i(100, 50, 200, 200), Color(0.2, 0.6, 0.9))
		src.save_png(folder.path_join("source.png"))
	var f := FileAccess.open(folder.path_join("meta.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(meta))
	f.close()


func _init() -> void:
	var root := "user://customs_test"
	clear_dir(root)
	Customs.dir = root.path_join("custom")

	# --- The cut-out: the corner colour goes, the middle stays, a soft edge.
	var photo := blob(200, 160, Color(1, 1, 1), Color(0.3, 0.4, 0.9))
	check(not Customs.has_transparency(photo), "a photo on white is not already cut out")
	var cut := Customs.remove_background(photo)
	check(cut.get_pixel(0, 0).a == 0.0 and cut.get_pixel(199, 159).a == 0.0, "the corners are see-through")
	check(cut.get_pixel(100, 80).a == 1.0, "the middle is kept")
	check(Customs.has_transparency(cut), "the cut-out counts as cut out")
	var soft := 0
	for x in 200:
		var a := cut.get_pixel(x, 80).a
		if a > 0.0 and a < 1.0:
			soft += 1
	check(soft == 2, "a one-pixel soft edge each side (got %d)" % soft)
	var noisy := blob(120, 120, Color(0.9, 0.9, 0.9), Color(0.1, 0.1, 0.1))
	noisy.set_pixel(1, 1, Color(0.95, 0.93, 0.92))   # off-white grain inside the tolerance
	check(Customs.remove_background(noisy).get_pixel(1, 1).a == 0.0, "near-background grain goes too")
	check(Customs.remove_background(noisy, 0).get_pixel(1, 1).a > 0.0, "with no tolerance it stays (as a soft edge)")

	# --- Sizes and files.
	var big := Customs.fit(Image.create(2000, 1000, false, Image.FORMAT_RGBA8))
	check(big.get_width() == 512 and big.get_height() == 256, "a big picture is fitted to 512 px (got %dx%d)" % [big.get_width(), big.get_height()])
	check(Customs.trim(cut).get_width() < 200, "trim crops to what is drawn")
	check(Customs.check_file("res://x.gif") != "", "a GIF is refused")
	check(Customs.check_file("res://nothing.png") != "", "a missing file is refused")
	var p := root.path_join("pic.png")
	DirAccess.make_dir_recursive_absolute(root)
	photo.save_png(p)
	check(Customs.check_file(p) == "", "a PNG is accepted")
	check(Customs.load_picture(p) != null, "and loads")
	var jpg := root.path_join("pic.jpg")
	photo.save_jpg(jpg)
	check(Customs.load_picture(jpg) != null, "a JPG loads (re-saved as PNG pixels only)")

	# --- The store round-trips.
	var id := Customs.add("Mr Biscuits!", [cut])
	check(id.begins_with("custom:mr-biscuits-"), "the id comes from the name (got %s)" % id)
	check(Species.custom.has(id), "species.gd answers for it")
	check(Species.row(id)["script"].resource_path.ends_with("still.gd"), "drawn by still.gd")
	check(Species.row(id)["rarity_max"] == "common" and not Species.is_special(id), "outside rarity")
	check(not Species.has(id) and not Species.DATA.has(id), "never in the cast's table")
	check(Species.row(id)["pop"].size() >= 1, "pop colours from the picture")
	Customs.record_visit(id)
	Customs.record_visit(id)
	Customs.load_all()
	check(Customs.all.has(id), "it loads back")
	var d: Dictionary = Customs.all.get(id, {})
	check(d.get("name") == "Mr Biscuits!" and int(d.get("seen", {}).get("count", 0)) == 2, "with its name and visits")
	check(Customs.frames(id).size() == 1, "one picture")
	var stored := Image.load_from_file(str(d.get("_dir", "")).path_join("image.png"))
	check(stored != null and stored.get_width() <= 512, "stored as a PNG within 512 px")
	var junk := Customs.dir.path_join("junk")
	DirAccess.make_dir_recursive_absolute(junk)
	Customs.load_all()
	check(Customs.all.size() == 1, "a folder without custom.json is skipped")

	# --- A custom.json cut short mid-write (a crash, a power cut) does not
	# lose the critter: the copy before it is read (save_file.gd).
	var cj := str(d.get("_dir", "")).path_join("custom.json")
	check(FileAccess.file_exists(cj + ".bak") and not FileAccess.file_exists(cj + ".tmp"), "each save keeps the one before it as .bak, and leaves no .tmp")
	FileAccess.open(cj, FileAccess.WRITE).close()   # empty, as a write that was cut short leaves it
	Customs.load_all()
	check(Customs.all.has(id), "a critter whose custom.json was cut short still loads")
	check(str(Customs.all.get(id, {}).get("name", "")) == "Mr Biscuits!", "with its name, from the copy before")
	Customs.record_visit(id)
	Customs.load_all()
	check(Customs.all.has(id) and typeof(JSON.parse_string(FileAccess.get_file_as_string(cj))) == TYPE_DICTIONARY, "and the next save writes a whole custom.json again")

	# --- The importer's preview is drawn but never arrives or lists.
	Customs.set_preview(cut, "left", 1.3)
	check(Species.custom.has(Customs.PREVIEW) and Customs.frames(Customs.PREVIEW).size() == 1, "the preview can be drawn")
	check(not Customs.PREVIEW in Customs.ids(), "but is not listed")
	var prng := RandomNumberGenerator.new()
	var leaked := false
	for i in 200:
		if Customs.pick(0.0, [0.1, 1.0, 3.0, 5.0], prng) == Customs.PREVIEW:
			leaked = true
	check(not leaked, "and never arrives")
	Customs.clear_preview()
	check(not Species.custom.has(Customs.PREVIEW), "cleared")

	# --- The arrival pick.
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var visits := [0.1, 1.0, 3.0, 5.0]
	var got := 0
	for i in 4000:
		if Customs.pick(9.0, visits, rng) == id:
			got += 1
	check(got > 280 and got < 520, "one custom at weight 1 against 9 of species: about 10%% (got %d of 4000)" % got)
	check(Customs.pick(0.0, visits, rng) == id, "with no species on, it is the only choice")
	Customs.all[id]["enabled"] = false
	check(Customs.pick(9.0, visits, rng) == "", "switched off, never")
	Customs.all[id]["enabled"] = true
	Customs.all[id]["visits"] = 0
	got = 0
	for i in 4000:
		if Customs.pick(9.0, visits, rng) != "":
			got += 1
	check(got < 120, "Visits 'rarely' is rare (got %d)" % got)
	Customs.all[id]["visits"] = 1

	# --- v2.0 carry-over.
	var v2 := root.path_join("v2")
	v2_critter(v2, "pip-a1b2c3", {"schema_version": 2, "name": "Pip", "frame_count": 4, "import_method": "static_jpg",
		"procedural_animation": true, "size_multiplier": 1.5, "speed_multiplier": 0.8, "sound_profile": "rabbit",
		"trail_palette": [[200, 100, 50], [250, 200, 150]]}, 4)
	v2_critter(v2, "wiggle-d4e5f6", {"schema_version": 2, "name": "Wiggle", "frame_count": 4,
		"import_method": "animated_gif", "procedural_animation": false}, 4)
	v2_critter(v2, "clean-0a0b0c", {"schema_version": 2, "name": "Clean", "frame_count": 4,
		"import_method": "static_png", "procedural_animation": true}, 4, true)
	v2_critter(v2, "photo-333333", {"schema_version": 2, "name": "Photo", "frame_count": 4, "import_method": "static_jpg",
		"procedural_animation": true}, 4, true, Color(1, 1, 1))     # its original still has its white background
	v2_critter(v2, "old-111111", {"name": "Old one"}, 1)          # schema 1: only a name
	v2_critter(v2, "broken-222222", {"name": "Broken"}, 0)        # no picture at all
	DirAccess.make_dir_recursive_absolute(v2.path_join("not-a-critter"))
	var seen := {"custom:pip-a1b2c3": {"common": 3, "rare": 1}}
	var came := Customs.carry_over(v2, seen)
	check(came == 5, "five of six v2.0 critters come over (got %d)" % came)
	var by_name := {}
	for k in Customs.all:
		by_name[Customs.all[k]["name"]] = k
	check(by_name.has("Pip") and by_name.has("Wiggle") and by_name.has("Clean") and by_name.has("Old one"), "by name")
	check(not by_name.has("Broken"), "the broken one is skipped")
	if by_name.has("Pip"):
		var pip: Dictionary = Customs.all[by_name["Pip"]]
		check(pip["from"] == "v2:pip-a1b2c3", "it remembers where it came from")
		check(pip["enabled"] == false, "and waits switched off until the player turns it on")
		check(is_equal_approx(pip["size"], 1.5) and is_equal_approx(pip["speed"], 0.8), "size and speed come over")
		check(pip["sound"] == "rabbit", "and its sound")
		check(int(pip["seen"].get("count", 0)) == 4, "and its sightings from v2.0's Seen Log")
		check(int(pip["frames"]) == 0, "a v2.0 still is one picture")
		check(pip["pop"].size() == 2, "its v2.0 colours")
		var pic := Image.load_from_file(str(pip["_dir"]).path_join("image.png"))
		check(pic != null and pic.get_height() == 80, "the unleaned frame, trimmed (got %d px tall)" % (pic.get_height() if pic else -1))
	if by_name.has("Wiggle"):
		check(int(Customs.all[by_name["Wiggle"]]["frames"]) == 4, "a v2.0 animation keeps its frames")
		check(Customs.frames(by_name["Wiggle"]).size() == 4, "and loads them")
	if by_name.has("Clean"):
		var clean := Image.load_from_file(str(Customs.all[by_name["Clean"]]["_dir"]).path_join("image.png"))
		check(clean != null and clean.get_width() == 200, "a cut-out PNG uses its original, trimmed (got %d px wide)" % (clean.get_width() if clean else -1))
	if by_name.has("Photo"):
		var ph := Image.load_from_file(str(Customs.all[by_name["Photo"]]["_dir"]).path_join("image.png"))
		check(ph != null and ph.get_width() == 200 and ph.get_height() == 200, "a photo's original is cut out again, not the 120 px frame (got %s)" % (str(ph.get_size()) if ph else "none"))
	check(Customs.carry_over(v2, seen) == 0, "each comes over once")
	# One the player deletes stays deleted: it came back at every start.
	if by_name.has("Pip"):
		Customs.remove(by_name["Pip"])
		check(Customs.carry_over(v2, seen) == 0, "a v2.0 critter deleted here does not come over again")
		Customs.load_all()
		check(Customs.carry_over(v2, seen) == 0, "nor at the next start")
		check(not Customs.all.values().any(func(c): return c.get("from") == "v2:pip-a1b2c3"), "it stays deleted")
	# An install from before the list was kept: the ones here count as come.
	DirAccess.remove_absolute(Customs.dir.path_join(Customs.V2_DONE))
	DirAccess.remove_absolute(Customs.dir.path_join(Customs.V2_DONE + ".bak"))
	if by_name.has("Wiggle"):
		check(Customs.carry_over(v2, seen) == 1, "with no list yet, only one no longer here comes over (the deleted one, once more)")
		Customs.remove(by_name["Wiggle"])
		check(Customs.carry_over(v2, seen) == 0, "and from then on a deleted one stays deleted")
	check(FileAccess.file_exists(v2.path_join("pip-a1b2c3/meta.json")), "v2.0's files are left alone")

	# --- A still critter moves.
	var world := World.new()
	root_add(world)
	for k in [id, by_name.get("Wiggle", id)]:
		var c = Species.row(k)["script"].new()
		c.species = k
		c.idles = Species.row(k)["idles"]
		world.add_child(c)
		c.setup(world, 500.0, 1, "walk")
		var x0: float = c.position.x
		for i in 90:
			c.tick(1.0 / 30.0)
		check(absf(c.position.x - x0) > 5.0, "%s walks (moved %.0f px)" % [k, c.position.x - x0])
		check(c.region_rect().size.x > 10.0 and c.hit_rect().size.y > 10.0, "it has a size on screen")
		c._go_loaf(5.0)
		c.tick(0.1)
		check(c.is_napping(), "it naps")
		c.vx = 0.0
		c.start_behaviour("shake_off", 0.8)
		for i in 10:
			c.tick(1.0 / 30.0)
		check(c.act == "shake_off", "it shakes off")
		c.wear(["bow"])
		c.queue_free()

	# --- Waddle and Squash (Use a picture's sliders): none slides upright,
	# lots rocks further and squashes more than before.
	var moves := {}
	for k in [0.0, 1.0, 2.0]:
		Customs.all[id]["waddle"] = k
		Customs.all[id]["squash"] = k
		var c = Species.row(id)["script"].new()
		c.species = id
		c.idles = Species.row(id)["idles"]
		world.add_child(c)
		c.setup(world, 500.0, 1, "walk")
		var rock := 0.0
		var low := 1.0
		for i in 90:
			c.tick(1.0 / 30.0)
			if c.mode != "walk":
				c._go_walk()
			rock = maxf(rock, absf(c.body.rotation))
			low = minf(low, c.body.scale.y)
		moves[k] = [rock, low]
		c.queue_free()
	check(moves[0.0][0] < 0.001 and moves[0.0][1] > 0.999, "at none it neither rocks nor squashes (%s)" % [moves[0.0]])
	check(moves[2.0][0] > moves[1.0][0] * 1.5 and moves[2.0][1] < moves[1.0][1], "at lots it rocks further and squashes more (%s, %s)" % [moves[1.0], moves[2.0]])
	Customs.all[id].erase("waddle")
	Customs.all[id].erase("squash")

	# --- The beta's version as shown, and as the updater compares it.
	check(Updater.version_name("3.0.90") == "3.1 beta 1" and Updater.version_name("3.0.91") == "3.1 beta 2", "3.0.90 shows as 3.1 beta 1")
	check(Updater.version_name("3.0.1") == "3.0.1", "a normal version shows as it is")
	check(not Updater.newer("3.0.1", "3.0.90") and Updater.newer("3.1.0", "3.0.90"), "a beta copy skips 3.0.x patches and takes 3.1.0")

	Customs.remove(id)
	check(not Customs.all.has(id) and not Species.custom.has(id), "remove takes it out")
	check(not DirAccess.dir_exists_absolute(str(d.get("_dir", ""))), "and deletes its folder")
	schema_2(root)
	own_sounds(root)
	clear_dir(root)
	print("CUSTOMS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func root_add(n: Node) -> void:
	get_root().add_child(n)


func write_json(path: String, d: Dictionary) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()


static func load_all_3_1_1(dir: String) -> Array:
	# customs.gd load_all() as it shipped in 3.1.1, frozen: the folders an
	# older copy would show. Kits must not be among them (plan 5.1).
	var out := []
	for name in DirAccess.get_directories_at(dir):
		var folder := dir.path_join(name)
		var d = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("custom.json"))) if FileAccess.file_exists(folder.path_join("custom.json")) else null
		if typeof(d) != TYPE_DICTIONARY or not FileAccess.file_exists(folder.path_join("image.png")):
			continue
		out.append("custom:" + name)
	return out


func schema_2(root: String) -> void:
	# Plan step A3: kinds, revs, the ways gate, unknown keys, the old loader,
	# and textures freed a minute after the last critter drawing them goes.
	var store := root.path_join("schema2")
	clear_dir(store)
	Customs.dir = store
	Customs.ways.clear()
	# A 3.1 sticker: schema 1, no kind, no rev, no thumb.
	var pic := blob(80, 60, Color(0, 0, 0, 0), Color(0.9, 0.5, 0.2))
	DirAccess.make_dir_recursive_absolute(store.path_join("old-111111"))
	pic.save_png(store.path_join("old-111111/image.png"))
	write_json(store.path_join("old-111111/custom.json"), {"schema": 1, "name": "Old", "size": 1.0, "visits": 1,
		"enabled": true, "frames": 0, "seen": {"count": 4}, "future_key": {"a": 1}})
	# A kit and a frame critter: no image.png.
	write_json(store.path_join("kit-222222/custom.json"), {"schema": 2, "kind": "kit", "plan": "side", "rev": 3, "name": "Kit"})
	write_json(store.path_join("anim-333333/custom.json"), {"schema": 2, "kind": "frames", "rev": 1, "name": "Anim"})
	write_json(store.path_join("odd-444444/custom.json"), {"schema": 9, "kind": "hologram", "name": "Odd"})

	Customs.load_all()
	check(Customs.all.has("custom:old-111111"), "a 3.1 sticker loads under schema 2")
	check(Customs.kind(Customs.all["custom:old-111111"]) == "sticker", "no kind means sticker")
	check(Customs.thumb("custom:old-111111").ends_with("image.png"), "a 3.1 sticker's card falls back to its picture")
	check(not Customs.all.has("custom:kit-222222") and not Customs.all.has("custom:anim-333333"), "kits and frame critters stay out while their ways are off")
	check(not Customs.all.has("custom:odd-444444"), "an unknown kind is skipped")
	check(load_all_3_1_1(store) == ["custom:old-111111"], "3.1.1's loader shows only the sticker")

	Customs.all_ways_on()
	Customs.load_all()
	check(not Customs.all.has("custom:kit-222222"), "with the ways on, a kit without its kit.json and parts is still skipped")
	check(Customs.way({"kind": "kit", "from": "shapes"}) == "shapes" and Customs.way({"kind": "kit"}) == "kit"
		and Customs.way({"kind": "frames"}) == "frames" and Customs.way({}) == "", "each kind waits behind its own way")
	Customs.ways.clear()

	# Unknown keys survive a save; a rev bump changes the texture key.
	var old := "custom:old-111111"
	var key0 := Customs.tex_key(old)
	Customs.bump_rev(old)
	var saved = JSON.parse_string(FileAccess.get_file_as_string(store.path_join("old-111111/custom.json")))
	check(typeof(saved) == TYPE_DICTIONARY and saved.get("future_key", {}).get("a", 0) == 1, "unknown keys survive a save")
	check(int(saved.get("rev", 0)) == 1 and Customs.tex_key(old) != key0, "a rev bump makes a new texture key")

	# A new sticker is schema 2 with a thumb.
	var nid := Customs.add("New", [pic])
	var nd: Dictionary = Customs.all[nid]
	check(int(nd["schema"]) == 2 and nd["kind"] == "sticker" and int(nd["rev"]) == 1, "a new sticker is schema 2, rev 1")
	check(FileAccess.file_exists(str(nd["_dir"]).path_join("thumb.png")) and not FileAccess.file_exists(str(nd["_dir"]).path_join("frames")), "and has a thumb")
	var th := Image.load_from_file(str(nd["_dir"]).path_join("thumb.png"))
	check(th != null and maxi(th.get_width(), th.get_height()) <= 128, "the thumb is at most 128 px")

	# Textures in use: kept while drawn, freed a minute after the last goes.
	var tex := Customs.frames(old)
	check(tex.size() == 1 and Customs._frames.has(Customs.tex_key(old)), "a sticker's texture is cached under its rev")
	Customs.acquire(old)
	Customs.acquire(old)
	Customs.release(old, 100.0)
	check(Customs.sweep(1000.0).is_empty(), "one still drawing it: nothing is freed")
	Customs.release(old, 100.0)
	check(Customs.sweep(159.0).is_empty(), "59 s after the last went: still kept")
	check(Customs.sweep(160.0) == [old] and not Customs._frames.has(Customs.tex_key(old)), "60 s after: freed")
	Customs.release(old, 200.0)
	check(Customs.sweep(1000.0).is_empty(), "a release with nothing held does nothing")
	Customs.frames(old)
	Customs.acquire(old)
	Customs.release(old, 300.0)
	Customs.acquire(old)   # back on screen before the minute is up
	check(Customs.sweep(400.0).is_empty() and Customs._frames.has(Customs.tex_key(old)), "coming back in time keeps them")
	Customs.release(old, 400.0)
	Customs.sweep(500.0)

	# A critter counts itself in and out.
	var c = Species.row(old)["script"].new()
	c.species = old
	c.setup(World.new(), 200.0, 1, "sit")
	check(Customs._refs.get(old, 0) == 1, "a homemade critter counts itself in")
	c.free()
	check(not Customs._refs.has(old) and Customs._idle.has(old), "and out when freed")
	Customs.sweep(1e9)
	clear_dir(store)


func beep(path: String, seconds: float, rate := 22050, stereo := false) -> void:
	# A plain tone as a 16-bit WAV.
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = rate
	w.stereo = stereo
	var ch := 2 if stereo else 1
	var data := PackedByteArray()
	data.resize(int(seconds * rate) * 2 * ch)
	for i in int(seconds * rate) * ch:
		data.encode_s16(i * 2, int(8000.0 * sin((i / ch) * TAU * 660.0 / rate)))
	w.data = data
	w.save_to_wav(path)


func own_sounds(root: String) -> void:
	# Plan B5: a homemade critter's own sound.
	var store := root.path_join("sounds")
	clear_dir(store)
	DirAccess.make_dir_recursive_absolute(store)
	Customs.dir = store.path_join("custom")
	Customs.load_all()
	var id := Customs.add("Beeper", [blob(60, 60, Color(0, 0, 0, 0), Color(0.5, 0.7, 0.9))])
	beep(store.path_join("good.wav"), 0.6)
	beep(store.path_join("long.wav"), 3.0)
	beep(store.path_join("big.wav"), 1.9, 96000, true)   # under 2 s but over 500 KB
	var f := FileAccess.open(store.path_join("song.mp3"), FileAccess.WRITE)
	f.store_string("not a sound")
	f.close()
	f = FileAccess.open(store.path_join("junk.wav"), FileAccess.WRITE)
	f.store_string("RIFF nonsense")
	f.close()
	check(Customs.check_sound(store.path_join("long.wav")).begins_with("Keep it to 2 seconds"), "a 3 s sound is refused")
	check(Customs.check_sound(store.path_join("big.wav")).contains("500 KB"), "a sound over 500 KB is refused")
	check(Customs.check_sound(store.path_join("song.mp3")) == "Use a WAV or OGG sound.", "an MP3 is refused")
	check(Customs.check_sound(store.path_join("junk.wav")) != "", "a broken WAV is refused")
	# Its data says how long it is, and that can be anything.
	var good := FileAccess.get_file_as_bytes(store.path_join("good.wav"))
	var whole := AudioStreamWAV.load_from_file(store.path_join("good.wav")).data
	check(Customs.wav(store.path_join("good.wav")).data == whole, "a good WAV is read as it was")
	var says := 12
	while good.slice(says, says + 4).get_string_from_ascii() != "data":
		says += 8 + good.decode_u32(says + 4)
	for n in [0x7FFFFFFF, 0xFFFFFFE8, 0xFFFFFFF0, 0xFFFFFFF8, 0xFFFFFFFF]:
		var bad := good.duplicate()
		bad.encode_u32(says + 4, n)
		f = FileAccess.open(store.path_join("bad.wav"), FileAccess.WRITE)
		f.store_buffer(bad)
		f.close()
		check(Customs.check_sound(store.path_join("bad.wav")) == "" and Customs.wav(store.path_join("bad.wav")).data == whole, "one that says it is %d bytes is read to its end" % n)
	# So can a tag's: Godot made room for all it said, here 1 GB.
	var tag := "LIST".to_ascii_buffer() + PackedByteArray([16, 0, 0, 0]) + "INFOISFT".to_ascii_buffer() + PackedByteArray([0, 0, 0, 64, 65, 65, 65, 65])
	var before := OS.get_static_memory_peak_usage()
	f = FileAccess.open(store.path_join("bad.wav"), FileAccess.WRITE)
	f.store_buffer(good.slice(0, says) + tag + good.slice(says))
	f.close()
	check(Customs.wav(store.path_join("bad.wav")).data == whole and OS.get_static_memory_peak_usage() - before < 100000000, "one with a tag that says it is 1 GB takes no more than it has")
	for n in [0, 11, 12, 30, says + 4]:
		f = FileAccess.open(store.path_join("bad.wav"), FileAccess.WRITE)
		f.store_buffer(good.slice(0, n))
		f.close()
		Customs.check_sound(store.path_join("bad.wav"))   # (it ends, whatever it says)
	check(Customs.set_sound(id, store.path_join("good.wav")) == "", "a short WAV is taken")
	var d: Dictionary = Customs.all[id]
	check(d["sound"] == "own" and Customs.own_sound_path(d).ends_with("sound.wav"), "it is kept with the critter")
	var st := Customs.sound_stream(id)
	check(st != null and absf(st.get_length() - 0.6) < 0.05, "and plays back the same length (%.2f s)" % (st.get_length() if st else -1.0))
	check(Species.row(id)["sound"] == id, "the critter's row plays its own sound")
	Customs.load_all()
	check(Species.row(id)["sound"] == id, "and still after loading again")
	clear_dir(store)
