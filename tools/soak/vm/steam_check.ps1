# On the test VM, on its desktop (through vm-run.ps1): what the Steam build's
# folder (build-v3.ps1 -Steam) must do, modelled on release_check.ps1's rows.
# Copy the folder to <Kit>\steam, this file, reporting_copy.ps1 and the itch
# copy's installer of the same version (build-v3.ps1) to <Kit>, then:
#
#   vm-run.ps1 -Name steam-check -TimeoutMin 30 -Command "powershell -NoProfile -ExecutionPolicy Bypass -File C:\soak\steam-check\steam_check.ps1 -Version 3.7.0 -From 3.5.0"
#
# There is no Steam here (no Steam app exists yet): the folder is started as
# Steam starts a game, its exe run from its own folder. Each row is logged
# PASS or FAIL in <Kit>\results.txt (INFO rows record and never fail); the
# last line is STEAM CHECK PASS, or STEAM CHECK FAIL with the rows that failed.
#
# A PC that never had the game:
#   start   the folder's exe starts: its log's START line says this version,
#           "Steam build" (the steam feature tag is in the exe), the native
#           layer loaded and a new save
#   tray    its tray icon is in the notification area: Windows knows one
#           icon, and only one, for the app's windows, on the first start
#           and again after a full quit and a restart
#   full    it is the full edition with no code: edition.json says not a
#           Founder, and --edition-probe finds the Studio open, a 4th
#           homemade critter kept and nothing locked
#   (then the welcome is answered, as a player does on the first start: a
#   second launch during the welcome only shows the welcome, main.gd
#   _second_launch. The edition is decided by then, so this PC stays one
#   that never had the game.)
#   second  a second launch exits while the first runs, and the first opens
#           Settings; the log file is still the first copy's
#   quit    asked to close, it goes, with its saves as it left them; started
#           again it loads the save it wrote (save loaded), not a new one;
#           and after all those runs there is no updates folder (an updater
#           without the Steam switch makes one on every start)
# A player who had the itch copy (-From, the installer, fetched from GitHub)
# moves to Steam:
#   updates the itch copy, given a local release feed, asks it within a
#           minute and records its 9.9.9; then, with the daily check's stamp
#           put back to never, so that any updater would ask, the Steam copy
#           is given the same feed: it never asks, and the itch copy's
#           update.json is left as it was, bytes and time
#   moved   the Steam copy reads the itch copy's saves: berries, Collection
#           and settings as the player left them, the edition full (or
#           Founder, for a player from before the split), nothing locked
#   startup INFO: where the Windows start-up entry points once the Steam
#           copy has run (it was the itch copy's): the last copy run takes
#           it (main.gd _heal_startup), which docs/steam-build-plan.md weighs
#   both    the itch copy running, the Steam copy is started: the itch copy
#           saves and quits by itself (ended by force, it would leave its mark
#           and the Steam copy would offer a crash report), then the Steam
#           copy starts on its saves, with a log of its own. Then the itch
#           copy is started beside it: that one leaves, and Settings opens in
#           the Steam copy. One copy at a time, either way round (the shared
#           mutex CritterOverlay.v3; main.gd, second_launch.gd take_over)
#   back    after a full quit, the itch copy starts again on the same saves
#   left    while the Steam copy runs, the itch copy is brought up to this
#           version, which leaves the Steam copy running, and then uninstalled:
#           it doesn't ask about the data, says that it stays
#           because the Steam copy uses it, and every file does; the Steam
#           copy goes on running, keeps its start-up entry, and starts again
#           on the same saves
#   own     on a PC the Steam copy never ran on, that uninstaller asks, says
#           that every copy shares the data and doesn't name Steam; at No, the
#           itch copy that was running has quit by itself, its start-up entry
#           is gone and every file is there
#           (at Yes: release_check.ps1's remove row)
#   scripts the Steam folder's own files, run by an engine that reports
#           script errors (reporting_copy.ps1): the one players have never
#           does, so no other row can see one. None in the settings tour or
#           in a plain start and close with the player's data. And a fault
#           made on purpose (--fault-test) is seen, or the row says nothing
#           about the rest
# With -Tour:
#   tour    the settings tour (main.gd _tour) on the Steam copy: every page
#           and the Studio on the screen as drawn, pictures kept in
#           <Kit>\tour (Settings > App shows Steam's Updates row)
#
# The rows wipe Critter Overlay's data and its start-up entry on this
# machine, so the script runs only as the VM's tester account, or on a machine
# of GitHub's own, as release_check.ps1 does. It leaves nothing installed.
param(
    [Parameter(Mandatory)][string]$Version,
    [Parameter(Mandatory)][string]$From,
    [string]$Kit = "C:\soak\steam-check",
    [switch]$Tour
)
$ErrorActionPreference = "Continue"
if ($env:USERNAME -ne "tester" -and $env:RUNNER_ENVIRONMENT -ne "github-hosted") {
    "steam_check.ps1 wipes Critter Overlay's data: it runs only as the test VM's tester account, or on GitHub's own machines."
    exit 2
}
$results = Join-Path $Kit "results.txt"
$data = Join-Path $env:APPDATA "Critter Overlay"
$log = Join-Path $data "logs\godot.log"
$steamExe = Join-Path $Kit "steam\CritterOverlay.exe"
$old = Join-Path $Kit "CritterOverlaySetup-$From.exe"
$new = Join-Path $Kit "CritterOverlaySetup-$Version.exe"
$runKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
if (-not (Test-Path $runKey)) { $null = New-Item $runKey }   # a new account has none yet
$script:failed = @()
Set-Content $results "steam check of $Version, moving from the itch copy $From, $(Get-Date -Format s)"

function Say([string]$row, [bool]$ok, [string]$detail) {
    if (-not $ok) { $script:failed += $row }
    "{0} {1} {2,-7} {3}" -f (Get-Date -Format HH:mm:ss), $(if ($ok) { "PASS" } else { "FAIL" }), $row, $detail | Add-Content $results
}

function Info([string]$row, [string]$detail) {
    "{0} INFO {1,-7} {2}" -f (Get-Date -Format HH:mm:ss), $row, $detail | Add-Content $results
}

# --- As release_check.ps1 has them -------------------------------------------

function Entries {
    @(Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*" -ErrorAction SilentlyContinue |
        Where-Object { $_.DisplayName -like "Critter Overlay*" })
}

function ItchExe {
    $e = Entries | Select-Object -First 1
    if ($e) { Join-Path $e.InstallLocation.TrimEnd("\") "CritterOverlay.exe" } else { "" }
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

function Wipe {
    # Nothing installed, no data, no start-up entry: a machine that never had the app.
    Stop-App
    foreach ($e in Entries) {
        Start-Process $e.UninstallString.Trim('"') -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait
    }
    $null = Wait-Until { @(Entries).Count -eq 0 } 60
    Start-Sleep -Seconds 2
    Remove-Item -Recurse -Force $data, (Join-Path $env:APPDATA "CritterOverlay") -ErrorAction SilentlyContinue
    Remove-ItemProperty $runKey -Name CritterOverlay -ErrorAction SilentlyContinue
}

function Install([string]$setup) {
    $name = [IO.Path]::GetFileNameWithoutExtension($setup)
    $p = Start-Process $setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=`"$Kit\$name.log`"" -PassThru -Wait
    $p.ExitCode
}

function Read-Json([string]$path) {
    try { Get-Content $path -Raw -ErrorAction Stop | ConvertFrom-Json } catch { $null }
}

function Log-Line([string]$text) {
    if (-not (Test-Path $log)) { return "" }
    $m = Select-String -Path $log -SimpleMatch $text | Select-Object -First 1
    if ($m) { $m.Line } else { "" }
}

$script:runs = 0
function Start-Copy([string]$exe, [string[]]$flags) {
    # As Steam (or the Start menu) starts it: from its own folder. With
    # nothing running, the last run's log is moved into <Kit>\logs first, so
    # what is read next is this run's, never the one before (and each run's
    # log is kept for a failed row).
    if ((Running).Count -eq 0 -and (Test-Path $log)) {
        $script:runs++
        New-Item -ItemType Directory -Force "$Kit\logs" | Out-Null
        Move-Item $log ("$Kit\logs\{0:D2}-before-{1}.log" -f $script:runs, (Split-Path (Split-Path $exe) -Leaf)) -Force -ErrorAction SilentlyContinue
    }
    if ($flags) { Start-Process $exe -WorkingDirectory (Split-Path $exe) -ArgumentList (@("--") + $flags) }
    else { Start-Process $exe -WorkingDirectory (Split-Path $exe) }
}

function Started([int]$seconds = 40) {
    # The START line of the copy just started, once it has settled.
    $null = Wait-Until { (Log-Line "START Critter Overlay") -ne "" } $seconds
    Start-Sleep -Seconds 8
    Log-Line "START Critter Overlay"
}

function Probe([string]$exe) {
    # Restarts the copy with --edition-probe and gives back its PROBE line. It is left running.
    Stop-App
    Start-Copy $exe @("--edition-probe")
    $null = Wait-Until { (Log-Line "PROBE ") -ne "" } 60
    Log-Line "PROBE "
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

function Seed {
    # A player's data, as release_check.ps1 seeds it.
    New-Item -ItemType Directory -Force $data | Out-Null
    '{"system": {"onboarded": true}, "sound": {"pops": false, "volume": 0}, "critters": {"size": 140}}' | Out-File "$data\settings.json" -Encoding ascii
    '{"version": 2, "berries": 4321, "lifetime_berries": 5000, "paid_first_session": true, "collection": {"kitten:common": {"count": 3, "first": 1790000000}, "panda:rare": {"count": 1, "first": 1790000000}}, "sightings": [{"species": "panda", "t": 1790000000, "tier": "rare", "variant": ""}]}' | Out-File "$data\economy.json" -Encoding ascii
}

function Data-Kept {
    $s = Read-Json "$data\settings.json"
    $e = Read-Json "$data\economy.json"
    if ($null -eq $s -or $null -eq $e) { return "settings.json or economy.json does not read" }
    if ($s.critters.size -ne 140 -or $s.system.onboarded -ne $true) { return "the settings changed" }
    if ($e.berries -lt 4321 -or $e.lifetime_berries -lt 5000) { return "berries were lost ($($e.berries))" }
    if ($e.collection."kitten:common".count -lt 3 -or $null -eq $e.collection."panda:rare") { return "the Collection changed" }
    ""
}

function Player-Files {
    # Every file in the player's data folder, but for the mark that the app is running and half-written ones.
    @(Get-ChildItem $data -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName.Substring($data.Length + 1) } |
        Where-Object { $_ -notmatch '^running\.json|\.tmp$' })
}

function Uninstall-Answering([int]$button) {
    # Uninstalls the itch copy with its message showing, presses that button,
    # and gives back what the message said ("" if none came).
    Get-Process _unins* -ErrorAction SilentlyContinue | Stop-Process -Force
    foreach ($e in Entries) { Start-Process $e.UninstallString.Trim('"') -ArgumentList "/VERYSILENT /NORESTART" }
    $script:said = ""
    $null = Wait-Until { $script:said = [SteamWin]::Answer("Uninstall", $button); $script:said -ne "" } 30
    $script:said
}

Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class SteamWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool PostMessageW(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)]
  public struct NOTIFYICONIDENTIFIER { public uint cbSize; public IntPtr hWnd; public uint uID; public Guid guidItem; }
  [DllImport("shell32.dll")] public static extern int Shell_NotifyIconGetRect(ref NOTIFYICONIDENTIFIER id, out RECT r);
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int how);
  public static bool Close(uint pid, string title) {
    bool sent = false;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      var t = new StringBuilder(200); GetWindowTextW(h, t, 200);
      // Godot's debug engine (the scripts row) adds "(DEBUG)" to the main window's.
      if (p == pid && (t.ToString() == title || t.ToString() == title + " (DEBUG)")) { sent = PostMessageW(h, 0x0010, IntPtr.Zero, IntPtr.Zero) || sent; }
      return true;
    }, IntPtr.Zero);
    return sent;
  }
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassNameW(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr h, EnumProc f, IntPtr l);
  public static string Answer(string title, int button) {
    // Presses a button (7 is No; 0 closes one that has only OK) of a showing
    // Windows message box whose title starts so, and gives back its words.
    string said = "";
    EnumWindows((h, l) => {
      var t = new StringBuilder(200); GetWindowTextW(h, t, 200);
      var c = new StringBuilder(200); GetClassNameW(h, c, 200);
      if (c.ToString() != "#32770" || !IsWindowVisible(h) || !t.ToString().StartsWith(title)) return true;
      EnumChildWindows(h, (k, m) => {
        var w = new StringBuilder(2000); GetWindowTextW(k, w, 2000);
        if (w.Length > said.Length) said = w.ToString();
        return true;
      }, IntPtr.Zero);
      PostMessageW(h, button == 0 ? 0x0010u : 0x0111u, (IntPtr)button, IntPtr.Zero);
      return false;
    }, IntPtr.Zero);
    return said;
  }
  public static int Wide(uint pid, int atLeast) {
    int n = 0;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      RECT r;
      if (p == pid && IsWindowVisible(h) && GetWindowRect(h, out r) && r.R - r.L >= atLeast) { n++; }
      return true;
    }, IntPtr.Zero);
    return n;
  }
  public static string Tray(uint pid) {
    // Godot's tray icon (StatusIndicator) is registered with Windows by one
    // of the process's windows and a small number. Asks Windows about every
    // window of the process with each of the numbers 0 to 7: "0" when it
    // knows none, else "<how many> <where the first is>". The app has one
    // icon, so one answer and only one: more would mean the question proves
    // nothing.
    int count = 0; string first = "";
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      if (p != pid) return true;
      for (uint id = 0; id < 8; id++) {
        var n = new NOTIFYICONIDENTIFIER();
        n.cbSize = (uint)Marshal.SizeOf(typeof(NOTIFYICONIDENTIFIER));
        n.hWnd = h; n.uID = id;
        RECT r;
        // 1 is a yes too: there, but behind the arrow, with the hidden icons.
        // Windows 10 puts it there from the second start on (2026-12-31).
        int answer = Shell_NotifyIconGetRect(ref n, out r);
        if (answer == 0 || answer == 1) {
          count++;
          if (first == "") first = String.Format("(icon {0} at {1},{2}, {3}x{4}{5})", id, r.L, r.T, r.R - r.L, r.B - r.T, answer == 1 ? ", with the hidden icons" : "");
        }
      }
      return true;
    }, IntPtr.Zero);
    return count == 0 ? "0" : count + " " + first;
  }
}
"@

function Ask-ToClose {
    $p = Running | Select-Object -First 1
    if (-not $p) { return $false }
    [SteamWin]::Close([uint32]$p.Id, "Critter Overlay")
}

function Tray-Of($p) {
    if (-not $p) { return "no copy running" }
    [SteamWin]::Tray([uint32]$p.Id)
}

function Serve($listener, [string]$json) {
    # One request to the local release feed: the release as GitHub describes it.
    $c = $listener.AcceptTcpClient()
    try {
        $c.ReceiveTimeout = 5000
        $s = $c.GetStream()
        $r = New-Object System.IO.StreamReader($s)
        $null = $r.ReadLine()
        while ($true) { $h = $r.ReadLine(); if ([string]::IsNullOrEmpty($h)) { break } }
        $body = [Text.Encoding]::UTF8.GetBytes($json)
        $head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: application/json`r`nContent-Length: $($body.Length)`r`nConnection: close`r`n`r`n")
        $s.Write($head, 0, $head.Length); $s.Write($body, 0, $body.Length); $s.Flush()
    } catch {} finally { $c.Close() }
}

function Feed-Requests([string]$exe, [int]$seconds) {
    # Starts a copy with a local release feed (a newer version, no installer
    # to fetch) and counts what asks the feed while it runs.
    $json = '{"tag_name": "v9.9.9", "html_url": "https://github.com/hstagg/critter-overlay/releases/latest", "draft": false, "prerelease": false, "assets": []}'
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 8899)
    $listener.Start()
    $n = 0
    try {
        Start-Copy $exe @("--update-url=http://127.0.0.1:8899/latest")
        $end = (Get-Date).AddSeconds($seconds)
        while ((Get-Date) -lt $end) {
            if ($listener.Pending()) { Serve $listener $json; $n++; continue }
            Start-Sleep -Milliseconds 200
        }
    } finally { $listener.Stop() }
    $n
}

try {
    if (-not (Test-Path $steamExe)) { throw "the Steam folder is not in $Kit\steam" }
    if ($Version -eq $From -or -not (Test-Path $new)) { throw "the left and own rows need this version's own installer, $new, and it is not the -From one" }

    # --- start ------------------------------------------------------------------
    Wipe
    Start-Copy $steamExe
    $start = Started
    $p = Running | Select-Object -First 1
    $ok = $start.StartsWith("START Critter Overlay $Version Steam build |") -and $start.Contains("native layer loaded") -and $start.EndsWith("save new") -and (Running).Count -eq 1 -and $p.Path -eq $steamExe
    Say "start" $ok "$(if ($start) { $start } else { 'no START line' }); running: $((Running).Count) $(if ($p) { $p.Path })"

    # --- tray -------------------------------------------------------------------
    $script:tray = ""
    $null = Wait-Until { $script:tray = Tray-Of (Running | Select-Object -First 1); $script:tray.StartsWith("1 ") } 15
    $trayUp = $script:tray

    # --- full -------------------------------------------------------------------
    $ed = Read-Json "$data\edition.json"
    $probe = Probe $steamExe
    $ok = $null -ne $ed -and $ed.founder -eq $false -and $probe.Contains("edition=full studio=opens fourth=kept locks=0")
    Say "full" $ok "edition.json founder: $(if ($ed) { $ed.founder } else { 'missing' }); $(if ($probe) { $probe } else { 'no PROBE line in the log' })"

    # --- the welcome answered -------------------------------------------------------
    $null = Ask-ToClose
    $null = Wait-Until { (Running).Count -eq 0 } 20
    Stop-App
    '{"system": {"onboarded": true}, "sound": {"pops": false, "volume": 0}}' | Out-File "$data\settings.json" -Encoding ascii
    Start-Copy $steamExe
    $null = Started

    # --- second -----------------------------------------------------------------
    $first = Running | Select-Object -First 1
    $before = if ($first) { [SteamWin]::Wide([uint32]$first.Id, 600) } else { 0 }
    $p = Start-Process $steamExe -WorkingDirectory (Split-Path $steamExe) -PassThru
    $null = $p.Handle
    $gone = $p.WaitForExit(20000)
    if (-not $gone) { $p.Kill() }
    $opened = $first -and (Wait-Until { [SteamWin]::Wide([uint32]$first.Id, 600) -gt $before } 10)
    $mine = (Log-Line "START Critter Overlay") -ne "" -and (Log-Line "already running") -eq ""
    Say "second" ($gone -and $opened -and $mine -and (Running).Count -eq 1) "the second launch $(if ($gone) { 'exited' } else { 'stayed' }); Settings $(if ($opened) { 'opened' } else { 'did not open' }) in the first; the log file is $(if ($mine) { 'still' } else { 'no longer' }) the first copy's; running: $((Running).Count)"

    # --- quit (and tray) ----------------------------------------------------------
    $asked = Ask-ToClose
    $gone = Wait-Until { (Running).Count -eq 0 } 20
    $s = Read-Json "$data\settings.json"
    $saved = (Read-Json "$data\economy.json") -ne $null -and $null -ne $s -and $s.system.onboarded -eq $true -and $s.sound.pops -eq $false
    $noUpdates = -not (Test-Path "$data\updates")
    Start-Copy $steamExe
    $again = Started
    $ok = $asked -and $gone -and $saved -and $noUpdates -and $again.Contains("Steam build") -and $again.EndsWith("save loaded")
    Say "quit" $ok "asked to close: $(if (-not $asked) { 'its main window was not found' } elseif ($gone) { 'gone' } else { 'still running' }); its saves read: $saved; updates folder: $(if ($noUpdates) { 'none, as it should be' } else { 'made' }); started again: $(if ($again) { $again.Substring($again.LastIndexOf('|') + 2) } else { 'no START line' })"
    $script:tray = ""
    $null = Wait-Until { $script:tray = Tray-Of (Running | Select-Object -First 1); $script:tray.StartsWith("1 ") } 15
    $trayAgain = $script:tray
    Say "tray" ($trayUp.StartsWith("1 ") -and $trayAgain.StartsWith("1 ")) "icons Windows knows for the app's windows, first start: $trayUp; after a full quit and a restart: $trayAgain"
    Stop-App

    # --- the itch player ----------------------------------------------------------
    Wipe
    if (-not (Test-Path $old)) {
        curl.exe -sfL -o $old "https://github.com/hstagg/critter-overlay/releases/download/v$From/CritterOverlaySetup-$From.exe"
    }
    if (-not (Test-Path $old)) { throw "the itch copy's installer is missing from $Kit and could not be fetched" }
    $code = Install $old
    Stop-App
    $itch = ItchExe
    Seed
    if ($itch -eq "" -or -not (Test-Path $itch)) { throw "installing $From gave exit $code and no copy" }
    # Start with Windows, as the itch copy's welcome would have set it.
    New-ItemProperty $runKey -Name CritterOverlay -Value "`"$itch`"" -PropertyType String -Force | Out-Null

    # --- updates ------------------------------------------------------------------
    # The itch copy first, as the control: it asks the feed and records 9.9.9.
    $asks = Feed-Requests $itch 60
    $uj = "$data\updates\update.json"
    $up = (Test-Path $uj) -and [bool](Select-String -Path $uj -SimpleMatch '"9.9.9"' -Quiet)
    $null = Ask-ToClose
    $null = Wait-Until { (Running).Count -eq 0 } 20
    Stop-App
    # Its daily check is stamped in the shared settings.json: put it back to
    # never, so an updater without the Steam switch would ask the feed at once.
    $sj = "$data\settings.json"
    $stamp = Get-Content $sj -Raw
    $reset = $stamp -replace '"update_checked":\s*[0-9.eE+-]+', '"update_checked": 0'
    [IO.File]::WriteAllText($sj, $reset)
    $wasReset = $reset -ne $stamp
    $before = if (Test-Path $uj) { "$((Get-FileHash $uj).Hash) $((Get-Item $uj).LastWriteTimeUtc.Ticks)" } else { "" }
    # Then the Steam copy on the same saves and the same feed, and a full quit.
    $steamAsks = Feed-Requests $steamExe 60
    $start = Log-Line "START Critter Overlay"
    $null = Ask-ToClose
    $null = Wait-Until { (Running).Count -eq 0 } 20
    Stop-App
    $after = if (Test-Path $uj) { "$((Get-FileHash $uj).Hash) $((Get-Item $uj).LastWriteTimeUtc.Ticks)" } else { "" }
    $ok = $asks -ge 1 -and $up -and $wasReset -and $steamAsks -eq 0 -and $before -ne "" -and $after -eq $before -and $start.Contains("Steam build")
    Say "updates" $ok "in a minute with a local release feed the itch copy asked it $asks times and recorded 9.9.9: $up; the daily check's stamp put back to never: $wasReset; then the Steam copy asked it $steamAsks times, and update.json is $(if ($before -eq '') { 'missing' } elseif ($after -eq $before) { 'as the itch copy left it (bytes and time)' } else { 'changed' }); $(if ($start) { $start.Substring(0, [Math]::Min(50, $start.Length)) } else { 'no START line' })"

    # --- moved --------------------------------------------------------------------
    $ed = Read-Json "$data\edition.json"
    $probe = Probe $steamExe
    $asked = Ask-ToClose
    $closed = Wait-Until { (Running).Count -eq 0 } 20
    $kept = Data-Kept
    $ok = $start.EndsWith("save loaded") -and $probe -match "edition=(full|founder) studio=opens fourth=kept locks=0" -and $closed -and $kept -eq ""
    Say "moved" $ok "the Steam copy on the itch copy's saves: $(if ($start) { $start.Substring($start.LastIndexOf('|') + 2) } else { 'no START line' }); $(if ($probe) { $probe } else { 'no PROBE line' }); edition.json founder: $(if ($ed) { $ed.founder } else { 'missing' }); after a full quit the data is $(if ($kept -eq '') { 'kept' } else { $kept })"
    $run = (Get-ItemProperty $runKey -Name CritterOverlay -ErrorAction SilentlyContinue).CritterOverlay
    Info "startup" "the start-up entry was the itch copy's; after the Steam copy ran it is: $(if ($run) { $run } else { 'gone' })"
    Stop-App

    # --- both ---------------------------------------------------------------------
    Start-Copy $itch
    $null = Started
    $first = Running | Select-Object -First 1
    $null = $first.Handle
    $pressed = Get-Date
    $p = Start-Process $steamExe -WorkingDirectory (Split-Path $steamExe) -PassThru
    $null = $p.Handle
    $null = $first.WaitForExit(20000)
    $took = [math]::Round(((Get-Date) - $pressed).TotalSeconds, 1)
    $saved = (Get-Item "$data\economy.json").LastWriteTime -gt $pressed
    $start = Started
    $over = Log-Line "TAKE OVER"
    $crash = Log-Line "REPORT the last run"
    $kept = Data-Kept
    $only = Running
    $s = [IO.File]::Open($log, "Open", "Read", "ReadWrite"); $bytes = New-Object byte[] $s.Length; $null = $s.Read($bytes, 0, $bytes.Length); $s.Close()
    $clean = $bytes.Length -gt 0 -and $bytes -notcontains 0
    $ok = $first.HasExited -and $saved -and $over -like "*saved and quit" -and $crash -eq "" -and $start.Contains("Steam build") -and $start.EndsWith("save loaded") -and $kept -eq "" -and $clean -and $only.Count -eq 1 -and $only[0].Id -eq $p.Id
    # The other way round.
    $wide = [SteamWin]::Wide([uint32]$p.Id, 600)
    $q = Start-Process $itch -WorkingDirectory (Split-Path $itch) -PassThru
    $null = $q.Handle
    $left = $q.WaitForExit(20000)
    if (-not $left) { $q.Kill() }
    $opened = Wait-Until { [SteamWin]::Wide([uint32]$p.Id, 600) -gt $wide } 10
    Say "both" ($ok -and $left -and $opened -and -not $p.HasExited) "the itch copy running, the Steam copy started: the itch copy was gone after $took s, its save written: $saved, crash mark: $(if ($crash) { $crash } else { 'none' }); the Steam copy: $(if ($start) { $start.Substring(0, [Math]::Min(45, $start.Length)) + ' ... ' + $start.Substring($start.LastIndexOf('|') + 2) } else { 'no START line' }), the data $(if ($kept -eq '') { 'kept' } else { $kept }), its log its own: $clean; running: $($only.Count) $(if ($only) { $only[0].Path }); then the itch copy, started beside it, $(if ($left) { 'left' } else { 'stayed' }) and Settings $(if ($opened) { 'opened' } else { 'did not open' }) in the Steam copy"
    $null = Ask-ToClose
    $null = Wait-Until { (Running).Count -eq 0 } 20
    Stop-App

    # --- back ---------------------------------------------------------------------
    Start-Copy $itch
    $back = Started
    $asked = Ask-ToClose
    $closed = Wait-Until { (Running).Count -eq 0 } 20
    $kept = Data-Kept
    Say "back" ($back.EndsWith("save loaded") -and -not $back.Contains("Steam build") -and $closed -and $kept -eq "") "the itch copy again: $(if ($back) { $back.Substring(0, [Math]::Min(60, $back.Length)) + ' ... ' + $back.Substring($back.LastIndexOf('|') + 2) } else { 'no START line' }); after a full quit the data is $(if ($kept -eq '') { 'kept' } else { $kept })"
    Stop-App

    # --- left ---------------------------------------------------------------------
    # This version's itch copy: an older one's uninstaller can't know better.
    Start-Copy $steamExe
    $null = Started
    $steam = Running | Select-Object -First 1
    $code = Install $new
    $through = $steam -and (Running).Count -eq 1 -and (Running)[0].Id -eq $steam.Id
    $had = Player-Files
    $said = Uninstall-Answering 0   # OK is all there is
    $gone = Wait-Until { @(Entries).Count -eq 0 -and -not (Test-Path $itch) } 60
    Start-Sleep -Seconds 3
    $on = $steam -and (Running).Count -eq 1 -and (Running)[0].Id -eq $steam.Id
    $run = (Get-ItemProperty $runKey -Name CritterOverlay -ErrorAction SilentlyContinue).CritterOverlay
    $still = Player-Files
    $lost = @($had | Where-Object { $_ -notin $still })
    $null = Ask-ToClose
    $null = Wait-Until { (Running).Count -eq 0 } 20
    Stop-App
    Start-Copy $steamExe
    $left = Started
    $null = Ask-ToClose
    $closed = Wait-Until { (Running).Count -eq 0 } 20
    $kept = Data-Kept
    $told = $said -like "*stay on this PC*Steam*" -and $said -notlike "*YES -*"
    $ok = $code -eq 0 -and $through -and $gone -and $told -and $on -and "$run" -eq "`"$steamExe`"" -and $had.Count -ge 4 -and $lost.Count -eq 0 -and $left.Contains("Steam build") -and $left.EndsWith("save loaded") -and $closed -and $kept -eq ""
    Say "left" $ok "the itch copy of $Version $(if ($gone) { 'uninstalled' } else { 'is still installed' }), saying '$($said -replace '\s+', ' ')'; the Steam copy went on running while it was installed: $([bool]$through), and uninstalled: $([bool]$on); the start-up entry: $(if ($run) { $run } else { 'gone' }); of $($had.Count) files these are missing: $(if ($lost) { $lost -join ', ' } else { 'none' }); started again: $(if ($left) { $left.Substring($left.LastIndexOf('|') + 2) } else { 'no START line' }), the data $(if ($kept -eq '') { 'kept' } else { $kept })"
    Stop-App

    # --- own ----------------------------------------------------------------------
    Wipe
    $code = Install $new
    Stop-App
    $itch = ItchExe
    Seed
    New-ItemProperty $runKey -Name CritterOverlay -Value "`"$itch`"" -PropertyType String -Force | Out-Null
    Start-Copy $itch
    $null = Started
    $had = Player-Files
    $up = (Running).Count -eq 1 -and (Test-Path "$data\running.json")
    $said = Uninstall-Answering 7   # No
    $gone = Wait-Until { @(Entries).Count -eq 0 -and (Running).Count -eq 0 -and -not (Test-Path $itch) } 60
    $quit = -not (Test-Path "$data\running.json")   # ended by force, its mark would be there
    $run = (Get-ItemProperty $runKey -Name CritterOverlay -ErrorAction SilentlyContinue).CritterOverlay
    $still = Player-Files
    $lost = @($had | Where-Object { $_ -notin $still })
    $told = $said -like "*delete*Every copy*shares*YES -*NO  -*" -and $said -notlike "*Steam*"
    $ok = $code -eq 0 -and $up -and $gone -and $told -and $quit -and -not $run -and $had.Count -ge 3 -and $lost.Count -eq 0
    Say "own" $ok "no Steam copy here: uninstalling asked '$($said -replace '\s+', ' ')'; at No, the itch copy that was running quit by itself: $quit; uninstalled: $gone; its start-up entry: $(if ($run) { $run } else { 'gone' }); of $($had.Count) files these are missing: $(if ($lost) { $lost -join ', ' } else { 'none' })"
    Stop-App

    # --- scripts ------------------------------------------------------------------
    $dir = Join-Path $Kit "scripts"
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $dir | Out-Null
    Copy-Item "$data\settings.json", "$data\economy.json" $dir   # the tour's own copies
    $why = @(); $faults = @()
    try {
        $rep = & "$PSScriptRoot\reporting_copy.ps1" -Exe $steamExe -Out "$dir\copy"
        # What to run, and what its log must have said.
        $tries = @(
            @("fault", "_fault_on_purpose", @("--fault-test", "--seconds=6")),
            @("tour", "^TOUR (done|FAIL:)", @("--settings-tour=$dir", "--settings=$dir\settings.json", "--save=$dir\economy.json")),
            @("start", "^START Critter Overlay $([regex]::Escape($Version)) Steam build", @())
        )
        foreach ($r in $tries) {
            Start-Copy $rep $r[2]
            if ($r[0] -eq "start") { $null = Started; $null = Ask-ToClose }
            if (-not (Wait-Until { (Running).Count -eq 0 } 360)) { $why += "$($r[0]) did not end"; Stop-App }
            if (@(Select-String -Path $log -Pattern $r[1] -ErrorAction SilentlyContinue).Count -eq 0) { $why += "$($r[0]) never said '$($r[1])'" }
            $faults += Script-Errors $log | Where-Object { $_ -notmatch "_fault_on_purpose" } | ForEach-Object { "$($r[0]): $_" }
        }
    } catch { $why += "$_" }
    Stop-App
    Remove-Item -Recurse -Force "$dir\copy" -ErrorAction SilentlyContinue   # 240 MB
    $kinds = @($faults | Group-Object | ForEach-Object { "$($_.Name)$(if ($_.Count -gt 1) { " ($($_.Count) times)" })" })
    Say "scripts" ($why.Count -eq 0 -and $kinds.Count -eq 0) "the Steam folder's files on Godot's own debug engine: $(if ($kinds.Count -eq 0) { 'no script error' } else { "$($kinds.Count) script errors: $($kinds -join '; ')" })$(if ($why.Count -gt 0) { '; ' + ($why -join '; ') } else { ', and the one made on purpose was seen' })"

    # --- tour ---------------------------------------------------------------------
    if ($Tour) {
        # The tour minimises and restores Settings and the Studio itself, with
        # no click to bring them forward, so any other window that is open
        # stays in front of them and hides what is drawn. Seen 2026-12-23
        # with this script's own console, then with a File Explorer window an
        # earlier run had left open. Those windows are not part of the test:
        # they all go to the taskbar first.
        (New-Object -ComObject Shell.Application).MinimizeAll()
        $null = [SteamWin]::ShowWindow([SteamWin]::GetConsoleWindow(), 6)   # SW_MINIMIZE
        Start-Sleep -Seconds 2
        $tourDir = Join-Path $Kit "tour"
        Remove-Item -Recurse -Force $tourDir, "$Kit\tour-economy.json*", "$Kit\tour.log", "$Kit\tour.err" -ErrorAction SilentlyContinue
        New-Item -ItemType Directory -Force $tourDir | Out-Null
        '{"system": {"onboarded": true}, "sound": {"pops": false, "volume": 0}}' | Out-File "$Kit\tour-settings.json" -Encoding ascii
        $p = Start-Process $steamExe -WorkingDirectory (Split-Path $steamExe) -ArgumentList "--", "--settings-tour=$tourDir", "--settings=$Kit\tour-settings.json", "--save=$Kit\tour-economy.json" `
            -RedirectStandardOutput "$Kit\tour.log" -RedirectStandardError "$Kit\tour.err" -PassThru
        $null = $p.Handle
        $done = $p.WaitForExit(6 * 60 * 1000)
        if (-not $done) { $p.Kill() }
        $out = @(Get-Content "$Kit\tour.log", "$Kit\tour.err" -ErrorAction SilentlyContinue)
        $bad = @($out | Where-Object { $_ -match "TOUR FAIL|Can't save" })
        $seen = @($out | Where-Object { $_ -match "^TOUR ok" }).Count
        $finished = @($out | Where-Object { $_ -match "^TOUR done" }).Count -gt 0
        Say "tour" ($done -and $finished -and $bad.Count -eq 0 -and $seen -ge 10) "$seen windows on the screen as drawn, $(@(Get-ChildItem "$tourDir\*.png" -ErrorAction SilentlyContinue).Count) pictures in $tourDir$(if (-not $done) { '; it did not finish in 6 minutes' })$(if ($bad.Count -gt 0) { '; ' + $bad[0] })"
        Stop-App
    }
} catch {
    Say "script" $false "$_"
} finally {
    Wipe   # nothing left installed, also when a row above stopped the script
}

$(if ($script:failed.Count -eq 0) { "STEAM CHECK PASS" } else { "STEAM CHECK FAIL: " + ($script:failed -join ", ") }) | Add-Content $results
