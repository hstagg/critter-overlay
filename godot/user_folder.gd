extends RefCounted
## Keeps tests, tools and scratch scripts out of the player's save folder.
##
## user:// is %APPDATA%\Critter Overlay, where the game installed on the same
## PC keeps its saves. A script that forgot to name a save file of its own
## wrote over them: on 2026-12-26 one replaced a real economy.json and its
## .bak with made-up play. So in a run that is not the game itself, user:// is
## "Critter Overlay tests", beside the real folder: a default nobody thought
## about and a path typed out in a script both end up there.
##
## A run from source is not the game when it has any of these:
##   --script (or -s), --headless
##   a scene that is not the game's own
##   any flag of the game's but --admin (--demo=, --settings-tour=, --set=, and
##   those not written yet): they are for testing and filming, and most met
##   critters, bought things or changed settings in the player's own save
##
## Left alone:
##   - a build (player or admin), whatever it is started with
##   - the game run from source in a window, plain or with --admin
##   - the Godot editor, and the exports it makes: the name of the folder is a
##     project setting, and an export writes those into the game
##   - a run with a folder of its own: APPDATA set to anywhere but Windows' own
##   - a run with --real-save after `--`, for one that means it
##
## It happens as this script is loaded, before the script that loads it runs a
## line. Every script here that names a place in user:// loads it, itself or
## through another (most through save_file.gd), and user_folder_test.gd checks
## that they do. A scratch script that types user:// and loads none of the
## game's must preload this first. Godot opens its own log before any script,
## in the real folder still: pass --log-file.

const SETTING := "application/config/custom_user_dir_name"
const TESTS := "Critter Overlay tests"


static func _static_init() -> void:
	if not OS.has_feature("editor") or Engine.is_editor_hint():
		return   # a build, or the editor
	if not not_the_game(OS.get_cmdline_args(), OS.get_cmdline_user_args(), DisplayServer.get_name() == "headless", OS.get_environment("APPDATA")):
		return
	var real := OS.get_user_data_dir()
	ProjectSettings.set_setting(SETTING, TESTS)   # read again each time user:// is used; never saved
	# Godot has made its shaders' folders by now, in the real one. Without them
	# here too, each shader it keeps prints an error.
	_same_folders(real.path_join("shader_cache"), OS.get_user_data_dir().path_join("shader_cache"))
	print("USER FOLDER %s (not the game: user_folder.gd)" % OS.get_user_data_dir())


static func _same_folders(from: String, to: String) -> void:
	DirAccess.make_dir_recursive_absolute(to)
	for d in DirAccess.get_directories_at(from):
		_same_folders(from.path_join(d), to.path_join(d))


static func not_the_game(args: PackedStringArray, user_args: PackedStringArray, headless: bool, appdata: String) -> bool:
	if user_args.has("--real-save"):
		return false
	var at := appdata.replace("\\", "/").simplify_path().to_lower()
	if at != "" and not at.ends_with("/appdata/roaming"):
		return false
	var game: String = ProjectSettings.get_setting("application/run/main_scene").get_file()
	return headless or args.has("--script") or args.has("-s") \
		or Array(args).any(func(a): return a.ends_with(".tscn") and a.get_file() != game) \
		or Array(user_args).any(func(a): return a != "--admin")
