extends SceneTree
## "A" or "an" before a name the game fills in (gui/ui.gd a).
##
## The Shop offered to "Call a otter", and a gift note could end "and a
## aviator cap." (seen in a settings tour picture, 2026-12-09): the text was
## written "a %s" and the name dropped in. UI.a() gives the name with the
## article its first sound takes.
##
## Checks the helper, and that no text in the windows or main.gd is written
## "a %s" or "an %s" again.
## Run: godot --headless --path godot --script res://articles_test.gd

const UI := preload("res://gui/ui.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	for pair in [["kitten", "a kitten"], ["otter", "an otter"], ["aviator cap", "an aviator cap"],
			["earmuffs", "an earmuffs"], ["igloo", "an igloo"], ["umbrella", "an umbrella"],
			["unicorn", "a unicorn"], ["one-eyed cat", "a one-eyed cat"], ["hourglass", "an hourglass"],
			["Otto", "an Otto"], ["  owl", "an   owl"], ["", "a "]]:
		check(UI.a(pair[0]) == pair[1], "%s -> %s (got %s)" % [pair[0], pair[1], UI.a(pair[0])])

	var written := RegEx.new()
	written.compile("\\b[Aa]n? %s")
	var files := ["res://main.gd"]
	for f in DirAccess.get_files_at("res://gui"):
		if f.ends_with(".gd") and f != "admin_page.gd":
			files.append("res://gui/" + f)
	check(files.size() > 10, "the windows' scripts are read: %d" % files.size())
	for path in files:
		var lines := FileAccess.get_file_as_string(path).split("\n")
		for i in lines.size():
			if written.search(lines[i]) != null:
				check(false, "%s:%d writes the article itself; use UI.a(): %s" % [path, i + 1, lines[i].strip_edges()])
	check(FileAccess.get_file_as_string("res://gui/settings_pages.gd").contains("\"Call %s\" % UI.a("), "the Shop's treats call a kitten, an otter")
	check(FileAccess.get_file_as_string("res://main.gd").contains("\", and %s.\" % UI.a("), "a gift's note names its item with the right article")
	print("ARTICLES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
