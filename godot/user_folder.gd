extends RefCounted
## Keeps tests, tools and scratch scripts out of the player's save folder.
##
## user:// is %APPDATA%\Critter Overlay, where the game installed on the same
## PC keeps its saves. A script that forgot to name a save file of its own
## wrote over them: on 2026-12-26 one replaced a real economy.json and its
## .bak with made-up play. So in a run that is not the game itself, user:// is
## "Critter Overlay tests", beside the real folder. That is the whole of
## user://, so a default nobody thought about and a path typed out in a script
## both end up there.
##
## Such a run is one from source with --script or --headless, of a scene that
## is not the game's, or of one critter doing one move over and over (--demo,
## which keeps its settings and homemade critters elsewhere already, but met
## its critter in the player's own Collection). Left alone:
##   - a build (player or admin), whatever it is started with
##   - the game run from source in a window (godot --path godot)
##   - the Godot editor, and the exports it makes: the name of the folder is a
##     project setting, and an export writes those into the game
##   - a run whose APPDATA points somewhere other than Windows' own, as a
##     script that sets up a save and reads it back does
##   - a run with --real-save after `--`, for one that means it
##
## It happens as this script is loaded, so each script that names a place in
## user:// loads it, itself or through another (most of them through
## save_file.gd). user_folder_test.gd checks that they do.

const SETTING := "application/config/custom_user_dir_name"
const TESTS := "Critter Overlay tests"


static func _static_init() -> void:
	if not OS.has_feature("editor") or Engine.is_editor_hint():
		return   # a build, or the editor
	if not not_the_game(OS.get_cmdline_args(), OS.get_cmdline_user_args(), DisplayServer.get_name() == "headless", OS.get_environment("APPDATA")):
		return
	ProjectSettings.set_setting(SETTING, TESTS)   # read again each time user:// is used; never saved
	DirAccess.make_dir_recursive_absolute(OS.get_user_data_dir())
	print("USER FOLDER %s (not the game: user_folder.gd)" % OS.get_user_data_dir())


static func not_the_game(args: PackedStringArray, user_args: PackedStringArray, headless: bool, appdata: String) -> bool:
	if user_args.has("--real-save"):
		return false
	var at := appdata.replace("\\", "/").simplify_path().to_lower()
	if at != "" and not at.ends_with("/appdata/roaming"):
		return false
	var main_scene = ProjectSettings.get_setting("application/run/main_scene")
	return headless or args.has("--script") or args.has("-s") \
		or Array(args).any(func(a): return a.ends_with(".tscn") and a != main_scene) \
		or Array(user_args).any(func(a): return a.begins_with("--demo="))
