# CritterOverlay — CLAUDE.md

This file governs how Claude works on this codebase. It is NOT a README.
Public repo: **github.com/hstagg/critter-overlay** — treat every file in this directory as potentially visible to anyone.

No other project's rules, note-taking conventions or file habits apply in this repo.

---

## Public repo discipline

This repo is public. Before committing anything, ask: "Could this embarrass the project or reveal something personal?"

**Never commit:**
- Real names of people (friends, family, recipients) — use neutral descriptions if needed
- References to who the app was made for or given to
- Second Brain vault conventions: wiki-links (`[[...]]`), YAML frontmatter with `tldr:`, `type:` fields
- Personal paths, usernames beyond `hstagg`, account details
- Harrison's location, university, or life situation
- A full-edition code, the key that signs them, its passphrase, or the list of batches. They are the developer's alone: never in a commit, a note or a chat. `tools/codes/mint.py` is run by him.

**CLAUDE.md itself** is committed and public, so the same rules apply to it.

---

## State of play (as of 2026-12-31)

- **Branch of record:** `main`. It holds what is released. Work for the next minor release is gathered on a `release-X.Y` branch (now `release-3.7`), which the Tests workflow also runs on; `main` is carried into it, and it is merged into `main` only on release day.
- **Releases:** v3 is public, on GitHub and itch.io (`gh release list` shows the newest). Installed copies update themselves from the newest GitHub release.
- **Editions (since 3.6.0):** the app is free, and a code opens the full edition (`godot/edition.gd`, `godot/codes.gd`; plans in `docs/editions-plan.md`, `docs/codes-plan.md`, `docs/split-build-plan.md`). Everyone who had the app before 3.6 keeps everything. The codes are sold on their own itch.io page, never on the app's page.
- **The plan:** `docs/v3-launch-plan.md`. It holds the audit, the phases, the item table, the decisions, and the game design rules (G1). Work through it phase by phase; record new decisions there.
- **v1/v2:** the Python app, its build scripts and archive were removed from the tree. They are kept at tag `v2-final`.
- **Release pipeline:** `release.ps1`, a single command: tests, version bump, build, a check of the built installer on the test VM, then commit, push, the GitHub release and the itch.io upload.

---

## How Claude should work on this project

### Plan before touching code

For any change beyond a single obvious bug fix, Claude proposes a plan first:
- Which files change and why
- What the approach is and whether alternatives were considered
- Any risks or things that need testing

Wait for go-ahead before writing code. The reason: this codebase has a lot of subtle Windows-specific behaviour (transparent click-through windows, the native layer, DPI and monitors, the Intel GL exit crash) where a plausible-looking change can break things in ways that only show up at runtime on Windows.

### One concern at a time

Don't refactor while fixing a bug. Don't fix adjacent issues while implementing a feature. Scope creep in a session always produces worse code than staying focused. If something adjacent is broken, note it and stop — don't fix it without being asked.

### Propose, don't assume

If the right approach is unclear, say so and give options with trade-offs. "I'll just do X" is less useful than "I see two approaches — here's the trade-off."

### Simplest thing that works

Minimum code that solves the problem. No features, options or abstractions nobody asked for; if 200 lines could be 50, rewrite it. (This and the next rule are adapted from forrestchang/andrej-karpathy-skills, MIT.)

### Define the check, then loop

Turn each task into something verifiable before starting: a failing test, a `--selftest` run, a measured frame time. Work until that check passes rather than until the code looks right.

### A fault on the test VM is a player's fault

The test VM has no graphics card, so Godot draws through ANGLE on Direct3D. That is the same fallback it uses on a player's PC whose OpenGL drivers are too old, so "it only happens on the VM" is not a reason to set a fault aside: the Settings window that died when minimised was seen there twice and shipped in every release up to 3.3.2. Treat it as real until it is shown not to happen on a real graphics card, and fix it or write down the proof.

Two rules from that fault:

- **Never change a window that is showing.** Setting `mode` (minimise, maximise, restore) or `always_on_top` on a showing window leaves a dead grey box that takes no clicks. Hide it, change it, show it again: `UI.set_mode` in `godot/gui/ui.gd` does it for modes, and `window_mode_test.gd` fails on any other mode change.
- **A picture of a window is not the screen.** A saved viewport image shows what the app drew, not what Windows shows. The settings tour (`--settings-tour`) compares each window with the screen itself; a new window or a new way of showing one gets the same check there.

And one from the pale boxes that flashed where each critter and note arrived (every release up to 3.3.3):

- **The clear colour is black at rest.** Windows paints a window that comes onto the screen, or grows, with the game's default clear colour until the game's next frame. A see-through window shows that as a pale box over whatever is behind it, and only black is invisible there: `project.godot` sets it, `UI.UNDRAWN` is the same colour while the game runs, and `blank_frame_test.gd` and the release check's `arrive` row hold it there. An ordinary window (Settings, the Studio) would be a black box for that frame, so it is shown, sized and maximised through `UI.painted`, which paints it in its own background and puts black back before anything else can happen (`first_frame_test.gd`; the release check's `tour` row watches the screen for a black box). When Windows itself brings one back (its taskbar button), the game is not there to do that, so after every show the native layer is given the window's colour to paint it with (`UI.keep_painted`, `paint_window` in `native/`; the release check's `restore` row). Never `Color(0, 0, 0, 0)`: Godot 4.7 ignores a change to exactly that colour. `win_pool.gd` has the measurements.

Player builds are release builds: the tests and a run from source use Godot's debug build, which is not what ships. A change to start-up, quitting, updating or the windows is proven on the built installer (`tools\soak\vm\release_check.ps1`), not from source.

### A row that fails is looked at, never loosened

When a row of the release check fails, open the picture and the log it saved before running anything again. A row that watches the screen fails on anything that changes there: on the 3.6.0 release day `arrive` failed twice on the shadow of the check's own console, fading as the game came in front of it. The proof was in the numbers (a change in proportion to the wallpaper, in a box the size of the console and its shadow, where a blank window adds one flat colour and fills its box), and the mend cleared the desk before the row. It did not loosen the row, and nobody reached for `-SkipVmCheck`. Write the proof down with the fix.

### Runs from source keep out of the player's saves

Godot finds `user://` through `APPDATA`, so a run from source on the developer's PC reads and writes his real saves unless told otherwise. `run-tests.ps1` points `APPDATA` at a scratch folder for the tests. Any other run from source, a scratch script included, sets its own save folder the same way first. Nobody restores, moves or rewrites anything in the real save folder without the developer's word.

### Design skill: web pages and app UI design sessions

`.claude/skills/design-taste-frontend/` (Leonxlnx/taste-skill, MIT, pinned at ce26fc2) is for two things:

- **The marketing site and store page.**
- **Design sessions for the Godot app's UI**, held with the developer and made with Claude Design, such as the design steps in `docs/custom-critters-build-plan.md`. The skill guides the design, which is drawn in the app's own look (`gui/theme.gd`, the GUI mock-ups in `design/`), not as a web page. The approved design is saved under `design/` and the Godot code follows it. Don't carry the skill's web code patterns (Tailwind, React, CSS libraries) into GDScript.

Skip its image-generation steps. It is large (about 22k tokens), so invoke it only for this work, not for ordinary app code changes.

### The Admin page lands with every feature (v3)

The v3 app has a developer-only Admin page (`godot/admin.gd`, `godot/gui/admin_page.gd`): spawn anything, play every move, force pairs and events, and the audit checklist. It lives on `main` like everything else, but only the admin build carries it:

- `.\build-v3.ps1` builds the player installer (export preset "Windows Desktop"), which leaves both admin files out. Never ship anything else.
- `.\build-v3.ps1 -Admin` builds `CritterOverlaySetup-<version>-admin.exe` (preset "Windows Admin", feature tag `admin`) for the developer's own machine.
- From source: `godot --path godot -- --admin`. `--admin-run=ACTION` presses an audit Run button, for testing.
- Nothing outside those two files may preload them: `main.gd` loads `admin.gd` by path only if it exists, and `main.admin` is null in the player build.

**Rule:** a change that adds something the player can see or trigger also adds its Admin control and its audit check, in the same change. New species, versions, colours, moves, pairs and clothes appear on the page by themselves (it reads the game's own tables); a new kind of feature (a new event, a new screen, a new system) needs its own button in `admin.gd` and a line in `checks()` in `admin_page.gd`.

### Changes that require discussion first

Before implementing any of these, stop and discuss:
- Changing the distribution format (the Inno Setup installer)
- Adding a dependency: a new Godot version, a godot-cpp change, or any bundled third-party asset
- Changing the native layer (`native/`): single instance, autostart, presence or hotkeys. It may gain a method but never lose one or change what one takes (`native/methods.txt`, held by `native_methods_test.gd`): an update that is cut short can leave an older exe beside the newer DLL.
- Changing how settings or the economy save are stored or migrated (`godot/settings.gd`, `godot/economy.gd`)
- Anything that affects the update checker (`godot/updater.gd`)
- What the free edition holds, what a code opens, or how codes are checked (`godot/edition.gd`, `godot/codes.gd`, `tools/codes/`)

---

## Build and run

```powershell
# Run from source (flags are listed at the top of godot/main.gd)
godot --path godot
godot --path godot -- --admin          # with the Admin page

# Headless tests (add -Native for native_test.gd, which needs the DLL)
.\run-tests.ps1

# Player installer, or the developer's admin installer
.\build-v3.ps1 -Version 3.0.1
.\build-v3.ps1 -Admin
# -SkipNative reuses the DLL already in godot\bin: only when native\ has not
# changed since that DLL was built
```

Needs Godot 4.7 with its export templates (`GODOT` or on PATH), Inno Setup 6, and rcedit (`RCEDIT`, or `..\tools\rcedit-x64.exe`). Building the native DLL is described in `native/README.md`. The installer lands in `installer\output\`.

---

## Project structure

```
godot/                   The v3 game (Godot 4 project)
  main.gd                Entry point: windows, arrivals, the frame loop, flags
  species.gd             The species table (rarity caps, versions, idles, sounds)
  critters/              One rig script per species; critter.gd is the base,
                         two_head.gd the base for critters that sit facing you
  host.gd                One critter's window: drag, throw, edges, climbing
  behaviours.gd          Behaviour catalogue and evaluator
  pairs.gd               Pair interactions
  presence.gd            Away detection (native layer, else a PowerShell poller)
  economy.gd             Berries, luck, gifts, Rare Hour, rarity rolls, the save
  edition.gd, codes.gd   The free and full editions, and the codes that open one
  settings.gd            Settings defaults, load/save, the v2.0 import
  wear.gd, aura.gd       Clothes and rarity auras
  prop.gd, trail.gd      Showpieces (beds) and trails
  updater.gd             Update checker and one-click installer
  admin.gd               Admin page actions (admin build only)
  gui/                   Settings window and pages, tray, toasts, welcome,
                         Collection; admin_page.gd (admin build only)
  art/                   SVG rig parts per species, versions and clothes
  *_test.gd              Headless tests
native/                  CritterNative GDExtension (C++, Windows calls)
installer/               installer-v3.iss and the licence
design/                  Art pipelines (studio rounds, wear builder, GUI mock-ups)
tools/                   economy_sim.py, the soak harness (tools/soak/) and the
                         code maker (tools/codes/, run by the developer only)
docs/                    Launch plan, the editions and codes plans, soak report
```

---

## Code style

- Module docstrings (the `##` comments at the top of a file) explain the file's role and non-obvious design choices.
- **Drawing style (built-in critters):** warm dark-brown outlines, not pure black. Big expressive eyes. Rosy blush marks. Baby-face proportions.
- Settings defaults live in `DEFAULTS` in `godot/settings.gd`. Saved settings are merged over them on load; never clobber keys you don't recognise (forward-compatibility; `settings_test.gd` checks it).
- Single-instance guard: the native mutex `CritterOverlay.v3` — do not remove or rename it.

---

## Testing

`.\run-tests.ps1` runs the headless tests (`godot/*_test.gd`) except `native_test.gd` (`-Native` adds it; it needs the DLL). The Tests workflow (`.github/workflows/tests.yml`) runs the same on every push to `main` or a `release-*` branch and every PR into one. A new `*_test.gd` is picked up by both without any change.

`tools\soak\vm\release_check.ps1` runs on the test VM against a built installer: the previous release with a player's data updates itself to it, it starts, refuses a second copy and opens Settings instead, quits and keeps its saves, the settings tour finds every window on the screen as drawn, critters and their notes arrive with no window showing blank, Settings comes back from the taskbar with no black box, a window that fills the screen (a film) hides the critters, and a fresh install starts. Since 3.6.0 it also holds the editions: a player from before 3.6 keeps everything and gets the thank-you dragon, a fresh install is the free edition with its locks, and a real full code opens the full edition and is still open after a restart. That last row (`code`) needs one real code on the VM, in `C:\soak\full-code.txt`, put there by the developer. The row types it into the app; nobody else opens that file, and a chat checks only that it is there. The check also runs the installed files on Godot's debug engine to catch a script error that a release build would hide, crashes on purpose and looks for the report, and uninstalls. `release.ps1` runs it before anything is published. It covers items 1, 5 and 6 below.

`tools\soak\vm\hour_run.ps1` is for a release that changes the window: on the test VM, the installed build makes a critter in the Studio, then runs for an hour while the real mouse goes through every page. Run it by hand after the release check has passed (`tools\soak\vm\README.md`).

Heavy runs (soaks, stress) go on the test VM, not the developer's PC. Manual checklist for any non-trivial change:

1. Does the installed app start with no console window, and does the tray icon appear?
2. Do critters arrive and walk, and does clicking one pop it (with sound if enabled)?
3. Do drag and throw work?
4. Does the pause shortcut (Ctrl+Shift+P by default) toggle pause?
5. Do settings and progress persist across a full quit and relaunch?
6. Does a second launch exit while one copy is running, and Settings open in the running one?
7. For anything the player can see: does its Admin audit row pass?

---

## Release checklist

The full pipeline is automated by `release.ps1`. For any release:

```powershell
# Patch / hotfix
.\release.ps1 -Version 3.0.1 -Title "fix startup mutex lockout"

# Minor / major (write release notes first, then pass the file)
.\release.ps1 -Version 3.1.0 -Title "critter sharing" -NotesFile release-notes-v3.1.md

# Add -SkipNative to reuse the native DLL already in godot\bin (only when
# native\ has not changed since that DLL was built)
```

The script: validates inputs → checks the tag is new, the test VM answers and butler can log in → checks git is clean on main → runs the headless tests → bumps `VERSION` in `godot/main.gd` and the exe version in `godot/export_presets.cfg` → runs `build-v3.ps1` (the player build) → refuses if the exe carries the Admin page → copies the installer to the test VM and runs `tools\soak\vm\release_check.ps1` there (about ten minutes) → commits and pushes → creates the GitHub release with the installer attached → uploads the same installer to itch.io with butler.

Nothing is published unless the tests and the VM check pass; a failure undoes the version bump. It needs SSH to the test VM (`-Vm`, default `critter-vm`) and butler with `BUTLER_API_KEY` set. `-SkipVmCheck` releases an installer nobody has started: only when the VM cannot be reached and the release cannot wait, and say so in the release notes. `-SkipItch` releases on GitHub only.

A v3 release is also what v2.0 installs' update checker will offer, since both read the repo's latest GitHub release.

**Before running for a minor/major release:**
1. Update `README.md` with what changed
2. Write `release-notes-vX.Y.md` for the GitHub release body
3. Ensure manual test checklist passes (see Testing section above)
4. Merge the `release-X.Y` branch into `main` and check that nothing but the website differs from what was checked. If the README names something the public cannot reach yet (a sale page, a price), that goes public first: the README is public the moment `main` is pushed.
5. A quiet PC: the build wants about 3 GB of free memory, and nothing else should be using the test VM.

Publishing needs the developer's word each time, given that day.

For patch releases, `--generate-notes` is used automatically (GitHub generates release notes from commits since the last tag).
