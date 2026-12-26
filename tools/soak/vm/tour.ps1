# On the test VM: a settings or welcome tour into C:\soak\<Name>, on the desktop.
#   tour.ps1 -Name p4t -Kind settings -Settings C:\soak\qdark.json
#   tour.ps1 -Name rc -Exe C:\soak\rc\CritterOverlay.exe     # an exported build
#                      (a player build reports no script error: give it the
#                      exe reporting_copy.ps1 makes of one to see them)
#
# The settings tour also checks each window is on the screen as it was drawn
# (main.gd _tour_on_screen), and presses Minimise and Maximise. PASS needs
# "TOUR done" as the log's last TOUR line, no TOUR FAIL and no script error.
# The exit code is 0 for PASS and 1 for FAIL: the app's own is always 0.
param([Parameter(Mandatory)][string]$Name, [ValidateSet("settings", "welcome")][string]$Kind = "settings", [string]$Settings = "C:\soak\q3e.json", [string]$Exe = "")
$dir = "C:\soak\$Name"
Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $dir | Out-Null
$run = if ($Exe -ne "") { "`"$Exe`"" } else { "C:\tools\godot\godot.exe --path godot" }
$cmd = "$run -- --$Kind-tour=$dir --settings=$Settings --save=C:\soak\e-$Name.json"
& powershell -NoProfile -ExecutionPolicy Bypass -File C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name $Name -TimeoutMin 8 -Command $cmd
$log = "C:\soak\$Name.log"
$bad = @(Select-String -Path $log -Pattern "SCRIPT ERROR", "TOUR FAIL", "Can't save")
$bad | Select-Object -First 8 | ForEach-Object Line
$done = @(Select-String -Path $log -Pattern "^TOUR done")
"{0} windows checked on screen, {1} pictures" -f @(Select-String -Path $log -Pattern "^TOUR ok").Count, (Get-ChildItem "$dir\*.png").Count
if ($bad.Count -eq 0 -and $done.Count -gt 0) { "TOUR PASS"; exit 0 }
"TOUR FAIL (see $log)"
exit 1
