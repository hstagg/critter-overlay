# On the test VM's desktop (through vm-run.ps1): an hour of a player using the
# window, on an installed player build. The build makes a critter in the Studio
# and saves it (--build-film=fox: the Studio's own controls, pressed by a
# scripted pointer), then runs for an hour with its window open while this
# script goes through every page with the real mouse: the sidebar's rows, a
# critter's page from its card, the Settings tabs and the wheel, once every
# three and a half seconds, with four minutes hands off in the middle so the
# critters nap and wake. Nothing it presses buys, deletes or resets.
#
#   vm-run.ps1 -Name hour-run -TimeoutMin 85 -Command 'powershell -NoProfile -ExecutionPolicy Bypass -File C:\critter-overlay\tools\soak\vm\hour_run.ps1 -Version 3.5.0'
#
# The installer is taken from the release check's folder unless -Setup names
# another; a copy of that version already installed is used as it is. The run
# keeps its own settings, save and homemade critters in <Kit>.
#
# Result: <Kit>\result.txt, last line HOUR RUN PASS or HOUR RUN FAIL. It fails
# on a crash or an early end, a Studio build that kept no critter, an error in
# either log, memory half as big again at the end, or more than 2,000 GDI
# objects (the limit the soak's judge.ps1 holds). hour.csv has the memory and
# object counts every 30 s, clicks.log each press, shot-NN.png the screen
# every ten minutes.
#
# The places it presses are fractions of the window as it was laid out in
# 3.7; a page that moves needs its line in $steps moved too. A press that
# misses fails nothing, so look at the pictures: 3.7's new row, the Behaviour
# Book, left "Shop" opening Make your own, and no Shop for an hour (2027-01-02).
#
# A player build never reports a script error, so this run can't fail on one.
# With -Reporting the same hour runs the installed game's files on an engine
# that does (reporting_copy.ps1).
param([Parameter(Mandatory)][string]$Version, [int]$Minutes = 60, [string]$Kit = "C:\soak\hour-run", [string]$Setup = "", [switch]$Reporting)
if ($Setup -eq "") { $Setup = "C:\soak\release-check\CritterOverlaySetup-$Version.exe" }
$ErrorActionPreference = "Continue"
if ($env:USERNAME -ne "tester") { "runs only as the test VM's tester account"; exit 2 }
Remove-Item -Recurse -Force $Kit -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $Kit | Out-Null
$out = "$Kit\result.txt"
$script:why = @()
function Note([string]$s) { "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s | Add-Content $out }
function Bad([string]$s) { $script:why += $s; Note "FAIL $s" }

function Entries {
    @(Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*" -ErrorAction SilentlyContinue |
        Where-Object { $_.DisplayName -like "Critter Overlay*" })
}
function AppExe {
    $e = Entries | Select-Object -First 1
    if ($e) { Join-Path $e.InstallLocation.TrimEnd("\") "CritterOverlay.exe" } else { "" }
}
function Mine { @(Get-Process CritterOverlay -ErrorAction SilentlyContinue) }
function Faults([string]$log) {
    # The log's error and warning lines. The VM has no sound device: Godot's
    # WASAPI start-up errors there are not the game's (as in judge.ps1).
    $lines = @(Get-Content $log -ErrorAction SilentlyContinue)
    for ($n = 0; $n -lt $lines.Count; $n++) {
        if ($lines[$n] -match "SCRIPT ERROR|^ERROR|^WARNING" -and ($lines[$n] + $(if ($n + 1 -lt $lines.Count) { $lines[$n + 1] })) -notmatch "WASAPI|audio_driver_wasapi|audio drivers failed") { $lines[$n] }
    }
}

$exe = AppExe
if ($exe -eq "" -or -not (Test-Path $exe) -or (Get-Item $exe).VersionInfo.ProductVersion -notlike "$Version*") {
    Mine | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Process $Setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait
    Start-Sleep -Seconds 8
    $exe = AppExe
}
Mine | Stop-Process -Force -ErrorAction SilentlyContinue   # the installer starts the app when it is done
Start-Sleep -Seconds 3
if ($exe -eq "" -or -not (Test-Path $exe)) { Bad "the app is not installed"; Add-Content $out "HOUR RUN FAIL: $($script:why -join '; ')"; exit 1 }
Note "installed: $exe, version $((Get-Item $exe).VersionInfo.ProductVersion)"
if ($Reporting) { $exe = & "$PSScriptRoot\reporting_copy.ps1" -Exe $exe -Out "$Kit\reporting"; Note "runs its files on Godot's debug engine: $exe" }

'{"system": {"onboarded": true, "updates": "off"}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\settings.json" -Encoding ascii
$own = @("--settings=$Kit\settings.json", "--save=$Kit\economy.json", "--custom-dir=$Kit\custom")

# --- The Studio: a critter built from a blank page and saved -------------------
$p = Start-Process $exe -ArgumentList (@("--log-file", "$Kit\build.log", "--", "--build-film=fox") + $own) -PassThru
if (-not $p.WaitForExit(15 * 60 * 1000)) { $p.Kill(); Bad "the Studio build did not finish in 15 minutes" }
$said = @(Select-String -Path "$Kit\build.log" -Pattern "^BUILD (done|FAIL)" -ErrorAction SilentlyContinue | ForEach-Object Line)
$kept = @(Get-ChildItem "$Kit\custom" -Directory -ErrorAction SilentlyContinue).Count
$berr = @(Faults "$Kit\build.log" | Where-Object { $_ -notlike "WARNING*" }).Count
Note "studio build: exit $($p.ExitCode); said '$($said -join ' | ')'; homemade critters kept $kept; error lines $berr"
if ($said -notcontains "BUILD done") { Bad "the Studio build did not say BUILD done" }
if ($kept -lt 1) { Bad "the Studio build kept no critter" }
if ($berr -gt 0) { Bad "the Studio build's log has $berr error lines" }

# --- The hour ---------------------------------------------------------------------
Add-Type -ReferencedAssemblies System.Drawing, System.Windows.Forms @"
using System; using System.Drawing; using System.Runtime.InteropServices;
public class HourWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint dx, uint dy, int data, UIntPtr extra);
  [DllImport("user32.dll")] public static extern uint GetGuiResources(IntPtr h, uint flags);
  public struct RECT { public int L, T, R, B; }
  public static int[] Wide(uint pid) {
    // The process's window that is big enough to be Settings: [left, top, width, height], or null.
    int[] found = null;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      RECT r;
      if (found == null && p == pid && IsWindowVisible(h) && !IsIconic(h) && GetWindowRect(h, out r) && r.R - r.L >= 900 && r.B - r.T >= 500) {
        found = new int[] { r.L, r.T, r.R - r.L, r.B - r.T };
      }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  public static void Click(int x, int y) {
    SetCursorPos(x, y); System.Threading.Thread.Sleep(150);
    mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(70); mouse_event(4, 0, 0, 0, UIntPtr.Zero);
  }
  public static void Wheel(int x, int y, int notches) {
    SetCursorPos(x, y); System.Threading.Thread.Sleep(100);
    mouse_event(0x0800, 0, 0, notches * 120, UIntPtr.Zero);
  }
  public static void Shot(string path) {
    var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds;
    using (var bmp = new Bitmap(b.Width, b.Height)) {
      using (var g = Graphics.FromImage(bmp)) { g.CopyFromScreen(b.Left, b.Top, 0, 0, bmp.Size); }
      bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
    }
  }
}
"@

# Where to press, as fractions of the window: [what, x, y, wheel notches (0 = a click)].
# Only rows of the sidebar, cards, tabs and the wheel: nothing that buys, deletes or resets.
$steps = @(
    @("Collection", 0.106, 0.454, 0), @("wheel", 0.6, 0.6, -4), @("wheel", 0.6, 0.6, -4), @("wheel", 0.6, 0.6, 12),
    @("Kitten's card", 0.369, 0.574, 0), @("wheel", 0.6, 0.6, -5), @("wheel", 0.6, 0.6, 8),
    @("Collection", 0.106, 0.454, 0), @("Rabbit's card", 0.607, 0.574, 0), @("wheel", 0.6, 0.6, -5),
    @("Behaviour Book", 0.106, 0.503, 0), @("wheel", 0.6, 0.6, -5), @("wheel", 0.6, 0.6, 8),
    @("Make your own", 0.106, 0.559, 0), @("the homemade card", 0.325, 0.266, 0),
    @("Shop", 0.106, 0.616, 0), @("wheel", 0.75, 0.7, -4), @("wheel", 0.75, 0.7, 6),
    @("Settings", 0.106, 0.798, 0), @("Desk tab", 0.286, 0.161, 0), @("wheel", 0.6, 0.6, -6),
    @("World tab", 0.343, 0.161, 0), @("Sound tab", 0.405, 0.161, 0), @("App tab", 0.461, 0.161, 0), @("wheel", 0.6, 0.6, -8),
    @("Codes tab", 0.544, 0.161, 0), @("Home", 0.106, 0.392, 0)
)

$secs = $Minutes * 60
$p = Start-Process $exe -ArgumentList (@("--log-file", "$Kit\hour.log", "--", "--seconds=$secs", "--gather-every=45", "--open=home") + $own) -PassThru
$h = $p.Handle
"t_s,ws_mb,private_mb,handles,threads,gdi,user" | Out-File "$Kit\hour.csv" -Encoding ascii
$t0 = Get-Date
$clicks = 0; $lost = 0; $i = 0; $nextSample = 0; $nextShot = 60; $shots = 0
Start-Sleep -Seconds 8
while (-not $p.HasExited) {
    $el = ((Get-Date) - $t0).TotalSeconds
    if ($el -gt $secs + 180) { Bad "still running three minutes after its hour was up"; $p.Kill(); break }
    if ($el -ge $nextSample) {
        $p.Refresh()
        try {
            "{0:F0},{1:F1},{2:F1},{3},{4},{5},{6}" -f $el, ($p.WorkingSet64 / 1MB), ($p.PrivateMemorySize64 / 1MB), $p.HandleCount, $p.Threads.Count,
                [HourWin]::GetGuiResources($h, 0), [HourWin]::GetGuiResources($h, 1) | Out-File "$Kit\hour.csv" -Append -Encoding ascii
        } catch {}
        $nextSample += 30
    }
    if ($el -ge $nextShot) {
        try { [HourWin]::Shot("$Kit\shot-{0:D2}.png" -f $shots) } catch {}
        $shots++; $nextShot += 600
    }
    # Minutes 30 to 34: hands off, so the critters nap and then wake.
    if ($el -ge 1800 -and $el -lt 2040) { Start-Sleep -Seconds 5; continue }
    $r = [HourWin]::Wide([uint32]$p.Id)
    if ($null -eq $r) {
        $lost++
        "{0:F0} no window" -f $el | Add-Content "$Kit\clicks.log"
        Start-Sleep -Seconds 4
        continue
    }
    $s = $steps[$i % $steps.Count]; $i++
    $x = [int]($r[0] + $r[2] * $s[1]); $y = [int]($r[1] + $r[3] * $s[2])
    if ($s[3] -eq 0) { [HourWin]::Click($x, $y); $clicks++ } else { [HourWin]::Wheel($x, $y, $s[3]) }
    "{0:F0} {1} at {2},{3}" -f $el, $s[0], $x, $y | Add-Content "$Kit\clicks.log"
    Start-Sleep -Milliseconds 3500
}
$p.WaitForExit()
$ran = ((Get-Date) - $t0).TotalSeconds
Note ("the hour: ran {0:F0} s, exit 0x{1:X8}, {2} clicks, {3} times its window was not found, {4} pictures" -f $ran, $p.ExitCode, $clicks, $lost, $shots)
if ($p.ExitCode -ne 0) { Bad ("the hour's run ended with exit code 0x{0:X8}" -f $p.ExitCode) }
if ($ran -lt $secs - 30) { Bad ("it ended early, after {0:F0} s" -f $ran) }
if ($lost -gt 20) { Bad "its window was missing $lost times" }
$errs = @(Faults "$Kit\hour.log")
$hard = @($errs | Where-Object { $_ -notlike "WARNING*" })
Note "log: $($hard.Count) error lines, $(@($errs).Count - $hard.Count) warnings"
$errs | Group-Object | Sort-Object Count -Descending | Select-Object -First 12 | ForEach-Object { Note ("  x{0} {1}" -f $_.Count, $_.Name.Substring(0, [Math]::Min(170, $_.Name.Length))) }
if ($hard.Count -gt 0) { Bad "the log has $($hard.Count) error lines" }
$rows = @(Import-Csv "$Kit\hour.csv")
if ($rows.Count -gt 12) {
    $early = $rows[6]; $last = $rows[-1]
    $peak = ($rows | ForEach-Object { [double]$_.private_mb } | Measure-Object -Maximum).Maximum
    Note ("memory (private MB): {0} at 3 min, {1} at the end, peak {2}; handles {3} -> {4}; gdi {5} -> {6}; user {7} -> {8}" -f $early.private_mb, $last.private_mb, $peak, $early.handles, $last.handles, $early.gdi, $last.gdi, $early.user, $last.user)
    if ([double]$last.private_mb -gt [double]$early.private_mb * 1.5 + 50) { Bad "memory grew from $($early.private_mb) to $($last.private_mb) MB" }
    if ([int]$last.gdi -gt 2000) { Bad "$($last.gdi) GDI objects at the end" }
}
Mine | Stop-Process -Force -ErrorAction SilentlyContinue
Add-Content $out $(if ($script:why.Count -eq 0) { "HOUR RUN PASS" } else { "HOUR RUN FAIL: $($script:why -join '; ')" })
