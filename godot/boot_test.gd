extends SceneTree
## The start-up check (main.gd _boot_check). A fault in a player build ends
## the function it is in without a word and the app carries on. A fault in
## _ready therefore left a running app with no tray icon, holding the "only
## copy" lock: nothing on the screen, and starting it again did nothing
## either. Now _ready notes when the app is built, and a check that runs once
## _ready has ended closes the app, with a message, if it was not.
##
## main.gd cannot be run headless, so this reads it; the release check starts
## the built app with --boot-fail (tools/soak/vm/release_check.ps1, "boot").
## Run: godot --headless --path godot --script res://boot_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func body_of(src: String, head: String) -> String:
	return src.get_slice("\n" + head, 1).get_slice("\nfunc ", 0)


func _init() -> void:
	var src := FileAccess.get_file_as_string("res://main.gd").replace("\r\n", "\n")
	var ready := body_of(src, "func _ready() -> void:")
	check(ready.strip_edges().begins_with("_boot_check.call_deferred()"), "_ready's first act is to ask for the check, for when it has ended")

	# The app counts as built once the tray, the windows and the save are.
	var built := ready.find("\n\tbooted = true")
	check(built > ready.find("tray = Tray.new()") and built > ready.find("settings.load_file()") and built > ready.find("sync_props()"),
		"the app counts as built after the settings, the tray and the showpieces")
	check(built > 0 and built < ready.find("\n\tif demo in"), "and before the ways a test run leaves _ready")

	# Every way out of _ready before that is one it means to take.
	var early := ready.substr(0, maxi(built, 0)).split("\n")
	var unmeant := []
	for i in early.size():
		if early[i].strip_edges() != "return":
			continue
		var before := "\n".join(early.slice(maxi(0, i - 6), i))
		if not (before.contains("booted = true") or before.contains("if boot_fail:")):
			unmeant.append(i)
	check(unmeant.is_empty(), "each early way out of _ready says the app is as it should be, or is the test's: lines %s" % [unmeant])
	check(not ready.substr(0, maxi(built, 0)).contains("await "), "_ready waits for nothing before then (the check runs when it first lets go)")

	var boot := body_of(src, "func _boot_check() -> void:")
	check(boot.strip_edges(true, false).find("if booted:\n\t\treturn") >= 0 and boot.find("if booted:") < boot.find("OS.alert("), "built: the check does nothing")
	check(boot.contains("print(\"BOOT FAILED") and boot.contains("OS.alert(BOOT_FAILED"), "not built: it says so in the log and to the player")
	check(boot.contains("if not boot_fail:\n\t\tOS.alert("), "the test run has no message box to wait on")
	check(boot.contains("OS.kill(OS.get_process_id())") and boot.find("OS.alert(") < boot.find("OS.kill("), "and then ends the app")
	check(not boot.contains(".save()") and not boot.contains("flush()") and not boot.contains("_quit("), "without saving what is half built")
	check(src.contains("\nconst BOOT_FAILED := \"Critter Overlay could not start"), "the message says the app could not start")
	check(ready.contains("if boot_fail:\n\t\treturn"), "--boot-fail ends _ready early, as a fault would")

	print("BOOT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
