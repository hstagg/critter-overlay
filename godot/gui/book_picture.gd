extends Control
## A small still of a Behaviour Book page's scene, for a layout that shows
## many of them at once (book_album.gd): the real critters caught at the page's
## own moment (book.gd POSES), so a new move or scene has its picture by
## itself, and a page a Rare kitten earned shows that kitten.
##
## Each is drawn once by a stage of its own (book_stage.gd), a few at a time
## (AT_ONCE) in the order they are asked for, then kept (KEPT). Until it is
## there its place is empty and it fades in. One scrolled out of sight before
## its turn is never drawn.

const Stage := preload("res://gui/book_stage.gd")
const Book := preload("res://book.gd")
const UI := preload("res://gui/ui.gd")
const Light := preload("res://gui/light.gd")

const AT_ONCE := 2                 # two, so the art one shares with the next is still there (book_stage.gd let_go_art)
const KEPT := 120                  # pictures; past it the oldest goes

static var _kept := {}             # what was asked for -> its picture
static var _drawing := 0
static var _line := []             # those waiting, first come first drawn

var _key := ""
var _p := {}
var _who := []
var _got := false
var _dusk := Color.BLACK
var _near := 1.0                   # how much closer it is looked at, when shown small
var _px := Vector2i.ZERO           # what it is drawn at: its size at the display's scale
var _stage: Node = null
var _from := -1                    # frames the screen had drawn when its scene stood still


static func make(p: Dictionary, who: Array, got: bool, dusk: Color, size: Vector2, scale := 1.0, shown := Vector2.ZERO) -> Control:
	# `shown`: smaller than it is drawn, so the big card's picture does for both.
	var s = load("res://gui/book_picture.gd").new()
	s.custom_minimum_size = size if shown == Vector2.ZERO else shown
	s.clip_contents = true
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if shown != Vector2.ZERO:
		s._near = 1.15 if who.size() > 1 else 1.25
	s._p = p
	s._who = who
	s._got = got
	s._dusk = dusk
	s._px = Vector2i((size * clampf(scale, 1.0, 2.0)).ceil())
	s._key = str([p.act, p.get("pose_of", p.id), who, got, dusk, s._px])
	if _kept.has(s._key):
		s._put(_kept[s._key])
	else:
		_line.append(s)
	s.set_process(not _kept.has(s._key))
	return s


static func forget() -> void:
	# The window is put away: what is on show keeps its picture, the rest go.
	_kept.clear()


func _put(tex: Texture2D) -> void:
	var pic := TextureRect.new()
	pic.texture = tex
	pic.material = Light.straight()   # it is the stage's own picture
	if _near > 1.0:
		var part := AtlasTexture.new()
		part.atlas = tex
		var all := tex.get_size()
		part.region = Rect2((all - all / _near) * Vector2(0.5, 0.9), all / _near)
		pic.texture = part
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_SCALE
	pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(pic)


func _process(_delta: float) -> void:
	if DisplayServer.get_name() == "headless":   # nothing is ever drawn there (a test)
		_let_go()
		set_process(false)
		return
	if _stage == null:
		if _kept.has(_key):   # another of the same was drawn meanwhile
			_done(_kept[_key])
			return
		while not _line.is_empty() and not is_instance_valid(_line[0]):
			_line.pop_front()
		if _drawing >= AT_ONCE or _line.find(self) >= AT_ONCE - _drawing or not Stage.ready_for(_who):
			return
		_line.erase(self)
		_drawing += 1
		_stage = Stage.make(_p.act, _who, _px.x, _px.y, _p.who.size() > 1)
		_stage.promised = Book.flag_of(_p)
		_stage.modulate.a = 0.0
		if not _got:
			_stage.shade(_dusk)
		_stage.ready.connect(_stage.freeze_soon.bind(float(Book.POSES.get(_p.id, 0.5))))
		add_child(_stage)
		return
	if not _stage.frozen:
		return
	if _from < 0:
		_from = Engine.get_frames_drawn()
	if Engine.get_frames_drawn() - _from < 3:   # drawn, not only passed: nothing is while no window shows, and an empty one would be kept
		_stage._vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		return
	var img: Image = _stage._vp.get_texture().get_image()
	if img == null:
		_let_go()
		set_process(false)
		return
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	while _kept.size() >= KEPT:
		_kept.erase(_kept.keys()[0])
	_kept[_key] = tex
	_done(tex)


func _done(tex: Texture2D) -> void:
	_let_go()
	set_process(false)
	_put(tex)
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.18)


func _let_go() -> void:
	_line.erase(self)
	if _stage != null:
		_drawing -= 1
		if is_instance_valid(_stage):
			_stage.queue_free()
		_stage = null


func _exit_tree() -> void:
	_let_go()
