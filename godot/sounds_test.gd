extends SceneTree
## Headless checks for the pop sounds (design/sounds/make_sounds.py makes them).
## Run: godot --headless --path godot --script res://sounds_test.gd

const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func peak_db(path: String) -> float:
	# The loudest sample of a take, from the .wav itself (the imported copy may be compressed).
	var w := AudioStreamWAV.load_from_file(ProjectSettings.globalize_path(path))
	var d := w.data
	var peak := 1
	for i in range(0, d.size() - 1, 2):
		peak = maxi(peak, absi(d.decode_s16(i)))
	return linear_to_db(peak / 32768.0)


func _init() -> void:
	var Main = load("res://main.gd")
	var names := {}
	for sp in Species.DATA:
		var own: String = Species.row(sp)["sound"]
		check(not names.has(own), "%s has a voice of its own (%s)" % [sp, own])   # the dragon had the unicorn's until 3.7
		names[own] = true
	for s in Customs.SOUNDS:
		names[s] = true   # every sound a homemade critter can borrow
	for name in names:
		var st = Main.load_sound(name)
		check(st is AudioStreamRandomizer, "%s loads" % name)
		if not st is AudioStreamRandomizer:
			continue
		check(st.streams_count >= 3, "%s has three takes (got %d)" % [name, st.streams_count])
		check(st.random_pitch > 1.0 and st.random_volume_offset_db > 0.0, "%s varies each play" % name)
		for n in st.streams_count:
			var p := peak_db("res://sounds/%s_%d.wav" % [name, n + 1])
			check(p < -6.0, "%s take %d stays soft (peak %.1f dBFS)" % [name, n + 1, p])
	check(Main.load_sound("no_such_critter") == null, "a missing sound is null, not an empty randomizer")

	print("SOUNDS TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
