#include "critter_native.h"

#include <godot_cpp/core/class_db.hpp>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <tlhelp32.h>
#endif

#include <algorithm>
#include <atomic>
#include <string>
#include <thread>
#include <vector>

using namespace godot;

namespace {

// One input thread per process, shared by every CritterNative instance.
std::atomic<bool> g_running{ false };
std::atomic<int64_t> g_last_real_tick{ 0 };   // GetTickCount64 of the last real-device input
std::atomic<int64_t> g_injected{ 0 };
std::atomic<int64_t> g_injected_keys{ 0 };
std::atomic<int> g_hotkey_presses[2] = { 0, 0 };   // 0 pause, 1 spawn
std::atomic<int> g_hotkey_ok[2] = { 0, 0 };        // 1 registered, -1 refused (taken), 0 none
std::thread g_thread;
#ifdef _WIN32
std::atomic<DWORD> g_thread_id{ 0 };
HANDLE g_instance_mutex = nullptr;
const wchar_t *RUN_KEY = L"Software\\Microsoft\\Windows\\CurrentVersion\\Run";
// v2.0's name for the entry, so upgrading keeps the user's choice and never
// leaves two entries.
const wchar_t *RUN_VALUE = L"CritterOverlay";
const int HOTKEY_ID = 0xC0DE;   // + slot
const UINT MSG_SET_HOTKEY = WM_APP + 1;   // wParam slot, lParam (mods << 16) | vk

LRESULT CALLBACK input_proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
	if (msg == WM_INPUT) {
		// Raw Input: no hooks, and only the header is read (which device,
		// mouse or keyboard), never the key or the movement. Input faked by
		// software (SendInput, mouse_event, keybd_event) has no device.
		RAWINPUTHEADER head;
		UINT size = sizeof(head);
		if (GetRawInputData((HRAWINPUT)lp, RID_HEADER, &head, &size, sizeof(RAWINPUTHEADER)) == sizeof(head)) {
			if (head.hDevice == nullptr) {
				if (head.dwType == RIM_TYPEKEYBOARD) {
					g_injected_keys.fetch_add(1);
				} else {
					g_injected.fetch_add(1);
				}
			} else {
				g_last_real_tick.store((int64_t)GetTickCount64());
			}
		}
		return DefWindowProcW(hwnd, msg, wp, lp);
	}
	if (msg == WM_HOTKEY && (wp == HOTKEY_ID || wp == HOTKEY_ID + 1)) {
		g_hotkey_presses[wp - HOTKEY_ID].fetch_add(1);
		return 0;
	}
	return DefWindowProcW(hwnd, msg, wp, lp);
}

HWND g_input_hwnd = nullptr;

void register_slot(int slot, int mods, int vk) {
	// On the input thread, which owns the window the hotkeys are sent to.
	UnregisterHotKey(g_input_hwnd, HOTKEY_ID + slot);
	if (vk == 0) {
		g_hotkey_ok[slot].store(0);
		return;
	}
	bool ok = RegisterHotKey(g_input_hwnd, HOTKEY_ID + slot, (UINT)mods | MOD_NOREPEAT, (UINT)vk) != 0;
	g_hotkey_ok[slot].store(ok ? 1 : -1);
}

void input_thread(int mods, int vk) {
	g_thread_id.store(GetCurrentThreadId());
	WNDCLASSW wc = {};
	wc.lpfnWndProc = input_proc;
	wc.hInstance = GetModuleHandleW(nullptr);
	wc.lpszClassName = L"CritterOverlayInput";
	RegisterClassW(&wc);
	HWND hwnd = CreateWindowExW(0, wc.lpszClassName, L"", 0, 0, 0, 0, 0, HWND_MESSAGE, nullptr, wc.hInstance, nullptr);
	if (!hwnd) {
		g_running.store(false);
		return;
	}
	// Mouse and keyboard, delivered even when another app has focus.
	// RIDEV_INPUTSINK reads events, it does not intercept them.
	RAWINPUTDEVICE devs[2] = {};
	devs[0].usUsagePage = 0x01;
	devs[0].usUsage = 0x02;   // mouse
	devs[0].dwFlags = RIDEV_INPUTSINK;
	devs[0].hwndTarget = hwnd;
	devs[1].usUsagePage = 0x01;
	devs[1].usUsage = 0x06;   // keyboard
	devs[1].dwFlags = RIDEV_INPUTSINK;
	devs[1].hwndTarget = hwnd;
	RegisterRawInputDevices(devs, 2, sizeof(RAWINPUTDEVICE));
	g_input_hwnd = hwnd;
	register_slot(0, mods, vk);
	g_last_real_tick.store((int64_t)GetTickCount64());

	MSG msg;
	while (g_running.load() && GetMessageW(&msg, nullptr, 0, 0) > 0) {
		if (msg.hwnd == nullptr && msg.message == MSG_SET_HOTKEY) {
			register_slot((int)msg.wParam, (int)(msg.lParam >> 16), (int)(msg.lParam & 0xFFFF));
			continue;
		}
		TranslateMessage(&msg);
		DispatchMessageW(&msg);
	}
	UnregisterHotKey(hwnd, HOTKEY_ID);
	UnregisterHotKey(hwnd, HOTKEY_ID + 1);
	g_input_hwnd = nullptr;
	devs[0].dwFlags = RIDEV_REMOVE;
	devs[0].hwndTarget = nullptr;
	devs[1].dwFlags = RIDEV_REMOVE;
	devs[1].hwndTarget = nullptr;
	RegisterRawInputDevices(devs, 2, sizeof(RAWINPUTDEVICE));
	DestroyWindow(hwnd);
	UnregisterClassW(wc.lpszClassName, wc.hInstance);
}
#endif

} // namespace

bool CritterNative::start(int hotkey_mods, int hotkey_vk) {
#ifdef _WIN32
	if (g_running.load()) {
		return true;
	}
	g_running.store(true);
	g_thread = std::thread(input_thread, hotkey_mods, hotkey_vk);
	return true;
#else
	return false;
#endif
}

void CritterNative::stop() {
#ifdef _WIN32
	if (!g_running.exchange(false)) {
		return;
	}
	DWORD id = g_thread_id.load();
	if (id != 0) {
		PostThreadMessageW(id, WM_QUIT, 0, 0);
	}
	if (g_thread.joinable()) {
		g_thread.join();
	}
	g_thread_id.store(0);
#endif
}

CritterNative::~CritterNative() {
	// The thread is process-wide; it stops with stop() or at process exit.
}

int64_t CritterNative::idle_ms() const {
#ifdef _WIN32
	LASTINPUTINFO lii = {};
	lii.cbSize = sizeof(lii);
	if (!GetLastInputInfo(&lii)) {
		return -1;
	}
	return (int64_t)(GetTickCount() - lii.dwTime);
#else
	return -1;
#endif
}

int64_t CritterNative::real_input_age_ms() const {
#ifdef _WIN32
	if (!g_running.load()) {
		return -1;
	}
	return (int64_t)GetTickCount64() - g_last_real_tick.load();
#else
	return -1;
#endif
}

int64_t CritterNative::injected_events() const {
	return g_injected.load() + g_injected_keys.load();
}

int64_t CritterNative::injected_keys() const {
	return g_injected_keys.load();
}

int CritterNative::poll_hotkey() {
	return g_hotkey_presses[0].exchange(0) > 0 ? 1 : 0;
}

int CritterNative::poll_hotkey_slot(int slot) {
	if (slot < 0 || slot > 1) {
		return 0;
	}
	return g_hotkey_presses[slot].exchange(0) > 0 ? 1 : 0;
}

bool CritterNative::set_hotkey(int slot, int mods, int vk) {
#ifdef _WIN32
	DWORD id = g_thread_id.load();
	if (slot < 0 || slot > 1 || id == 0) {
		return false;
	}
	g_hotkey_ok[slot].store(0);
	return PostThreadMessageW(id, MSG_SET_HOTKEY, (WPARAM)slot, (LPARAM)(((mods & 0xFFFF) << 16) | (vk & 0xFFFF))) != 0;
#else
	return false;
#endif
}

int CritterNative::hotkey_state(int slot) const {
	return (slot < 0 || slot > 1) ? 0 : g_hotkey_ok[slot].load();
}

bool CritterNative::hide_from_taskbar(int64_t hwnd_value) {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	if (!IsWindow(hwnd)) {
		return false;
	}
	LONG_PTR ex = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
	ex = (ex & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW;
	// The taskbar only notices a style change across a hide and show.
	bool visible = IsWindowVisible(hwnd) != 0;
	if (visible) {
		ShowWindow(hwnd, SW_HIDE);
	}
	SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex);
	if (visible) {
		ShowWindow(hwnd, SW_SHOWNOACTIVATE);
	}
	return true;
#else
	return false;
#endif
}

bool CritterNative::show_in_taskbar(int64_t hwnd_value) {
	// A taskbar button for a window Godot made as an owned window (Settings),
	// which otherwise has none and cannot be found again once minimised.
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	if (!IsWindow(hwnd)) {
		return false;
	}
	LONG_PTR ex = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
	ex = (ex & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW;
	bool visible = IsWindowVisible(hwnd) != 0;
	if (visible) {
		ShowWindow(hwnd, SW_HIDE);
	}
	SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex);
	if (visible) {
		ShowWindow(hwnd, SW_SHOW);
	}
	return true;
#else
	return false;
#endif
}

bool CritterNative::single_instance(const String &name) {
#ifdef _WIN32
	if (g_instance_mutex != nullptr) {
		return true;
	}
	std::wstring wname((const wchar_t *)name.wide_string().get_data());
	g_instance_mutex = CreateMutexW(nullptr, FALSE, wname.c_str());
	if (g_instance_mutex != nullptr && GetLastError() == ERROR_ALREADY_EXISTS) {
		CloseHandle(g_instance_mutex);
		g_instance_mutex = nullptr;
		return false;
	}
	return true;
#else
	return true;
#endif
}

#ifdef _WIN32
namespace {

std::wstring exe_of(HANDLE process) {
	wchar_t path[1024];
	DWORD n = 1024;
	return QueryFullProcessImageNameW(process, 0, path, &n) ? std::wstring(path, n) : std::wstring();
}

struct Asked {
	DWORD pid;
	int windows;
};

// Asks the game with that process id to close, by its main window: that is
// the one that saves and quits. (taskkill asks whichever window it finds
// first, which may be a note, or the welcome, and only that one goes.)
BOOL CALLBACK ask_to_close(HWND hwnd, LPARAM lp) {
	Asked *asked = (Asked *)lp;
	DWORD pid = 0;
	GetWindowThreadProcessId(hwnd, &pid);
	if (pid == asked->pid) {
		wchar_t cls[16] = {}, title[32] = {};
		GetClassNameW(hwnd, cls, 16);
		GetWindowTextW(hwnd, title, 32);
		if (wcscmp(cls, L"Engine") == 0 && wcscmp(title, L"Critter Overlay") == 0 && PostMessageW(hwnd, WM_CLOSE, 0, 0)) {
			asked->windows++;
		}
	}
	return TRUE;
}

} // namespace
#endif

int CritterNative::close_other_copies(int wait_ms) {
#ifdef _WIN32
	// Found by the exe: the same file name, in another folder, on this
	// Windows session. One in the same folder is this copy started twice.
	std::wstring own = exe_of(GetCurrentProcess());
	std::wstring name = own.substr(own.find_last_of(L'\\') + 1);
	DWORD session = 0;
	HANDLE all = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
	if (own.empty() || all == INVALID_HANDLE_VALUE || !ProcessIdToSessionId(GetCurrentProcessId(), &session)) {
		return 0;
	}
	std::vector<std::pair<DWORD, HANDLE>> others;
	PROCESSENTRY32W p = {};
	p.dwSize = sizeof(p);
	for (BOOL more = Process32FirstW(all, &p); more; more = Process32NextW(all, &p)) {
		DWORD where = 0;
		if (_wcsicmp(p.szExeFile, name.c_str()) != 0 || !ProcessIdToSessionId(p.th32ProcessID, &where) || where != session) {
			continue;
		}
		HANDLE h = OpenProcess(SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION, FALSE, p.th32ProcessID);
		if (h == nullptr) {
			continue;
		}
		std::wstring exe = exe_of(h);
		Asked asked = { p.th32ProcessID, 0 };
		if (!exe.empty() && _wcsicmp(exe.c_str(), own.c_str()) != 0) {
			EnumWindows(ask_to_close, (LPARAM)&asked);
		}
		if (asked.windows > 0) {
			others.push_back({ p.th32ProcessID, h });
		} else {
			CloseHandle(h);   // this copy's own exe, v2.0, or one that can't be asked (run as administrator)
		}
	}
	CloseHandle(all);
	ULONGLONG until = GetTickCount64() + (ULONGLONG)(wait_ms > 0 ? wait_ms : 0);
	int gone = 0;
	for (auto &o : others) {
		DWORD state = WaitForSingleObject(o.second, 0);
		while (state == WAIT_TIMEOUT && GetTickCount64() < until) {
			state = WaitForSingleObject(o.second, 1000);
			if (state == WAIT_TIMEOUT) {
				Asked again = { o.first, 0 };
				EnumWindows(ask_to_close, (LPARAM)&again);
			}
		}
		gone += state == WAIT_OBJECT_0;
		CloseHandle(o.second);
	}
	return gone == (int)others.size() ? gone : -1;
#else
	return 0;
#endif
}

bool CritterNative::set_launch_at_startup(bool enabled, const String &exe_path, const String &args) {
#ifdef _WIN32
	HKEY key;
	if (RegOpenKeyExW(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_SET_VALUE, &key) != ERROR_SUCCESS) {
		return false;
	}
	LSTATUS st;
	if (enabled) {
		String cmd = "\"" + exe_path.replace("/", "\\") + "\"" + (args.is_empty() ? String() : " " + args);
		std::wstring w((const wchar_t *)cmd.wide_string().get_data());
		st = RegSetValueExW(key, RUN_VALUE, 0, REG_SZ, (const BYTE *)w.c_str(), (DWORD)((w.size() + 1) * sizeof(wchar_t)));
	} else {
		st = RegDeleteValueW(key, RUN_VALUE);
		if (st == ERROR_FILE_NOT_FOUND) {
			st = ERROR_SUCCESS;
		}
	}
	RegCloseKey(key);
	return st == ERROR_SUCCESS;
#else
	return false;
#endif
}

String CritterNative::startup_command() const {
	// The startup entry exactly as stored, or "" (for tests to restore it).
#ifdef _WIN32
	HKEY key;
	if (RegOpenKeyExW(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_QUERY_VALUE, &key) != ERROR_SUCCESS) {
		return String();
	}
	wchar_t buf[2048];
	DWORD size = sizeof(buf);
	DWORD type = 0;
	LSTATUS st = RegQueryValueExW(key, RUN_VALUE, nullptr, &type, (BYTE *)buf, &size);
	RegCloseKey(key);
	if (st != ERROR_SUCCESS || type != REG_SZ) {
		return String();
	}
	return String((const char16_t *)buf);
#else
	return String();
#endif
}

bool CritterNative::set_startup_command(const String &command) {
	// Writes the entry exactly as given; "" removes it.
#ifdef _WIN32
	HKEY key;
	if (RegOpenKeyExW(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_SET_VALUE, &key) != ERROR_SUCCESS) {
		return false;
	}
	LSTATUS st;
	if (command.is_empty()) {
		st = RegDeleteValueW(key, RUN_VALUE);
		if (st == ERROR_FILE_NOT_FOUND) {
			st = ERROR_SUCCESS;
		}
	} else {
		std::wstring w((const wchar_t *)command.wide_string().get_data());
		st = RegSetValueExW(key, RUN_VALUE, 0, REG_SZ, (const BYTE *)w.c_str(), (DWORD)((w.size() + 1) * sizeof(wchar_t)));
	}
	RegCloseKey(key);
	return st == ERROR_SUCCESS;
#else
	return false;
#endif
}

bool CritterNative::is_launch_at_startup() const {
#ifdef _WIN32
	HKEY key;
	if (RegOpenKeyExW(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_QUERY_VALUE, &key) != ERROR_SUCCESS) {
		return false;
	}
	LSTATUS st = RegQueryValueExW(key, RUN_VALUE, nullptr, nullptr, nullptr, nullptr);
	RegCloseKey(key);
	return st == ERROR_SUCCESS;
#else
	return false;
#endif
}

bool CritterNative::keep_icon(int64_t hwnd_value) {
	// Godot's own icon, as display_server_windows.cpp makes it: the first is
	// number 0 of the main window and tells it of clicks with WM_USER + 1.
	// The number has to stay: Windows keeps the player's choice to show an
	// icon beside the clock by program and number, and Godot gives one that
	// is hidden and shown again the next number.
#ifdef _WIN32
	NOTIFYICONDATAW icon = {};
	icon.cbSize = sizeof(icon);
	icon.hWnd = (HWND)(intptr_t)hwnd_value;
	if (!IsWindow(icon.hWnd) || Shell_NotifyIconW(NIM_MODIFY, &icon)) {
		return true;
	}
	icon.uFlags = NIF_MESSAGE;
	icon.uCallbackMessage = WM_USER + 1;
	icon.uVersion = NOTIFYICON_VERSION;
	if (Shell_NotifyIconW(NIM_ADD, &icon)) {   // refused until the taskbar is ready
		Shell_NotifyIconW(NIM_SETVERSION, &icon);
	}
	return false;
#else
	return true;
#endif
}

bool CritterNative::user_busy() const {
#ifdef _WIN32
	QUERY_USER_NOTIFICATION_STATE state;
	if (FAILED(SHQueryUserNotificationState(&state))) {
		return false;
	}
	return state == QUNS_BUSY || state == QUNS_RUNNING_D3D_FULL_SCREEN || state == QUNS_PRESENTATION_MODE;
#else
	return false;
#endif
}

#ifdef _WIN32
namespace {

BOOL CALLBACK find_icons_host(HWND hwnd, LPARAM out) {
	if (FindWindowExW(hwnd, nullptr, L"SHELLDLL_DefView", nullptr) != nullptr) {
		*(HWND *)out = hwnd;
		return FALSE;
	}
	return TRUE;
}

// The top-level window that holds the desktop's icons: Progman, or a WorkerW
// when Windows has made one for the wallpaper. Show desktop (Win+D) raises it
// over the apps, so windows kept directly above it stay in view then too.
HWND desktop_host() {
	static HWND host = nullptr;
	static ULONGLONG found_at = 0;
	ULONGLONG now = GetTickCount64();
	if (host == nullptr || !IsWindow(host) || now - found_at > 5000) {
		HWND h = nullptr;
		EnumWindows(find_icons_host, (LPARAM)&h);
		host = h != nullptr ? h : GetShellWindow();
		found_at = now;
	}
	return host;
}

} // namespace
#endif

int CritterNative::pin_to_desktop(const PackedInt64Array &hwnds) {
	// Directly above the desktop's icons and below every app window. Called
	// often (main.gd), so it first checks whether they are there already:
	// going up from the desktop, past windows nobody can see, ours should all
	// come before the first visible window that is not ours.
#ifdef _WIN32
	HWND host = desktop_host();
	if (host == nullptr) {
		return -1;
	}
	std::vector<HWND> ours;
	for (int64_t i = 0; i < hwnds.size(); i++) {
		HWND w = (HWND)(intptr_t)hwnds[i];
		if (IsWindow(w)) {
			ours.push_back(w);
		}
	}
	size_t in_place = 0;
	for (HWND w = GetWindow(host, GW_HWNDPREV); w != nullptr; w = GetWindow(w, GW_HWNDPREV)) {
		if (std::find(ours.begin(), ours.end(), w) != ours.end()) {
			in_place++;
		} else if (IsWindowVisible(w)) {
			break;
		}
	}
	if (in_place == ours.size()) {
		return 0;
	}
	int moved = 0;
	for (HWND w : ours) {
		// Under whatever is directly above the desktop now, so directly above
		// the desktop. Placed under a non-topmost window it stops being
		// topmost too.
		HWND over = GetWindow(host, GW_HWNDPREV);
		if (over == w) {
			continue;
		}
		SetWindowPos(w, over != nullptr ? over : HWND_TOP, 0, 0, 0, 0,
				SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOOWNERZORDER);
		moved++;
	}
	return moved;
#else
	return -1;
#endif
}

int CritterNative::float_on_top(const PackedInt64Array &hwnds) {
	// Back on top of everything. Done here, not with Godot's always-on-top
	// flag: changing that on a window already shown made it stop drawing
	// (the VM, 2026-10-25).
#ifdef _WIN32
	int n = 0;
	for (int64_t i = 0; i < hwnds.size(); i++) {
		HWND w = (HWND)(intptr_t)hwnds[i];
		if (IsWindow(w) && SetWindowPos(w, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOOWNERZORDER)) {
			n++;
		}
	}
	return n;
#else
	return 0;
#endif
}

int CritterNative::window_z(int64_t hwnd_value) const {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	int i = 0;
	for (HWND w = GetTopWindow(nullptr); w != nullptr; w = GetWindow(w, GW_HWNDNEXT)) {
		if (w == hwnd) {
			return i;
		}
		i++;
	}
#endif
	return -1;
}

#ifdef _WIN32
namespace {

// paint_window. Windows asks a window to paint its background (WM_ERASEBKGND)
// when part of it comes onto the screen with nothing drawn there yet: shown,
// grown, or brought back from the taskbar. Godot answers for every window with
// one brush, the clear colour, which the game keeps black for the critters'
// see-through windows (gui/ui.gd UNDRAWN). An ordinary window painted black is
// a black box until the game's next frame. The game can change that colour
// round a show or a resize of its own (ui.gd painted), but not when Windows is
// the one bringing the window back. So the window's procedure is replaced by
// one that answers that single message with the window's own colour and hands
// every other message on untouched. Both are kept on the window itself:
const wchar_t *PAINT_PROC = L"CritterOverlay.PaintProc";     // the procedure it had
const wchar_t *PAINT_BRUSH = L"CritterOverlay.PaintBrush";   // what it is painted with
const wchar_t *FRAME_ON = L"CritterOverlay.Frame";           // it has Windows' frame, none of it drawn

LRESULT CALLBACK paint_proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
	WNDPROC before = (WNDPROC)GetPropW(hwnd, PAINT_PROC);
	if (msg == WM_ERASEBKGND) {
		HBRUSH brush = (HBRUSH)GetPropW(hwnd, PAINT_BRUSH);
		RECT rect;
		// The device context is clipped to what needs painting.
		if (brush != nullptr && GetClientRect(hwnd, &rect)) {
			FillRect((HDC)wp, &rect, brush);
			return 1;
		}
	} else if (msg == WM_NCCALCSIZE && GetPropW(hwnd, FRAME_ON) != nullptr) {
		// frame_window. Windows asks how much of the window is frame: none,
		// so all of it stays the game's to draw. Maximised, Windows hangs the
		// frame it expects over the screen's edges, so the drawing area is
		// cut back to the work area; where that is the whole screen (a hidden
		// taskbar, or none on that screen) one row less, which leaves the
		// taskbar a strip to come back by and keeps the window from counting
		// as a full-screen app.
		RECT *area = (RECT *)lp;   // the first rectangle either way
		if (IsZoomed(hwnd)) {
			MONITORINFO mi = {};
			mi.cbSize = sizeof(mi);
			if (GetMonitorInfoW(MonitorFromRect(area, MONITOR_DEFAULTTONEAREST), &mi)) {
				RECT work = mi.rcWork;
				if (EqualRect(&mi.rcWork, &mi.rcMonitor)) {
					work.bottom -= 1;
				}
				IntersectRect(area, area, &work);
			}
		}
		return 0;
	} else if (msg == WM_STYLECHANGING && wp == (WPARAM)GWL_STYLE && GetPropW(hwnd, FRAME_ON) != nullptr) {
		// Godot writes all of a window's styles afresh when it changes one.
		// The frame stays.
		((STYLESTRUCT *)lp)->styleNew |= WS_CAPTION | WS_THICKFRAME;
	} else if (msg == WM_NCDESTROY) {
		// The window's last message: it gets its own procedure back, unless
		// something else has replaced ours since.
		HBRUSH brush = (HBRUSH)RemovePropW(hwnd, PAINT_BRUSH);
		RemovePropW(hwnd, PAINT_PROC);
		RemovePropW(hwnd, FRAME_ON);
		if (before != nullptr && (WNDPROC)GetWindowLongPtrW(hwnd, GWLP_WNDPROC) == paint_proc) {
			SetWindowLongPtrW(hwnd, GWLP_WNDPROC, (LONG_PTR)before);
		}
		if (brush != nullptr) {
			DeleteObject(brush);
		}
	}
	return before != nullptr ? CallWindowProcW(before, hwnd, msg, wp, lp) : DefWindowProcW(hwnd, msg, wp, lp);
}

// Puts paint_proc in front of a window's own procedure, once. Only a window
// of this process, and only from the thread that runs it (the game's main
// thread): a procedure cannot be changed from any other.
bool hook(HWND hwnd) {
	DWORD pid = 0;
	if (!IsWindow(hwnd) || GetWindowThreadProcessId(hwnd, &pid) != GetCurrentThreadId() || pid != GetCurrentProcessId()) {
		return false;
	}
	if (GetPropW(hwnd, PAINT_PROC) == nullptr) {
		WNDPROC before = (WNDPROC)GetWindowLongPtrW(hwnd, GWLP_WNDPROC);
		if (before == nullptr || !SetPropW(hwnd, PAINT_PROC, (HANDLE)before)) {
			return false;
		}
		SetWindowLongPtrW(hwnd, GWLP_WNDPROC, (LONG_PTR)paint_proc);
	}
	return true;
}

} // namespace
#endif

bool CritterNative::paint_window(int64_t hwnd_value, const Color &colour) {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	if (!hook(hwnd)) {
		return false;
	}
	HBRUSH brush = CreateSolidBrush(RGB(colour.get_r8(), colour.get_g8(), colour.get_b8()));
	if (brush == nullptr) {
		return false;
	}
	HBRUSH old = (HBRUSH)GetPropW(hwnd, PAINT_BRUSH);
	if (!SetPropW(hwnd, PAINT_BRUSH, brush)) {
		DeleteObject(brush);
		return false;
	}
	if (old != nullptr) {
		DeleteObject(old);
	}
	return true;
#else
	return false;
#endif
}

int CritterNative::window_paint(int64_t hwnd_value) const {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	LOGBRUSH lb = {};
	if (IsWindow(hwnd) && (WNDPROC)GetWindowLongPtrW(hwnd, GWLP_WNDPROC) == paint_proc) {
		HBRUSH brush = (HBRUSH)GetPropW(hwnd, PAINT_BRUSH);
		if (brush != nullptr && GetObjectW(brush, sizeof(lb), &lb) == sizeof(lb)) {
			return (GetRValue(lb.lbColor) << 16) | (GetGValue(lb.lbColor) << 8) | GetBValue(lb.lbColor);
		}
	}
#endif
	return -1;
}

bool CritterNative::frame_window(int64_t hwnd_value) {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	if (!hook(hwnd) || !SetPropW(hwnd, FRAME_ON, (HANDLE)1)) {
		return false;
	}
	// A title bar and a sizing border are what Windows snaps, and animates
	// to and from the taskbar. WM_NCCALCSIZE above keeps both off the screen.
	SetWindowLongPtrW(hwnd, GWL_STYLE, GetWindowLongPtrW(hwnd, GWL_STYLE) | WS_CAPTION | WS_THICKFRAME);
	SetWindowPos(hwnd, nullptr, 0, 0, 0, 0, SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE);
	return true;
#else
	return false;
#endif
}

bool CritterNative::window_command(int64_t hwnd_value, int what) {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	DWORD pid = 0;
	if (!IsWindow(hwnd) || GetWindowThreadProcessId(hwnd, &pid) == 0 || pid != GetCurrentProcessId() || what < 0 || what > 2) {
		return false;
	}
	const int how[] = { SW_MINIMIZE, SW_MAXIMIZE, SW_RESTORE };
	ShowWindow(hwnd, how[what]);
	return true;
#else
	return false;
#endif
}

#ifdef _WIN32
namespace {

// front_window, window_fills. As the taskbar judges a full-screen app: the
// window shows, and its drawing area covers the whole screen. Its frame does
// not count, so a maximised window (which has a title bar, or leaves the
// taskbar its strip) is not one.
bool fills(HWND hwnd, const RECT &screen) {
	RECT client;
	POINT corner = { 0, 0 };
	if (!IsWindowVisible(hwnd) || IsIconic(hwnd) || !GetClientRect(hwnd, &client) || !ClientToScreen(hwnd, &corner)) {
		return false;
	}
	return corner.x <= screen.left && corner.y <= screen.top &&
			corner.x + client.right >= screen.right && corner.y + client.bottom >= screen.bottom;
}

} // namespace
#endif

Dictionary CritterNative::front_window() const {
	Dictionary out;
#ifdef _WIN32
	HWND hwnd = GetForegroundWindow();
	MONITORINFO mi = {};
	mi.cbSize = sizeof(mi);
	if (hwnd == nullptr || !GetMonitorInfoW(MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST), &mi)) {
		return out;
	}
	DWORD pid = 0;
	DWORD shell_pid = 0;
	GetWindowThreadProcessId(hwnd, &pid);
	HWND shell = GetShellWindow();
	if (shell != nullptr) {
		GetWindowThreadProcessId(shell, &shell_pid);
	}
	wchar_t cls[64] = L"";
	GetClassNameW(hwnd, cls, 64);
	const RECT &m = mi.rcMonitor;
	out["id"] = (int64_t)(intptr_t)hwnd;
	out["own"] = pid == GetCurrentProcessId();
	// The desktop fills its screen too, and so does Alt+Tab for a moment.
	out["shell"] = (shell_pid != 0 && pid == shell_pid) || wcscmp(cls, L"Progman") == 0 || wcscmp(cls, L"WorkerW") == 0;
	out["screen"] = Rect2i(m.left, m.top, m.right - m.left, m.bottom - m.top);
	out["fills"] = fills(hwnd, m);
#endif
	return out;
}

bool CritterNative::window_fills(int64_t hwnd_value, const Rect2i &screen) const {
#ifdef _WIN32
	HWND hwnd = (HWND)(intptr_t)hwnd_value;
	RECT rect = { screen.position.x, screen.position.y, screen.position.x + screen.size.x, screen.position.y + screen.size.y };
	return IsWindow(hwnd) && fills(hwnd, rect);
#else
	return false;
#endif
}

void CritterNative::_bind_methods() {
	ClassDB::bind_method(D_METHOD("start", "hotkey_mods", "hotkey_vk"), &CritterNative::start);
	ClassDB::bind_method(D_METHOD("stop"), &CritterNative::stop);
	ClassDB::bind_method(D_METHOD("idle_ms"), &CritterNative::idle_ms);
	ClassDB::bind_method(D_METHOD("real_input_age_ms"), &CritterNative::real_input_age_ms);
	ClassDB::bind_method(D_METHOD("injected_events"), &CritterNative::injected_events);
	ClassDB::bind_method(D_METHOD("injected_keys"), &CritterNative::injected_keys);
	ClassDB::bind_method(D_METHOD("poll_hotkey"), &CritterNative::poll_hotkey);
	ClassDB::bind_method(D_METHOD("hide_from_taskbar", "hwnd"), &CritterNative::hide_from_taskbar);
	ClassDB::bind_method(D_METHOD("show_in_taskbar", "hwnd"), &CritterNative::show_in_taskbar);
	ClassDB::bind_method(D_METHOD("single_instance", "name"), &CritterNative::single_instance);
	ClassDB::bind_method(D_METHOD("close_other_copies", "wait_ms"), &CritterNative::close_other_copies);
	ClassDB::bind_method(D_METHOD("set_launch_at_startup", "enabled", "exe_path", "args"), &CritterNative::set_launch_at_startup);
	ClassDB::bind_method(D_METHOD("is_launch_at_startup"), &CritterNative::is_launch_at_startup);
	ClassDB::bind_method(D_METHOD("startup_command"), &CritterNative::startup_command);
	ClassDB::bind_method(D_METHOD("set_startup_command", "command"), &CritterNative::set_startup_command);
	ClassDB::bind_method(D_METHOD("user_busy"), &CritterNative::user_busy);
	ClassDB::bind_method(D_METHOD("keep_icon", "hwnd"), &CritterNative::keep_icon);
	ClassDB::bind_method(D_METHOD("front_window"), &CritterNative::front_window);
	ClassDB::bind_method(D_METHOD("window_fills", "hwnd", "screen"), &CritterNative::window_fills);
	ClassDB::bind_method(D_METHOD("pin_to_desktop", "hwnds"), &CritterNative::pin_to_desktop);
	ClassDB::bind_method(D_METHOD("window_z", "hwnd"), &CritterNative::window_z);
	ClassDB::bind_method(D_METHOD("float_on_top", "hwnds"), &CritterNative::float_on_top);
	ClassDB::bind_method(D_METHOD("poll_hotkey_slot", "slot"), &CritterNative::poll_hotkey_slot);
	ClassDB::bind_method(D_METHOD("set_hotkey", "slot", "mods", "vk"), &CritterNative::set_hotkey);
	ClassDB::bind_method(D_METHOD("hotkey_state", "slot"), &CritterNative::hotkey_state);
	ClassDB::bind_method(D_METHOD("paint_window", "hwnd", "colour"), &CritterNative::paint_window);
	ClassDB::bind_method(D_METHOD("window_paint", "hwnd"), &CritterNative::window_paint);
	ClassDB::bind_method(D_METHOD("frame_window", "hwnd"), &CritterNative::frame_window);
	ClassDB::bind_method(D_METHOD("window_command", "hwnd", "what"), &CritterNative::window_command);
}
