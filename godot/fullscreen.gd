extends RefCounted
## Is a full-screen app showing on the screen the critters live on?
##
## Windows has its own answer (native user_busy), and the game still asks it,
## but it is for the main screen only: with a film full screen on a second
## screen it said "nothing is full screen", and the critters walked over the
## film (2026-12-08). So the game looks itself, through the native layer:
##
##   - The window in front decides for the screen it is on: if its drawing
##     area covers the whole screen, taskbar strip and all, the screen is
##     taken; if it does not (an ordinary or a maximised window), it is free.
##   - This app's own windows and the shell's (the desktop, the taskbar,
##     Alt+Tab) decide nothing: the desktop fills its screen too.
##   - A window that took the screen keeps it while it still fills it, so the
##     critters stay away when you click on another screen and the film plays
##     on.
##
## Nothing about the window is read but its size and whose it is.

var window := 0    # the window that fills the critters' screen, or 0


func taken(native: RefCounted, screen: Rect2i) -> bool:
	# `screen` in Windows' coordinates (windows_rect). Asked once a second.
	if native == null or not native.has_method("front_window"):
		return false
	var f: Dictionary = native.front_window()
	if not f.is_empty() and not f.own and not f.shell and f.screen == screen:
		window = f.id if f.fills else 0
	elif window != 0 and not native.window_fills(window, screen):
		window = 0
	return window != 0


static func windows_rect(screen: Rect2i) -> Rect2i:
	# Godot counts positions from the top-left corner of all the screens
	# together, Windows from the main screen's corner.
	return Rect2i(screen.position - DisplayServer.screen_get_position(DisplayServer.get_primary_screen()), screen.size)
