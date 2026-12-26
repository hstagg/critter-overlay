# release.ps1 - Full release pipeline for Critter Overlay (v3, the Godot build)
#
# Runs the tests, bumps the version, builds the player installer, tries the
# installer on the test VM, and only then commits, pushes, creates the GitHub
# release and uploads to itch.io, in one command. build-v3.ps1 handles the
# native DLL, Godot export, exe version stamp and Inno Setup step; this
# script owns everything around it.
#
# Usage:
#   .\release.ps1 -Version 3.0.1 -Title "fix startup mutex lockout"
#   .\release.ps1 -Version 3.1.0 -Title "critter sharing" -NotesFile release-notes-v3.1.md
#   .\release.ps1 -Version 3.0.1 -Title "..." -SkipNative    # reuse the DLL in godot\bin
#
# Prerequisites (build-v3.ps1 finds them on PATH, by env var, or in the
# usual places): Godot 4.7 with export templates (GODOT), rcedit (RCEDIT),
# Inno Setup 6 (ISCC), SCons for the native DLL unless -SkipNative, the gh
# CLI, authenticated, SSH to the test VM (-Vm, tools\soak\vm\README.md), and
# butler for itch.io (BUTLER, on PATH, or ..\tools\butler\butler.exe) with
# BUTLER_API_KEY set or a butler login.
#
# Nothing is published that has not run. Until 3.3.3 this script built an
# installer and released it unopened, and every release up to 3.3.2 went out
# with a Settings window that died when minimised. Now:
#   [3] the headless tests (run-tests.ps1) must pass;
#   [6] the built installer must pass tools\soak\vm\release_check.ps1 on the
#       test VM: the previous release, with a player's data, updates itself
#       to it; it starts, refuses a second copy, quits and keeps its saves;
#       the settings tour finds every window on the screen as drawn; no
#       script error in its files; and a fresh install starts.
# -SkipVmCheck leaves [6] out, for when the VM cannot be reached and the
# release cannot wait: say so in the release notes and run the check after.
# -SkipItch releases on GitHub only.
#
# Always the player build: the Admin page (build-v3.ps1 -Admin) is never
# released, and step [5] refuses an installer whose exe carries it. A failed
# build or check undoes the version bump; after the release, step [8] checks
# GitHub gave the asset the sha256 digest the updater needs.

param(
    [Parameter(Mandatory=$true)]
    [string]$Version,

    [Parameter(Mandatory=$true)]
    [string]$Title,

    [string]$NotesFile = "",

    [switch]$SkipNative,

    [switch]$SkipVmCheck,

    [switch]$SkipItch,

    [string]$Vm = "critter-vm"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

function Step([string]$msg) {
    Write-Host ""
    Write-Host $msg -ForegroundColor Cyan
}

function Ok([string]$msg)   { Write-Host "  $msg" -ForegroundColor Green }
function Fail([string]$msg) { Write-Host "  $msg" -ForegroundColor Red; exit 1 }

$bumped = @("godot\main.gd", "godot\export_presets.cfg")
function Undo-Bump {
    # A failed build leaves the tree as it was, so the next try starts clean.
    git checkout -- @bumped
    Write-Host "  Version bump undone." -ForegroundColor Yellow
}

# ---------------------------------------------------------------------------
# [0] Validate inputs
# ---------------------------------------------------------------------------

Step "[0] Validating inputs..."

if ($Version -notmatch '^\d+\.\d+\.\d+$') {
    Fail "Version must be X.Y.Z (e.g. 3.0.1). Got: $Version"
}

Ok "Version : $Version"
Ok "Title   : $Title"
if ($NotesFile) {
    if (-not (Test-Path $NotesFile)) { Fail "NotesFile not found: $NotesFile" }
    Ok "Notes   : $NotesFile"
} else {
    Ok "Notes   : auto-generated from commits"
}

# ---------------------------------------------------------------------------
# [1] Prerequisites (build-v3.ps1 finds the build tools itself)
# ---------------------------------------------------------------------------

Step "[1] Checking prerequisites..."

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Fail "gh CLI not found. Install with: winget install GitHub.cli"
}
$ghStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) { Fail "gh is not authenticated. Run: gh auth login" }
Ok "gh authenticated"

git fetch --tags --quiet origin
if (git tag --list "v$Version") { Fail "Tag v$Version already exists." }
Ok "v$Version is a new tag"

# The release players have now: the VM check updates from it.
$previous = "$(gh release view --repo hstagg/critter-overlay --json tagName --jq .tagName)".Trim().TrimStart("v")
if ($previous -notmatch '^\d+\.\d+\.\d+$') { Fail "Could not read the newest release's version from GitHub (got '$previous')." }
Ok "Players have $previous"

$ssh = @("-o", "LogLevel=ERROR", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30")
if ($SkipVmCheck) {
    Write-Host "  -SkipVmCheck: the installer will NOT be tried before it is published." -ForegroundColor Yellow
} else {
    $who = "$(ssh @ssh $Vm 'echo $env:USERNAME')".Trim()
    if ($LASTEXITCODE -ne 0 -or $who -ne "tester") {
        Fail "Cannot reach the test VM as its tester account (ssh $Vm; got '$who'). Start it, or pass -SkipVmCheck to release untried."
    }
    Ok "Test VM reachable ($Vm)"
}

$butler = $null
if (-not $SkipItch) {
    $butler = @($env:BUTLER, (Get-Command butler -ErrorAction SilentlyContinue).Source, "$ProjectRoot\..\tools\butler\butler.exe") |
        Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    if (-not $butler) { Fail "butler not found (set BUTLER, or put it on PATH). Pass -SkipItch to release on GitHub only." }
    if (-not $env:BUTLER_API_KEY -and -not (Test-Path "$env:USERPROFILE\.config\itch\butler_creds")) {
        Fail "butler has no login: set BUTLER_API_KEY, or run 'butler login'. Pass -SkipItch to release on GitHub only."
    }
    Ok "butler ready for itch.io"
}

# ---------------------------------------------------------------------------
# [2] Git working tree must be clean
# ---------------------------------------------------------------------------

Step "[2] Checking git state..."

Set-Location $ProjectRoot
$dirty = git status --porcelain
if ($dirty) {
    Write-Host ""
    Write-Host $dirty
    Fail "Working tree is not clean. Commit or stash changes before releasing."
}
Ok "Working tree clean"

$currentBranch = git rev-parse --abbrev-ref HEAD
if ($currentBranch -ne "main") {
    Fail "Not on main branch (currently on '$currentBranch'). Releases must ship from main."
}
Ok "On main"

# ---------------------------------------------------------------------------
# [3] The headless tests
# ---------------------------------------------------------------------------

Step "[3] Running the headless tests (run-tests.ps1)..."

& "$ProjectRoot\run-tests.ps1"
if ($LASTEXITCODE -ne 0) { Fail "The headless tests fail. Run .\run-tests.ps1 to see why." }
Ok "Tests pass"

# ---------------------------------------------------------------------------
# [4] Bump version files
# ---------------------------------------------------------------------------

Step "[4] Bumping version files to $Version..."

# godot/main.gd: the version the app shows and compares for updates
$mainGd = Join-Path $ProjectRoot "godot\main.gd"
$text = [IO.File]::ReadAllText($mainGd)
$text = $text -replace 'const VERSION := "[^"]*"', "const VERSION := `"$Version`""
[IO.File]::WriteAllText($mainGd, $text)
Ok "godot/main.gd -> $Version"

# godot/export_presets.cfg: the exe's file and product version (both presets)
$presets = Join-Path $ProjectRoot "godot\export_presets.cfg"
$text = [IO.File]::ReadAllText($presets)
$text = $text -replace 'application/file_version="[^"]*"', "application/file_version=`"$Version.0`""
$text = $text -replace 'application/product_version="[^"]*"', "application/product_version=`"$Version.0`""
[IO.File]::WriteAllText($presets, $text)
Ok "godot/export_presets.cfg -> $Version.0"

# ---------------------------------------------------------------------------
# [5] Build (the player build, never -Admin)
# ---------------------------------------------------------------------------

Step "[5] Building installer (build-v3.ps1 -Version $Version)..."

try {
    if ($SkipNative) {
        & "$ProjectRoot\build-v3.ps1" -Version $Version -SkipNative
    } else {
        & "$ProjectRoot\build-v3.ps1" -Version $Version
    }
} catch {
    Undo-Bump
    Fail "Build failed: $_"
}

$installerPath = Join-Path $ProjectRoot "installer\output\CritterOverlaySetup-$Version.exe"
if (-not (Test-Path $installerPath)) {
    Undo-Bump
    Fail "Installer not found at expected path: $installerPath"
}
# The Admin page's two scripts, as the export names them (compiled to .gdc).
$exe = [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes((Join-Path $ProjectRoot "build\CritterOverlay.exe")))
$found = @("admin.gdc", "admin_page.gdc", "res://admin.gd", "res://gui/admin_page.gd", "gui/book_cards", "gui/book_ticks", "critters/drawn", "_drawn.gd", "art/drawn/", "critters/kit/fixtures.gd") | Where-Object { $exe.Contains($_) }
if ($found) {
    Undo-Bump
    Fail "The built exe carries the Admin page ($($found -join ', ')). Check the 'Windows Desktop' export preset's exclude filter."
}
$extra = git status --porcelain | Where-Object { $_ -notmatch 'godot/(main\.gd|export_presets\.cfg)$' }
if ($extra) {
    Write-Host ($extra -join "`n")
    Undo-Bump
    Fail "The build changed files besides the version bump."
}
Ok "Installer ready, no Admin page: $installerPath"

# ---------------------------------------------------------------------------
# [6] Try the installer on the test VM (tools\soak\vm\release_check.ps1)
# ---------------------------------------------------------------------------

Step "[6] Trying the installer on the test VM (about ten minutes)..."

if ($SkipVmCheck) {
    Write-Host "  SKIPPED (-SkipVmCheck). Nothing has started this installer." -ForegroundColor Yellow
} else {
    # The results file is cleared first: a run that never starts must not
    # leave an older PASS to be read.
    ssh @ssh $Vm 'New-Item -ItemType Directory -Force C:\soak\release-check | Out-Null; Remove-Item C:\soak\release-check\results.txt -ErrorAction SilentlyContinue'
    scp @ssh -q $installerPath "$ProjectRoot\tools\soak\vm\release_check.ps1" "$ProjectRoot\tools\soak\vm\reporting_copy.ps1" "${Vm}:C:/soak/release-check/"
    if ($LASTEXITCODE -ne 0) {
        Undo-Bump
        Fail "Could not copy the installer to the test VM."
    }
    ssh @ssh $Vm "C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name release-check -TimeoutMin 30 -Command 'powershell -NoProfile -ExecutionPolicy Bypass -File C:\soak\release-check\release_check.ps1 -Version $Version -From $previous'" | Out-Null
    $rows = @(ssh @ssh $Vm 'Get-Content C:\soak\release-check\results.txt')
    $rows | ForEach-Object { Write-Host "  $_" }
    if ($rows.Count -lt 2 -or $rows[0] -notlike "release check of $Version,*" -or $rows[-1] -ne "RELEASE CHECK PASS") {
        Undo-Bump
        Fail "The installer did not pass on the test VM, so nothing was published. Details: C:\soak\release-check on the VM."
    }
    Ok "The installer passed on the test VM"
}

# ---------------------------------------------------------------------------
# [7] Commit and push
# ---------------------------------------------------------------------------

Step "[7] Committing version bump..."

git add godot\main.gd godot\export_presets.cfg
git diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
    # The version files already said $Version (the first release of a line).
    Ok "Version files already at ${Version}: nothing to commit"
} else {
    git commit -m "release: v$Version - $Title"
    if ($LASTEXITCODE -ne 0) { Fail "git commit failed." }
    Ok "Committed"
}

git push origin main
if ($LASTEXITCODE -ne 0) { Fail "git push failed." }
Ok "Pushed to main"

# ---------------------------------------------------------------------------
# [8] GitHub release
# ---------------------------------------------------------------------------

Step "[8] Creating GitHub release v$Version..."

$releaseArgs = @(
    "release", "create", "v$Version",
    $installerPath,
    "--title", "v$Version - $Title"
)

if ($NotesFile) {
    $releaseArgs += @("--notes-file", $NotesFile)
} else {
    $releaseArgs += "--generate-notes"
}

& gh @releaseArgs
if ($LASTEXITCODE -ne 0) { Fail "gh release create failed." }

# The one-click updater (godot/updater.gd) needs the asset under this exact
# name, with a sha256 digest from GitHub. Without them every installed copy
# falls back to "download it yourself".
$asset = (gh api "repos/hstagg/critter-overlay/releases/tags/v$Version" | ConvertFrom-Json).assets |
    Where-Object { $_.name -eq "CritterOverlaySetup-$Version.exe" }
if (-not $asset -or $asset.size -le 0 -or "$($asset.digest)" -notlike "sha256:*") {
    Fail "Released, but the asset has no sha256 digest or the wrong name: one-click updates will not offer it."
}
Ok "Asset $($asset.name), $($asset.size) bytes, $($asset.digest)"

# ---------------------------------------------------------------------------
# [9] itch.io (the same installer, so the store page never falls behind)
# ---------------------------------------------------------------------------

Step "[9] Uploading to itch.io..."

if ($SkipItch) {
    Write-Host "  SKIPPED (-SkipItch). itch.io still has the older version." -ForegroundColor Yellow
} else {
    & $butler push $installerPath "critteroverlay/critter-overlay:windows" --userversion $Version
    if ($LASTEXITCODE -ne 0) {
        Fail "Released on GitHub, but the itch.io upload failed. Run it again by hand: butler push `"$installerPath`" critteroverlay/critter-overlay:windows --userversion $Version"
    }
    Ok "itch.io has $Version"
}

# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------

Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host "  RELEASED v$Version" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  https://github.com/hstagg/critter-overlay/releases/tag/v$Version" -ForegroundColor Green
Write-Host ""
if ($SkipVmCheck) {
    Write-Host "Next: this installer was released untried. Run tools\soak\vm\release_check.ps1 on the test VM." -ForegroundColor Yellow
    Write-Host ""
}
