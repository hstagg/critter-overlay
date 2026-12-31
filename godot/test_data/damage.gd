extends RefCounted
## For the damaged-file tests: a good save, damaged in every way one value can
## be (each value in turn made each wrong kind of thing, or left out), and
## what Godot reports while the game reads and uses it. A player's build says
## nothing of an error and usually goes on to the next line with nothing in
## hand, so what matters is that there is none.

const WRONG := {"null": null, "true": true, "text": "abc", "no text": "", "minus": -7, "huge": 1e300, "endless": INF,
	"list": [], "table": {}, "a list of null": [null], "a list of lists": [[1]],
	"a table of null": {"kitten": null, "x": null}, "a table of text": {"kitten": "x"}}


class Errors extends Logger:
	var seen := []
	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			seen.append("%s:%d %s" % [file.get_file(), line, why if why != "" else code])


var errors := Errors.new()
var cases := 0
var faults := {}        # what went wrong -> the cases it went wrong in


func each(good: Dictionary, use: Callable) -> void:
	# use(damaged, the key at the top, case) for every damaged copy of good.
	OS.add_logger(errors)
	for path in _paths(good):
		var name := ".".join(path.map(func(k): return str(k)))
		for w in WRONG:
			_case(good, path, "%s is %s" % [name, w], func(at, k): at[k] = _copy(WRONG[w]), use)
		if path[-1] is String:
			_case(good, path, name + " is missing", func(at, k): at.erase(k), use)
	OS.remove_logger(errors)


func fault(what: String, case: String) -> void:
	if not faults.has(what):
		faults[what] = []
	faults[what].append(case)


func summary() -> String:
	var out := "%d faults in %d cases" % [faults.size(), cases]
	for what in faults:
		out += "\n    %s  (%d, such as %s)" % [what, faults[what].size(), faults[what][0]]
	return out


func _case(good: Dictionary, path: Array, case: String, damage: Callable, use: Callable) -> void:
	var d: Dictionary = good.duplicate(true)
	var at = d
	for k in path.slice(0, -1):
		at = at[k]
	damage.call(at, path[-1])
	cases += 1
	errors.seen.clear()
	use.call(d, str(path[0]), case)
	for e in errors.seen:
		fault(e, case)


static func _copy(v: Variant) -> Variant:
	return v.duplicate(true) if v is Array or v is Dictionary else v


static func _paths(d: Variant, at := []) -> Array:
	# Every value in it; of a list, the first thing.
	var out := []
	if d is Dictionary or (d is Array and not d.is_empty()):
		for k in (d.keys() if d is Dictionary else [0]):
			out.append(at + [k])
			out.append_array(_paths(d[k], at + [k]))
	return out
