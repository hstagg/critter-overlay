# The Steam build

Stream C of 3.7 (`docs/release-3.7-plan.md`). Written 23 December 2026.

- **Stage 1 is built:** a Steam build of the game as it is, made by
  `.\build-v3.ps1 -Steam`.
- **Stage 2 is research only.** Talking to Steam itself, through GodotSteam,
  would be a new dependency. Nothing has been added and no SDK has been
  downloaded.
- **No Steam app exists yet,** because Valve's checks on the developer's
  account are still running. So nothing here has been near Steam.

The plan follows option A of `docs/editions-plan.md`: one app, where the
Steam build is the full edition, the free edition is the Steam demo, and
packs are DLC.

## 1. In short

**What exists now.** `.\build-v3.ps1 -Steam` makes a folder of three files
that a Steam depot can upload. It has no installer.

The game in that folder:

- is the full edition with no code;
- never checks GitHub or updates itself, because Steam does that;
- has no Admin page;
- keeps its saves in the same place as the itch copy, so an itch player who
  moves to Steam keeps everything.

Nothing changes for the itch and GitHub builds. Tests prove both halves.
`tools\soak\vm\steam_check.ps1` checks the folder on the test VM: it
starts, shows its tray icon, refuses a second copy, quits, and keeps its
saves (section 2.6 has the results).

**What we learned about Steam.** None of these needs a dependency:

- Valve's wait from paying the fee to release is 21 days, not the 30
  `docs/editions-plan.md` says.
- Valve currently takes up to 12 business days to review a build (as of
  November 2026).
- Cloud saves can be switched on in Steamworks with no code at all.
- The Steam overlay is the main risk for a see-through app. Other desktop
  companions' players report black boxes, and turning the overlay off is the
  usual fix. It is a setting in Steamworks.

**What needs the developer:** the decisions in section 5, ranked. The first
two shape everything after:

1. how the game starts with Windows on Steam;
2. what the Steam build says about itch and codes.

## 2. Stage 1: what is built

### 2.1 The pieces

| Piece | What it does |
|---|---|
| Export preset "Windows Steam" (`godot/export_presets.cfg`) | The player build's files and exe options exactly, plus the feature tag `steam`. It exports to `build-steam\`. Like the player preset, it leaves out the Admin page and the tests. |
| `edition.gd` (already there from the split) | Under the tag, the edition is full. A Founder stays a Founder. |
| `updater.gd` | Under the tag, nothing happens: no check, no download, no install. The updater never reads or writes `update.json`, because that file belongs to an itch copy on the same PC. Every line it gained is behind `if steam`. |
| Settings > App > Updates | Under the tag it says "Steam keeps Critter Overlay up to date.", with no buttons. |
| The log's START line | It says "Steam build" after the version. A crash report then shows which build it came from, and the VM check uses it to prove the tag reached the exe. |
| `build-v3.ps1 -Steam` | Native DLL, export, icon and version stamp, then the folder: `CritterOverlay.exe`, `critter_native.windows.template_release.x86_64.dll` and `THIRD-PARTY-NOTICES.txt`. It refuses a folder with any other file, an exe that carries the Admin page, or an exe stamped with the wrong version. |
| Admin page | An audit row, "The Steam build has no updater". Its Run button switches this session's updater to the Steam one and opens Settings > App. |
| `godot/steam_build_test.gd` | 46 checks, set out in 2.5. |
| CI (`.github/workflows/tests.yml`) | The check that the player pack has no Admin page and no test files now checks the Steam pack too. |
| `tools/soak/vm/steam_check.ps1` | The VM rows, in 2.6. |

### 2.2 What the installer did, and what the Steam folder does instead

The itch and GitHub copies come as an Inno Setup installer
(`installer/installer-v3.iss`). The Steam copy is a plain folder, and Steam
installs it. Each of the installer's jobs is covered, dropped or noted:

| The installer's job | On Steam |
|---|---|
| Puts the files in Program Files (or the user's own folder) | Steam puts them in its library folder (`steamapps\common\<folder>`). The game never writes into its own folder, so where it lands doesn't matter. |
| Start menu entry, optional desktop shortcut | Steam's library, and Steam's own desktop shortcut option. |
| Shows the licence before installing | Dropped. Steamworks can show an end-user licence if one is set. **The current licence says "free of charge"**, which doesn't fit a paid edition: decision 7. |
| Starts the game when it finishes | Steam's Play button. |
| One-click updates: waits for the app to let go, moves the old files aside, puts them back if the update fails, starts the app again | Steam updates the folder itself, so the updater is off (2.1). Steam doesn't change a running game's files, so an update waits until the player quits. That matters for an app that runs all day. (From general knowledge of Steam, not from a Valve page: check it on the first real update.) |
| Uninstaller, which asks whether to delete the player's data | Steam's uninstall removes the folder and asks nothing. The saves stay in `%APPDATA%\Critter Overlay`, so a reinstall picks up where the player left off. A player who wants them gone deletes that folder. |
| Uninstall removes the start-with-Windows entry | **Not covered.** After a Steam uninstall the entry points at an exe that is gone. Windows skips it without a message, but it is untidy. Valve's install script can run a clean-up step at uninstall ([installscripts](https://partner.steamgames.com/doc/sdk/installscripts)). That needs the Steam app, and it ties in with decision 1. |
| Closes a running copy before installing or uninstalling | Not needed. Steam doesn't update a running game, and the mutex below keeps to one copy. |
| Closes v2.0 and removes its old runtime folder | Dropped. Nobody installs v2.0 through Steam. A Steam copy still imports v2.0 settings it finds, as every build does. |
| Shares v2.0's installer ID, so v3 upgrades v2.0 in place | Not needed. The Steam copy is its own folder beside any itch copy. |
| **The native DLL** | It sits in the folder beside the exe, the same release DLL the installer carries. Its C++ runtime is built in (`native/README.md`), so no Visual C++ redistributable is needed, and in Steamworks the redistributables can stay off. |
| **The single-instance mutex `CritterOverlay.v3`** | Unchanged: it is in the exe, not the installer. A Steam copy and an itch copy on one PC can't run together. A second launch of either opens Settings in the one that is running. VM row `both`. |
| **File version stamps** (rcedit) | The same as the player build: icon, file and product version, names. The build checks the stamp. |
| `THIRD-PARTY-NOTICES.txt` beside the exe | Copied into the folder. |
| No code signing (none today) | Files Steam downloads don't carry the "came from the internet" mark, so Windows SmartScreen doesn't ask about them. Windows 11's Smart App Control may still question an unsigned exe. (Secondary sources only: [Microsoft on reputation](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation), [a Steam player's thread](https://steamcommunity.com/app/2432860/discussions/0/568176211023434607/).) |

### 2.3 Saves stay where they are

Every build reads and writes `%APPDATA%\Critter Overlay`, which is set once
in `project.godot`. The Steam build uses the same project file, and the
only way the tag could move its saves is a project setting overridden for
`steam`. The test fails if one ever appears. The VM's `moved` row proves it
end to end: an itch player's berries, Collection and settings are all there
in the Steam copy, and still there in the itch copy afterwards (`back`).

What the editions do on a shared PC:

- **A fresh PC that installs the Steam copy** writes `edition.json` saying
  "not a Founder". The Steam copy is full by its tag. A free itch copy on the
  same PC stays free, because a Steam purchase doesn't unlock the itch copy.
  That follows the split's own rules.
- **A player who had the game before the split** is a Founder in both
  copies.

### 2.4 Known gaps, accepted for now

- **The Steam folder runs without Steam.** Stage 1 doesn't talk to Steam, so
  anyone with a copy of the folder has the full edition. This is the same
  kind of gap as the public source code (option A accepted that), and many
  small Steam games ship without copy protection. Stage 2's ownership check
  would close the casual case. **The Steam folder must never be posted on
  GitHub or itch.**
- **The Steam build still shows itch.** The Edition and codes tab links to
  the Supporter Pack's itch page and has the code box. Valve's rules on this
  are in 3.5. The change waits on decision 2, so the 3.6 session's tab is
  left as it is.
- **Start with Windows starts the exe directly,** not through Steam. See
  decision 1. The VM's `startup` row records that the last copy run takes
  over the entry (`main.gd _heal_startup`): after the Steam copy runs once,
  Windows starts the Steam copy.

### 2.5 The tests

`godot/steam_build_test.gd` has 46 checks. It fails on the code before this
change: the preset was missing, and the updater had no Steam switch, which
gave a script error. It passes after. It checks:

- **The presets:** "Windows Steam" exists and carries only the tag `steam`.
  No other preset carries it. It takes in and leaves out exactly the player
  build's files: no Admin page, no tests. Its exe options are the player
  build's, and it exports to its own folder.
- **The save folder:** no project setting is overridden for `steam`, and the
  folder is "Critter Overlay".
- **The edition:** with the tag, a new PC is full and not a Founder, and an
  earlier player's saves make a Founder. Without the tag, a new PC is free.
- **The updater:** with the tag, on a PC whose itch copy was part way
  through an update:
  - `update.json` isn't read, and no update is reported;
  - nothing is tidied away;
  - Check now and the daily check do nothing;
  - nothing downloads or installs;
  - a stand-in GitHub hears nothing;
  - `update.json` is left byte for byte.

  The same calls without the tag behave as before: the file is read, the
  failed update is reported, the old installer is tidied away, and Check now
  reaches the stand-in.

The whole suite passed afterwards (2.6).

### 2.6 On the test VM

`steam_check.ps1` runs on the VM's desktop like `release_check.ps1`. Its
rows:

| Row | What it shows |
|---|---|
| `start` | The folder's exe, started from its folder as Steam starts it. The START line says "Steam build", the native layer loaded, a new save, and there is no script error. |
| `tray` | Windows knows exactly one tray icon for the app, at first start and after a full quit and restart. |
| `full` | Full with no code, nothing locked: the Studio opens and a 4th homemade critter is kept. |
| `second` | A second launch exits, and Settings opens in the first. |
| `quit` | Asked to close, it goes. Started again, it loads the save it wrote. |
| `both` | With the itch copy running, the Steam copy won't start beside it and opens the itch copy's Settings instead. |
| `updates` | With a local release feed, the itch copy asks it within a minute. The Steam copy never does, and leaves `update.json` untouched. |
| `moved` | The Steam copy on the itch copy's saves: all kept, full or Founder, nothing locked. |
| `back` | The itch copy again, on the same saves. |
| `startup` (info) | Where the start-with-Windows entry points after the Steam copy has run. |
| `tour` (with `-Tour`) | The settings tour on the Steam copy, with pictures. |

**Results:** see the pull request; this section is updated when the run is
in.

### 2.7 How a release would carry the Steam folder (a proposal, not built)

`release.ps1` is unchanged, so 3.6.0 ships as planned. Once the Steam app
exists, a release would add these steps after the installer's VM check
passes:

1. `build-v3.ps1 -Steam -Version X -SkipNative`, reusing the DLL the
   installer used, so both builds carry the same one.
2. `steam_check.ps1` on the VM, about five minutes more.
3. An upload with Valve's `steamcmd`, from a build script kept in
   `tools/steam/`, to a **beta branch**. Valve doesn't let a script put a
   build live on the default branch
   ([uploading](https://partner.steamgames.com/doc/sdk/uploading)). The
   developer sets it live in Steamworks after a look, so nothing reaches Steam
   players without his eyes.
4. The upload signs in with a builder account that has only the upload
   permissions, as Valve advises. Its login lives outside the repo, like
   butler's key, and its Steam Guard step is the developer's.

The demo (the free edition) would be a second folder from a second preset
(decision 2), uploaded to the demo's own app the same way.

## 3. Stage 2: what we found

Helper agents gathered these from Valve's documentation, the GodotSteam
project, and Steam Community threads on 23 December 2026. Nothing was
downloaded and nobody signed in. "Press" means a news report, not Valve's
own pages.

### 3.1 GodotSteam for Godot 4.7

- **A build exists for our Godot.** GodotSteam ships as a GDExtension that
  "works on any Godot version 4.4 and up". The newest is v4.24 (7 Nov 2026,
  Steamworks SDK 1.65). It uses Godot's normal export templates, so the rest
  of the build is unchanged
  ([releases](https://codeberg.org/godotsteam/godotsteam/releases),
  [Asset Library](https://godotengine.org/asset-library/asset/2445)).
- **The project is active, and it has moved.** The GitHub repository was
  archived on 12 Dec 2026 and moved to Codeberg. There were releases every
  month from August to November 2026.
- **What ships:** the GodotSteam library, Valve's `steam_api64.dll` and a
  small `.gdextension` file, all in the game's folder. `steam_appid.txt` is
  for testing only and must not ship
  ([Steam API](https://partner.steamgames.com/doc/sdk/api)).
- **Licence:** GodotSteam is MIT, which Valve says is fine alongside its SDK
  ([open source and the SDK](https://partner.steamgames.com/doc/sdk/uploading/distributing_opensource)).
  Valve's own files are under the Steamworks SDK agreement, and we found
  nothing that allows them in a public repository. **So neither goes in the
  repo.** `build-v3.ps1 -Steam` would fetch a pinned release and check its
  hash, as CI does for Godot.
- **Keeping it out of the other builds** is harder in Godot 4.7 than it
  should be. Leaving its files out of an export works, but Godot still lists
  the extension, which gives harmless start-up errors. Godot 4.8 adds a
  proper switch
  ([proposal 9322](https://github.com/godotengine/godot-proposals/issues/9322)).
  The clean way for 4.7: the Steam build step copies GodotSteam into the
  project, exports, and removes it again, so the itch and GitHub builds never
  see it. The game asks whether Steam is there before using it.
- **If Steam isn't running,** the start call fails politely and says why
  (`steamInitEx` returns a status;
  [GodotSteam](https://godotsteam.com/classes/main/)). The game carries on
  without Steam.
- **The other way:** a few Steam calls written into our own native DLL
  instead. It is maybe 100 to 200 lines, but the DLL every build uses would
  then need Valve's DLL beside it, or fail to load in the itch copy. Keeping
  Steam in a separate library, which is what GodotSteam is, avoids that.

### 3.2 What we would use it for

| Use | What Valve's pages say | For us |
|---|---|---|
| **Owning the game** | `BIsSubscribedApp` checks a given app, such as the full game from the demo. The start call fails for someone who doesn't own the game ([ISteamApps](https://partner.steamgames.com/doc/api/ISteamApps)). | Closes the "folder runs without Steam" gap (2.4). Not needed to launch. |
| **DLC: the Supporter Pack, seasonal packs** | Each DLC is its own small app under the game. Looks-only DLC can be "ownership only": the items ship in the game for everyone and unlock when `BIsDlcInstalled` says so. A signal arrives when it is bought mid-session ([DLC](https://partner.steamgames.com/doc/store/application/dlc)). Valve hints that DLC on day one may not be wise; it isn't forbidden. Minimum price $0.99 ([pricing](https://partner.steamgames.com/doc/store/pricing)). | This is what needs GodotSteam. Without it, Steam can sell only the game, as `docs/editions-plan.md` said. The packs' items are already in the game (`wear.gd`), so ownership-only DLC fits. |
| **Achievements from the Behaviour Book** | A new game is capped at 100 until Steam trusts it. Achievements are set and then stored. After 2018's achievement-spam games, games below Valve's confidence bar don't count towards players' profiles ([achievements](https://partner.steamgames.com/doc/features/achievements); press: [PC Gamer](https://pcgamer.com/steam-will-restrict-fake-games-which-exist-solely-for-achievement-farming)). | **Milestones, not one per page:** 10, 25, 50, 100 pages and so on, and a handful for special scenes (two dragons). The book will pass 100 pages, and one achievement per page reads as spam. The book itself still ticks every page. Valve suggests no achievements in a demo ([demos](https://partner.steamgames.com/doc/store/application/demos)). |
| **Cloud saves** | Steam Auto-Cloud needs no code. Steamworks is told which files to copy (the Windows roaming folder works), with a size and file-count limit. It copies before the game starts and after it exits. Steam asks the player which copy to keep when two PCs disagree ([cloud](https://partner.steamgames.com/doc/features/cloud)). | Possible with no dependency. Two catches. It only happens when the game is started **through Steam** (decision 1). And an all-day app copies only when it quits, so a PC that crashes or loses power keeps the newer save locally and syncs later. Leave the screen choice out, since it belongs to one PC. |
| **Rich presence** (what friends see) | A line of text from a small file uploaded to Steamworks. With nothing set, friends see Steam's plain "In-Game" ([rich presence](https://partner.steamgames.com/doc/features/enhancedrichpresence)). | Low value. A pet that runs all day doesn't need to tell friends more. |

### 3.3 The big unknown: our kind of app inside Steam

Other desktop companions on Steam show what can go wrong. Players' threads
are the main source; no developer has written it up.

- **The overlay** (Shift+Tab, notifications) hooks into any game Steam
  starts ([overlay](https://partner.steamgames.com/doc/features/overlay)).
  - Desktop Mate's and Character House's players report black or white boxes
    where the see-through window should be. Turning off the Steam overlay was
    one player's fix
    ([Character House](https://steamcommunity.com/app/4868310/discussions/0/573801622447232953/),
    [Desktop Mate](https://steamcommunity.com/app/3301060/discussions/1/594011662423440731)).
  - Our app is many small see-through windows, so the risk is greater. Steam
    could draw its notifications inside an 88-pixel critter.
  - **The developer can switch the overlay off for the whole app in
    Steamworks**, with no code (Installation > General). Players can also
    switch it off per game.
- **Steam Input** can take over controllers. Bongo Cat's developer told
  players to turn it off
  ([thread](https://steamcommunity.com/app/3419430/discussions/0/603024565119004311)).
  Our shortcuts go through the native layer, not Steam, but switching it off
  for the app in Steamworks costs nothing.
- **"Running" all day.** Started through Steam, the game shows as "In-Game"
  to friends and counts playtime the whole time.
  - Wallpaper Engine, the biggest always-running app on Steam, avoids it by
    design: it runs outside Steam and shows "In-Game" only while its
    Workshop is open
    ([Wallpaper Engine help](https://help.wallpaperengine.io/en/steam/ingame.html)).
  - Desktop Mate's players asked how to stop it counting
    ([thread](https://steamcommunity.com/app/3301060/discussions/1/594011910715761865)).
  - Spirit City's players saw Steam still showing it running after they quit
    ([thread](https://steamcommunity.com/app/2113850/discussions/0/4357870121617250601)).
  - Steam doesn't stop players starting a second game.
- **Start with Windows.** Desktop Mate's players copy the Steam shortcut into
  their Startup folder
  ([guide](https://kosgames.com/desktop-mate-auto-launch-guide-56201/)),
  which starts the game through Steam. Our entry starts the exe directly. That
  keeps "In-Game" and playtime away, but it also skips cloud saves and the
  overlay. Decision 1.
- **Steam Deck and Linux:** see-through windows are unreliable under Proton
  ([Rusty's Retirement](https://steamcommunity.com/app/2666510/discussions/0/4357871761802797422)).
  Our native layer is Windows-only anyway. Expect to mark the Deck as not
  supported.

None of this can be tested properly until a Steam client starts the game. 3.6
says how to try it before the app exists.

### 3.4 The demo, depots, review and the waits

- **The demo is its own app,** made from the game's page in Steamworks
  ("Add Demo"). It has its own depots and builds, and either a button on the
  game's page or a small page of its own. It can come out while the game is
  still Coming Soon. After it is released, the game's page must be published
  again for the "Download Demo" button to show
  ([demos](https://partner.steamgames.com/doc/store/application/demos)).
- **The demo and the game can share saves.** Valve suggests Steam Cloud for
  that. Our two builds already share the folder.
- **Valve's own pattern is ours:** one program, the full parts unlocked by
  owning the game (`BIsSubscribedApp` on the full app). Without GodotSteam,
  the demo and the full game would be two separate builds, each set by its
  tag.
- **Depots and uploading:**
  - A depot is the folder Steam ships.
  - Two small script files describe it, and `steamcmd` uploads it.
  - Patches upload only what changed, in chunks of about 1 MB.
  - Uploads use a builder account with just the upload permissions; Steam
    Guard may ask for a code once.
  - The default branch is set live by hand
    ([uploading](https://partner.steamgames.com/doc/sdk/uploading)).
- **Build review:** Valve installs through Steam on a clean machine and
  presses Play. Valve checks:
  - the game starts without crashing;
  - it can be quit from inside the game (our tray's Quit should count);
  - it matches the store page;
  - Cloud and achievements work if they are switched on;
  - the developer has played the build through Steam in the last 7 days.

  Valve's pages say nothing about overlay-style apps
  ([review](https://partner.steamgames.com/doc/store/review_process)).
- **The fixed waits:**
  - **21 days** from paying the fee to release for a first game; the identity
    and tax checks "may take up to 30 days"
    ([onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding)).
    The editions plan's "30 days" should read 21.
  - Coming Soon for at least two weeks before release
    ([release dates](https://partner.steamgames.com/doc/store/release_dates)).
  - Store page review: "3 to 5 business days" by Valve's pages. Build
    reviews were running at up to 12 business days in November 2026
    (press: [VGC](https://www.videogameschronicle.com/news/steam-says-its-running-behind-when-reviewing-pre-release-games-because-of-how-many-re-reviews-it-has-to-do/)).
    Plan on 12, and allow a second round, since a failed review starts
    again.
  - The order is store page, then build review, then Release, which is
    pressed by hand ([releasing](https://partner.steamgames.com/doc/store/releasing)).
  - For Next Fest, the demo goes to review 3 to 5 weeks ahead
    ([Next Fest](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest)).

### 3.5 Valve's rules on selling and codes inside a Steam game

- Anything bought **inside** a Steam game must go through Steam's own
  payments ([microtransactions](https://partner.steamgames.com/doc/features/microtransactions)).
- Steam keys may be sold elsewhere, as long as Steam buyers don't get a worse
  deal ([keys](https://partner.steamgames.com/doc/features/keys)).
- We found no rule that allows or forbids, inside a Steam game:
  - links to a shop elsewhere (the Supporter Pack's itch page);
  - mentioning the free edition on itch or GitHub;
  - a box that redeems codes sold elsewhere.

  That is probably in the distribution agreement, which only the account
  holder can read.
- **Recommendation:** the Steam build shows no buy links to itch, and the
  question goes to Valve in writing before the Steam build keeps a code box.
  Decision 2.

### 3.6 What can be tried before the Steam app exists

- **Steam's own "Add a non-Steam game" button.** This needs no dependency and
  no app of ours. Add the Steam folder's exe to a signed-in Steam client and
  start it from Steam. The overlay then hooks it, so it shows the overlay on
  our windows, Steam Input, and the "In-Game" state, before anything is
  built.
  - It needs a Steam account signed in on a test machine. That sign-in is
    the developer's (or a spare account's); Claude never signs in for him.
  - The VM has no graphics card, and the overlay doesn't hook software
    drawing, so it may prove little there. A real PC is the better test.
  - Claude doesn't open windows on the developer's PC, so he would run it
    himself.
- **Valve's public test app, Spacewar (app 480).** Many developers test
  GodotSteam against it before they have their own app
  ([SteamDB](https://steamdb.info/app/480/config)). It needs GodotSteam in a
  test build (the dependency decision) and a signed-in Steam client, the
  same as above.
- **Needs the developer's own Steamworks access:** creating the app, the
  demo and DLC, depots, the builder account, the Steamworks settings (overlay
  off, Steam Input off, Cloud), and uploading.

## 4. Recommendation

1. **Ship stage 1 as the first Steam build.** It needs no dependency, it
   passes the same checks as the player build, and it is ready for Valve's
   build review the day the app exists.
2. **In Steamworks, once the app exists:**
   - switch the Steam overlay off for the app;
   - switch Steam Input off;
   - leave the redistributables off;
   - try the overlay on a real PC (3.6) before deciding to switch it back on.
3. **Start with Windows stays direct** (decision 1), as Wallpaper Engine
   does. Starting with Windows shouldn't show the player as "In-Game" all
   day or need Steam running. Starting from Steam's Play button still counts
   as Steam.
4. **GodotSteam when the first Steam DLC is ready, not before.** It is the
   right tool: MIT, active, a separate library, and it fails politely. But
   until a pack is sold on Steam, all it would add at launch is achievements
   and an ownership check, and neither is needed to launch. Fetch it at build
   time and add it to the Steam build only (3.1).
5. **A demo preset next** (decision 2): a second tag, `steam_demo`, with the
   updater off and the free edition. It is about a day's work once the codes
   question is answered.

## 5. The developer's decisions, ranked

1. **Start with Windows on Steam.**
   - **(a) Direct,** as now (recommended). Steam doesn't see those runs: no
     "In-Game" all day, no playtime, and no cloud sync for them.
   - **(b) Through Steam** (a `steam://` link in the start-up entry). Friends
     see "In-Game" all day and playtime counts. Cloud saves sync, but Steam
     must start first.
2. **What the Steam build says about itch and codes.** Recommended: no links
   to buy on itch inside the Steam build; ask Valve in writing whether a
   Steam player may redeem a code bought on itch; and the demo is the free
   edition with no code box until Valve answers. It changes the Edition and
   codes tab, which the 3.6 session owns, so it happens after 3.6.0 ships.
3. **GodotSteam, a new dependency: yes, and when.** Recommended: yes, for
   the first Steam DLC (February in the editions plan). Fetched at build
   time, in the Steam build only.
4. **The Steam overlay: off for the app** (recommended), until a test on a
   real PC shows it behaves.
5. **Steam Cloud: on, through Auto-Cloud** (no code), for the saves that
   matter (economy, edition, codes, homemade critters). Leave out what
   belongs to one PC. Only useful with 1(b), or when started from the Play
   button.
6. **Achievements: milestones from the Behaviour Book,** about 10 to 20, not
   one per page. They come with GodotSteam.
7. **The licence text.** `installer/license.txt` says "free of charge" and
   "non-commercial". A paid edition needs wording that fits. Steamworks can
   show an end-user licence; it is optional.
8. **Steam Deck: marked not supported.** It is a store setting, decided
   with the store page.

## 6. What waits on whom

| Who | What |
|---|---|
| Valve | The account checks, then the app exists. |
| The developer | Section 5. Creating the app, the demo and the builder account. Signing a Steam client in on a test machine (3.6). Asking Valve the codes question (3.5). |
| Claude, now | Keep stage 1 merged up with 3.6 as it moves. Draft the Steamworks settings list and the upload scripts (`tools/steam/`), without credentials. The demo preset, once decision 2 is made. |
| Claude, after decision 3 | GodotSteam in the Steam build: fetched and pinned, the ownership check, DLC for the packs, the book's milestones. |
