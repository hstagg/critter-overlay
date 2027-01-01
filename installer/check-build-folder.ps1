# check-build-folder.ps1 <folder> - stops a build whose files installer-v3.iss
# would not install, or would leave behind.
#
# The installer takes files only, not folders, and its uninstaller removes the
# game's files by the names under [UninstallDelete]. So the folder may hold no
# subfolder and no file without such a line, or players would get a game with a
# piece missing, or keep a file after an uninstall. The same goes for a file that
# [Files] adds from elsewhere. build-v3.ps1 runs this before it makes the
# installer, and the Tests workflow with its stand-ins.

param([Parameter(Mandatory)][string]$Folder)

$ErrorActionPreference = "Stop"
$iss = Get-Content "$PSScriptRoot\installer-v3.iss" -Raw
$exe = [regex]::Match($iss, '#define MyAppExeName "(.+?)"').Groups[1].Value
$section = [regex]::Match($iss, '(?ms)^\[UninstallDelete\](.+?)^\[').Value
$removed = @([regex]::Matches($section, '(?m)^Type: files; Name: "\{app\}\\(.+?)"') | ForEach-Object { $_.Groups[1].Value.Replace("{#MyAppExeName}", $exe) })
$added = @([regex]::Matches($iss, '(?m)^Source: "(.+?)"; DestDir: "\{app\}\\new"') | ForEach-Object { Split-Path $_.Groups[1].Value -Leaf } | Where-Object { $_ -ne "*" })
if (-not $exe -or -not $removed -or -not $added) { throw "check-build-folder.ps1 cannot read installer-v3.iss any more: they have to be changed together." }

$have = @(Get-ChildItem $Folder -Force)
if ($exe -notin $have.Name) { throw "$Folder does not hold $exe." }
$dirs = @($have | Where-Object PSIsContainer)
if ($dirs) { throw "The installer takes no folders, so the game would be missing: $($dirs.Name -join ', ')" }
$left = @(@($have.Name) + $added | Where-Object { $f = $_; -not ($removed | Where-Object { $f -like $_ }) })
if ($left) { throw "An uninstall would leave behind: $($left -join ', '). Give it a line under [UninstallDelete] in installer-v3.iss." }
