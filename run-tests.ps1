# run-tests.ps1 - runs the v3 headless tests (godot\*_test.gd), as CI does.
#
#   .\run-tests.ps1            # every test but native_test.gd
#   .\run-tests.ps1 -Native    # native_test.gd too (needs the native DLL built)
#
# A test passes when Godot exits 0 and prints no SCRIPT ERROR or Parse Error.
# One that has nothing here to test prints NOTHING CHECKED and is shown as
# SKIP, not as a pass (drawn_test.gd without the new drawings, which are not
# in git yet).
# A test script that does not compile never quits, so each one has a time
# limit. Godot is found as in build-v3.ps1: GODOT, or godot_console / godot
# on PATH.
#
# One run at a time on a machine. The tests keep their scratch files in fixed
# folders under the app's data folder (user://customs_test and so on), so two
# runs at once, from two checkouts, delete each other's files and one of them
# hangs: on 2026-12-06 that stalled a release at its test step. A second run
# waits for the first to finish.
#
# Each test writes Godot's own log beside its output here, not in the app's
# data folder. Godot keeps five logs there, and every start throws the oldest
# away and starts godot.log again from empty. So one run of the tests threw
# away every log the installed app had written on this PC, and cut the top
# off the log of a copy that was running (found 2026-12-10, looking for the
# log of a fault the developer had seen that morning). The build's own Godot
# runs (import, export) write no log there.

param(
    [switch]$Native,
    [int]$TimeoutSec = 300
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

$godot = $env:GODOT
if (-not ($godot -and (Test-Path $godot))) {
    $c = Get-Command godot_console, godot -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $c) { throw "Cannot find Godot. Put godot_console on PATH or set GODOT." }
    $godot = $c.Source
}

$tests = Get-ChildItem "$Root\godot" -Filter *_test.gd | Where-Object { $Native -or $_.Name -ne "native_test.gd" }
if (-not $tests) { throw "No tests found in godot\" }

$lock = [Threading.Mutex]::new($false, "CritterOverlayTests")
$held = $false
try {
    try { $held = $lock.WaitOne(0) } catch [Threading.AbandonedMutexException] { $held = $true }
    if (-not $held) {
        Write-Host "Another test run is going on this machine; waiting for it to finish..." -ForegroundColor Yellow
        try { $held = $lock.WaitOne([TimeSpan]::FromMinutes(45)) } catch [Threading.AbandonedMutexException] { $held = $true }
        if (-not $held) { throw "Another test run has held the lock for 45 minutes." }
    }

$failed = @()
$skipped = @()
foreach ($t in $tests) {
    $log = Join-Path ([IO.Path]::GetTempPath()) "critter-$($t.BaseName).log"
    $p = Start-Process $godot -ArgumentList "--headless", "--path", "`"$Root\godot`"", "--log-file", "`"$log.godot`"", "--script", "res://$($t.Name)" `
        -RedirectStandardOutput $log -RedirectStandardError "$log.err" -NoNewWindow -PassThru
    $null = $p.Handle   # without this, ExitCode is empty once the process has gone
    $finished = $p.WaitForExit($TimeoutSec * 1000)
    if (-not $finished) { $p.Kill() }
    $out = (@(Get-Content $log, "$log.err" -ErrorAction SilentlyContinue) -join "`n")
    $why = if (-not $finished) { "did not finish in $TimeoutSec s" }
        elseif ($p.ExitCode -ne 0) { "exit code $($p.ExitCode)" }
        elseif ($out -match "SCRIPT ERROR|Parse Error") { "script error" }
        else { "" }
    $summary = ($out -split "`n" | Where-Object { $_ -match "checks" } | Select-Object -Last 1)
    if ($why -eq "" -and $out -match "NOTHING CHECKED") {
        Write-Host "SKIP  $($t.Name)  $summary" -ForegroundColor Yellow
        $skipped += $t.Name
    } elseif ($why -eq "") {
        Write-Host "PASS  $($t.Name)  $summary" -ForegroundColor Green
    } else {
        Write-Host "FAIL  $($t.Name)  ($why)" -ForegroundColor Red
        Write-Host $out
        if ($env:GITHUB_ACTIONS) { Write-Host "::error file=godot/$($t.Name)::$($t.Name) failed: $why" }
        $failed += $t.Name
    }
}

} finally {
    # Before `exit`: called from another script (release.ps1), this one's
    # process lives on, and would keep the lock.
    if ($held) { $lock.ReleaseMutex() }
    $lock.Dispose()
}

if ($failed) {
    Write-Host ""
    Write-Host "$($failed.Count) of $($tests.Count) failed: $($failed -join ', ')" -ForegroundColor Red
    exit 1
}
Write-Host ""
Write-Host "All $($tests.Count - $skipped.Count) passed." -ForegroundColor Green
if ($skipped) { Write-Host "Nothing checked by: $($skipped -join ', ')" -ForegroundColor Yellow }
exit 0
