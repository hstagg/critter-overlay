extends SceneTree
## The app closes just after a dragon has left, with its sheets still being
## read. The check is the exit code: a reader left running crashes the app as
## it closes. Its own file, as nothing else may wait for them first.
##
##   godot --headless --path godot --script res://dragon_quit_test.gd

const Dragon := preload("res://critters/dragon.gd")


func _initialize() -> void:
	var d = Dragon.new()
	root.add_child(d)
	await process_frame
	for clip in Dragon.info().clips:
		Dragon.ask("jade", clip)
	d.queue_free()
	await process_frame
	var ok := Dragon.reading()
	print("DRAGON QUIT TEST: 1 checks, %d fails -> %s" % [0 if ok else 1, "PASS" if ok else "FAIL"])
	quit(0 if ok else 1)
