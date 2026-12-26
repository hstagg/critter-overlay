extends Node
## The unicorn's arrival: out of the sky, down a road of rainbow that comes up
## under its hooves and goes to stars behind it. A glint high up; it gallops
## out of it, small and far away, and grows as it comes; it lands in a ring of
## stars, goes up on its hind legs with its horn alight, and says hello. Then
## it lives here like anyone. (design/studio/unicorn_arrival.py has the same
## numbers, and films it.)
##
## The road is far longer than a critter's own window, so for these few
## seconds the unicorn is drawn in a wider one that stands still (win_pool.gd),
## as a partner is lent to the dragon's (dragon_pairs.gd). Its own window goes
## with it, empty, so it can still be caught, popped or paused: any of those
## ends the show at once, and the unicorn is itself.

const Region := preload("res://region.gd")

const STAGE := Vector2(640, 360)       # px at zoom 1
const MOST := 1.25                     # the zoom the stage stops growing at
const FLOOR := 326.0                   # its floor, from the top
const GLINT := 0.7                     # s: the star before it
const FLIGHT := 3.2                    # eight strides of its gallop
const LAND := GLINT + FLIGHT + 0.16    # its front hooves come down on the floor, braking
const REAR := GLINT + FLIGHT + 0.80    # when it goes up on its hind legs
const END := REAR + 2.8
const CLIPS := ["gallop", "gallop", "gallop", "gallop", "gallop", "gallop", "gallop", "gallop", "gallop-stop", "prance", "hello"]
const PICTURES := 30.0                 # of the gallop, a second: it moves on with each one, so a hoof that is down stays where it is
# Where its hooves are: s from the start of the flight, px from the left, px over the floor, how big. The first and the last row are only for
# the curve. The times are such that it goes as fast as its legs do (unicorn_gallop.py SPEED, times how big it is).
const WAY := [[-0.4, 35, 281, 0.11], [0.0, 50, 272, 0.2], [0.4, 70.8, 259.8, 0.306], [0.8, 99, 241, 0.416], [1.2, 135.1, 213.9, 0.542], [1.6, 179.3, 177.1, 0.679],
	[2.0, 232.3, 130.6, 0.814], [2.4, 295.6, 77.7, 0.927], [2.8, 371.5, 27.8, 0.992], [3.2, 461, 0, 1.0], [3.6, 555, 0, 1.0]]
const TIP := 0.8                       # how much of the road's slope it tips with
const HOME := 520.0                    # where it comes to a stand
const ROAD := ["#FF9DB5", "#FFC59A", "#FFE9A0", "#A9EBC0", "#9FD0FF", "#C9A9FF"]
const LIFE := 1.25                     # s a piece of the road lasts
const WIDE := 30.0
const STARS := ["#FFF3C4", "#FFFFFF", "#FFC9DE", "#CBB5FF", "#BFE3FF"]

var host: Node
var win: Window
var at := Vector2.ZERO                 # the stage's place on the screen
var k := 1.0                           # its zoom
var way := 1                           # 1: it comes from the left
var t := 0.0
var holder := Node2D.new()
var back := Paint.new()                # behind it: the road
var front := Paint.new()               # over it: the stars
var dust := []                         # [born, x, y, vx, vy, size, colour, life]
var hole := Rect2(-1, -1, 0, 0)
var braked := false
var done := false


class Paint extends Node2D:
	var show: Callable
	func _draw() -> void:
		if show.is_valid():                   # not once the show is over and its window is on its way back
			show.call(self)


static func fits(area: Rect2, zoom: float) -> bool:
	var s := STAGE * minf(zoom, MOST)
	return area.size.x > s.x * 1.1 and area.size.y > s.y * 1.1


func start(h: Node) -> void:
	host = h
	name = "Arrival"
	process_mode = Node.PROCESS_MODE_ALWAYS       # a pause stops its host, and has to end this
	k = minf(h.zoom, MOST)
	way = [-1, 1].pick_random()
	var r: Rect2 = h.main.area
	var s := STAGE * k
	at = Vector2(randf_range(r.position.x, r.end.x - s.x), randf_range(r.position.y, r.end.y - s.y)).round()
	win = h.main.win_pool.take()
	win.size = Vector2i(s)
	back.show = _draw_back
	front.show = _draw_front
	win.add_child(back)
	win.add_child(holder)
	win.add_child(front)
	h.main.win_pool.put_out(win, Vector2i(at))
	h.main.layer(win)
	_scatter()
	var c = h.critter
	c.paired = true                      # nobody asks it to do anything else meanwhile
	c._go_sit()
	c.mode_left = INF
	c.facing = way
	c.want_facing = way
	c.face_shown = way
	h.spin.remove_child(h.track)
	holder.add_child(h.track)
	holder.visible = false
	_glow(0.0)
	_put(0.0)


func _process(delta: float) -> void:
	if done:
		return
	if not is_instance_valid(host) or host.win == null or host.state != "live" or host.leaving or host.parked:
		finish()
		return
	var was := t
	t += delta
	if was < GLINT and t >= GLINT:
		var c = host.critter
		c.scene = "arrival"
		c.act = ""
		c.mode = "act"
		c.goal = INF
		c.todo = CLIPS.duplicate()
		c._start("gallop", t - GLINT)
		holder.visible = true
	_put(t - GLINT)
	_glow(smoothstep(LAND, LAND + 0.7, t))
	_hole()
	back.queue_redraw()
	front.queue_redraw()
	if t >= END:
		finish()


func finish() -> void:
	# The unicorn goes back to its own window, and this one to the pool.
	if done:
		return
	done = true
	if is_instance_valid(host):
		var tr: Node2D = host.track
		if is_instance_valid(tr) and tr.get_parent() == holder:
			holder.remove_child(tr)
			host.spin.add_child(tr)
			host.spin.move_child(tr, 0)
		var c = host.critter
		c.paired = false
		if t < LAND:                     # caught on its way down
			c.todo.clear()
			c._end_scene()
		_glow(1.0)
		if is_instance_valid(host.main) and is_instance_valid(host.main.win_pool):
			host.main.win_pool.give_back(win)
	queue_free()


func _exit_tree() -> void:
	finish()


func _hole() -> void:
	# Clicks go through it wherever the pointer is (region.gd says how): to what is below, or to the unicorn's own window.
	if host.main.get("no_passthrough"):
		return
	var m := Vector2(DisplayServer.mouse_get_position()) - at
	var size := Vector2(win.size)
	var h := Rect2(m + Region.HOLE_FROM, Region.HOLE_TO - Region.HOLE_FROM).intersection(Rect2(Vector2.ZERO, size))
	if h != hole:
		hole = h
		DisplayServer.window_set_mouse_passthrough(Region.polygon(size, h), win.get_window_id())


static func spot(s: float) -> Vector3:
	# Smoothly through WAY: x, y, how big.
	s = clampf(s, 0.0, WAY[-2][0])
	var i := 1
	while i < WAY.size() - 3 and s >= WAY[i + 1][0]:
		i += 1
	var u: float = (s - WAY[i][0]) / (WAY[i + 1][0] - WAY[i][0])
	var p := []
	for j in [i - 1, i, i + 1, i + 2]:
		var q: Array = WAY[j]
		p.append(Vector3(q[1], q[2], q[3]))
	return 0.5 * (2.0 * p[1] + (p[2] - p[0]) * u + (2.0 * p[0] - 5.0 * p[1] + 4.0 * p[2] - p[3]) * u * u + (3.0 * p[1] - p[0] - 3.0 * p[2] + p[3]) * u * u * u)


func _on_stage(x: float, y: float) -> Vector2:
	return Vector2(x if way > 0 else STAGE.x - x, FLOOR - y) * k


func _put(s: float) -> void:
	# The unicorn on its road, s seconds into the flight.
	var c = host.critter
	var on_road: bool = not braked and c.cur != "gallop-stop" and s < FLIGHT + 0.5
	var p := spot(floorf(s * PICTURES + 0.01) / PICTURES)
	var feet := _on_stage(p.x, maxf(0.0, p.y))
	var lean := 0.0
	if on_road:
		var q := spot(s + 0.06) - spot(s)
		lean = -TIP * atan2(q.y, maxf(1.0, q.x))
		c.position.x = at.x + feet.x
		host.y = at.y + feet.y
	else:
		if not braked:                   # its last clip moves it itself, from where the road ends
			braked = true
			c.position.x += at.x + _on_stage(WAY[-2][1], 0.0).x - c.from_x
			c.from_x = at.x + _on_stage(WAY[-2][1], 0.0).x
			host.y = at.y + FLOOR * k
		feet = Vector2(c.position.x, host.y) - at       # on its own feet
	host.track.position.x = -c.position.x               # it was put there before it was moved here
	var size := p.z * smoothstep(-0.05, 0.2, s)
	holder.transform = Transform2D(lean * way, Vector2.ONE * maxf(0.01, size), 0.0, feet) * Transform2D(0.0, Vector2(0.0, -host.foot_drop))


func _glow(a: float) -> void:
	# Its Legendary light, which is round its own window: it comes up as it lands.
	if is_instance_valid(host) and host.aura != null and is_instance_valid(host.aura):
		host.aura.modulate.a = a
		if host.aura.get("front") != null:
			host.aura.front.modulate.a = a


func _scatter() -> void:
	for i in 150:                        # off the road behind it
		var s := FLIGHT * i / 150.0
		var p := spot(s + 0.1)
		dust.append([GLINT + s + 0.1 + randf_range(0.25, 1.0), p.x + randf_range(-6, 6), p.y - randf_range(-8, 26) * p.z, randf_range(-16, 10), randf_range(-34, -6),
			randf_range(1.6, 4.2) * (0.5 + p.z / 2.0), Color(STARS.pick_random()), randf_range(0.5, 1.1)])
	for i in 34:                         # and as it lands
		var a := PI * (i + randf()) / 34.0
		var v := randf_range(70, 175)
		dust.append([LAND, HOME - 6.0 + 26.0 * cos(a), 6.0, v * cos(a) * 1.15, v * sin(a) * 0.95, randf_range(2.6, 6.5), Color(STARS.pick_random()), randf_range(0.6, 1.15)])


func _draw_back(on: Node2D) -> void:
	# The road, from its oldest piece to a body's length ahead of its hooves, in one go: its six colours, and a soft edge each side.
	var s := t - GLINT
	var to := minf(s + 0.12 + 0.42 * spot(s).z, FLIGHT) if s > 0.0 else 0.0
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var rows := 0
	var q := maxf(0.0, s - LIFE)
	while q < to:
		var p := spot(q)
		var n := spot(q + 0.02) - p
		var up := Vector2(-n.y, n.x).normalized()
		var old := clampf((s - q) / LIFE, 0.0, 1.0)
		var fresh := sqrt(1.0 - pow(1.0 - minf(1.0, (to - q) / 0.24), 2.0))         # its front is round
		var w := WIDE * p.z * (1.0 - 0.55 * old * old) * fresh
		var a := pow(1.0 - old, 0.7) * minf(1.0, 0.25 + fresh) * 0.92
		var top := Vector2(p.x, p.y) - up * ((WIDE * 0.5 - 1.0) * p.z - w * 0.5)
		top.y = maxf(0.0, top.y)
		w = minf(w, (top.y + 1.0) / maxf(0.001, up.y))       # it thins to nothing where it meets the floor
		var edge := [-0.22, 0.0]
		for i in 6:
			edge.append_array([i / 6.0, (i + 1) / 6.0])
		edge.append_array([1.0, 1.22])
		for i in edge.size():
			var c := Color(ROAD[clampi(i / 2 - 1, 0, 5)])
			c.a = a * (0.0 if i in [0, edge.size() - 1] else 0.45 if i in [1, edge.size() - 2] else 1.0)
			var v: Vector2 = top - up * w * edge[i]
			pts.append(_on_stage(v.x, v.y))
			cols.append(c)
		if rows > 0:
			var b := rows * edge.size()
			for i in range(0, edge.size(), 2):
				for j in [b + i, b + i + 1, b + i - edge.size(), b + i + 1, b + i + 1 - edge.size(), b + i - edge.size()]:
					idx.append(j)
		rows += 1
		q += 1.0 / 60.0
	if idx.size() > 0:
		RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, pts, cols)
	_ring(on, PI)
	_stars(on, true)                     # what flies up as it lands is behind it: in front, a star sat on its eye
	var h := _alight()
	if h.z > 0.02:                       # the light round its horn is behind it: over its face it was a grey veil
		_halo(on, Vector2(h.x, h.y), 44.0 * k * h.z)


func _alight() -> Vector3:
	# Its horn as it stands up: where, and how bright.
	var c = host.critter if is_instance_valid(host) else null
	if c == null or c.cur != "prance" or done:
		return Vector3.ZERO
	var p: Vector2 = holder.transform * (host.track.transform * (c.transform * _horn(c)))
	return Vector3(p.x, p.y, pow(sin(PI * clampf((c.cur_t - 0.45) / 1.15, 0.0, 1.0)), 1.5))


func _draw_front(on: Node2D) -> void:
	var g := pow(sin(PI * clampf(t / (GLINT + 0.45), 0.0, 1.0)), 1.5)
	if g > 0.02:                         # the glint it comes out of
		_flare(on, _on_stage(WAY[1][1], WAY[1][2] + 8.0), 30.0 * k * g, 0.5 * t)
	_ring(on, 0.0)
	_stars(on, false)
	var h := _alight()
	if h.z > 0.02:
		_flare(on, Vector2(h.x, h.y), 16.0 * k * h.z, 0.35 * t)


func _stars(on: Node2D, landing: bool) -> void:
	for d in dust:
		if (d[0] == LAND) != landing:
			continue
		var a: float = (t - d[0]) / d[7]
		if a > 0.0 and a < 1.0:
			var s: float = a * d[7]
			var y: float = d[2] + d[4] * s - (95.0 * s * s if d[4] > 0.0 else 0.0)
			_star(on, _on_stage(d[1] + d[3] * s, maxf(3.0, y)), d[5] * k * sin(PI * minf(1.0, a * 1.15 + 0.12)) * (0.8 + 0.2 * sin(20.0 * t + d[1])), Color(d[6], 1.0 - a * a * a), 0.30, 0.0)


func _ring(on: Node2D, from: float) -> void:
	# Half the ring as it lands: the far half is behind it.
	var v := (t - LAND) / 0.55
	if v > 0.0 and v < 1.0:
		var pts := PackedVector2Array()
		var r := (20.0 + 92.0 * (1.0 - (1.0 - v) * (1.0 - v))) * k
		for i in 25:
			var a := from + PI * i / 24.0
			pts.append(_on_stage(HOME - 4.0, 0.0) + Vector2(cos(a), 0.24 * sin(a)) * r)
		on.draw_polyline(pts, Color(1.0, 0.95, 0.77, 0.9 * (1.0 - v)), 4.0 * k * (1.0 - v) + 1.0, true)


func _horn(c) -> Vector2:
	# The tip of its horn, in the critter's own px: up from the middle of its head and a little ahead, whichever way that is tipped.
	var f: int = c._frame()
	var h: PackedFloat32Array = c.info.clips[c.cur].head.slice(f * 7, f * 7 + 7)
	var a := deg_to_rad(h[5])             # its nose up
	var up := Vector2(32.0 * cos(a) - 86.0 * sin(a), 86.0 * cos(a) + 32.0 * sin(a))
	return Vector2((h[0] + up.x) * c.face_shown, -h[1] - up.y) * c.unit()


func _halo(on: Node2D, p: Vector2, r: float) -> void:
	var pts := PackedVector2Array([p])
	var cols := PackedColorArray([Color(1.0, 0.91, 0.63, 0.5)])
	var idx := PackedInt32Array()
	for i in 33:
		pts.append(p + Vector2.from_angle(TAU * i / 32.0) * r)
		cols.append(Color(1.0, 0.91, 0.63, 0.0))
		if i > 0:
			idx.append_array([0, i, i + 1])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), idx, pts, cols)


func _flare(on: Node2D, p: Vector2, r: float, turn: float) -> void:
	_star(on, p, r, Color("#FFF3C4"), 0.12, turn)
	_star(on, p, r * 0.55, Color.WHITE, 0.2, turn + PI / 4.0)


func _star(on: Node2D, p: Vector2, r: float, c: Color, thin: float, turn: float) -> void:
	if r < 0.3:
		return
	var pts := PackedVector2Array()
	for j in 8:
		pts.append(p + Vector2.from_angle(turn + j * PI / 4.0) * r * (1.0 if j % 2 == 0 else thin))
	on.draw_colored_polygon(pts, c)
