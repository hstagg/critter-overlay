# On the test VM, on its desktop (through vm-run.ps1): what a built installer
# must do before release.ps1 publishes it. release.ps1 copies this file,
# reporting_copy.ps1 and the installer to <Kit> and runs:
#
#   vm-run.ps1 -Name release-check -TimeoutMin 30 -Command "powershell -NoProfile -ExecutionPolicy Bypass -File C:\soak\release-check\release_check.ps1 -Version 3.3.3 -From 3.3.2"
#
# Each row is logged PASS or FAIL in <Kit>\results.txt; the last line is
# RELEASE CHECK PASS, or RELEASE CHECK FAIL with the rows that failed.
#   update  the release players have now (-From, fetched from GitHub),
#           installed with a player's settings and save, is offered the new
#           installer by a local release feed and updates itself
#           (--when-ready=install): the new version is installed and running
#           again, and the settings and the save are as they were
#   start   the running app's own log file has its START line (this version,
#           the native layer loaded, not the admin build)
#   second  a second launch exits while the first runs, and the first
#           opens Settings (a wide window it did not have before); the log
#           file still has the first copy's START line and none of the
#           second's lines (second_launch.gd put_log_back)
#   quit    asked to close (a close request to its main window, as an
#           installer or Windows sends one), it goes, and its settings and
#           save still read
#   tour    the settings tour on the installed app (main.gd _tour): every
#           page and the Studio on the screen as drawn, Minimise and Maximise
#           pressed; and the log file ends with the tour's last line (it is
#           written as it is printed, log_test.gd). The screen is captured
#           as fast as it will go all the while: Settings and the Studio are
#           never a black box before they are drawn (ui.gd painted), which
#           is a large patch of the screen turned exactly black. And each
#           Windows window they have, the minimised ones too, has its own
#           paint colour from the native layer (the TOUR painted lines)
#   scripts the installed game's own files, run by an engine that reports
#           script errors (reporting_copy.ps1): the one players have never
#           does, so no other row can see one. No script error in the settings
#           tour with the player's data, the welcome, a busy desk (visitors
#           coming and going, naps and wake-ups), or a plain start with a
#           second launch and a close. And a fault made on purpose
#           (--fault-test) is seen, or the row says nothing about the rest
#   boot    start-up ended early on purpose (--boot-fail), the app says so
#           in its log and closes, rather than run on unseen with no tray
#           icon (main.gd _boot_check)
#   arrive  four critters arrive with their notes, twice, while the screen
#           is captured as fast as it will go: no window shows before it has
#           drawn. A blank one changes what is behind it by one flat amount
#           (win_pool.gd says why), so no capture may have a large patch
#           changed by one and the same amount over many colours. The
#           second time Settings opens as they arrive: what it is painted
#           with until it is drawn must not reach a critter's window
#   restore Settings is minimised and brought back from outside the app
#           eight times, as its taskbar button does, with thirty critters
#           out to keep the game busy, while the screen is captured: it is
#           never a black box. The game is not the one showing it then, so
#           the native layer paints it (ui.gd keep_painted); without that
#           the box was there in 8 of 8 (2026-12-07)
#   film    a borderless window the size of the screen comes to the front,
#           as a film in a browser does, with six critters out: the game's
#           own look sees it (its log says so; Windows' answer alone missed
#           a film on a second screen, 2026-12-08), a capture of the screen
#           shows nothing over it, and the log says when it is over
#   crash   crashed on purpose (--crash-test), the app sees at its next
#           start that the last run never ended, and offers a report; sent
#           (--report-test=send) to a stand-in relay here, the report holds
#           the crash, this version and no Windows user name
#   founder the update row's player had the app before 3.6.0, so the new
#           version marks the PC a Founder (edition.json) and holds nothing
#           back: started with --edition-probe, the Studio opens and a 4th
#           homemade critter is kept (and removed again)
#   dragon  a Founder is owed the dragon's one thank-you visit: with
#           somebody at the PC it comes, edition.json says it has, and it
#           stays away at the next start. From 3.6.0 on two players are
#           looked at: one updating from 3.6.0, who gets one visit from the
#           two versions together, never a second; and one coming straight
#           from before 3.6 (the same saves, no edition.json), whom this
#           version has to make a Founder and send the dragon to itself
#   remove  uninstalled, keeping the data, while the app runs with its crash
#           report up: it saves and quits before it goes. The report takes
#           the uninstaller's first request to close (installer-v3.iss
#           CloseRunning); ended without a save, the app also leaves its
#           running mark, and would be offered as a crash once reinstalled.
#           Every file of the player's is still there after that No. Then
#           installed again and uninstalled with a Yes to deleting the data:
#           every file goes but the Founder mark (edition.json) and the codes
#           (codes.json), which are left exactly as they were
#   fresh   uninstalled, the data wiped, installed new: it starts, on a new
#           save, with no script error
#   free    that fresh install is the free edition: edition.json says not a
#           Founder, and --edition-probe finds the Studio refused, a 4th
#           homemade critter refused and Make a critter's three ways locked
#   code    a real full code (kept on this VM only, in C:\soak\full-code.txt,
#           never in the repo) redeemed on the fresh install
#           (--redeem-file) makes it full; after a full quit and a restart
#           the probe finds everything open
#   tray    its tray icon is with Windows, and when Explorer is ended and has
#           started again, the same icon is back (gui/tray.gd _keep_icon): one
#           with another number would have lost the player's choice to keep it
#           beside the clock. An older native DLL in the installer fails here
#           too: the game runs without the call it lacks and says nothing. The
#           icon's picture is not looked at (tray_test.gd, and the Admin page's
#           tray_back)
#   desk    after that restart, the taskbar's Show desktop is clicked with
#           Settings open and critters out: Settings goes down, which shows
#           that the click worked, and no critter does. A new taskbar takes a
#           critter's window for an ordinary one unless it is marked
#           (win_pool.gd show_away), and each then shrank to a small title
#           bar and stayed so: 3.5.0, 4 of 4 (2026-12-28). These two are
#           last, because no other row should run on a taskbar that has just
#           restarted
#
# tour, arrive and restore watch the screen, and are only as good as their
# captures are many: with fewer than 10 a second, or 5 in any one look, the
# row fails and says so (Too-Few).
#
# The rows wipe Critter Overlay's data on this machine, so the script runs
# only as the VM's tester account, or on a machine of GitHub's own, which is
# thrown away after the run (.github/workflows/release-check.yml).
param(
    [Parameter(Mandatory)][string]$Version,
    [Parameter(Mandatory)][string]$From,
    [string]$Kit = "C:\soak\release-check"
)
$ErrorActionPreference = "Continue"
if ($env:USERNAME -ne "tester" -and $env:RUNNER_ENVIRONMENT -ne "github-hosted") {
    "release_check.ps1 wipes Critter Overlay's data: it runs only as the test VM's tester account, or on GitHub's own machines."
    exit 2
}
$results = Join-Path $Kit "results.txt"
$data = Join-Path $env:APPDATA "Critter Overlay"
$log = Join-Path $data "logs\godot.log"
$new = Join-Path $Kit "CritterOverlaySetup-$Version.exe"
$old = Join-Path $Kit "CritterOverlaySetup-$From.exe"
$script:failed = @()
Set-Content $results "release check of $Version, updating from $From, $(Get-Date -Format s)"

function Say([string]$row, [bool]$ok, [string]$detail) {
    if (-not $ok) { $script:failed += $row }
    "{0} {1} {2,-6} {3}" -f (Get-Date -Format HH:mm:ss), $(if ($ok) { "PASS" } else { "FAIL" }), $row, $detail | Add-Content $results
}

function Too-Few([int[]]$got, [double[]]$took) {
    # Captures and seconds of each look at the screen. What shows for one frame
    # can come and go between two captures. A quiet VM gives 15 to 28 a second;
    # with its host busy it was 2 (2026-12-26), which is no reason to say that
    # nothing was wrong.
    $rates = @(for ($i = 0; $i -lt $got.Count; $i++) { $got[$i] / $took[$i] })
    if ($rates.Count -eq 0) { return "" }         # it never got to look: the row says why
    $all = ($got | Measure-Object -Sum).Sum / ($took | Measure-Object -Sum).Sum
    $least = ($rates | Measure-Object -Minimum).Minimum
    if ($all -ge 10 -and $least -ge 5) { return "" }
    "; TOO FEW CAPTURES TO GO BY: {0:0.0} a second, {1:0.0} in the worst look, and it takes 10 and 5. Something kept the VM busy: run the check again when it and its host are quiet, and if it is the same then, look at the game" -f ([math]::Floor($all * 10) / 10), ([math]::Floor($least * 10) / 10)
}

function Entries {
    # Apps & features entries for Critter Overlay. (Callers wrap it in @():
    # PowerShell 5.1 gives one object no .Count.)
    @(Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*" -ErrorAction SilentlyContinue |
        Where-Object { $_.DisplayName -like "Critter Overlay*" })
}

function AppExe {
    $e = Entries | Select-Object -First 1
    if ($e) { Join-Path $e.InstallLocation.TrimEnd("\") "CritterOverlay.exe" } else { "" }
}

function Installed {
    # The installed exe's version, "" while there is none (or it is being replaced).
    $x = AppExe
    try { if ($x -ne "" -and (Test-Path $x)) { return (Get-Item $x).VersionInfo.ProductVersion } } catch {}
    ""
}

function Running { @(Get-Process CritterOverlay -ErrorAction SilentlyContinue) }

function Wait-Until([scriptblock]$test, [int]$seconds) {
    $end = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $end) {
        if (& $test) { return $true }
        Start-Sleep -Milliseconds 500
    }
    [bool](& $test)
}

function Stop-App {
    Running | Stop-Process -Force -ErrorAction SilentlyContinue
    $null = Wait-Until { (Running).Count -eq 0 } 20
}

function Clear-Desk {
    # Nothing else on the screen for the rows that watch it. This console's own
    # shadow, fading as the game came in front of it, was taken for a blank
    # window (2,156 pixels on 2026-12-28; 3,624 on 2026-12-31, by an amount in
    # proportion to the wallpaper, where a blank window adds one flat colour),
    # and a console that comes back to the front as Settings is minimised lies
    # over the tour.
    (New-Object -ComObject Shell.Application).MinimizeAll()
    Start-Sleep 2
}

function Wipe {
    # Nothing installed, no data: a machine that never had the app.
    Stop-App
    foreach ($e in Entries) {
        Start-Process $e.UninstallString.Trim('"') -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait
    }
    # The uninstaller hands over to a copy of itself, so -Wait returns early.
    $null = Wait-Until { @(Entries).Count -eq 0 } 60
    Start-Sleep -Seconds 2
    Remove-Item -Recurse -Force $data, (Join-Path $env:APPDATA "CritterOverlay") -ErrorAction SilentlyContinue
}

function Install([string]$setup) {
    $name = [IO.Path]::GetFileNameWithoutExtension($setup)
    $p = Start-Process $setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=`"$Kit\$name.log`"" -PassThru -Wait
    $p.ExitCode
}

function Read-Json([string]$path) {
    try { Get-Content $path -Raw -ErrorAction Stop | ConvertFrom-Json } catch { $null }
}

function Player-Files {
    # Every file in the player's data folder, but for the mark that the app is running and half-written ones.
    @(Get-ChildItem $data -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName.Substring($data.Length + 1) } |
        Where-Object { $_ -notmatch '^running\.json|\.tmp$' })
}

function Script-Errors([string]$file) {
    # Each script error in a run's error output, with where it was. A signal
    # or a deferred call that can't reach its function is one too, though
    # Godot puts only ERROR before it.
    $lines = @(Get-Content $file -ErrorAction SilentlyContinue)
    for ($n = 0; $n -lt $lines.Count; $n++) {
        if ($lines[$n] -match "^(?:SCRIPT ERROR|ERROR(?=: Error calling)): (.*)") { "$($Matches[1]) $("$($lines[$n + 1])".Trim())" }
    }
}

function Log-Line([string]$text) {
    # The first line of the app's log file that holds $text, or "".
    if (-not (Test-Path $log)) { return "" }
    $m = Select-String -Path $log -SimpleMatch $text | Select-Object -First 1
    if ($m) { $m.Line } else { "" }
}

function Probe {
    # Restarts the installed app with --edition-probe and gives back its
    # PROBE line (main.gd _edition_probe), or "". It is left running.
    Stop-App
    Start-Process (AppExe) -ArgumentList "--", "--edition-probe"
    $null = Wait-Until { (Log-Line "PROBE ") -ne "" } 60
    Log-Line "PROBE "
}


function Data-Kept {
    # The settings and save Seed wrote, as the app now has them: "" or what is wrong.
    $s = Read-Json "$data\settings.json"
    $e = Read-Json "$data\economy.json"
    if ($null -eq $s -or $null -eq $e) { return "settings.json or economy.json does not read" }
    if ($s.critters.size -ne 140 -or $s.system.onboarded -ne $true) { return "the settings changed" }
    if ($e.berries -lt 4321 -or $e.lifetime_berries -lt 5000) { return "berries were lost ($($e.berries))" }
    if ($e.collection."kitten:common".count -lt 3 -or $null -eq $e.collection."panda:rare") { return "the Collection changed" }
    ""
}

Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Threading;
public class CritterWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool PostMessageW(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int how);
  public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassNameW(IntPtr h, StringBuilder s, int n);
  [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int what, out int value, int size);
  public static string[] Others(string app) {
    // Other programs' windows on the screen, as "powershell 980x510": not the
    // app's, the desktop and the taskbar, or one Windows keeps out of sight.
    var found = new System.Collections.Generic.List<string>();
    EnumWindows((h, l) => {
      RECT r; int hidden;
      if (!IsWindowVisible(h) || IsIconic(h) || !GetWindowRect(h, out r) || r.R - r.L < 100 || r.B - r.T < 50) return true;
      if (DwmGetWindowAttribute(h, 14, out hidden, 4) == 0 && hidden != 0) return true;
      var c = new StringBuilder(200); GetClassNameW(h, c, 200);
      if (c.ToString() == "Progman" || c.ToString() == "WorkerW" || c.ToString().EndsWith("TrayWnd")) return true;
      uint p; GetWindowThreadProcessId(h, out p);
      string who; try { who = System.Diagnostics.Process.GetProcessById((int)p).ProcessName; } catch (Exception) { who = "pid " + p; }
      if (who != app) found.Add(who + " " + (r.R - r.L) + "x" + (r.B - r.T));
      return true;
    }, IntPtr.Zero);
    return found.ToArray();
  }
  public static bool Close(uint pid, string title) {
    // WM_CLOSE to each of the process's windows with this title: the main
    // window, and Settings when it is open (it has the same title, and only
    // hides when asked to close). On the reporting copy Godot's debug engine
    // adds "(DEBUG)" to the main window's.
    bool sent = false;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      var t = new StringBuilder(200); GetWindowTextW(h, t, 200);
      if (p == pid && (t.ToString() == title || t.ToString() == title + " (DEBUG)")) { sent = PostMessageW(h, 0x0010, IntPtr.Zero, IntPtr.Zero) || sent; }
      return true;
    }, IntPtr.Zero);
    return sent;
  }
  public static int Wide(uint pid, int atLeast) {
    // How many of the process's showing windows are at least this wide:
    // Settings is, a critter or a note is not.
    int n = 0;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      RECT r;
      if (p == pid && IsWindowVisible(h) && GetWindowRect(h, out r) && r.R - r.L >= atLeast) { n++; }
      return true;
    }, IntPtr.Zero);
    return n;
  }
  public static IntPtr Find(uint pid, string title, int atLeast) {
    // The process's showing window with this title that is at least this
    // wide, or minimised: Settings (the main window has the same title, and
    // is small and never minimised).
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      var t = new StringBuilder(200); GetWindowTextW(h, t, 200);
      RECT r;
      if (p == pid && IsWindowVisible(h) && t.ToString() == title && GetWindowRect(h, out r) && (r.R - r.L >= atLeast || IsIconic(h))) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  [StructLayout(LayoutKind.Sequential)] struct TrayIcon { public int Size; public IntPtr Window; public uint Number; public Guid Id; }
  [DllImport("shell32.dll")] static extern int Shell_NotifyIconGetRect(ref TrayIcon icon, out RECT r);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr FindWindowW(string c, string t);
  public static string Tray(uint pid) {
    // The numbers of the process's tray icons that Windows knows: "0" for
    // the game's one, "none" without. Windows tells only who asks by window
    // and number. It answers 0 for one it can place, and on Windows 10's
    // generation 1 for one behind the taskbar's arrow while that is shut,
    // which is where a new taskbar puts it (Server 2022, 2026-12-28).
    string found = "";
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      if (p != pid) return true;
      for (uint i = 0; i < 12; i++) {
        var icon = new TrayIcon(); RECT r;
        icon.Size = Marshal.SizeOf(typeof(TrayIcon)); icon.Window = h; icon.Number = i;
        int said = Shell_NotifyIconGetRect(ref icon, out r);
        if (said == 0 || said == 1) found += (found == "" ? "" : ", ") + i;
      }
      return true;
    }, IntPtr.Zero);
    return found == "" ? "none" : found;
  }
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint flags, uint dx, uint dy, uint data, UIntPtr extra);
  [DllImport("user32.dll")] static extern int GetSystemMetrics(int what);
  public static void ShowDesktop() {
    // Show desktop is the taskbar's very end, the corner of the screen.
    int w = GetSystemMetrics(0), h = GetSystemMetrics(1);
    SetCursorPos(w - 1, h - 5); Thread.Sleep(400);
    mouse_event(2, 0, 0, 0, UIntPtr.Zero); Thread.Sleep(80); mouse_event(4, 0, 0, 0, UIntPtr.Zero);
    Thread.Sleep(200); SetCursorPos(w / 2, 5);
  }
  public static int Down(uint pid) {
    // How many of the process's windows are minimised.
    int n = 0;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      if (p == pid && IsWindowVisible(h) && IsIconic(h)) n++;
      return true;
    }, IntPtr.Zero);
    return n;
  }
  public static uint Taskbar() {
    // The process that has the taskbar, 0 while there is none.
    uint p = 0; GetWindowThreadProcessId(FindWindowW("Shell_TrayWnd", null), out p); return p;
  }
  public static bool Press(string title, int button) {
    // A button (6 is Yes) of a showing Windows message box whose title starts so.
    bool sent = false;
    EnumWindows((h, l) => {
      var t = new StringBuilder(200); GetWindowTextW(h, t, 200);
      var c = new StringBuilder(200); GetClassNameW(h, c, 200);
      if (c.ToString() == "#32770" && IsWindowVisible(h) && t.ToString().StartsWith(title)) sent = PostMessageW(h, 0x0111, (IntPtr)button, IntPtr.Zero);
      return !sent;
    }, IntPtr.Zero);
    return sent;
  }
  public static void Later(IntPtr h, int how, int ms) {
    // ShowWindow from outside the app, as the taskbar does, a moment from now.
    new Thread(() => { Thread.Sleep(ms); ShowWindow(h, how); }).Start();
  }
}
"@

Add-Type -ReferencedAssemblies System.Drawing, System.Windows.Forms @"
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public class CritterScreen {
  // The longest time between two captures in the last look, in seconds.
  public static double Gap;

  // The primary screen, captured again and again for `seconds`, each capture
  // held against the first. A window shown before it has drawn adds its blank
  // colour to whatever is behind it: many pixels, of many different colours,
  // all changed by one and the same amount. (Something drawn changes each
  // pixel by its own amount; one flat colour over one flat colour is the
  // same amount but over one colour.) Every second pixel each way is looked
  // at. Returns "captures pixels red green blue second left top width height"
  // for the worst capture, the last four being the box round what changed. A
  // capture with enough of it to fail the row is saved as `picture`, and the
  // first capture beside it as "...-before.png".
  public static string Flat(double seconds, string picture) {
    var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds;
    int w = b.Width, h = b.Height;
    var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
    var g = Graphics.FromImage(bmp);
    var buf = new byte[w * h * 4]; byte[] first = null;
    var sw = System.Diagnostics.Stopwatch.StartNew();
    int n = 0; double worstAt = 0, last = 0; Gap = 0; Shadow = 0;
    var worst = new int[8];
    while (sw.Elapsed.TotalSeconds < seconds) {
      double t = sw.Elapsed.TotalSeconds;
      Gap = Math.Max(Gap, t - last); last = t;
      g.CopyFromScreen(b.Left, b.Top, 0, 0, new Size(w, h));
      var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
      Marshal.Copy(d.Scan0, buf, 0, buf.Length);
      bmp.UnlockBits(d);
      n++;
      if (first == null) { first = (byte[])buf.Clone(); continue; }
      var patch = Patch(first, buf, w, h, worst[0]);
      if (patch == null) continue;
      worst = patch; worstAt = t;
      if (worst[0] < 2000) continue;
      bmp.Save(picture, ImageFormat.Png);
      using (var before = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
        d = before.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        Marshal.Copy(first, 0, d.Scan0, first.Length);
        before.UnlockBits(d);
        before.Save(picture.Replace(".png", "-before.png"), ImageFormat.Png);
      }
    }
    Gap = Math.Max(Gap, sw.Elapsed.TotalSeconds - last);
    return String.Format("{0} {1} {2} {3} {4} {5:0.0} {6} {7} {8} {9}", n, worst[0], worst[1], worst[2], worst[3], worstAt, b.Left + worst[4], b.Top + worst[5], worst[6], worst[7]);
  }

  // The most pixels of another window's shadow that the last look left out.
  public static int Shadow;

  // One capture held against the first: the largest patch of more than `over`
  // pixels changed by one amount, as {pixels, red, green, blue, left, top,
  // width, height}, or null. Not a patch of shadow: Windows fades the shadow
  // round a window that loses the focus, and that changes what is behind it in
  // proportion, thinly all round the window (1% of its box: the 3.6.0 release
  // was stopped by it twice, 2026-12-31). A blank window adds the same to
  // whatever is behind it, and fills its box.
  // A colour that is at its brightest now (255) could go no further, so by how
  // much it changed is not known: it is CUT, and only the other two count.
  // Over the blue wallpaper of Windows 10 a blank window was split into so many
  // amounts of blue that none was seen. Two have to be known.
  const int CUT = 256;
  static int Change(byte was, byte now) { return now == 255 ? CUT : now - was; }
  public static int[] Patch(byte[] first, byte[] buf, int w, int h, int over) {
    var counts = new Dictionary<int, int>();
    for (int y = 0; y < h; y += 2) {
      int o = y * w * 4;
      for (int x = 0; x < w; x += 2, o += 8) {
        if (Math.Abs(buf[o] - first[o]) < 8 && Math.Abs(buf[o + 1] - first[o + 1]) < 8 && Math.Abs(buf[o + 2] - first[o + 2]) < 8) continue;   // too little to see
        int db = Change(first[o], buf[o]), dg = Change(first[o + 1], buf[o + 1]), dr = Change(first[o + 2], buf[o + 2]);
        if ((db == CUT ? 1 : 0) + (dg == CUT ? 1 : 0) + (dr == CUT ? 1 : 0) > 1) continue;
        int key = ((dr + 255) << 18) | ((dg + 255) << 9) | (db + 255);
        int c; counts.TryGetValue(key, out c); counts[key] = c + 1;
      }
    }
    var most = new List<KeyValuePair<int, int>>(counts);
    most.Sort((p, q) => q.Value.CompareTo(p.Value));
    var behind = new HashSet<int>();
    for (int i = 0; i < Math.Min(most.Count, 5); i++) {
      int pixels = most[i].Value * 4;
      if (pixels <= over) return null;
      int r = ((most[i].Key >> 18) & 511) - 255, g = ((most[i].Key >> 9) & 511) - 255, b = (most[i].Key & 511) - 255;
      int kr = r == CUT ? 0 : 1, kg = g == CUT ? 0 : 1, kb = b == CUT ? 0 : 1;      // known: 1
      int x0 = w, y0 = h, x1 = 0, y1 = 0; double sr = 0, sg = 0, sb = 0;
      behind.Clear();
      for (int y = 0; y < h; y += 2) {
        int o = y * w * 4;
        for (int x = 0; x < w; x += 2, o += 8) {
          if (Change(first[o], buf[o]) != b || Change(first[o + 1], buf[o + 1]) != g || Change(first[o + 2], buf[o + 2]) != r) continue;
          sb += kb * first[o]; sg += kg * first[o + 1]; sr += kr * first[o + 2];
          behind.Add(kb * first[o] | (kg * first[o + 1] << 8) | (kr * first[o + 2] << 16));
          x0 = Math.Min(x0, x); x1 = Math.Max(x1, x); y0 = Math.Min(y0, y); y1 = Math.Max(y1, y);
        }
      }
      if (behind.Count < 64) continue;
      int bw = x1 - x0 + 2, bh = y1 - y0 + 2, n = most[i].Value;
      double k = n * (kr * r + kg * g + kb * b) / Math.Max(1.0, sr + sg + sb);      // the share of what is behind it
      bool inProportion = Math.Abs(kr * r - k * sr / n) < 1 && Math.Abs(kg * g - k * sg / n) < 1 && Math.Abs(kb * b - k * sb / n) < 1;
      if (inProportion && pixels < 0.05 * bw * bh) { Shadow = Math.Max(Shadow, pixels); continue; }
      return new int[] { pixels, r, g, b, x0, y0, bw, bh };
    }
    return null;
  }

  // The primary screen, captured again and again until `p` exits or `seconds`
  // have passed, each capture held against the first. An ordinary window
  // shown before it has drawn is whatever Windows painted it with: black,
  // unless the app says otherwise. Counts the pixels that have changed and
  // are now exactly black. Returns "captures pixels second" for the worst.
  public static string Black(System.Diagnostics.Process p, double seconds) {
    var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds;
    int w = b.Width, h = b.Height;
    var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
    var g = Graphics.FromImage(bmp);
    var buf = new byte[w * h * 4]; byte[] first = null;
    var sw = System.Diagnostics.Stopwatch.StartNew();
    int n = 0, worst = 0; double worstAt = 0, last = 0; Gap = 0;
    while (sw.Elapsed.TotalSeconds < seconds && !p.HasExited) {
      double t = sw.Elapsed.TotalSeconds;
      Gap = Math.Max(Gap, t - last); last = t;
      g.CopyFromScreen(b.Left, b.Top, 0, 0, new Size(w, h));
      var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
      Marshal.Copy(d.Scan0, buf, 0, buf.Length);
      bmp.UnlockBits(d);
      n++;
      if (first == null) { first = (byte[])buf.Clone(); continue; }
      int black = 0;
      for (int o = 0; o < buf.Length; o += 4) {
        if (buf[o] == 0 && buf[o + 1] == 0 && buf[o + 2] == 0 && (first[o] != 0 || first[o + 1] != 0 || first[o + 2] != 0)) black++;
      }
      if (black > worst) { worst = black; worstAt = t; }
    }
    Gap = Math.Max(Gap, sw.Elapsed.TotalSeconds - last);
    return String.Format("{0} {1} {2:0.0}", n, worst, worstAt);
  }

  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  delegate bool FilmEnum(IntPtr h, IntPtr l);
  struct FilmRect { public int L, T, R, B; }
  [DllImport("user32.dll", EntryPoint = "EnumWindows")] static extern bool FilmWindows(FilmEnum f, IntPtr l);
  [DllImport("user32.dll", EntryPoint = "IsWindowVisible")] static extern bool FilmShowing(IntPtr h);
  [DllImport("user32.dll", EntryPoint = "GetWindowRect")] static extern bool FilmWhere(IntPtr h, out FilmRect r);
  [DllImport("user32.dll")] static extern void mouse_event(uint flags, uint dx, uint dy, uint data, UIntPtr extra);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);

  // The mouse moved a little and back, so the app sees somebody at the PC.
  public static void Nudge() { mouse_event(1, 3, 0, 0, UIntPtr.Zero); mouse_event(1, unchecked((uint)-3), 0, 0, UIntPtr.Zero); }

  // A film's stand-in: a borderless window the size of the primary screen,
  // all one colour, in front for `seconds`. The screen is captured `after`
  // seconds in. It is clicked once, as a person clicks their film, which is
  // what puts it in front. Returns "pixels front who": how many pixels were
  // not the film's colour then inside a showing window of process `pid` (the
  // game showing over it; a notification of Windows' own is not counted, as
  // on 2026-12-09 one of those was all there was), whether it was
  // the window in front all the while, and whose window was when it was not.
  public static string Film(double seconds, double after, string picture, uint pid) {
    var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds;
    int w = b.Width, h = b.Height;
    var f = new System.Windows.Forms.Form();
    f.FormBorderStyle = System.Windows.Forms.FormBorderStyle.None;
    f.StartPosition = System.Windows.Forms.FormStartPosition.Manual;
    f.Bounds = b;
    f.BackColor = Color.FromArgb(255, 0, 255);
    f.Show();
    // Alt down and up: Windows then lets a window that asks come to the front.
    keybd_event(0x12, 0, 0, UIntPtr.Zero); SetForegroundWindow(f.Handle); keybd_event(0x12, 0, 2, UIntPtr.Zero);
    System.Windows.Forms.Application.DoEvents();
    SetCursorPos(b.Left + w / 2, b.Top + h / 3);
    mouse_event(2, 0, 0, 0, UIntPtr.Zero); mouse_event(4, 0, 0, 0, UIntPtr.Zero);
    var sw = System.Diagnostics.Stopwatch.StartNew();
    int over = -1; bool front = true; string who = "-";
    while (sw.Elapsed.TotalSeconds < seconds) {
      System.Windows.Forms.Application.DoEvents();
      System.Threading.Thread.Sleep(50);
      IntPtr fg = GetForegroundWindow();
      if (sw.Elapsed.TotalSeconds > 1.0 && fg != f.Handle) {
        if (front) {
          uint fp = 0; GetWindowThreadProcessId(fg, out fp);
          try { who = fg == IntPtr.Zero ? "nothing" : System.Diagnostics.Process.GetProcessById((int)fp).ProcessName.Replace(' ', '_'); }
          catch (Exception) { who = "pid" + fp; }
        }
        front = false;
      }
      if (over < 0 && sw.Elapsed.TotalSeconds >= after) {
        var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        var g = Graphics.FromImage(bmp);
        g.CopyFromScreen(b.Left, b.Top, 0, 0, new Size(w, h));
        if (picture != "") bmp.Save(picture, ImageFormat.Png);
        var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        var buf = new byte[w * h * 4];
        Marshal.Copy(d.Scan0, buf, 0, buf.Length);
        bmp.UnlockBits(d);
        var mine = new bool[w * h];
        FilmWindows((hw, l) => {
          uint p; GetWindowThreadProcessId(hw, out p);
          FilmRect r;
          if (p == pid && FilmShowing(hw) && FilmWhere(hw, out r)) {
            for (int y = Math.Max(r.T - b.Top, 0); y < Math.Min(r.B - b.Top, h); y++)
              for (int x = Math.Max(r.L - b.Left, 0); x < Math.Min(r.R - b.Left, w); x++) mine[y * w + x] = true;
          }
          return true;
        }, IntPtr.Zero);
        over = 0;
        for (int o = 0; o < buf.Length; o += 4) {
          if (mine[o / 4] && (buf[o] != 255 || buf[o + 1] != 0 || buf[o + 2] != 255)) over++;
        }
      }
    }
    f.Close(); f.Dispose();
    return over + " " + front + " " + who;
  }
}
"@

function Ask-ToClose {
    # A close request to the app's main window, as an installer or Windows
    # sends one. (taskkill without /F makes the app save and quit too, but
    # with the welcome or the report window up, that window gets the request
    # and closes only itself.)
    $p = Running | Select-Object -First 1
    if (-not $p) { return $false }
    [CritterWin]::Close([uint32]$p.Id, "Critter Overlay")
}

function Take-Report($listener) {
    # One POST to the stand-in relay: its body, answered as the relay answers.
    $c = $listener.AcceptTcpClient()
    try {
        $s = $c.GetStream()
        $s.ReadTimeout = 10000
        $raw = [Text.Encoding]::GetEncoding(28591)   # a byte a character: offsets match
        $all = New-Object IO.MemoryStream
        $buf = New-Object byte[] 65536
        $want = -1
        while ($want -lt 0 -or $all.Length -lt $want) {
            $n = $s.Read($buf, 0, $buf.Length)
            if ($n -le 0) { break }
            $all.Write($buf, 0, $n)
            if ($want -lt 0) {
                $text = $raw.GetString($all.ToArray())
                $head = $text.IndexOf("`r`n`r`n")
                if ($head -ge 0 -and $text -match "(?i)content-length:\s*(\d+)") { $want = $head + 4 + [int]$Matches[1] }
            }
        }
        $bytes = $all.ToArray()
        $head = $raw.GetString($bytes).IndexOf("`r`n`r`n")
        $reply = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: application/json`r`nContent-Length: 11`r`nConnection: close`r`n`r`n{`"ok`":true}")
        $s.Write($reply, 0, $reply.Length)
        if ($head -lt 0) { return "" }
        [Text.Encoding]::UTF8.GetString($bytes, $head + 4, $bytes.Length - $head - 4)
    } catch { "" } finally { $c.Close() }
}

function Serve($listener, [string]$json, [string]$setup) {
    # One request to the local release feed: the release as GitHub describes
    # it, or the installer.
    $c = $listener.AcceptTcpClient()
    try {
        $c.ReceiveTimeout = 5000
        $s = $c.GetStream()
        $r = New-Object System.IO.StreamReader($s)
        $line = $r.ReadLine()
        while ($true) { $h = $r.ReadLine(); if ([string]::IsNullOrEmpty($h)) { break } }
        if ($line -match "setup\.exe") { $body = [IO.File]::ReadAllBytes($setup); $type = "application/octet-stream" }
        else { $body = [Text.Encoding]::UTF8.GetBytes($json); $type = "application/json" }
        $head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: $type`r`nContent-Length: $($body.Length)`r`nConnection: close`r`n`r`n")
        $s.Write($head, 0, $head.Length); $s.Write($body, 0, $body.Length); $s.Flush()
    } catch {} finally { $c.Close() }
}

try {
    # --- update -------------------------------------------------------------
    Wipe
    if (-not (Test-Path $old)) {
        curl.exe -sfL -o $old "https://github.com/hstagg/critter-overlay/releases/download/v$From/CritterOverlaySetup-$From.exe"
    }
    if (-not (Test-Path $new) -or -not (Test-Path $old)) { throw "an installer is missing from $Kit (new: $(Test-Path $new), old: $(Test-Path $old))" }
    $code = Install $old
    Stop-App
    $had = Installed
    # A player's data: settings that differ from the defaults, berries, a Collection.
    New-Item -ItemType Directory -Force $data | Out-Null
    '{"system": {"onboarded": true}, "sound": {"pops": false, "volume": 0}, "critters": {"size": 140}}' | Out-File "$data\settings.json" -Encoding ascii
    '{"version": 2, "berries": 4321, "lifetime_berries": 5000, "paid_first_session": true, "collection": {"kitten:common": {"count": 3, "first": 1790000000}, "panda:rare": {"count": 1, "first": 1790000000}}, "sightings": [{"species": "panda", "t": 1790000000, "tier": "rare", "variant": ""}]}' | Out-File "$data\economy.json" -Encoding ascii
    $size = (Get-Item $new).Length
    $sha = (Get-FileHash $new -Algorithm SHA256).Hash.ToLower()
    $json = '{"tag_name": "v' + $Version + '", "html_url": "https://github.com/hstagg/critter-overlay/releases/latest", "draft": false, "prerelease": false, "assets": [{"name": "CritterOverlaySetup-' + $Version + '.exe", "browser_download_url": "http://127.0.0.1:8899/setup.exe", "size": ' + $size + ', "digest": "sha256:' + $sha + '"}]}'
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 8899)
    $listener.Start()
    $updated = $false
    $requests = 0
    if ($had -eq "$From.0") {
        Start-Process (AppExe) -ArgumentList "--", "--update-url=http://127.0.0.1:8899/latest", "--when-ready=install"
        $end = (Get-Date).AddMinutes(8)
        $tick = 0
        while ((Get-Date) -lt $end -and -not $updated) {
            if ($listener.Pending()) { Serve $listener $json $new; $requests++; continue }
            Start-Sleep -Milliseconds 200
            $tick++
            if ($tick % 10 -eq 0) {
                $updated = @(Get-Process "CritterOverlaySetup*" -ErrorAction SilentlyContinue).Count -eq 0 -and (Installed) -eq "$Version.0" -and (Running).Count -gt 0
            }
        }
    }
    $listener.Stop()
    if ($updated) {
        Start-Sleep -Seconds 15   # the new version starts, reads the save, writes update.json
        $u = Read-Json "$data\updates\update.json"
        $kept = Data-Kept
        $pending = $null -eq $u -or $null -ne $u.pending
        Say "update" ($kept -eq "" -and -not $pending) "$From to $(Installed) by the app's own updater; data: $(if ($kept -eq '') { 'kept' } else { $kept })$(if ($pending) { '; update.json still says an update is under way' })"
    } else {
        $tail = (Get-Content "$data\updates\install-$Version.log" -Tail 3 -ErrorAction SilentlyContinue) -join " / "
        Say "update" $false "installing $From gave exit $code and version '$had'; after 8 minutes: installed '$(Installed)', running $((Running).Count), $requests requests to the feed. $tail"
        # The rows below still check the new build.
        Stop-App
        $null = Install $new
        Start-Process (AppExe)
    }

    # --- start --------------------------------------------------------------
    $null = Wait-Until { (Log-Line "START Critter Overlay") -ne "" } 40
    Start-Sleep -Seconds 10
    $start = Log-Line "START Critter Overlay"
    $err = Log-Line "SCRIPT ERROR"
    $ok = $start.StartsWith("START Critter Overlay $Version |") -and $start.Contains("native layer loaded") -and $err -eq "" -and (Running).Count -eq 1
    Say "start" $ok $(if ($ok) { $start } else { "running: $((Running).Count); log: '$start' $err" })

    # --- dragon -------------------------------------------------------------
    $both = ""
    if ([version]$From -ge [version]"3.6.0") {
        # Its logs are kept beside the new version's, so both are counted.
        $null = Wait-Until { [CritterScreen]::Nudge(); $false } 25   # it sets out after ten
        $visits = @(Select-String -Path "$data\logs\*.log" -SimpleMatch "THANK-YOU DRAGON" -ErrorAction SilentlyContinue).Count
        $ed = Read-Json "$data\edition.json"
        if ($visits -ne 1 -or $null -eq $ed -or $ed.dragon_sent -ne $true) { $both = "from $From, wrong: " } else { $both = "from ${From}: " }
        $both += "$visits visit(s) in all, dragon_sent $(if ($ed) { $ed.dragon_sent } else { 'missing' }); straight from before 3.6: "
        Stop-App
        Remove-Item "$data\edition.json", "$data\edition.json.bak", "$data\edition.json.tmp" -ErrorAction SilentlyContinue
        Start-Process (AppExe)
        $null = Wait-Until { (Running).Count -eq 1 } 20
        Start-Sleep -Seconds 3   # its own log, not the last start's
    }
    # It waits for somebody to be here: the mouse is moved, as a player's is.
    $came = Wait-Until { [CritterScreen]::Nudge(); (Log-Line "THANK-YOU DRAGON") -ne "" } 60
    Start-Sleep -Seconds 2
    $ed = Read-Json "$data\edition.json"
    Stop-App
    Start-Process (AppExe)
    $null = Wait-Until { (Running).Count -eq 1 } 20
    Start-Sleep -Seconds 3
    $again = Wait-Until { [CritterScreen]::Nudge(); (Log-Line "THANK-YOU DRAGON") -ne "" } 25   # it sets out after ten
    Say "dragon" ($came -and $null -ne $ed -and $ed.dragon_sent -eq $true -and -not $again -and $both -notlike "*wrong*") "${both}the thank-you dragon came: $came; edition.json dragon_sent: $(if ($ed) { $ed.dragon_sent } else { 'missing' }); came again at the next start: $again"

    # --- founder ------------------------------------------------------------
    $ed = Read-Json "$data\edition.json"
    $probe = Probe
    $ok = $null -ne $ed -and $ed.founder -eq $true -and $ed.by -eq $Version -and $probe.Contains("edition=founder studio=opens fourth=kept locks=0")
    Say "founder" $ok "edition.json founder: $(if ($ed) { "$($ed.founder), by $($ed.by)" } else { 'missing' }); $(if ($probe) { $probe } else { 'no PROBE line in the log' })"

    # --- second -------------------------------------------------------------
    # Settings is 1100 wide at 100%, and no narrower than 600 on a small
    # screen; nothing else the app shows comes near that.
    $first = Running | Select-Object -First 1
    $before = if ($first) { [CritterWin]::Wide([uint32]$first.Id, 600) } else { 0 }
    $p = Start-Process (AppExe) -PassThru
    $null = $p.Handle
    $gone = $p.WaitForExit(20000)
    if (-not $gone) { $p.Kill() }
    $opened = $first -and (Wait-Until { [CritterWin]::Wide([uint32]$first.Id, 600) -gt $before } 10)
    $mine = (Log-Line "START Critter Overlay") -ne "" -and (Log-Line "already running") -eq ""
    Say "second" ($gone -and $opened -and $mine -and (Running).Count -eq 1) "the second launch $(if ($gone) { 'exited' } else { 'stayed' }); Settings $(if ($opened) { 'opened' } else { 'did not open' }) in the first; the log file is $(if ($mine) { 'still' } else { 'no longer' }) the first copy's; running: $((Running).Count)"

    # --- quit ---------------------------------------------------------------
    $asked = Ask-ToClose
    $gone = Wait-Until { (Running).Count -eq 0 } 20
    $kept = Data-Kept
    Say "quit" ($asked -and $gone -and $kept -eq "") "asked to close: $(if (-not $asked) { 'its main window was not found' } elseif ($gone) { 'gone' } else { 'still running' }); data: $(if ($kept -eq '') { 'kept' } else { $kept })"
    Stop-App

    # --- tour ---------------------------------------------------------------
    $tour = Join-Path $Kit "tour"
    Remove-Item -Recurse -Force $tour, "$Kit\tour-economy.json*", "$Kit\tour.log", "$Kit\tour.err" -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $tour | Out-Null
    '{"system": {"onboarded": true, "updates": "off"}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\tour-settings.json" -Encoding ascii
    Clear-Desk
    $p = Start-Process (AppExe) -ArgumentList "--", "--settings-tour=$tour", "--settings=$Kit\tour-settings.json", "--save=$Kit\tour-economy.json" `
        -RedirectStandardOutput "$Kit\tour.log" -RedirectStandardError "$Kit\tour.err" -PassThru
    $null = $p.Handle
    $others = @([CritterWin]::Others("CritterOverlay"))
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $box = [CritterScreen]::Black($p, 6 * 60) -split " "
    $few = Too-Few $box[0] $sw.Elapsed.TotalSeconds; $gap = [CritterScreen]::Gap
    # One of these on top of Settings fails the tour, whoever's it is.
    $others = @($others + [CritterWin]::Others("CritterOverlay") | Select-Object -Unique)
    $done = $p.WaitForExit(10000)
    if (-not $done) { $p.Kill() }
    $out = @(Get-Content "$Kit\tour.log", "$Kit\tour.err" -ErrorAction SilentlyContinue)
    $bad = @($out | Where-Object { $_ -match "SCRIPT ERROR|TOUR FAIL|Can't save" })
    $seen = @($out | Where-Object { $_ -match "^TOUR ok" }).Count
    $painted = @($out | Where-Object { $_ -match "^TOUR painted" }).Count
    $finished = @($out | Where-Object { $_ -match "^TOUR done" }).Count -gt 0
    $inFile = (Log-Line "TOUR done") -ne ""
    # 20,000 pixels is a square 141 across. The least of the black boxes was
    # 110,000 (the room the Studio gains at Maximise); a healthy tour has under 10.
    $black = [int]$box[1] -ge 20000
    $ok = $done -and $finished -and $bad.Count -eq 0 -and $seen -ge 10 -and $painted -ge 10 -and $inFile -and -not $black -and $few -eq ""
    Say "tour" $ok "$seen windows on the screen as drawn, $(@(Get-ChildItem "$tour\*.png").Count) pictures; $($box[0]) captures of the screen (at most $([math]::Round($gap, 1)) s apart), $(if ($black) { "a window was a black box: $($box[1]) pixels at $($box[2]) s" } else { 'no window was a black box' }); $painted checks that Settings and the Studio have their own paint colour$(if (-not $done) { '; it did not finish in 6 minutes' })$(if (-not $finished) { '; no TOUR done line' })$(if (-not $inFile) { '; the log file lacks the last line' })$(if ($bad.Count -gt 0) { '; ' + $bad[0] })$few$(if (-not $ok -and $others.Count -gt 0) { "; other programs' windows were on the screen: " + ($others -join ", ") })"
    Stop-App

    # --- scripts ------------------------------------------------------------
    $godot = if ((Log-Line "Godot Engine v") -match "v([\d.]+\.[a-z]+\d*)\.") { $Matches[1] } else { "unknown" }
    $dir = Join-Path $Kit "scripts"
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $dir | Out-Null
    $why = @(); $faults = @()
    try {
        $rep = & "$PSScriptRoot\reporting_copy.ps1" -Exe (AppExe) -Out "$dir\copy" -Godot $godot
        $own = @("--settings=$dir\settings.json", "--save=$dir\economy.json", "--custom-dir=$dir\custom")
        # What to run, how long it may take, and a line it must have said (the
        # tour row judges the tour: here it only has to reach its end).
        $runs = @(
            @("fault", 60, "FAULT TEST", @("--fault-test", "--seconds=6")),
            @("tour", 360, "TOUR (done|FAIL:)", @("--settings-tour=$dir")),
            @("welcome", 60, "TOUR done", @("--welcome-tour=$dir")),
            @("desk", 150, "SIGHTING", @("--seconds=75", "--gather-every=3", "--stay=20", "--idle-sim=25,10"))
        )
        foreach ($r in $runs) {
            Copy-Item "$data\settings.json", "$data\economy.json" $dir -Force   # the update row's player
            $p = Start-Process $rep -ArgumentList (@("--") + $r[3] + $own) -RedirectStandardOutput "$dir\$($r[0]).log" -RedirectStandardError "$dir\$($r[0]).err" -PassThru
            $null = $p.Handle
            if (-not $p.WaitForExit($r[1] * 1000)) { $p.Kill(); $why += "$($r[0]) did not end" }
            elseif ($p.ExitCode -ne 0) { $why += "$($r[0]) crashed (exit $($p.ExitCode))" }
            if (@(Select-String -Path "$dir\$($r[0]).log" -Pattern "^$($r[2])" -ErrorAction SilentlyContinue).Count -eq 0) { $why += "$($r[0]) never said '$($r[2])'" }
            $e = @(Script-Errors "$dir\$($r[0]).err")
            if ($r[0] -eq "fault") {
                if (@($e | Where-Object { $_ -match "_fault_on_purpose" }).Count -ne 1) { $why += "the fault made on purpose was not seen, so nothing here can be trusted" }
                $e = @($e | Where-Object { $_ -notmatch "_fault_on_purpose" })
            }
            $faults += $e | ForEach-Object { "$($r[0]): $_" }
        }
        # A plain start on the player's own data, as the app starts for them.
        Remove-Item $log -ErrorAction SilentlyContinue   # the desk run's, with a START of its own
        Start-Process $rep -RedirectStandardOutput "$dir\start.log" -RedirectStandardError "$dir\start.err"
        if (-not (Wait-Until { (Log-Line "START Critter Overlay") -ne "" } 40)) { $why += "start never said START" }
        Start-Sleep -Seconds 5
        $p = Start-Process $rep -RedirectStandardOutput "$dir\second.log" -RedirectStandardError "$dir\second.err" -PassThru
        $null = $p.Handle
        if (-not $p.WaitForExit(20000)) { $p.Kill(); $why += "second did not end" }
        Start-Sleep -Seconds 3
        if (-not (Ask-ToClose)) { $why += "start was not there to close" }
        if (-not (Wait-Until { (Running).Count -eq 0 } 20)) { $why += "start did not close when asked" }
        foreach ($n in "start", "second") { $faults += Script-Errors "$dir\$n.err" | ForEach-Object { "${n}: $_" } }
    } catch { $why += "$_" }
    Stop-App
    Remove-Item -Recurse -Force "$dir\copy" -ErrorAction SilentlyContinue   # 240 MB
    $kinds = @($faults | Group-Object | ForEach-Object { "$($_.Name)$(if ($_.Count -gt 1) { " ($($_.Count) times)" })" })
    Say "scripts" ($why.Count -eq 0 -and $kinds.Count -eq 0) "the installed files on Godot's own debug engine ($godot): $(if ($kinds.Count -eq 0) { 'no script error' } else { "$($kinds.Count) script errors: $($kinds -join '; ')" })$(if ($why.Count -gt 0) { '; ' + ($why -join '; ') } else { ', and the one made on purpose was seen' })"

    # --- boot ---------------------------------------------------------------
    Stop-App
    $p = Start-Process (AppExe) -ArgumentList @("--", "--boot-fail") -PassThru
    $null = $p.Handle
    $closed = $p.WaitForExit(30000)
    if (-not $closed) { $p.Kill() }
    $said = (Log-Line "BOOT FAILED") -ne ""
    Say "boot" ($closed -and $said) "start-up ended early on purpose: $(if ($closed) { 'the app closed' } else { 'the app ran on' }); said so in its log: $said"
    Stop-App

    # --- arrive -------------------------------------------------------------
    Stop-App
    Clear-Desk
    $arrived = 0; $got = @(); $took = @(); $gap = 0.0; $worst = 0; $worstIs = ""; $shadow = 0
    foreach ($i in 1, 2) {
        Remove-Item "$Kit\arrive-$i.png", "$Kit\arrive-$i-before.png", "$Kit\arrive-economy.json*", "$Kit\arrive.log", "$Kit\arrive.err" -ErrorAction SilentlyContinue
        '{"system": {"onboarded": true, "updates": "off"}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\arrive-settings.json" -Encoding ascii
        $flags = @("--", "--species=kitten", "--kittens=4", "--tier=rare", "--seconds=9", "--settings=$Kit\arrive-settings.json", "--save=$Kit\arrive-economy.json")
        if ($i -eq 2) { $flags += "--open=home" }   # Settings opens as they arrive
        $p = Start-Process (AppExe) -ArgumentList $flags `
            -RedirectStandardOutput "$Kit\arrive.log" -RedirectStandardError "$Kit\arrive.err" -PassThru
        $null = $p.Handle
        $sw = [Diagnostics.Stopwatch]::StartNew()
        $f = [CritterScreen]::Flat(8.0, "$Kit\arrive-$i.png") -split " "
        $got += [int]$f[0]; $took += $sw.Elapsed.TotalSeconds; $gap = [math]::Max($gap, [CritterScreen]::Gap); $shadow = [math]::Max($shadow, [CritterScreen]::Shadow)
        if (-not $p.WaitForExit(20000)) { $p.Kill() }
        Stop-App
        $arrived += @(Get-Content "$Kit\arrive.log" -ErrorAction SilentlyContinue | Where-Object { $_ -match "^SIGHTING kitten rare" }).Count
        if ([int]$f[1] -gt $worst) { $worst = [int]$f[1]; $worstIs = "$($f[1]) pixels changed by ($($f[2]), $($f[3]), $($f[4])) at $($f[5]) s of start $i, $([math]::Round(100 * $f[1] / ([int]$f[8] * [int]$f[9])))% of a box $($f[8])x$($f[9]) at $($f[6]),$($f[7])$(if ([int]$f[1] -ge 2000) { "; the picture is $Kit\arrive-$i.png, and arrive-$i-before.png what it was held against" })" }
    }
    # 2,000 pixels is a square 45 across. A blank critter window is 57,600, and the
    # blank square the app used to flash in the screen's corner at start-up 4,096.
    $captures = ($got | Measure-Object -Sum).Sum
    $few = Too-Few $got $took
    $ok = $arrived -eq 8 -and $few -eq "" -and $worst -lt 2000
    Say "arrive" $ok "$arrived of 8 critters arrived in two starts (Settings opening in the second), $captures captures of the screen (at most $([math]::Round($gap, 1)) s apart); $(if ($worst -lt 2000) { 'no window showed blank' } else { 'part of the screen changed by one flat amount, as a window showing blank does: ' + $worstIs })$(if ($worst -gt 0 -and $worst -lt 2000) { ' (the largest flat change: ' + $worstIs + ')' })$(if ($shadow -ge 2000) { "; another window's shadow faded, $shadow pixels, not counted" })$few"

    # --- restore ------------------------------------------------------------
    Stop-App
    Remove-Item "$Kit\restore-economy.json*", "$Kit\restore.log", "$Kit\restore.err" -ErrorAction SilentlyContinue
    '{"system": {"onboarded": true, "updates": "off"}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\restore-settings.json" -Encoding ascii
    $p = Start-Process (AppExe) -ArgumentList "--", "--open=home", "--kittens=30", "--seconds=120", "--settings=$Kit\restore-settings.json", "--save=$Kit\restore-economy.json" `
        -RedirectStandardOutput "$Kit\restore.log" -RedirectStandardError "$Kit\restore.err" -PassThru
    $null = $p.Handle
    $null = Wait-Until { [CritterWin]::Wide([uint32]$p.Id, 600) -gt 0 } 20
    Start-Sleep -Seconds 6                         # the critters are out
    $back = 0; $got = @(); $took = @(); $gap = 0.0; $worst = 0; $boxes = 0
    foreach ($i in 1..8) {
        $h = [CritterWin]::Find([uint32]$p.Id, "Critter Overlay", 600)
        if ($h -eq [IntPtr]::Zero) { break }
        $null = [CritterWin]::ShowWindow($h, 6)    # SW_MINIMIZE
        Start-Sleep -Milliseconds 1500
        $down = [CritterWin]::IsIconic($h)
        [CritterWin]::Later($h, 9, 700)            # SW_RESTORE, 0.7 s into the captures
        $sw = [Diagnostics.Stopwatch]::StartNew()
        $b = [CritterScreen]::Black($p, 3.0) -split " "
        $got += [int]$b[0]; $took += $sw.Elapsed.TotalSeconds; $gap = [math]::Max($gap, [CritterScreen]::Gap)
        if ($down -and [CritterWin]::Wide([uint32]$p.Id, 600) -gt 0) { $back++ }
        # 20,000 pixels as in the tour row; Settings is some 700,000.
        if ([int]$b[1] -ge 20000) { $boxes++ }
        if ([int]$b[1] -gt $worst) { $worst = [int]$b[1] }
    }
    $err = @(Get-Content "$Kit\restore.log", "$Kit\restore.err" -ErrorAction SilentlyContinue | Where-Object { $_ -match "SCRIPT ERROR" })
    Stop-App
    $captures = [int]($got | Measure-Object -Sum).Sum
    $few = Too-Few $got $took
    $ok = $back -eq 8 -and $few -eq "" -and $boxes -eq 0 -and $err.Count -eq 0
    Say "restore" $ok "Settings minimised and brought back from outside $back of 8 times with 30 critters out, $captures captures of the screen (at most $([math]::Round($gap, 1)) s apart); $(if ($boxes -eq 0) { 'never a black box' } else { "a black box $boxes times, the largest $worst pixels" })$(if ($err.Count -gt 0) { '; ' + $err[0] })$few"

    # --- film ---------------------------------------------------------------
    Stop-App
    Remove-Item "$Kit\film-economy.json*", "$Kit\film.log", "$Kit\film.err" -ErrorAction SilentlyContinue
    '{"system": {"onboarded": true, "updates": "off"}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\film-settings.json" -Encoding ascii
    $p = Start-Process (AppExe) -ArgumentList "--", "--kittens=6", "--seconds=30", "--settings=$Kit\film-settings.json", "--save=$Kit\film-economy.json" `
        -RedirectStandardOutput "$Kit\film.log" -RedirectStandardError "$Kit\film.err" -PassThru
    $null = $p.Handle
    Start-Sleep -Seconds 8                          # the critters are out
    $film = [CritterScreen]::Film(8.0, 6.0, "$Kit\film.png", [uint32]$p.Id) -split " "
    if (-not $p.WaitForExit(40000)) { $p.Kill() }
    Stop-App
    $filmLog = @(Get-Content "$Kit\film.log" -ErrorAction SilentlyContinue)
    $filmSeen = @($filmLog | Where-Object { $_ -match "^FULLSCREEN on .*own look: true" }).Count
    $filmOver = @($filmLog | Where-Object { $_ -match "^FULLSCREEN off" }).Count
    # 500 pixels is a square 22 across; one critter is some thousands.
    $ok = $film[1] -eq "True" -and [int]$film[0] -ge 0 -and [int]$film[0] -lt 500 -and $filmSeen -ge 1 -and $filmOver -ge 1
    Say "film" $ok "a window the size of the screen in front for 8 s with 6 critters out$(if ($film[1] -ne 'True') { " (it did not stay in front: $($film[2]) was)" }): the game's own look saw it: $($filmSeen -ge 1); $($film[0]) pixels of the game showing over it after 6 s; the log says when it was over: $($filmOver -ge 1)"

    # --- crash --------------------------------------------------------------
    Stop-App
    $p = Start-Process (AppExe) -ArgumentList @("--", "--crash-test") -PassThru
    $null = $p.Handle
    $died = $p.WaitForExit(60000)
    if (-not $died) { $p.Kill() }
    Start-Sleep -Seconds 2
    $relay = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 8898)
    $relay.Start()
    $body = ""
    try {
        Start-Process (AppExe) -ArgumentList @("--", "--report-url=http://127.0.0.1:8898/report", "--report-test=send")
        $null = Wait-Until { $relay.Pending() } 60
        if ($relay.Pending()) { $body = Take-Report $relay }
    } finally { $relay.Stop() }
    $r = $null
    try { $r = $body | ConvertFrom-Json } catch {}
    $told = Wait-Until { (Log-Line "REPORT crash: sent") -ne "" } 15
    $named = $body -match [regex]::Escape($env:USERNAME)
    $ok = $died -and $r -and $r.kind -eq "crash" -and $r.version -eq $Version -and ($r.log -match "CRASH TEST: crashing on purpose") -and -not $named -and $told
    Say "crash" $ok "crashed on purpose: $died; report: kind '$($r.kind)', version '$($r.version)', $($body.Length) characters, the crashed run's log in it: $([bool]($r.log -match 'CRASH TEST: crashing on purpose')), user name in it: $named; the app says sent: $told"

    # --- remove -------------------------------------------------------------
    Stop-App                                       # ended, not quit: its mark stays
    Start-Process (AppExe)
    $up = Wait-Until { $a = Running | Select-Object -First 1; $a -and [CritterWin]::Find([uint32]$a.Id, "Critter Overlay report", 100) -ne [IntPtr]::Zero } 60
    # Something of each kind a player has: a critter of their own, a read-only file, bought codes.
    New-Item -ItemType Directory -Force "$data\custom\stand-in" | Out-Null
    Set-Content "$data\custom\stand-in\critter.json" '{"name": "stand-in"}'
    Set-Content "$data\stand-in.json" "{}"
    Set-ItemProperty "$data\stand-in.json" IsReadOnly $true
    if (-not (Test-Path "$data\codes.json")) { Set-Content "$data\codes.json" '{"stand-in": "a code this PC holds"}' }
    $had = Player-Files
    $asked = Get-Date
    foreach ($e in Entries) { Start-Process $e.UninstallString.Trim('"') -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait }
    $gone = Wait-Until { @(Entries).Count -eq 0 -and (Running).Count -eq 0 } 60
    $save = Get-Item "$data\economy.json" -ErrorAction SilentlyContinue
    $saved = $save -and $save.LastWriteTime -gt $asked
    $quit = -not (Test-Path "$data\running.json")
    $still = Player-Files
    $lost = @($had | Where-Object { $_ -notin $still })
    $no = $had.Count -ge 7 -and $lost.Count -eq 0
    # Again, with a Yes. Not /SUPPRESSMSGBOXES: the question has to be asked.
    # (An uninstaller asks from its own copy, _unins.tmp. One left from before
    # must not be the one answered, and none may stay on the screen after.)
    Get-Process _unins* -ErrorAction SilentlyContinue | Stop-Process -Force
    $null = Install $new
    $marks = "$data\edition.json", "$data\codes.json"
    $was = @($marks | ForEach-Object { (Get-FileHash $_ -ErrorAction SilentlyContinue).Hash })
    foreach ($e in Entries) { Start-Process $e.UninstallString.Trim('"') -ArgumentList "/VERYSILENT /NORESTART" }
    $yes = Wait-Until { [CritterWin]::Press("Uninstall", 6) } 30   # the question's title
    $gone2 = Wait-Until { @(Entries).Count -eq 0 -and -not (Test-Path "$data\economy.json") } 60
    Start-Sleep -Seconds 2
    Get-Process _unins* -ErrorAction SilentlyContinue | Stop-Process -Force
    $extra = @(Get-ChildItem $data -Force -ErrorAction SilentlyContinue | ForEach-Object { $_.Name } | Where-Object { $_ -notmatch '^(edition|codes)\.json(\.tmp|\.bak)?$' })
    $now = @($marks | ForEach-Object { (Get-FileHash $_ -ErrorAction SilentlyContinue).Hash })
    $kept = $was[0] -and $was[1] -and "$now" -eq "$was" -and (Read-Json $marks[0]).founder -eq $true
    $wiped = $yes -and $gone2 -and $extra.Count -eq 0
    Say "remove" ($up -and $gone -and $saved -and $quit -and $no -and $wiped -and $kept) "crash report up: $up; uninstalled: $gone; the app saved as it closed: $([bool]$saved), and quit rather than being ended: $quit; after No, of $($had.Count) files these are missing: $(if ($lost) { $lost -join ', ' } else { 'none' }); after Yes (asked: $yes, uninstalled: $gone2), besides the Founder mark and the codes these are left: $(if ($extra) { $extra -join ', ' } else { 'none' }), and those two are as they were: $([bool]$kept)"

    # --- fresh --------------------------------------------------------------
    Wipe
    $code = Install $new
    $have = Installed
    if ($have -ne "") { Start-Process (AppExe) }
    $null = Wait-Until { (Log-Line "START Critter Overlay") -ne "" } 40
    Start-Sleep -Seconds 10
    $start = Log-Line "START Critter Overlay"
    $err = Log-Line "SCRIPT ERROR"
    $ok = $code -eq 0 -and $have -eq "$Version.0" -and $start.StartsWith("START Critter Overlay $Version |") -and $start.Contains("native layer loaded") -and $start.EndsWith("save new") -and $err -eq "" -and (Running).Count -eq 1
    Say "fresh" $ok "install exit $code, version '$have', running: $((Running).Count)$(if (-not $ok) { "; log: '$start' $err" })"

    # --- free ---------------------------------------------------------------
    $ed = Read-Json "$data\edition.json"
    $probe = Probe
    $ok = $null -ne $ed -and $ed.founder -eq $false -and $ed.dragon_sent -ne $true -and $probe.Contains("edition=free studio=refused fourth=refused locks=3")
    Say "free" $ok "edition.json founder: $(if ($ed) { $ed.founder } else { 'missing' }); $(if ($probe) { $probe } else { 'no PROBE line in the log' })"

    # --- code ---------------------------------------------------------------
    $codeFile = "C:\soak\full-code.txt"
    if (-not (Test-Path $codeFile)) {
        Say "code" $false "no full code on this VM: the developer makes one, and it goes in $codeFile (never in the repo)"
    } else {
        Stop-App
        Start-Process (AppExe) -ArgumentList "--", "--redeem-file=$codeFile"
        $null = Wait-Until { (Log-Line "REDEEM ") -ne "" } 40
        $redeem = Log-Line "REDEEM "
        Start-Sleep -Seconds 2
        $asked = Ask-ToClose   # a full quit, not a kill: what a player does
        $closed = Wait-Until { (Running).Count -eq 0 } 30
        $probe = Probe
        $ok = $redeem.StartsWith("REDEEM ok") -and $redeem.EndsWith("edition=full") -and $closed -and $probe.Contains("edition=full studio=opens fourth=kept locks=0")
        Say "code" $ok "$(if ($redeem) { $redeem } else { 'no REDEEM line' }); quit when asked: $closed; after a restart: $(if ($probe) { $probe } else { 'no PROBE line' })"
    }
    Stop-App

    # --- tray ---------------------------------------------------------------
    Remove-Item "$Kit\restore-economy.json*" -ErrorAction SilentlyContinue
    if ((AppExe) -ne "") { Start-Process (AppExe) -ArgumentList "--", "--open=home", "--kittens=6", "--settings=$Kit\restore-settings.json", "--save=$Kit\restore-economy.json" }
    $icon = { $a = Running | Select-Object -First 1; if ($a) { [CritterWin]::Tray([uint32]$a.Id) } else { "no copy running" } }
    $null = Wait-Until { (& $icon) -eq "0" } 40
    Start-Sleep -Seconds 3
    $first = & $icon
    $shell = [CritterWin]::Taskbar()
    if ($shell -ne 0) { Stop-Process -Id $shell -Force }
    $sw = [Diagnostics.Stopwatch]::StartNew()
    # Windows starts it again by itself, in a second or two.
    $bar = { $b = [CritterWin]::Taskbar(); $b -ne 0 -and $b -ne $shell }
    if (-not (Wait-Until $bar 15)) { Start-Process explorer.exe; $null = Wait-Until $bar 30 }
    # A new taskbar takes no icons at first: for 4 s mostly, in some restarts
    # for 32 (2026-12-27, 9 restarts).
    $null = Wait-Until { (& $icon) -eq "0" } 60
    $after = [math]::Round($sw.Elapsed.TotalSeconds)
    Start-Sleep -Seconds 3
    $then = & $icon
    $ok = $shell -ne 0 -and (& $bar) -and $first -eq "0" -and $then -eq "0"
    Say "tray" $ok "its tray icon, by number: $first; $after s after Explorer was ended$(if (-not (& $bar)) { ', which never came back' }): $then"

    # --- desk ---------------------------------------------------------------
    # The app the tray row left running, on the taskbar that row restarted.
    $a = Running | Select-Object -First 1
    $id = if ($a) { [uint32]$a.Id } else { 0 }
    $open = { [CritterWin]::Wide($id, 600) }       # Settings, when it is up
    $was = & $open
    [CritterWin]::ShowDesktop(); Start-Sleep -Seconds 4
    $gone = & $open; $down = [CritterWin]::Down($id)
    $ok = $was -eq 1 -and $gone -eq 0 -and $down -eq 1
    Say "desk" $ok "Show desktop after Explorer was ended: Settings $(if ($was -eq 1 -and $gone -eq 0) { 'went down' } else { "did not go down ($was, then $gone)" }); critters that shrank to a title bar: $([math]::Max(0, $down - 1))"
    Stop-App
} catch {
    Say "script" $false "$_"
    Stop-App
}

$(if ($script:failed.Count -eq 0) { "RELEASE CHECK PASS" } else { "RELEASE CHECK FAIL: " + ($script:failed -join ", ") }) | Add-Content $results
