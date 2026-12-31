extends RefCounted
## Reading and writing the player's JSON saves (settings.json, economy.json)
## so that neither a bad write nor a damaged file loses their progress.
##
##   - write: the new text goes to <file>.tmp; the old file, if it reads,
##     becomes <file>.bak; then <file>.tmp becomes <file>. A crash at any
##     point leaves a complete copy in one of the three.
##   - read: the first of <file>, <file>.tmp, <file>.bak that is a JSON
##     object. A file that exists but does not read is first copied aside as
##     <file>.corrupt-<unix time>, so it can be recovered by hand; it is never
##     simply overwritten.
##   - read, two more: a file another program holds open (a virus scan, a
##     backup) is waited for, not taken for a damaged one; and a newer, whole
##     <file>.tmp is the last save, whose renames failed: <file> is read-only
##     (as ones brought back from a backup can be), or was in use just then.
##     It used to be passed over, so the next start went back to <file>.

const UserFolder := preload("res://user_folder.gd")   # keeps tests and tools out of the player's folder

static var patience_ms := 3000   # left to wait for files in use: in all, not for each



static func read(path: String) -> Variant:
	# The saved object, or null when there is nothing readable.
	var tmp := path + ".tmp"
	if FileAccess.file_exists(tmp) and FileAccess.file_exists(path) and FileAccess.get_modified_time(tmp) >= FileAccess.get_modified_time(path):
		var last = JSON.parse_string(_text(tmp))
		if typeof(last) == TYPE_DICTIONARY:
			push_warning("%s could not be replaced: read from %s, which is newer" % [path.get_file(), tmp.get_file()])
			return last
	for p in [path, tmp, path + ".bak"]:
		if not FileAccess.file_exists(p):
			continue
		var d = JSON.parse_string(_text(p))
		if typeof(d) == TYPE_DICTIONARY:
			if p != path:
				push_warning("%s: read from %s" % [path.get_file(), p.get_file()])
			return d
		_set_aside(p)
	return null


static func _text(p: String) -> String:
	while FileAccess.open(p, FileAccess.READ) == null and patience_ms > 0:
		OS.delay_msec(50)
		patience_ms -= 50
	return FileAccess.get_file_as_string(p)


static func any(path: String) -> bool:
	# The save or one of its copies is there, readable or not. A write cut
	# short can leave only <file>.tmp or <file>.bak, which read() still
	# finds: that is a save, not a first run.
	return FileAccess.file_exists(path) or FileAccess.file_exists(path + ".tmp") or FileAccess.file_exists(path + ".bak")


static func write(path: String, data: Dictionary) -> bool:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_warning("cannot write %s: %s" % [tmp, error_string(FileAccess.get_open_error())])
		return false
	f.store_string(JSON.stringify(data, " "))
	f.close()
	if FileAccess.file_exists(path):
		if typeof(JSON.parse_string(FileAccess.get_file_as_string(path))) == TYPE_DICTIONARY:
			if FileAccess.file_exists(path + ".bak"):
				DirAccess.remove_absolute(path + ".bak")
			DirAccess.rename_absolute(path, path + ".bak")
		else:
			_set_aside(path)
			DirAccess.remove_absolute(path)
	var err := DirAccess.rename_absolute(tmp, path)
	if err != OK:
		push_warning("cannot save %s: %s" % [path, error_string(err)])
		return false
	return true


static func _set_aside(p: String) -> void:
	# Once per damaged file: a copy with the same bytes is already kept.
	var text := FileAccess.get_file_as_string(p)
	var base := p.get_file() + ".corrupt-"
	for n in DirAccess.get_files_at(p.get_base_dir()):
		if n.begins_with(base) and FileAccess.get_file_as_string(p.get_base_dir().path_join(n)) == text:
			return
	var to := "%s.corrupt-%d" % [p, int(Time.get_unix_time_from_system())]
	if DirAccess.copy_absolute(p, to) == OK:
		push_warning("%s could not be read; kept as %s" % [p.get_file(), to.get_file()])
	else:
		push_warning("%s could not be read or kept aside" % p.get_file())


static func fit(v: Variant, like: Variant, fallback: Variant) -> Variant:
	# v if it is of the same kind as `like`, else the fallback. A list ([what
	# each is]) or a table ({"": what each is}) loses only what is wrong in
	# it. A number is one that an int can hold.
	if like is float:
		return clampf(v, -9e15, 9e15) if (v is float or v is int) and not is_nan(v) else fallback
	if typeof(v) != typeof(like):
		return fallback
	if like is Array and not like.is_empty():
		return v.map(func(x): return fit(x, like[0], null)).filter(func(x): return x != null)
	if like is Dictionary and not like.is_empty():
		var out := {}
		for k in v:
			var x = fit(v[k], like[""], null)
			if x != null:
				out[k] = x
		return out
	return v


static func fit_record(d: Dictionary, like: Dictionary) -> void:
	# A record's values by name ({key: what it is}): one of another kind is
	# left out, so whatever reads it takes its usual value. Keys that aren't
	# in `like` are kept as they are.
	for k in like:
		if d.has(k):
			d[k] = fit(d[k], like[k], null)
			if d[k] == null:
				d.erase(k)
