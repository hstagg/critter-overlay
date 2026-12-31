# Windows test VM

A Windows 11 VM on a spare Linux box (KVM), for soak and stress runs that
would otherwise tie up a working PC. Reached over SSH through the host.

## What it is good for, and what not

Good for: long soaks (8 to 24 h), leaks (working set, GDI and USER objects,
Godot object counts), script errors, behaviour logic and anomalies, exit
codes. Not for: frame rates, CPU cost, or the Intel GL exit crash. The VM
has no GPU (software rendering), so those numbers say nothing about real
hardware; run the performance and exit-crash checks on a real Intel machine
(`../night_exit.ps1` as a one-off scheduled task).

## Build it

On the Linux host, with passwordless sudo:

1. Download the Windows 11 Enterprise evaluation ISO from Microsoft's
   Evaluation Center (90 days; rebuild when it expires).
2. Copy `autounattend.xml` and `firstlogon.ps1` to a folder and fill in
   their placeholders: `__PASSWORD__` (the local `tester` account; keep it
   in a file only you can read) and `__SSHKEY__` (the public key that may
   log in).
3. `./create-vm.sh WINDOWS_ISO THAT_FOLDER`. Windows installs unattended,
   logs in as `tester`, keeps the session awake and unlocked, and enables
   OpenSSH with key login only: 30 to 45 minutes.
4. Give the VM a fixed address (`virsh net-update default add ip-dhcp-host
   ...`) and an SSH entry with `ProxyJump` through the host.
5. Over SSH: `vm-setup.ps1 -Branch <branch>` installs Git, Godot 4.7.2 and
   its export templates, and clones the repo to `C:\critter-overlay`.
6. Copy the native DLLs into `C:\critter-overlay\godot\bin` (gitignored;
   build them or take them from a dev checkout) and import once:
   `godot --headless --path godot --import`.

On the VM, Godot finds no OpenGL 3.3 and falls back to ANGLE on Microsoft's
software Direct3D 11 renderer; critters, auras and trails draw correctly,
6 Legendaries at about 33 fps. There is no audio device, so runs are
silent (Godot logs a WASAPI error and uses its dummy driver).

## Run tests

Programs started straight from SSH have no desktop, so their windows never
appear. `vm-run.ps1` runs a command in the logged-in session instead and
waits for it:

```powershell
C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name soak -Command 'bash tools/soak/run.sh soak 4200 --seconds=3900 --gather-every=90 --stay=900 --idle-sim=480,240 --soak-mode=soak --soak-every=60'
```

Results land in `C:\critter-overlay\tools\soak\out`; copy them back with
`scp`. Use `-NoWait` for long runs and check back later.

## The release check

`release_check.ps1` is what `release.ps1` runs here before it publishes an
installer: the previous release, with a player's settings and save, updates
itself to the new one from a local release feed; the new version starts,
refuses a second copy (and opens Settings in the first), quits when asked and keeps its saves; the settings
tour finds every window on the screen as drawn; no script error in its files
(below); uninstalled while it runs, it saves first; a fresh install starts; and
the tray icon comes back when Explorer has ended and started again, and Show
desktop then leaves the critters whole.
Each row is PASS or FAIL in `C:\soak\release-check\results.txt`.

To run it by hand against an installer copied to `C:\soak\release-check`:

```powershell
C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name release-check -TimeoutMin 30 -Command 'powershell -NoProfile -ExecutionPolicy Bypass -File C:\soak\release-check\release_check.ps1 -Version 3.3.3 -From 3.3.2'
```

It uninstalls the app and wipes its data on the machine it runs on, so it
refuses any account but the VM's `tester` (and GitHub's own machines, below).

The same check runs without the VM, on two of GitHub's Windows machines at
once: the Windows 10 generation, which the VM cannot show, and the Windows 11
one. It builds the player installer from the commit itself, so nothing is
copied:

```powershell
git push origin HEAD:refs/heads/release-check/some-name
gh run watch
git push origin --delete release-check/some-name
```

About twenty minutes, or twelve for a second push to the same branch, which
finds its downloads and native layer kept. The results and pictures are on the
run's page. `.github/workflows/release-check.yml` says what it leaves out (the
`code` row; `release.ps1` still asks the VM) and which fault of the Windows 10
generation is known, and only a warning.

`tour.ps1` runs the settings tour alone, from source or on an exported
build.

## The Steam check

`steam_check.ps1` runs the Steam folder build (`.\build-v3.ps1 -Steam`) as
Steam would start it, beside an installed itch copy. Its rows are listed at
the top of the script; `docs/steam-build-plan.md` says what they are for. Put
the folder (as `steam\`), the previous release's installer, this version's
(`.\build-v3.ps1`), the script and `reporting_copy.ps1` in a folder of their own
on the VM, then:

```powershell
C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name steam-check -TimeoutMin 40 -Command 'powershell -NoProfile -ExecutionPolicy Bypass -File C:\soak\steam-check\steam_check.ps1 -Version 3.7.0 -From 3.6.0 -Tour'
```

The last line of `results.txt` there is `STEAM CHECK PASS` or
`STEAM CHECK FAIL: ...`.

## The hour's run

`hour_run.ps1` is an hour of a player using the window, on an installed
player build: it makes a critter in the Studio and saves it, then keeps the
window open for an hour while the real mouse goes through every page, each
critter's page and the Settings tabs. It is for a release that changes the
window, after the release check has passed (which leaves the installer in
`C:\soak\release-check`):

```powershell
C:\critter-overlay\tools\soak\vm\vm-run.ps1 -Name hour-run -TimeoutMin 85 -Command 'powershell -NoProfile -ExecutionPolicy Bypass -File C:\critter-overlay\tools\soak\vm\hour_run.ps1 -Version 3.5.0'
```

The last line of `C:\soak\hour-run\result.txt` is `HOUR RUN PASS` or
`HOUR RUN FAIL` with the reasons; its header says what fails it. Like the
release check, it runs only as the VM's `tester`.

## Script errors in a player build

A player build never reports one. It runs on Godot's release engine, which has
that part left out: a fault in a script leaves no line in the log, and the game
usually goes on to the next line. So "no SCRIPT ERROR in the installed build's log"
says nothing.

`reporting_copy.ps1` makes a copy that does report them: Godot's debug engine
(from the VM's export templates) with the installed exe beside it as its
`.pck`, so the game's files are the very ones players have. The release check's
`scripts` row runs it through the tour, the welcome, a busy desk and a plain
start, and first has the game make a fault on purpose (`--fault-test`), which
must be seen. Any other run on an installed build can use the same copy;
`hour_run.ps1 -Reporting` does.
