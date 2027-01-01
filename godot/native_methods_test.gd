extends SceneTree
## Checks that the native layer keeps its promise (native/README.md): no method
## in native/methods.txt is gone or takes a different number of things. An update
## that is cut off can leave an older exe with a newer DLL, and that exe asks for
## what it knew.
##
## This reads the source, so it needs no DLL and runs everywhere the tests do.
## native_test.gd asks the same of the built DLL. A new method passes; the last
## line of the output names it until it is in the list.
## Run: godot --headless --path godot --script res://native_methods_test.gd

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


static func _read(path: String) -> String:
	return FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../native").path_join(path).simplify_path())


## The promised methods: name -> how many things it takes.
static func promised() -> Dictionary:
	var list := {}
	for line in _read("methods.txt").split("\n"):
		var words := line.strip_edges().split(" ", false)
		if words.size() == 2 and not line.begins_with("#"):
			list[words[0]] = int(words[1])
	return list


## What `have` breaks of what `list` promises, a line for each.
static func broken(have: Dictionary, list: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for m in list:
		if not have.has(m):
			out.append("%s is gone" % m)
		elif have[m] != list[m]:
			out.append("%s takes %d, not %d" % [m, have[m], list[m]])
	return out


func _init() -> void:
	var have := {}
	var binds := RegEx.create_from_string("bind_method\\(D_METHOD\\(\"(\\w+)\"((?:, \"\\w+\")*)\\)")
	for m in binds.search_all(_read("src/critter_native.cpp")):
		have[m.get_string(1)] = m.get_string(2).count(",")
	var list := promised()
	check(list.size() >= 29, "native/methods.txt reads (%d methods)" % list.size())
	var wrong := broken(have, list)
	check(wrong.is_empty(), "the source keeps every method in native/methods.txt: %s" % ", ".join(wrong))

	check(broken({"a": 1, "b": 0}, {"a": 1}).is_empty(), "a new method breaks nothing")
	check(broken({"b": 0}, {"a": 1}).size() == 1, "a method that is gone is seen")
	check(broken({"a": 2}, {"a": 1}).size() == 1, "a method that takes something else is seen")

	var new := have.keys().filter(func(m): return not list.has(m))
	print("native_methods_test: %d checks, %d failed%s" % [checks, fails, "" if new.is_empty() else "; not in native/methods.txt yet: " + ", ".join(new)])
	quit(0 if fails == 0 else 1)
