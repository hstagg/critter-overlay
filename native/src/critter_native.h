// Critter Overlay's Windows layer: the few things Godot cannot do itself.
//
//   idle_ms()               time since any input (GetLastInputInfo)
//   real_input_age_ms()     time since input from a real device. Software
//                           that fakes input (mouse jigglers, auto-clickers)
//                           arrives through Raw Input with no device, so it
//                           does not count. Only counts are kept, never keys.
//   injected_events()       how many faked events have been seen
//   injected_keys()         of which faked key presses
//   poll_hotkey()           1 once per press of the global pause shortcut
//   poll_hotkey_slot(n)     the same for shortcut n (0 pause, 1 spawn)
//   set_hotkey(n, mods, vk) (re)register shortcut n; vk 0 clears it
//   hotkey_state(n)         1 registered, -1 refused (another app has it), 0 none
//   hide_from_taskbar(hwnd) no taskbar button for that window
//   show_in_taskbar(hwnd)   a taskbar button for an owned window (Settings)
//   single_instance(name)   false if another copy is already running
//   close_other_copies(ms)  copies of the game that run from another folder
//                           than this one (the itch copy, for the Steam one)
//                           are asked to save and quit, once a second, and
//                           waited for, at most that long; never by force. 0
//                           there was none, else how many went; -1 one is
//                           still there
//   set_launch_at_startup / is_launch_at_startup   HKCU Run entry
//   user_busy()             true while a full-screen app, game or
//                           presentation has the screen (Windows' own
//                           "do not disturb" test, SHQueryUserNotificationState).
//                           It answers for the main screen only: a film full
//                           screen on another one is "not busy"
//   keep_icon(hwnd)         is the game's tray icon there? If not (Explorer has
//                           ended and started again, and every icon went with
//                           it) one is added, without a picture, as soon as
//                           Windows takes it; false until a look finds it
//   front_window()          the window in front, for the game's own look at
//                           the screen the critters live on (fullscreen.gd):
//                           its id, the screen it is on (in Windows'
//                           coordinates), whether it fills that screen as a
//                           full-screen app does (its drawing area covers
//                           all of it, the taskbar's strip too; a maximised
//                           window does not), whether it is this app's own,
//                           and whether it is the shell's (the desktop, the
//                           taskbar, Alt+Tab). Empty with none. Nothing of
//                           what the window is, or shows, is read
//   window_fills(hwnd, screen)  true while that window still shows and
//                           still fills that screen
//   pin_to_desktop(hwnds)   Stay on the desktop: these windows go directly
//                           above the desktop's icons, below every app
//                           window; how many had to move (0 when all were
//                           there already)
//   float_on_top(hwnds)     back on top of everything (Stay on the desktop
//                           turned off)
//   window_z(hwnd)          its place in Windows' stacking order, 0 at the
//                           top, -1 if no such window (the Admin audit)
//   paint_window(hwnd, colour)  Windows paints that window in this colour
//                           whenever part of it comes onto the screen before
//                           the game has drawn it, in place of the one colour
//                           Godot has for every window (Settings and the
//                           Studio, brought back by their taskbar button).
//                           Again with another colour changes it
//   window_paint(hwnd)      the colour set that way as 0xRRGGBB, -1 if none
//   frame_window(hwnd)      that window gets Windows' own frame with none of
//                           it drawn: all of it is still the game's to draw,
//                           but Windows now treats it as any other window.
//                           Dragged to the top of a screen it fills it, to a
//                           side it takes half, pulled down from there it
//                           goes back, and minimise, maximise and restore
//                           are animated. A borderless window, which is all
//                           Godot offers, gets none of that (Settings and
//                           the Studio). Maximised, its drawing area is the
//                           screen's work area
//   window_command(hwnd, what)  0 minimise, 1 maximise, 2 restore: Windows
//                           does it to the showing window, as its title bar
//                           buttons would, with the animation
//
// A background thread owns a message-only window that receives the hotkey
// and Raw Input. No hooks: nothing runs on, or sits in, anyone's input.

#pragma once

#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/color.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_int64_array.hpp>
#include <godot_cpp/variant/rect2i.hpp>
#include <godot_cpp/variant/string.hpp>

namespace godot {

class CritterNative : public RefCounted {
	GDCLASS(CritterNative, RefCounted)

protected:
	static void _bind_methods();

public:
	bool start(int hotkey_mods, int hotkey_vk);
	void stop();
	int64_t idle_ms() const;
	int64_t real_input_age_ms() const;
	int64_t injected_events() const;
	int64_t injected_keys() const;
	int poll_hotkey();
	int poll_hotkey_slot(int slot);
	bool set_hotkey(int slot, int mods, int vk);
	int hotkey_state(int slot) const;
	bool hide_from_taskbar(int64_t hwnd);
	bool show_in_taskbar(int64_t hwnd);
	bool single_instance(const String &name);
	int close_other_copies(int wait_ms);
	bool set_launch_at_startup(bool enabled, const String &exe_path, const String &args);
	bool is_launch_at_startup() const;
	String startup_command() const;
	bool set_startup_command(const String &command);
	bool user_busy() const;
	bool keep_icon(int64_t hwnd);
	Dictionary front_window() const;
	bool window_fills(int64_t hwnd, const Rect2i &screen) const;
	int pin_to_desktop(const PackedInt64Array &hwnds);
	int float_on_top(const PackedInt64Array &hwnds);
	int window_z(int64_t hwnd) const;
	bool paint_window(int64_t hwnd, const Color &colour);
	int window_paint(int64_t hwnd) const;
	bool frame_window(int64_t hwnd);
	bool window_command(int64_t hwnd, int what);

	~CritterNative();
};

} // namespace godot
