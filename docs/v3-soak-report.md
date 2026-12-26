# v3 stability and performance soak

October 2026, branch `v3` at 6c4b53b (all ten critters built). Harness and
how to rerun: `tools/soak/README.md`.

**Machine:** Windows 11, Intel Iris Xe (OpenGL 3.3, driver 32.0.101.5542),
1920×1080 primary. Godot 4.7.2 editor binary (debug) for harness runs; a
release export of the same commit for the release numbers.

**Update, 8 October:** the dedicated exit test ran on the release export of
the fixed branch: 40 of 40 clean (section 3). After merging current `v3`:
353 more art SVGs (the version folders) got their `keep` import files, and a
new `import_test.gd` guards them; the Admin page's pair checks and
`--pair-demo` now start the two close enough to meet (10 of 10 pairs act).
A 6-hour soak on the test VM (`tools/soak/vm/`) is under way.

**Release candidate, 22 October** (Phase 5's S5 and Phase 8, `main` after
PR #21; judged by `tools/soak/judge.ps1`). The 6-hour soak above was
replaced by this one.

- 8 h VM soak, 02:07-10:10: `run.sh soak8h 30600 --seconds=28800
  --idle-sim=480,240 --soak-mode=soak`. Debug editor binary, software
  rendering, 10 to start and 12 at most, 30 fps.

  | Row | Measured | Threshold | |
  |---|---|---|---|
  | GDI objects | end 49; hour 1 median 47, last hour 49 | ≤ 2,000, flat | PASS |
  | USER objects, threads, child processes | 49 → 51, 35 → 31, 0 → 0 (hourly medians) | flat | PASS |
  | Working set | hour 1 89 MB, end 75 MB | ≤ hour 1 + 15% | PASS |
  | Window count | at most 14; no sample over its limit | ≤ critters + props + 14 | PASS |
  | Errors, crashes | 0 errors, 0 anomalies, exit 0, 0 crash events | 0 | PASS |
  | Pair completion | 419 of 439 (95%) | ≥ 90% | PASS |

  Finding 4 (the GDI leak) no longer shows over 8 h: windows are reused
  (`win_pool.gd`), and only 12 were made all night. The first judging
  failed threads and crash events. Threads bob between about 25 and 44
  each hour with no trend, and the "crash events" were two Windows
  RADAR_PRE_LEAK notices from before the soak. `judge.ps1` now compares
  hourly medians and takes the run's start from its samples; the corrected
  rules still fail a made-up leaking run.
- Dev PC (Intel Iris Xe), release export, `perf.ps1 -Row all`: frame rate,
  CPU awake, paused, full screen and 25 critters all pass. Napping at
  10 fps measured 6.0%, accepted by the developer, so its threshold is now
  7%. Exit test: 30 of 30 clean, no crash events. The numbers are in
  `docs/v3-launch-plan.md`, Phase 8.

## Findings

| # | Finding | Severity | Evidence | Status |
|---|---|---|---|---|
| 1 | An export made outside `build-v3.ps1` (by hand, from the editor, in CI) from a fresh clone has no critter art. The art SVGs need `importer="keep"`, but the `.import` files were gitignored, so a clone imports them as textures and the `.pck` has no raw SVG for `critter.gd` to read. `build-v3.ps1` rewrites them to `keep` before exporting, so installers built with it were never affected. | Low (corrected from High on 8 Oct: the build script already covered the installer) | Direct export from a clean worktree: 453 errors in 2 min (`load_svg_from_buffer: buffer_size == 0`, `Invalid image: image is empty`), 69 per kitten = 23 parts × 3. With the `keep` files: 0 errors for every species. | **Fixed**: `.import` files committed for every art SVG; `import_test.gd` guards them |
| 2 | `main.gd` appends to `process_ms` and `fps` every frame in every run, not only report runs: unbounded growth. | Medium (slow leak in the shipped app) | Soak: 129,421 entries per array after 65 min; static memory 43.2 → 49.8 MB, about 2 × 129k Variants. Projects to about 100 MB per 24 h at 40 fps. | **Fixed**: only collected with `--report` |
| 3 | A second launch while the app is running can crash on exit (0xC0000005). The "already running" branch calls `get_tree().quit()`, which runs the GL teardown that `_quit()` exists to skip. | Medium (a double-clicked shortcut gives a crash report) | 1 of 10 second-instance launches of the release export exited with an access violation (bash exit 139); the other 9 printed the known teardown warnings. | **Fixed** and confirmed: that branch now calls `_quit(0)`; 10 of 10 second launches clean |
| 4 | GDI objects leak about 1.75 per window created (critter windows and toasts). Godot bug: `display_server_windows.cpp:1905` creates an `HRGN` for `DwmEnableBlurBehindWindow` on every transparent window and never deletes it. | Low to medium (10,000 per-process limit) | Soak: 53 → 108 over 65 min, rising only while present (arrivals, pops, toasts), flat while away. Churn (564 pops, about 570 windows): 62 → 1,061 in 8 min. Normal play: about 55 per hour, so the limit is about 180 h of continuous presence away. Found since (Godot 4.7.2 source, 2026-10-20): hiding a `Window` destroys its native window and showing it makes a new one, so every pause, full-screen hide and cottage nap leaked one per critter too. | **Fixed for critters and notes, measured 24 Dec 2026** (section 5): windows are made once, parked off screen instead of hidden, and reused (`win_pool.gd`). Tips, menus, showpieces, the tray panel, Settings and the Studio still cost one or two an opening; no danger |
| 5 | 36% of natural pair interactions give up during the approach. `APPROACH_LIMIT` is 8 s, but pairs start up to `NEAR` = 420 px apart and cruise speeds are 12 to 35 px/s (12 to 35 s to close 420 px). | Medium (visible: two critters head for each other, then turn away) | Soak: 77 pairs started, 49 ended in `act`, 28 in `approach`. `--pair-demo` and the Admin page's pair checks failed for all 10 pairs (critters placed 340 px apart): 0 acts in 20 runs. | Admin and demo spacing **fixed** (10 of 10 act); natural pairs proposed |
| 6 | CPU and frame rate. 10 to 12 critters keep about 0.7 to 0.8 of a CPU core busy and run below 60 fps; 20 Legendaries reach 15 fps. Game logic is a small part of it: the cost is drawing and presenting one GL window per critter. | Medium (battery and fan on laptops) | Release, 10 critters, 10 min: fps median 49 (p95 62), main `_process` 3.7 ms median, 426 CPU-s in 600 s. Debug soak: about 33 fps, p50 27 ms, p95 50 ms, 5.4% of frames over 50 ms (7,052 of 129,421). Debug, 20 Legendaries awake: about 15 fps, p50 57 to 67 ms. Everyone napping: about 39 fps, p95 38 ms. | Proposed |
| 7 | Nothing handles `WM_CLOSE` on the main window (logoff, `taskkill` without `/f`): Godot quits with the full teardown and without `economy.save()`. Saves happen every 60 s, so at most a minute of focus is lost. | Low | Code reading: no `NOTIFICATION_WM_CLOSE_REQUEST` handler, `auto_accept_quit` left on. Exit test: 10 of 10 `WM_CLOSE` exits clean, so the teardown did not crash here; only the skipped save remains. | Proposed: route it through `_quit()` |
| 8 | The timed-run economy save (`critter_test_economy.json`) is never reset, unlike the test settings, so bond levels and the collection carry over between test runs. A bonded critter then curls up by a resting pointer mid-test (looked like a stuck squirrel). | Low (test hygiene) | Specials rerun: squirrel in `loaf`, `hold_nap=true` for 4 min with presence forced on; bond levels came from an earlier churn run. | Noted |
| 9 | Behaviour lunges (hunt, prance) don't clamp to the screen edge. Back-to-back with no cooldown, a kitten got to x = -1,100. | Low (harness artefact; never seen in natural play) | Specials rerun only; 0 anomalies in the 65-min soak and the other stress runs. | Noted |

Nothing else turned up. In about 2 h of runs: no script errors, no warnings
in play, no orphan nodes, no NaN or lost critters, no stuck throws.

## 1. Mixed soak: 65 minutes

10 to 12 critters of all eight common species, arrivals every 90 s of focus,
visits up to 15 min, presence cycling 8 min here and 4 min away
(`--idle-sim=480,240`), pairs on, beta odds with about 15% Legendary. Plus, from the
harness: a pop every 5 min, a throw every 7, a special visitor every 10
(3 came: unicorn, golden kitten, unicorn).

| Measure | Start | End | Note |
|---|---|---|---|
| Working set | 319 MB (1 min) | 376 MB | Plateaus from about 37 min (375 to 390 MB) |
| Private bytes | 236 MB | 293 MB | Tracks video memory |
| Video memory (Godot) | 49 MB | 78 MB | Steps up with new species and specials, then flat from 36 min |
| Static memory (Godot) | 43.2 MB | 49.8 MB | Finding 2 |
| Objects / nodes | 2,245 to 2,525 / 442 to 628 | | Follow the critter count; no drift |
| Orphan nodes | 0 | 0 | |
| Handles / threads | 726 / 29 | 712 / 25 | Flat |
| GDI / USER objects | 53 / 40 | 108 / 39 | Finding 4 |
| CPU | | 2,955 CPU-s in 3,900 s | 76% of one core on average |
| Exit | | code 0 | |

Frame time by presence (per-minute medians; debug binary):

| | Minutes | fps | p50 ms | p95 ms | p99 ms | Hitches > 50 ms per min |
|---|---|---|---|---|---|---|
| Present | 44 | 31 | 30.4 | 52.7 | 76.7 | 134 |
| Away (napping) | 20 | 39 | 24.4 | 38.2 | 49.4 | 58 |
| All | 64 | 33 | 27.3 | 50.1 | 72.5 | 110 |

No degradation over time: p95 was 51 ms in the first 10 min and 35 ms in the
last 10 (fewer critters out by then). Activity: 77 pairs (49 acted), 37
arrivals, 13 pops, 9 throws, 11 bumps, 1 gift, 5 welcome-backs. Stdout: no
`ERROR`, `WARNING` or `SCRIPT ERROR` lines.

## 2. Stress runs

| Run | Setup | Result |
|---|---|---|
| 20 Legendaries | `--kittens=16 --tier=legendary` plus 2 unicorns and 2 golden kittens: 20 auras, 20 heart trails, 5 min | Stable: 0 anomalies, objects and nodes flat, working set 404 to 432 MB, exit 0. Slow while awake: about 15 fps, p50 57 to 67 ms, p99 up to 141 ms; once napping, about 31 fps. Main `_process` 6.1 ms median. |
| Pop and refill churn | Pop up to 4 every 3 s, Spawn refills 3, arrivals every 5 s, 8 min | 564 pops, about 570 arrivals: 0 anomalies, orphans 0, objects and nodes back to baseline after each wave, exit 0. GDI 62 → 1,061 (finding 4). Static memory 52.3 → 53.7 MB (finding 2). |
| Throws | A throw every 2 s at 150 to 4,000 px/s, refilling to 12, 5 min | 134 throws, 283 bumps, 18 thrown off the screen and replaced: no stuck slides (none over 20 s), no lost or NaN critters, exit 0. |
| Species behaviours | All 10 species in a row, each doing its own behaviours back to back, 5 min (twice) | Every one ran repeatedly: ball_up, snuffle, belly_roll, chase_tail, hunt, listen, chitter, head_tuck, nose_twitch, stand_lookout, panda_roll, peck_ground, preen, prance. 0 errors, objects flat, exit 0. Findings 8 and 9 from the rerun. |
| Pair demos | `--pair-demo=` each of the 10, twice (30 s each, presence forced on) | All exit 0 with no errors, but no pair got past `approach` (finding 5). |

## 3. Exit cleanliness

| Path | Runs | Clean | Crashes |
|---|---|---|---|
| Timed exit through `_quit()`, soak and stress runs (debug and release) | 39 | 39 | 0 |
| Second instance, before the fix (release) | 10 | 9 | 1 (0xC0000005) |
| Exit test, 8 Oct, release export of the fixed branch: | | | |
| Timed exit through `_quit()`, 6 Legendaries | 20 | 20 | 0 |
| Second instance, "already running" | 10 | 10 | 0 |
| `WM_CLOSE` from outside (`taskkill` without `/f`) | 10 | 10 | 0 |

No crash events in the Application log during the exit test. The Intel
workaround holds on every exit path, and the second-instance branch, the one
gap, is closed (finding 3). Run with `tools/soak/night_exit.ps1`, sound off.

A note for scheduling it: the Claude desktop app is packaged (MSIX), so
files its tools write under `AppData` are redirected to its own package
folder and invisible to Task Scheduler. The first scheduled attempt failed
in 2 s (0xFFFD0000, PowerShell's "file not found") for that reason; keep the
kit outside `AppData`.

## 4. Critter Studio soak: 8 hours (3.3, 2026-11-30)

Step H3 of `docs/custom-critters-build-plan.md`. On the VM, main at 624fed6
(3.3.0 plus tickling), `tools/soak/run.sh h3 29700 --seconds=28800
--gather-every=90 --stay=900 --idle-sim=480,240 --soak-mode=soak
--soak-every=60`, with five homemade critters set to arrive often (a drawn
kit, a shapes critter, a frame critter and two pictures). They made 53
visits between them; 479 samples. `judge.ps1`:

| Row | Result | |
|---|---|---|
| GDI objects | 53 at the end, flat | PASS |
| USER objects, threads, children | 55, 33, 0, flat | PASS |
| Working set | hour 1 123.2 MB, end 110.4 MB | PASS |
| Windows | at most 16, none over | PASS |
| Pairs | 693 of 717 reached the interaction (97%) | PASS |
| Errors | 29 engine errors, 0 anomalies, exit 0, no crash events | FAIL |

The working set ending below hour 1 is the homemade critters' textures
being let go (`Customs.RELEASE_AFTER`). The 29 errors were all "Invalid
polygon data, triangulation failed" at `trail.gd:123`: a Legendary's heart
trail drew its point with `draw_colored_polygon`, which fails once a heart
fades to a few pixels. Nothing showed on screen. Fixed in #101
(`draw_primitive`); on the VM, 5 minutes with 20 Legendaries logged 14 of
these on main and none with the fix. Frame-time targets (H3's 1 ms against
12 built-ins, VRAM under 150 MB) need real hardware: the VM renders in
software.

## 5. Drawing handles: what still adds them, and the limit (2026-12-24)

Finding 4 again, after a run with the mouse kept busy climbed by 160 an hour.
Windows allows a process 10,000 GDI objects. On the VM, built Admin installs
of `release-3.7`, counted from outside the process.

**What adds one that never comes back.** Each done 100 times (the
Studio 29):

| Action | Handles each time |
|---|---|
| A tip shown | 1 |
| A dropdown opened | 1 |
| The tray panel opened | 1 |
| A showpiece put out and away; its menu opened | 1 each |
| Settings opened and closed | 1 (ours, below) |
| The Studio opened and closed | 2 (one ours, one a tip) |
| A critter arrives and is popped; a note | 0.04 |
| Pause; hidden for a full-screen app; a question box; the tray icon; a new click-through shape | 0 |

Finding 4 counted 1.75 for each window made; here it is about 1. Why was not
looked into.

**An ordinary desk, 200 minutes** (a visit every minute or so, a note every
five, the tray panel every ten, Settings every fifteen, sometimes a dropdown
or a tip): 44 at 10 minutes, 60 at one hour, 72 at two, 88 at three. That is
about 14 an hour, one for each thing opened, and it does not level off while
things are opened. The visits and notes used the same 10 windows 141 times
over. At that rate the limit is about a month of running without a restart.

**At the limit** (twice, the probe using up 10,000 first): the count stops
there and the game goes on. Critters, notes and the tray panel are drawn as
before. In three rounds of opening everything, six to eight windows did not
open (Settings, a tip, a dropdown: "Failed to create sub window") and the
others did. It did not end, and quit cleanly. Windows logs a `GDIObjectLeak`
report. Not measured: a critter's click-through shape is made from the same
handles, so clicks beside one might stop passing through.

**Whose it is.**

- **Godot's, all but the next.** About ten of the desk's fourteen an hour.
  Still in 4.7: a see-through window is given an `HRGN` for
  `DwmEnableBlurBehindWindow` (`display_server_windows.cpp`) that is never
  deleted. Tips, dropdowns, menus and the tray panel are see-through
  windows made new each time.
- **Ours, one for each opening of Settings or the Studio.** About four of the
  fourteen, with Settings opened every fifteen minutes. The brush that
  paints the window's first frame (`paint_window` in
  `native/src/critter_native.cpp`) is to be deleted at `WM_NCDESTROY`, and is
  not: 50 windows, 49 brushes left. Probably Godot puts its own window
  procedure back at `WM_DESTROY`, so ours never hears of it (from reading; not
  tested). Deleting it at `WM_DESTROY` as well should cure it. It is in the
  native layer and gains one handle an opening, so it can wait for the next
  change there.

Nothing here is worth a change by itself. A tray panel that is kept and
parked, as notes are, would save the one an ordinary player opens most.

## Proposed fixes (not made)

- **Finding 4, GDI leak.** Report upstream with the one-line fix
  (`DeleteObject(hRgn)` after `DwmEnableBlurBehindWindow`, at both call sites);
  it is in Godot, not this project. Critters' and notes' windows are reused
  meanwhile (`win_pool.gd`), so they no longer add to it; section 5 has what
  still does.

  Seen again on 12 December 2026 (a 3.5.0 test build, `vm\hour_run.ps1`):
  the engine's tooltips are see-through windows too, made new each time,
  so each tip shown leaks one object (20 tips, 20 objects; an hour of
  pointing at everything, 165). The window pool does not reach them. Left
  as it is: at that rate the limit is 60 hours of pointing without a rest.
- **Finding 5, pairs.** Either start pairs only when the walker can arrive in
  time (`|dx| / cruise < APPROACH_LIMIT`), or scale the limit to the distance
  (for example `max(8, 1.5 * |dx| / cruise)`). (`--pair-demo` and the Admin
  pair checks now start the two 120 px apart.)
- **Finding 6, CPU.** Cap the frame rate when nothing needs it: 30 fps while
  everyone is napping or away, perhaps 30 to 40 normally, via
  `Engine.max_fps`; measure the CPU saving on this machine. Longer term,
  windows only for critters that are on screen and moving, or fewer
  presents for still critters. A design call, so not attempted here.
- **Finding 7, WM_CLOSE.** Set `get_tree().auto_accept_quit = false` and call
  `_quit(0)` on `NOTIFICATION_WM_CLOSE_REQUEST`: the same exit as the tray's
  Quit, so the economy is saved and the teardown skipped. The exit test found
  no crash on this path, so this is now only about the save.
- **Finding 8.** Delete the test economy save at the start of each timed run,
  as the test settings already are, or have the harness pass a fresh `--save=`.

## Pulling the `.import` files into an existing checkout

Git refuses to pull a commit that adds files that already exist untracked,
even with the same content, and a checkout that has been opened in Godot has
its own `.import` files. After the merge on GitHub, in that checkout:

```bash
git fetch && git diff --name-only HEAD origin/v3 --diff-filter=A -- '*.import' | xargs rm -- && git pull
```

That removes only the `.import` files the pull is about to add (the pull
puts identical copies back). Untracked art of your own keeps its imports.
