extends SceneTree
## Headless checks of win_pool.gd's bookkeeping: a window given back is
## parked and handed out again, never twice, and the pool keeps no more than
## its limit. (Whether Windows' GDI count stays flat is the VM's job.)
## Run: godot --headless --path godot --script res://win_pool_test.gd

const WinPool := preload("res://win_pool.gd")

class Native extends RefCounted:
	var hidden := 0
	func hide_from_taskbar(_hwnd: int) -> bool:
		hidden += 1
		return true


class FakeWindows extends RefCounted:
	var now := 10

	func compositor() -> int:
		return now


var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	var pool := WinPool.new()
	pool.keep = 2
	root.add_child(pool)

	var a: Window = pool.take()
	check(pool.made == 1 and pool.reused == 0, "a new window is counted as made")
	check(a.get_parent() == pool, "windows live under the pool")
	check(not a.visible, "a new window waits hidden until put out")
	var thing := Node2D.new()
	a.add_child(thing)
	a.window_input.connect(func(_e): pass)
	a.size = Vector2i(120, 90)
	var native := Native.new()
	WinPool.native = native
	pool.put_out(a, Vector2i(100, 200))
	pool.put_out(a, Vector2i(100, 200))
	check(native.hidden == 1, "it is kept off the taskbar, once, when first shown")
	check("WinPool.native = native" in FileAccess.get_file_as_string("res://main.gd"), "and main.gd gives the pool the native layer")
	WinPool.native = null
	check(a.visible and a.position == WinPool.AWAY, "put_out shows it off the screen first, so it draws before it is seen")
	check(a.size == Vector2i(120, 90), "made a pixel across (so nothing shows where Godot first puts it), then given its size")
	pool.move(a, Vector2i(120, 210))
	check(a.position == WinPool.AWAY, "a move while held waits for the hold")
	pool._process(0.016)
	check(a.position == WinPool.AWAY, "not before it has drawn")
	WinPool.test_frames = 0
	pool.reveal(a, Vector2i(120, 210))
	for i in WinPool.HOLD_FRAMES:
		WinPool.test_frames += 1
		pool._process(0.016)
	check(a.position == Vector2i(120, 210), "then it goes where it was last asked")
	pool.move(a, Vector2i(130, 220))
	check(a.position == Vector2i(130, 220), "once drawn, moves are immediate")

	pool.give_back(a)
	check(pool.spare == [a], "a shown window given back is kept")
	check(a.visible, "and is never hidden (hiding would destroy it)")
	check(a.position == WinPool.AWAY, "but parked off the screen")
	check(thing.is_queued_for_deletion(), "what was drawn in it goes")
	check(a.window_input.get_connections().is_empty(), "the old owner no longer hears its input")
	check(a.process_mode == Node.PROCESS_MODE_DISABLED, "and nothing in it runs")
	pool.give_back(a)
	check(pool.spare.size() == 1, "given back twice, it is kept once")

	var b: Window = pool.take()
	check(b == a, "the spare is handed out again")
	check(pool.made == 1 and pool.reused == 1, "reuse is counted, nothing new made")
	check(b.process_mode == Node.PROCESS_MODE_INHERIT, "and runs again")

	var never: Window = pool.take()
	pool.give_back(never)
	check(never.is_queued_for_deletion() and not never in pool.spare, "one never shown is freed, not kept")

	var ws := []
	for i in 3:
		var w: Window = pool.take()
		pool.put_out(w, Vector2i(10 * i, 0))
		ws.append(w)
	for w in ws:
		pool.give_back(w)
	check(pool.spare.size() == 2, "no more spares than the limit")
	check(ws[2].is_queued_for_deletion(), "the one over the limit is freed")

	await process_frame
	# The compositor ends and starts again: noticed once, when the new one is
	# there. (That the windows are see-through again is seen on the screen.)
	var windows := FakeWindows.new()
	WinPool.compositor = 0
	WinPool.native = null
	check(not WinPool.keep_see_through(), "without the native layer nothing is done")
	WinPool.native = RefCounted.new()
	check(not WinPool.keep_see_through(), "nor with an older one")
	WinPool.native = windows
	check(not WinPool.keep_see_through() and not WinPool.keep_see_through(), "the first compositor seen is the one there is")
	windows.now = 0
	check(not WinPool.keep_see_through(), "while there is none, it waits")
	windows.now = 20
	check(WinPool.keep_see_through(), "a new one: every window is told to be see-through again")
	check(not WinPool.keep_see_through(), "once")
	WinPool.compositor = 0
	WinPool.native = null
	check(FileAccess.get_file_as_string("res://main.gd").contains("if WinPool.keep_see_through():"), "main.gd: looks once a second")

	# Statics outlive the test: put the real frame counter back and let go
	# of the windows, or tearing down at exit touches freed objects (a crash
	# on CI with every check passed).
	WinPool.test_frames = -1
	WinPool.held.clear()
	print("WIN POOL TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 and checks > 0 else 1)
