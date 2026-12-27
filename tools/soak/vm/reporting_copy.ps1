# The game players have, run by an engine that says when a script goes wrong.
#
#   $exe = & .\reporting_copy.ps1 -Exe "C:\...\CritterOverlay.exe" -Out C:\soak\release-check\reporting
#
# A player build never writes "SCRIPT ERROR". It runs on Godot's release
# engine, and the part that reports a script error is not in that one at all
# (gdscript_vm.cpp, under DEBUG_ENABLED): a fault leaves no line, in the log or
# anywhere, and the game usually goes on to the next line. So a check that looked for
# the words in an installed build's log passed whatever the scripts did (every
# release up to 3.5.0).
#
# This makes a folder with three files, and gives back its exe:
#   CritterOverlay.exe   Godot's debug engine: the export template of the
#                        version the game was exported with
#   CritterOverlay.pck   the installed exe, renamed. The game's files sit at
#                        its end, and Godot reads them from there: the same
#                        bytes players have, not a second export
#   the native DLL       the installed one, under the name the debug engine
#                        asks for (critter_native.gdextension)
#
# It is not what players run: a fault ends its function there, where a player
# build usually carries on. So it adds to the checks on the installed app, and takes
# the place of none.
param([Parameter(Mandatory)][string]$Exe, [Parameter(Mandatory)][string]$Out, [string]$Godot = "4.7.2.stable")
$ErrorActionPreference = "Stop"
$engine = Join-Path $env:APPDATA "Godot\export_templates\$Godot\windows_debug_x86_64.exe"
if (-not (Test-Path $engine)) { throw "no debug engine at ${engine}: vm-setup.ps1 installs it with the export templates" }
if (Test-Path $Out) { Remove-Item "$Out\*" -Recurse -Force }
New-Item -ItemType Directory -Force $Out | Out-Null
Copy-Item $engine "$Out\CritterOverlay.exe"
Copy-Item $Exe "$Out\CritterOverlay.pck"
$dll = @(Get-ChildItem (Split-Path $Exe) -Filter "critter_native.*.dll")
if ($dll.Count -ne 1) { throw "expected one native DLL beside $Exe, found $($dll.Count)" }
Copy-Item $dll[0].FullName (Join-Path $Out $dll[0].Name.Replace("template_release", "template_debug"))
"$Out\CritterOverlay.exe"
