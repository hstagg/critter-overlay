# build-v3.ps1 - builds the Critter Overlay v3 installer from the Godot project.
#
#   .\build-v3.ps1                  # version 3.0.0
#   .\build-v3.ps1 -Version 3.0.1
#   .\build-v3.ps1 -Admin           # the developer's build, with the Admin page
#   .\build-v3.ps1 -Steam           # the Steam build: a folder, no installer
#
# Steps: native DLL (release) -> Godot export -> exe icon and version
# (rcedit) -> Inno Setup installer in installer\output\ (or, with -Steam,
# the finished folder build-steam\).
#
# Needs, found on PATH or given by environment variable:
#   godot or godot_console        GODOT    (Godot 4.7 with its export templates)
#   rcedit-x64.exe                RCEDIT
#   Inno Setup 6 (ISCC.exe)       ISCC     (default install paths are searched)
#   SCons for the native DLL      SCONS_PYTHON (a python with scons), and
#                                 godot-cpp beside this repo (see native\README.md)
# -SkipNative uses the DLL already in godot\bin, if it was built from the
# source that is in native\ now.
# -Admin exports the "Windows Admin" preset (feature tag "admin", with
# admin.gd and gui/admin_page.gd) to build-admin\ and names the installer
# CritterOverlaySetup-<version>-admin.exe. Never ship it: the player preset
# ("Windows Desktop") leaves the Admin page out entirely.
# -Steam exports the "Windows Steam" preset (feature tag "steam": the full
# edition, and no self-updater, since Steam updates it) to build-steam\ and
# stops there: that folder is what a Steam depot uploads (exe, native DLL,
# THIRD-PARTY-NOTICES.txt). No installer, so nothing of installer-v3.iss
# runs; docs\steam-build-plan.md says what each of its jobs became. It
# refuses a folder that carries the Admin page or anything else.

param(
    [string]$Version = "3.0.0",
    [switch]$SkipNative,
    [switch]$Admin,
    [switch]$Steam
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

function Step([string]$m) { Write-Host ""; Write-Host $m -ForegroundColor Cyan }
function Find([string]$envName, [string[]]$names, [string[]]$paths) {
    $v = [Environment]::GetEnvironmentVariable($envName)
    if ($v -and (Test-Path $v)) { return $v }
    foreach ($n in $names) { $c = Get-Command $n -ErrorAction SilentlyContinue; if ($c) { return $c.Source } }
    foreach ($p in $paths) { if (Test-Path $p) { return $p } }
    throw "Cannot find $($names[0]). Put it on PATH or set $envName."
}

if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "Version must look like 3.0.0" }
if ($Admin -and $Steam) { throw "-Admin and -Steam are two different builds: pick one." }

$godot = Find "GODOT" @("godot_console", "godot") @()
$rcedit = Find "RCEDIT" @("rcedit-x64.exe", "rcedit") @("$Root\..\tools\rcedit-x64.exe")
$iscc = if ($Steam) { "" } else { Find "ISCC" @("ISCC.exe") @("C:\Program Files (x86)\Inno Setup 6\ISCC.exe", "C:\Program Files\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") }

# The version shown in the app (main.gd VERSION) must match.
$main = Get-Content "$Root\godot\main.gd" -Raw
if ($main -notmatch "const VERSION := `"$([regex]::Escape($Version))`"") {
    throw "godot\main.gd VERSION is not $Version. Update it first."
}

if (-not $SkipNative) {
    Step "[1/4] Native DLL (release)"
    $py = if ($env:SCONS_PYTHON) { $env:SCONS_PYTHON } else { "python" }
    Push-Location "$Root\native"
    & $py -m SCons custom_api_file=extension_api.json target=template_release
    if ($LASTEXITCODE -ne 0) { Pop-Location; throw "native build failed" }
    Pop-Location
}
$dll = "$Root\godot\bin\critter_native.windows.template_release.x86_64.dll"
if (-not (Test-Path $dll)) {
    throw "The release native DLL is missing; build it (drop -SkipNative)."
}
# The game does without whatever an old DLL has not got and says nothing, so an
# old one is refused here. The DLL carries a mark of its source (native\SConstruct,
# which works it out the same way; line endings don't count).
$names = [string[]](Get-ChildItem "$Root\native\src" -File | Where-Object { $_.Extension -in ".cpp", ".h" } | ForEach-Object { $_.Name })
[Array]::Sort($names, [StringComparer]::Ordinal)
$latin = [Text.Encoding]::GetEncoding(28591)   # a byte a character, whatever the bytes are
$text = (@("SConstruct") + ($names | ForEach-Object { "src\$_" }) | ForEach-Object { $latin.GetString([IO.File]::ReadAllBytes("$Root\native\$_")) }) -join ""
$hash = [Security.Cryptography.SHA256]::Create().ComputeHash($latin.GetBytes($text.Replace("`r", "")))
$mark = "critter-native-source:" + [BitConverter]::ToString($hash).Replace("-", "").ToLower()
if (-not $latin.GetString([IO.File]::ReadAllBytes($dll)).Contains($mark)) {
    throw "The native DLL in godot\bin was not built from the source in native\, so what changed there would be missing from the game. Build it afresh (drop -SkipNative)."
}

Step "[2/4] Godot export"
# The folder players' saves are in. Tests move theirs (godot\user_folder.gd), and a build must never pick that up.
if ((Get-Content "$Root\godot\project.godot" -Raw) -notmatch 'custom_user_dir_name="Critter Overlay"\r?\n') { throw "project.godot does not keep saves in the usual folder (custom_user_dir_name)" }
# The game reads its SVG art as text (it rasterises at its own scale), so the
# export must carry the files themselves, not Godot's imported textures.
# Written byte for byte as committed (LF, as Godot writes them), so a build
# leaves the tree clean.
Get-ChildItem "$Root\godot\art" -Recurse -Filter *.svg | ForEach-Object {
    [IO.File]::WriteAllText("$($_.FullName).import", "[remap]`n`nimporter=`"keep`"`n`n")
}
& $godot --headless --path "$Root\godot" --import

$preset = if ($Admin) { "Windows Admin" } elseif ($Steam) { "Windows Steam" } else { "Windows Desktop" }
$out = if ($Admin) { "$Root\build-admin" } elseif ($Steam) { "$Root\build-steam" } else { "$Root\build" }
if (Test-Path $out) { Remove-Item "$out\*" -Recurse -Force }
New-Item -ItemType Directory -Force $out | Out-Null
& $godot --headless --path "$Root\godot" --export-release $preset "$out\CritterOverlay.exe"
if (-not (Test-Path "$out\CritterOverlay.exe")) { throw "export failed" }

Step "[3/4] Icon and version"
& $rcedit "$out\CritterOverlay.exe" --set-icon "$Root\godot\icon.ico" `
    --set-file-version "$Version.0" --set-product-version "$Version.0" `
    --set-version-string "ProductName" "Critter Overlay" `
    --set-version-string "FileDescription" "Critter Overlay" `
    --set-version-string "CompanyName" "Critter Overlay" --set-version-string "LegalCopyright" "Copyright (c) 2026 Critter Overlay"
if ($LASTEXITCODE -ne 0) { throw "rcedit failed" }

if ($Steam) {
    Step "[4/4] Steam folder"
    # What the installer added beside the export, the Steam folder gets too.
    Copy-Item "$Root\THIRD-PARTY-NOTICES.txt" $out
    # Exactly these files: a debug DLL, a .pdb or a stray file never goes to Steam.
    $want = @("CritterOverlay.exe", "critter_native.windows.template_release.x86_64.dll", "THIRD-PARTY-NOTICES.txt")
    $have = @(Get-ChildItem $out -Recurse -File | ForEach-Object { $_.FullName.Substring($out.Length + 1) })
    $odd = @($have | Where-Object { $_ -notin $want }) + @($want | Where-Object { $_ -notin $have } | ForEach-Object { "missing $_" })
    if ($odd) { throw "build-steam holds the wrong files: $($odd -join ', ')" }
    # The Admin page's two scripts, as the export names them (as release.ps1 checks the player exe).
    $exe = [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes("$out\CritterOverlay.exe"))
    $found = @("admin.gdc", "admin_page.gdc", "res://admin.gd", "res://gui/admin_page.gd", "critters/drawn", "_drawn.gd", "art/drawn/", "critters/kit/fixtures.gd") | Where-Object { $exe.Contains($_) }
    if ($found) { throw "The Steam exe carries the Admin page ($($found -join ', ')). Check the 'Windows Steam' export preset's exclude filter." }
    $stamped = (Get-Item "$out\CritterOverlay.exe").VersionInfo.ProductVersion
    if ($stamped -ne "$Version.0") { throw "The Steam exe is stamped '$stamped', not $Version.0." }
    Write-Host ""
    Write-Host "Built build-steam\ (Steam $Version, no Admin page): the folder a Steam depot uploads." -ForegroundColor Green
    return
}

Step "[4/4] Installer"
& "$Root\installer\check-build-folder.ps1" $out
Push-Location "$Root\installer"
$setup = if ($Admin) { "CritterOverlaySetup-$Version-admin" } else { "CritterOverlaySetup-$Version" }
& $iscc "/DMyAppVersion=$Version" "/DBuildDir=$out" "/F$setup" "installer-v3.iss"
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "Inno Setup failed" }
Pop-Location

Write-Host ""
Write-Host "Built installer\output\$setup.exe" -ForegroundColor Green
