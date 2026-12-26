extends SceneTree
## Pictures of the Behaviour Book's scenes for its mock-ups (mock.py): every
## page's scene, played by the real critters (gui/book_stage.gd) and caught at
## a few moments, on a see-through ground.
##
##   godot --path godot --script ABSOLUTE/design/behaviour-book/stills.gd -- OUT_DIR [KIND]
##
## It draws, so it opens a window: on the test VM only. Each picture is
## OUT_DIR/<page>-<per cent of the act>.png, `W` x `H` at SCALE. The cast is the
## page's own (book.gd default_cast), but for the few in CASTS. With a KIND
## (dragon) only its pages, as the shadows of a page not seen: what book.gd
## POSES is chosen from.

const Stage := preload("res://gui/book_stage.gd")
const Book := preload("res://book.gd")

const W := 440
const H := 230
const SCALE := 2
const PARTS := [0.15, 0.35, 0.5, 0.65, 0.85]
const CASTS := {
	"pair:sniff": ["kitten:epic", "rabbit:common"], "pair:near_miss": ["kitten:rare", "rabbit:common"],
	"pair:sit_together": ["otter:rare", "hedgehog:common"], "move:groom": ["kitten:epic"],
}


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	preload("res://gui/controls.gd").c = preload("res://gui/palette.gd").colours(true)
	var kind: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else ""
	var rows := []
	for p in Book.pages():
		var keys: Array = CASTS.get(p.id, Book.default_cast(p))
		if kind != "" and not keys.any(func(k): return k.begins_with(kind)):
			continue
		var cast: Array = keys.map(func(k): return Book.unpack(k))
		var st = Stage.make(p.act.trim_prefix("clip:") if p.kind == "move" and not p.act.begins_with("clip:") else p.act, cast, W * SCALE, H * SCALE, p.kind != "move")
		root.add_child(st)
		if kind != "":
			st.shade(preload("res://gui/book_page.gd")._dusk())
		for part in PARTS if kind == "" else [0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95]:
			st.freeze(part)
			await process_frame
			await process_frame
			await process_frame
			st._vp.get_texture().get_image().save_png("%s/%s-%d.png" % [out, p.id.replace(":", "_"), int(part * 100)])
		st.queue_free()
		await process_frame
		rows.append({"id": p.id, "name": p.name, "line": p.line, "hint": p.hint, "tier": p.tier, "chapter": p.chapter, "cast": keys, "best": Book.best_points(p)})
	# Each kind sitting, for the row of faces.
	for sp in Book.Species.DATA if kind == "" else []:
		var st = Stage.make("sit_and_look", [[sp, "", ""]], W * SCALE, H * SCALE, false)
		root.add_child(st)
		st.freeze(0.5)
		for i in 3:
			await process_frame
		st._vp.get_texture().get_image().save_png("%s/raw_%s.png" % [out, sp])
		st.queue_free()
	var f := FileAccess.open(out + "/pages.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"pages": rows, "chapters": Book.CHAPTERS}, " "))
	f.close()
	print("STILLS DONE ", rows.size())
	preload("res://critters/dragon.gd").finish_reading()
	quit()
