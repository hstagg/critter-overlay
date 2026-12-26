extends SceneTree
## A .critter file somebody made by hand, or from a damaged critter, with any
## one value in it wrong (test_data/damage.gd), and one cut short or altered
## on the way: opening it gives the critter, or says why not.
##
## A value of the wrong kind ended the reading there: opening such a file
## did nothing and said nothing (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_share_test.gd

const Damage := preload("res://test_data/damage.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Customs := preload("res://customs.gd")
const Raster := preload("res://raster_kit.gd")
const Share := preload("res://share.gd")
const ROOT := "user://damaged_share_test"

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func open(files: Dictionary) -> Dictionary:
	# Sealed again after the damage, as whoever made it would have.
	var path := ROOT.path_join("x.critter")
	var zw := ZIPPacker.new()
	zw.open(path)
	for n in files:
		zw.start_file(n)
		zw.write_file(files[n])
		zw.close_file()
	zw.close()
	return Share.stage_install(path, "99.0.0", ROOT.path_join("staging"))


func bytes(d: Dictionary) -> PackedByteArray:
	return JSON.stringify(d).replace(":inf", ":1e999").to_utf8_buffer()   # (a number JSON can't write)


func _init() -> void:
	Share.clear_dir(ROOT)
	Customs.all_ways_on()
	Customs.dir = ROOT.path_join("store")
	Fixtures.blob_kit(Customs.dir.path_join("slime"), "slime")
	Fixtures.pixel_cat(Customs.dir.path_join("cat"), false, true)
	Customs.load_all()
	for job in [["custom:slime", "kit.json"], ["custom:slime", "meta.json"], ["custom:slime", "manifest.json"], ["custom:cat", "clips.json"]]:
		var sent := ROOT.path_join("sent.critter")
		Share.export_critter(job[0], sent, "3.0.0")
		var files: Dictionary = Raster.zip_files(sent).files
		check(open(files).get("error", "?") == "", "%s opens as it was sent" % job[0])
		var good: Dictionary = JSON.parse_string(files[job[1]].get_string_from_utf8())
		var damage := Damage.new()
		damage.each(good, func(d: Dictionary, _top: String, case: String):
			var f := files.duplicate()
			f[job[1]] = bytes(d)
			if job[1] != "manifest.json":
				var m: Dictionary = JSON.parse_string(f["manifest.json"].get_string_from_utf8())
				f["manifest.json"] = bytes(m.merged({"hash": Share.content_hash(f)}, true))
			var r := open(f)
			if r.get("error", "") == "" and r.get("folder", "") == "":
				damage.fault("neither a critter nor why not", case))
		check(damage.faults.is_empty(), "%s of %s: %s" % [job[1], job[0], damage.summary()])

	# Cut short, or a byte of it changed, on the way.
	var whole := FileAccess.get_file_as_bytes(ROOT.path_join("sent.critter"))
	var through := []
	for i in 60:
		var part := whole.slice(0, whole.size() * i / 60)
		if i % 2 == 1:
			part = whole.duplicate()
			part[whole.size() * i / 60] ^= 0x55
		var f := FileAccess.open(ROOT.path_join("y.critter"), FileAccess.WRITE)
		f.store_buffer(part)
		f.close()
		var r := Share.stage_install(ROOT.path_join("y.critter"), "99.0.0", ROOT.path_join("staging"))
		if r.get("error", "") == "" and (r.get("folder", "") == "" or i % 2 == 0):
			through.append(i)
	check(through.is_empty(), "a file cut short or altered says so: not %s" % [through])

	Share.clear_dir(ROOT)
	print("DAMAGED SHARE TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
