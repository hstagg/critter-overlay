extends "res://critters/drawn.gd"
## The panda, drawn: design/studio/panda_*.py, packed by pu_export.py. Its clips are in art/drawn/panda.
##
## The bamboo panda is the common one with a sprig in its mouth: a picture of its own, from every side the head is seen
## from, over everything else. clips.json says for each picture where it hangs and which view of it ("sprig").

const LOW := 55.0                 # px at zoom 1: a friend no taller than this is leaned on from higher up

var sprig: Sprite2D


func _define() -> void:
	species = "panda"
	shape = "panda"
	speed_range = Vector2(20.0, 30.0)      # it was drawn at 23 px a second
	super()


func _build() -> void:
	super()
	sprig = Sprite2D.new()
	sprig.centered = false
	sprig.region_enabled = true
	sprig.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprig.material = ShaderMaterial.new()
	sprig.material.shader = Shade
	pic.add_child(sprig)
	_sprites.append(sprig)


func _show() -> void:
	var was := _shown
	super()
	if is_same(was, _shown):
		return
	sprig.visible = version == "bamboo"
	if not sprig.visible:
		return
	var i := _frame() * 4
	var at: Array = info.clips[cur].sprig.slice(i, i + 4)
	var d := file(shape, "wear-sprig")
	var q: Array = d.at[str(int(at[3]))]
	var u := float(info.px) * float(size)
	sprig.position = Vector2(at[0], -at[1]) * u
	sprig.rotation = deg_to_rad(at[2])
	sprig.offset = Vector2(q[4], q[5])
	sprig.material.set_shader_parameter("taps", 2 if zoom / float(size) < 0.74 else 1)
	_put(sprig, d, PackedInt32Array(q.slice(0, 4)), 0)


func _half(p) -> String:
	var n := super(p)
	if n == "panda_snuggle-a" and p.b.critter.head_top_px() < LOW:
		return n + "-low"
	return n
