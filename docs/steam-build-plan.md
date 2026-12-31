# The Steam build

Stream C of 3.7 (`docs/release-3.7-plan.md`). Written 23 December 2026.

- **Stage 1 is built:** a Steam copy of the game as it is today, made by
  `.\build-v3.ps1 -Steam`.
- **Stage 2 is research only.** Nothing has been added to the game for it and
  nothing has been downloaded.
- **No Steam app exists yet,** so nothing here has been near Steam itself.

The plan follows option A of `docs/editions-plan.md`. On Steam that means:

- the game is the full edition;
- the free edition is the Steam demo;
- the Supporter Pack and seasonal packs are DLC (paid extras).

Sections 1 and 2 are for the developer. Section 3 says what was built,
section 4 what was found, and the appendix holds the detail for whoever
works on the code.

## 1. In short

**What exists now.** One command makes the Steam copy: a folder of three
files, with no installer, ready to hand to Steam. That copy:

- is the full edition;
- never looks for updates itself, because Steam does that;
- has no Admin page;
- keeps its saves in the same place as the itch copy, so an itch player who
  moves to Steam keeps everything.

Nothing changes for the itch and GitHub copies. Automatic tests check both.
On the test VM, a script checks that the Steam copy starts, shows its tray
icon, refuses a second copy, quits and keeps its saves (section 3.5).

**What we learned about Steam,** with sources in section 4:

- **The demo may miss Desktop Companion Fest (14 to 18 January).** No Steam
  app exists yet, and the game's page has to be sent to Valve before a demo
  can be. A demo sent on 4 January comes back by 11 January at Valve's normal
  speed, but Valve said in November it was taking up to 12 working days,
  which is 20 January. The game's page alone can still make the fest.
- **Valve asks that a game doesn't link to other shops.** The game's itch
  links should go from the Steam copies (2.1).
- **Asking Steam anything probably shows the player as "In-Game" until they
  quit.** So the game should ask only when Steam started it (2.5).
- The Steam overlay (Steam's own layer drawn over games) is untested with
  small see-through windows like ours.
- Selling the packs on Steam needs a free add-on called GodotSteam (section
  4.1). Everything else in stage 1 works without it.
- Valve's wait from paying the app fee to release is 21 days, not the 30 that
  `docs/editions-plan.md` says.

**What needs the developer:** the decisions in section 2, in the order they
are needed. The first one is needed now.

### Steam words used here

| Word | What it means |
|---|---|
| Steamworks | Valve's website for developers, where the game, the demo and the DLC are set up. |
| Demo | A separate small app on Steam, linked to the game's page. Ours would be the free edition. |
| DLC | A paid extra for the game, each with its own small store entry. |
| Depot | The set of files Steam downloads to players. For us, the three-file folder. |
| Branch | Not a code branch: a version of the game on Steam. Players get the **default** branch; a **beta** branch is a private one to check a build first. A build goes live on the default branch when someone presses "set live" in Steamworks. |
| Builder account | A second Steam account that can only upload builds, so the main account's password is never on a build machine. |
| Steam Guard | Steam's sign-in code, sent by email or the phone app. |
| Overlay | Steam's layer drawn over a game: Shift+Tab, chat, Steam's screenshots, pop-ups. |
| Steam Input | Steam taking over game controllers. We have none to take over. |
| Redistributables | Microsoft helper packages Steam can install with a game. Ours needs none. |
| GodotSteam | A free add-on (MIT licence) that lets a Godot game talk to Steam: who owns the game, its DLC, achievements. |
| Dependency | Someone else's code shipped inside our game. GodotSteam would be one, which CLAUDE.md says needs discussing first. |

## 2. The developer's decisions, by when they are needed

The dates come from `docs/editions-plan.md`:

- 3.6.0, whose free edition is the demo, ships on 4 January, and the demo is
  sent to Valve that day;
- Desktop Companion Fest runs 14 to 18 January;
- the Supporter Pack becomes Steam DLC from 1 February;
- the Steam launch is in early March.

### 2.1 Now: what the demo says about itch and codes

**Recommended:**

- The demo (the free edition) has no links to buy anything on itch.
- Its locked cards point to the game's Steam page ("wishlist"), not to itch.
- It has no code box.
- The full Steam copy also loses the itch buy link.
- In both, Settings' **Help** opens the game's Steam page instead of its itch
  page, which is a shop too.
- The critter guide's link (**Open the guide**) can stay for launch. It goes
  to GitHub, which isn't a shop, though the free edition can be downloaded
  there. A guide on Steam could replace it later.
- The full Steam copy hides the code box until Valve says whether a Steam
  player may redeem a code bought on itch.
- Codes already redeemed on itch keep working in the Steam copy, because they
  are in the shared saves.

**Why:** Valve's review notes say anything bought in a game goes through
Steam, and that a game shouldn't link to other shops. They also say a demo
can't sell anything inside it. We found nothing on codes bought elsewhere
(section 4.5).

**If no:** the demo goes as the free edition is today, with itch links and
the code box. It may pass review, or it may be sent back, which costs another
review.

**The trade-off:** Steam players can't buy the Supporter Pack until it is
Steam DLC (section 2.3).

**The work:**

- A demo build, made like the Steam copy, once 3.6.0 is finished.
- Changes to the Edition and codes tab and the lock lines under the Steam
  builds. These are the 3.6 session's screens, so it is done with that
  session or after 3.6.0 ships.
- **For the developer:**
  - The game's page sent to Valve as soon as Steam lets the app be created.
    Valve asks for 7 working days; its reviews take 3 to 5.
  - The fest's own page in Steamworks, which only he can open: its opt-in
    deadline may already have passed (4.4).
  - The question to Valve about codes. Claude can draft it; he sends it from
    Steamworks support. We don't know how long Valve takes to answer.

**Needed by:** now, so the demo can go the day 3.6.0 is out. If the fest is
missed, `docs/editions-plan.md` already covers it: the page goes up when it
clears.

### 2.2 When the app and the demo exist: the Steamworks settings

These are settings in Steamworks, not code. All of them can be changed again
later.

| Setting | Recommended | Why | What it costs |
|---|---|---|---|
| Steam overlay | **Off**, for the game and the demo, unless a test shows it is harmless | We found nobody who has tried it with many small see-through windows like ours. The evidence against it is thin: one player of another companion fixed a black box by turning it off (4.3). Off is the safe start. | Players lose Shift+Tab, Steam's screenshot key and Steam chat over the game. Buying DLC inside the game uses the overlay, and achievement pop-ups may too (not confirmed). A DLC "Buy" button can open Steam's own store page instead. **To check:** Steamworks has the box, but Valve's page describes it only for apps of the "Software" kind. |
| Steam Input | Off | We have no controller support for Steam to take over. | Nothing. |
| Redistributables | None | The game needs no Microsoft helper packages. | Nothing. |
| Steam Cloud (saves copied between PCs) | **Off for now** | With the start-with-Windows choice in 2.5, Steam rarely sees the game start or stop, so it would rarely copy. When the saves change outside Steam, Steam can ask the player which copy to keep, and the wrong answer loses progress. Valve also tests Cloud in its review if it is on. The Privacy text ("saved on this computer and nowhere else") would have to change too. | Players with two PCs don't get their progress on both. Reconsider after launch if players ask. |
| Steam Deck | Not supported | Our see-through windows rely on Windows; on Steam Deck and Linux they are unreliable. | Probably set already with the store page. |

**Before switching the overlay back on:** try it on a real PC (section 4.6).
That needs Steam signed in on a PC that has the Steam copy, which is the
developer's own sign-in.

### 2.3 By mid-January: GodotSteam (a new dependency)

**Recommended: yes, in the launch build.**

- The Supporter Pack as Steam DLC (1 February in the editions plan) can't
  work without it.
- It is free (MIT), actively kept, and separate from our own code.
- If Steam isn't running, it says so and the game carries on.
- It goes into the Steam copies only, never the itch or GitHub ones.
- Valve's files that come with it can't go in the public repository as far
  as we found, so the build would fetch them.

**If no:** Steam sells the game and nothing else. The packs stay itch codes,
and section 2.1 may not allow those in the Steam copy. There would also be no
ownership check (2.4) and no achievements (2.6).

**The work:**

- For Claude: the build step, the ownership check, the packs as DLC, and
  tests. It is a bigger job than stage 1, which took an afternoon.
- **For the developer:** a test on a PC signed in to Steam, using Valve's
  public test app (section 4.6).

**A timing point:** the plan sells the Supporter Pack from 1 February, before
the March launch, so it is DLC on day one. Valve's DLC page says that "might
not be a good idea", though it is allowed. The Pack is already on sale on
itch, so it isn't a piece cut out of the game. The developer may still prefer
to put the DLC on sale a few weeks after launch. GodotSteam would be in the
launch build either way.

**Needed by:** mid-January, so the full build can go to Valve around
1 February. That leaves time for a second review before an early-March
launch. `docs/split-build-plan.md` put this decision in February; the DLC
date pulls it forward.

### 2.4 By mid-January: copy protection

The Steam copy as built doesn't ask Steam who owns it, so a copy of its
folder works anywhere (section 3.4). The options:

- **(a) None at launch.** Many small games ship like this, and option A
  already accepted that the public source can be built unlocked.
- **(b) GodotSteam's ownership check (recommended, with 2.3).** The game asks
  Steam whether the player owns it, and runs as the free edition if not.
  - It asks only when Steam started it. Started by Windows, it uses the last
    answer Steam gave (2.5 says why).
  - That answer lasts a set number of days (30, say), so a paying player is
    never locked out by a PC that is offline or a Steam that isn't running.
- **(c) Valve's DRM wrapper** (DRM: copy protection Steam wraps round the
  game). No code, but every start then goes through Steam, which undoes 2.5's
  recommendation. Valve itself says it stops only casual copying, and that it
  can set off antivirus programs
  ([DRM](https://partner.steamgames.com/doc/features/drm)).

**If no to (b):** (a).

**Needed by:** with 2.3.

### 2.5 By mid-January: how the game starts with Windows on Steam

**(a) It starts itself directly, as now (recommended).** Wallpaper Engine's
help gives this as the way not to show as "In-Game" all day.

- Friends don't see "In-Game" all day, and Steam counts no playtime for those
  runs.
- A player who starts it from Steam's Play button still shows "In-Game" until
  they quit the critters.
- **It needs one rule once GodotSteam is in (2.3).** Asking Steam anything,
  even from a game Windows started, very likely shows "In-Game" until the
  game quits. So a copy Windows started doesn't ask: it uses the answer Steam
  gave last time (2.4). A DLC bought while it runs unlocks at the next start
  from Steam, or when the player presses a "Check Steam" button.
- **The catch:** Steam doesn't know a directly started copy is running.
  - Windows doesn't let a running program's files be replaced, so a Steam
    update while the critters run probably fails until the player quits them.
    We found no page that says what Steam does then.
  - An uninstall while they run may leave files behind.
  - Under (b) Steam knows the game is running and waits.
  - **To be proven** on the first real update, through a beta branch, before
    any player sees it.

**(b) Through Steam.** The start-up entry asks Steam to start the game.

- Friends see "In-Game" all day and playtime counts.
- Updates wait for the player to quit.
- If Steam isn't set to start with Windows, Steam starts first (its window,
  or its sign-in).

**If (a), and the update test shows a problem:** switch to (b).

**The work:** (a) is built. (b) is small: the game already writes its own
start-up entry, and would write Steam's instead.

**Needed by:** before the full build goes to Valve around 1 February.

### 2.6 Later: achievements

**Recommended:** milestones from the Behaviour Book, about 10 to 20 (10, 25,
50 and 100 pages, and a few for special scenes), not one per page.

- **Why:** a new game is limited to 100 achievements, and Steam can stop
  counting a game's achievements on players' profiles if they look like spam.
- **The work:** each one needs a name, a line of text and two icons (art),
  plus GodotSteam (2.3) and the Book (stream A).
- **If no:** no achievements; nothing else changes.
- **Needed by:** after launch is fine.

### 2.7 A note, not a decision: the licence

`installer/license.txt`, which is also the repository's `LICENSE`, says
permission to use the game is "granted, free of charge … for personal,
non-commercial purposes".

- Read plainly, "free of charge" is about the permission, not the price of a
  copy. That is the usual wording, and it probably fits a paid edition, on
  itch from 4 January as well as on Steam.
- Steamworks can show a licence before install; it is optional.
- Claude isn't a lawyer. If it matters to him, someone qualified should read
  it before the itch sale.

### 2.8 What each release will cost him, once Steam is in

- **Signing in:** a Steam Guard code when the build machine first signs in
  with the builder account, and now and then after.
- **Going live:** pressing "set live" in Steamworks after a look at the beta
  branch.
- **Before each Valve review (before launch):** playing the build through
  Steam himself within the 7 days before. Valve asks for that.

## 3. Stage 1: what is built

### 3.1 The Steam copy

`.\build-v3.ps1 -Steam -Version X` builds the game and puts three files in
`build-steam\`:

- the game;
- the small Windows library the game uses (start with Windows, one copy
  at a time, the pause shortcut);
- the notices for the free software inside.

The build refuses to finish if:

- the folder has any other file;
- the Admin page got in;
- the version stamp is wrong.

In the game:

- **The edition is full.** A player from before the split is still a Founder.
- **Updates:** the updater does nothing. It doesn't check, download or
  install, and it doesn't touch the itch copy's update notes.
- **Settings > App > Updates** says "Steam keeps Critter Overlay up to date."
  with no buttons.
- **Settings > App > Privacy** no longer says the app asks GitHub for new
  versions once a day, because the Steam copy never does.
- **Log:** its first line says "Steam build", so a crash report shows which
  copy it came from.
- **The Admin page** (in the developer's admin build) gains a row, "The Steam
  build has no updater". Its button shows the Steam copy's Updates row.

The appendix lists the files.

### 3.2 What the installer did, and what the Steam copy does instead

The itch and GitHub copies come with an installer. Steam installs the Steam
copy itself. Each of the installer's jobs:

| The installer's job | On Steam |
|---|---|
| Puts the game in Program Files | Steam puts it in its own library folder. The game never writes into its own folder, so where it lands doesn't matter. |
| Start menu entry, desktop shortcut | Steam's library and Steam's own shortcut option. |
| Shows the licence | Dropped; Steamworks can show one (2.7). |
| Starts the game when it finishes | Steam's Play button. |
| Updates the game in one click | Steam updates it. The game's own updater is off. Whether Steam can update a copy it doesn't know is running is in 2.5. |
| Uninstalls, asking whether to delete the player's data | Steam's uninstall removes the game and asks nothing. The saves stay, so a reinstall picks up where the player left off. |
| Removes the start-with-Windows entry on uninstall | **Not covered.** After a Steam uninstall the entry points at a game that is gone. Windows probably skips it quietly (not tested). Valve's install script can run a clean-up at uninstall, with care: it also runs when a player asks Steam to verify the files, and the entry may belong to an itch copy. Recommended later, if players notice. |
| Closes a running copy first | Not covered under 2.5 (a); see the catch there. |
| Upgrades v2.0 in place | Not needed. The Steam copy still imports v2.0 settings it finds, as every copy does. |
| The Windows library beside the game | In the folder, the same one the installer carries. It needs no Microsoft helper packages. |
| One copy at a time | Built into the game, not the installer. A Steam copy and an itch copy can't run together. A second start opens Settings in the running copy, except that the Steam copy takes over from a running itch copy (3.4). |
| Version stamps and icon | The same as the itch copy; the build checks them. |
| No code signing (none today) | Files Steam downloads don't carry the "came from the internet" mark, so Windows SmartScreen doesn't ask about them. Windows 11's Smart App Control may still question an unsigned program (secondary sources: [Microsoft on reputation](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation), [a Steam player's thread](https://steamcommunity.com/app/2432860/discussions/0/568176211023434607/)). |

### 3.3 Saves stay where they are

Every copy reads and writes `%APPDATA%\Critter Overlay`. A test fails if the
Steam copy is ever given a different folder. The VM run checks it end to end:

- an itch player's berries, Collection and settings are all there in the
  Steam copy;
- they are still there in the itch copy afterwards.

On a PC with both copies:

- **The Steam copy on a new PC** is full by itself. It records that this PC
  is not a Founder, so a free itch copy installed later stays free: buying on
  Steam doesn't unlock the itch copy.
- **A player who had the game before the split** is a Founder in both.
- **Homemade critters made in the Steam copy** stay in a free itch copy.
  Free refuses to add more past its limit, and nothing is ever deleted (the
  split's rule).

### 3.4 Known gaps

- **The Steam copy runs without Steam.** Until GodotSteam's ownership check
  (2.4), a copy of the folder works anywhere. **The Steam folder must never
  be posted on GitHub or itch.**
- **The Steam copy still links outside Steam:** the Supporter Pack link and
  the code box in the Edition and codes tab, Help (the itch page), and the
  critter guide (GitHub). That waits on 2.1.
- **A Steam buyer with the free itch copy still running** got the free one:
  only one copy runs at a time, and pressing Play on Steam opened Settings in
  the copy that was there. Fixed in 3.7 (the developer's go, 31 December). The
  Steam copy asks a running itch copy to save and quit, waits for it, then
  starts on what it saved.
  - Every public v3 release answers the request; it needs no update. v2.0,
    the old Python app, isn't asked, and runs beside the Steam copy.
  - The itch copy is never ended by force. If it hasn't gone after ten
    seconds, pressing Play opens its Settings, as before. That is also what
    happens if the itch copy runs as administrator, which Windows lets no
    ordinary program close.
  - It works one way only. An itch copy started while the Steam copy runs
    opens Settings in the Steam copy.
  - A Steam demo must not take over from the full Steam copy.
- **Start with Windows starts the game directly** (2.5). The last copy run
  takes over the entry, so after the Steam copy runs once, Windows starts the
  Steam copy.
- **Uninstalling an older itch copy reaches into the Steam copy.** Fixed in
  3.7 (the developer's go, 31 December). Before that, the itch uninstaller
  closed any running copy, removed the start-with-Windows entry whoever's it
  was, and a Yes to deleting the data deleted the Steam copy's progress too,
  without saying so. Now:
  - The Steam copy leaves a small file, `steam-copy.txt`, beside the saves at
    each start. Where it is, the itch uninstaller deletes nothing and doesn't
    ask: it says that everything stays because the Steam copy uses it. That
    holds after the Steam copy is uninstalled too, since Steam leaves the
    saves for a reinstall.
  - On a PC without that file, the question says that every copy on the PC
    shares the data. It doesn't name Steam: whoever sees it has no copy from
    there.
  - It closes the game and removes the entry only when they are its own.

  **What this can't reach:** an itch copy of 3.6.0 or older keeps its old
  uninstaller until it updates, and a Yes there still deletes everything but
  the Founder mark and the codes. A Steam demo would have to leave the same
  file.
- **Two copies on different versions.** If one copy is newer and its release
  changed how saves are written, the older one plays without saving rather
  than damage them. So Steam should be set live on the day the other copies
  are released.

### 3.5 How it was checked

- **Tests:** a new test file with 46 checks. It failed on the code before this
  change and passes after. It checks that:
  - the Steam build is set up like the itch build, apart from its tag;
  - the saves don't move;
  - the edition is full on Steam and unchanged elsewhere;
  - the updater does nothing on Steam, while the same calls without the tag
    behave as before.
- **The Settings tests** also build Settings > App as the Steam copy shows it
  (one line, no buttons), and check that its Privacy text says Steam does the
  updating.
- **The whole test suite** runs on GitHub on every push to the pull request.
- **The GitHub check** that the itch build carries no Admin page now checks
  the Steam build too.
- **On the test VM,** `tools\soak\vm\steam_check.ps1` runs the rows below. All
  of them last passed there on 31 December, coming from the public 3.6.0, with
  that day's changes and the new installer. They pass on GitHub's own Windows
  machines (Server 2022 and 2025) too, where the script can also run.

| Row | What it shows | Result |
|---|---|---|
| `start` | The Steam copy starts from its folder as Steam starts it, says "Steam build", and makes a new save | Pass |
| `tray` | Exactly one tray icon, at first start and after a restart | Pass |
| `full` | Full with no code: the Studio opens and a 4th homemade critter is kept | Pass |
| `second` | A second start exits and opens Settings in the first | Pass |
| `quit` | Asked to close, it goes; started again, its save is there. After all those starts there is no updates folder, which the updater would have made | Pass |
| `updates` | The itch copy asks a stand-in GitHub for updates. Then, with its "checked today" mark cleared so any updater would ask, the Steam copy never does, and leaves the itch copy's update notes alone | Pass |
| `moved` | The Steam copy on the itch copy's saves: all kept, nothing locked | Pass |
| `startup` | Where the start-with-Windows entry points afterwards (information only) | The Steam copy |
| `both` | With the itch copy running, starting the Steam copy makes the itch copy save and quit, and the Steam copy starts on its saves. An itch copy started beside the Steam copy leaves, and Settings opens in the Steam copy | Pass |
| `back` | The itch copy again, on the same saves | Pass |
| `left` | The itch copy is updated to this version and then uninstalled, both while the Steam copy runs: it says the data stays, and every file does; the Steam copy goes on running, keeps its start-up entry and starts again on the same saves | Pass |
| `own` | With no Steam copy, it asks, says that every copy shares the data, and doesn't name Steam; at No, the itch copy closes by itself, its entry goes and every file stays | Pass |
| `scripts` | No script error in the Steam folder's own files, run by an engine that reports them (added 28 December) | Pass |
| `tour` | The settings tour on the Steam copy, with pictures | Pass: 24 windows on the screen as drawn |

**Script errors have a row of their own, `scripts`.** A build made for players
never writes "SCRIPT ERROR": a small project with three deliberate mistakes
(25 December) had all three reported by the test kind of build and none by the
players' kind, which carried on. So that row runs the Steam folder's own files
on the test kind of engine, as `release_check.ps1` does, and looks there. The
other rows show that the windows, the saves and the updates behave, not that
no script failed.

### 3.6 How a release would carry the Steam copy (a proposal, not built)

`release.ps1` is unchanged, so 3.6.0 ships as planned. Once the Steam app
exists, a release would add these steps after the installer's VM check:

1. Build the Steam copy with the same Windows library as the installer.
2. Run `steam_check.ps1` on the VM (it took five minutes).
3. Upload with Valve's upload tool (`steamcmd`) to a **beta branch**. Valve
   doesn't let a script put a build live
   ([uploading](https://partner.steamgames.com/doc/sdk/uploading)). The
   developer sets it live after a look, so nothing reaches Steam players
   without him seeing it.
4. Upload with the builder account. Its login lives outside the repository,
   like the itch upload key, and its Steam Guard code is his.

The demo would be a second folder from a second build setting, uploaded to
the demo's own app the same way.

## 4. Stage 2: what we found

Helper agents gathered these from Valve's documentation, the GodotSteam
project and Steam Community threads on 23 December 2026, and the claims the
advice rests on were then checked at their sources a second time. Nothing was
downloaded and nobody signed in. "Press" means a news report, not Valve's own
pages. Players' threads are a few people's reports, not proof.

### 4.1 GodotSteam for our Godot

- **A build exists for our Godot.** The newest, v4.24 (7 Nov 2026), "works on
  any Godot version 4.4 and up"
  ([releases](https://codeberg.org/godotsteam/godotsteam/releases),
  [Asset Library](https://godotengine.org/asset-library/asset/2445)).
- **It is active, and it has moved.** The GitHub repository was archived on
  12 Dec 2026 and moved to Codeberg. There were releases every month from
  August to November 2026.
- **Licence:** GodotSteam is MIT, which Valve says is fine alongside its own
  files ([open source and Steam](https://partner.steamgames.com/doc/sdk/uploading/distributing_opensource)).
  Valve's own files are under Valve's agreement, and we found nothing that
  allows them in a public repository. **So neither goes in the repository;**
  the Steam build would fetch a fixed release and check it.
- **Open faults in our Godot version:** we found two, both about online play,
  which we don't use
  ([894](https://codeberg.org/godotsteam/godotsteam/issues/894),
  [922](https://codeberg.org/godotsteam/godotsteam/issues/922)). We found no
  open report of it failing to load or crashing.
- **Keeping it out of the itch and GitHub copies** is simple in our Godot
  version: we tried it with our own Windows library (appendix).
- **If Steam isn't running,** GodotSteam reports it and the game carries on
  without Steam ([GodotSteam](https://godotsteam.com/classes/main/)).
- **The alternative,** Steam calls written into our own Windows library, would
  make every copy, itch included, need Valve's files to start. GodotSteam,
  being separate, avoids that.

### 4.2 What GodotSteam would be for

| Use | What Valve's pages say | For us |
|---|---|---|
| **Who owns the game** | Steam can say whether the player owns the game, from the game or from the demo ([ISteamApps](https://partner.steamgames.com/doc/api/ISteamApps)). | The copy protection in 2.4. |
| **DLC: the Supporter Pack, seasonal packs** | Each DLC is its own small store entry under the game. Looks-only DLC can ship inside the game for everyone and unlock when Steam says it is owned, even mid-session ([DLC](https://partner.steamgames.com/doc/store/application/dlc)). Allowed on day one, though Valve says it "might not be a good idea". Lowest price $0.99 ([pricing](https://partner.steamgames.com/doc/store/pricing)). | The packs' items are already in the game, so this fits. It is the main reason for GodotSteam (2.3). |
| **Achievements** | A new game is limited to 100. Since 2018, games Valve doesn't trust yet don't count towards players' profiles; Valve doesn't say how a game earns that trust ([achievements](https://partner.steamgames.com/doc/features/achievements); press: [PC Gamer](https://pcgamer.com/steam-will-restrict-fake-games-which-exist-solely-for-achievement-farming)). Valve suggests none in a demo ([demos](https://partner.steamgames.com/doc/store/application/demos)). | Milestones from the Behaviour Book (2.6). |
| **Cloud saves** | Needs no code: Steamworks is told which files to copy. It copies before the game starts and after it exits, and only for starts through Steam. When two PCs disagree, Steam asks the player which copy to keep ([cloud](https://partner.steamgames.com/doc/features/cloud)). | Off for now (2.2). |
| **What friends see** | A line of text instead of Steam's plain "In-Game" ([rich presence](https://partner.steamgames.com/doc/features/enhancedrichpresence)). | Not worth it. |

### 4.3 The big unknown: our kind of app inside Steam

Other desktop companions on Steam show what can go wrong:

- **The overlay** is added to games Steam starts
  ([overlay](https://partner.steamgames.com/doc/features/overlay)). A game
  Windows starts directly probably doesn't get it.
  - Character House's and Desktop Mate's players report black or white boxes
    where the see-through window should be
    ([Character House](https://steamcommunity.com/app/4868310/discussions/0/573801622447232953/),
    [Desktop Mate](https://steamcommunity.com/app/3301060/discussions/1/594011662423440731)).
    One Character House player fixed it by turning the overlay off. The other
    fixes were graphics settings, and Desktop Mate's developer blamed a heavy
    graphics load, not the overlay.
  - Ours is many small see-through windows, so we can't tell from theirs. Our
    guess, untested: Steam might draw a pop-up inside one 88-pixel critter.
  - Steamworks has a box for it (Installation > General Installation, "Enable
    Steam Overlay for Application"). Valve's page describes it for "Software"
    apps, where the overlay starts off, and doesn't say whether a game can
    use it to turn the overlay off. Players can turn it off for one game.
- **Steam Input:** Bongo Cat's developer told players to turn it off
  ([thread](https://steamcommunity.com/app/3419430/discussions/0/603024565119004311)).
  Our shortcuts don't go through Steam.
- **"In-Game" all day.** Started through Steam, the game shows as "In-Game"
  to friends and counts playtime the whole time.
  - Wallpaper Engine's help says to start it directly to avoid that, and that
    it shows "In-Game" only while its Workshop or editor is open
    ([Wallpaper Engine help](https://help.wallpaperengine.io/en/steam/ingame.html)).
  - **Starting directly isn't enough once a game talks to Steam.** Steam
    watches the program that made the first call and shows the game as running
    until that program ends. Valve's pages don't say so; the makers of a
    widely used Steam add-on do
    ([Steamworks.NET](https://steamworks.github.io/faq/)), and so does
    another project that hit it
    ([its fix](https://github.com/FAForeverRustClient/FAForeverRustClient/pull/366)).
    Hence the rule in 2.5. To be tested (4.6).
  - Desktop Mate's players asked how to stop it counting
    ([thread](https://steamcommunity.com/app/3301060/discussions/1/594011910715761865)).
  - Spirit City's players saw Steam still showing it running after they quit
    ([thread](https://steamcommunity.com/app/2113850/discussions/0/4357870121617250601)).
  - Good news: "In-Game" doesn't stop a player starting another game.
- **Start with Windows.** Desktop Mate's players copy its Steam shortcut into
  Windows' Startup folder
  ([guide](https://kosgames.com/desktop-mate-auto-launch-guide-56201/)), which
  starts it through Steam. Ours starts the game directly (2.5).
- **Steam Deck and Linux:** see-through windows are unreliable there
  ([Rusty's Retirement](https://steamcommunity.com/app/2666510/discussions/0/4357871761802797422)),
  and our Windows library is Windows-only anyway (2.2).

None of this can be tested properly until Steam starts the game. Section 4.6
says how to try it before the app exists.

### 4.4 The demo, uploading, review and the waits

- **The demo is its own app,** made from the game's page in Steamworks
  ("Add Demo"). It has its own files and builds, and either a button on the
  game's page or a small page of its own. It can come out while the game is
  still Coming Soon. After the demo is released, the game's page must be
  published again for its "Download Demo" button to show
  ([demos](https://partner.steamgames.com/doc/store/application/demos)).
- **The demo and the game can share saves.** Ours already share their
  folder.
- **Valve's suggested way to build a demo** is one program for both, with the
  full parts unlocked when Steam says the player owns the game. That needs
  GodotSteam, and it asks Steam at every start (2.5). Without it, the demo and
  the game are two builds of the same code, each set by its tag. That works
  today and is what we would do first.
- **Uploading:** Valve's tool uploads the folder, and only what changed after
  the first time. A beta branch and "set live" are in the word list
  ([uploading](https://partner.steamgames.com/doc/sdk/uploading)).
- **Build review:** Valve installs the game through Steam on a clean machine,
  presses Play, and checks:
  - that it starts without crashing;
  - that it can be quit from inside the game (our tray's Quit should count);
  - that it matches the store page;
  - that Cloud and achievements work, if they are on;
  - that someone has played the build through Steam for five minutes in the
    last 7 days.

  Valve's pages say nothing about desktop companions
  ([review](https://partner.steamgames.com/doc/store/review_process)). Valve
  reviews demos too; for Next Fest it asks for the demo 3 to 5 weeks ahead
  ([Next Fest](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest)).
- **The fixed waits:**
  - **21 days** from paying the app fee to the first release ("A 21-day
    waiting period",
    [onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding)).
    The editions plan's "30 days" should read 21. If the fee was paid in
    mid-December as planned, this is over in early January.
  - **Two weeks** with a Coming Soon page before release
    ([release dates](https://partner.steamgames.com/doc/store/release_dates)).
  - **Store page review:** 3 to 5 working days, and Valve asks for it 7 days
    ahead ([releasing](https://partner.steamgames.com/doc/store/releasing)).
  - **Build review:** normally also 3 to 5. On 3 November 2026 Valve said it
    was "taking up to 12 business days"
    ([Valve](https://store.steampowered.com/news/group/4145017/view/696528162820984745)).
    On 30 November it said demos were held up too, and cancelled February's
    Next Fest
    ([Valve](https://store.steampowered.com/news/group/4145017/view/696530069632320391)).
    On 18 December it reported good progress, with no new number
    ([Valve](https://store.steampowered.com/news/group/4145017/view/689776572217952829)).
    The 12 days is for builds; `docs/editions-plan.md` applied it to the
    store page too. Allow a second round, since a build that fails goes back
    in the queue. We found nothing on whether Valve reviews over Christmas.
  - **The order:** the store page is sent, then the build can be sent without
    waiting for the page's answer. Both must pass. Release is then pressed by
    hand ([releasing](https://partner.steamgames.com/doc/store/releasing)).
  - **Desktop Companion Fest:** the page and a demo are both welcome, and a
    demo isn't required
    ([events](https://partner.steamgames.com/doc/marketing/upcoming_events)).
    Its opt-in deadline is on a page only the developer can open.
    Registration for these fests is usually open for six weeks or more, so it
    may be closing or closed.
  - **The earliest launch** is whichever comes last: 21 days after the fee,
    two weeks after the Coming Soon page went live, and a passed build review.
    For early March, the build review is the one to plan for.

### 4.5 Valve's rules on selling and codes inside a Steam game

- Anything bought **inside** a Steam game must go through Steam
  ([microtransactions](https://partner.steamgames.com/doc/features/microtransactions)).
  Demos can't sell anything inside them
  ([review](https://partner.steamgames.com/doc/store/review_process)).
- The same review page tells games not to link to other shops or ways to pay.
  It says so in its notes on buying inside a game, so it may not be meant for
  a game that sells nothing inside. The Supporter Pack's itch link is close
  enough that we should drop it.
- Steam keys may be sold elsewhere, as long as Steam buyers don't get a worse
  deal ([keys](https://partner.steamgames.com/doc/features/keys)).
- We found no rule that allows or forbids, inside a Steam game:
  - mentioning the free edition on itch or GitHub;
  - a box that redeems codes sold elsewhere.

  That is probably in Valve's distribution agreement, which only the account
  holder can read. Hence the question in 2.1.

### 4.6 What can be tried before the Steam app exists

- **Steam's own "Add a non-Steam game" button.** It needs no add-on and no
  app of ours. Add the Steam copy's game to Steam on a PC, start it from
  Steam, and the overlay, Steam Input and "In-Game" all apply.
  - It needs Steam signed in on that PC, which is the developer's own sign-in
    (or a spare account's).
  - The test VM draws through Direct3D without a graphics card, and the
    overlay draws over Direct3D games, so the VM would show something. A
    real PC with a graphics card is the better test, since that is what
    players have.
  - On his own PC he would run this himself.
- **Valve's public test app, Spacewar (app 480).** Developers test GodotSteam
  against it before they have their own app
  ([SteamDB](https://steamdb.info/app/480/config)). It needs GodotSteam in a
  test build (2.3) and Steam signed in, as above. It is also how to prove the
  "In-Game" rule in 2.5: start the test build directly, have it ask Steam one
  question, and see what a friend sees until it quits.
- **Only the developer's Steamworks access can do the rest:** creating the
  app, the demo and the DLC, the builder account, the settings in 2.2, and
  the uploads.

## 5. Recommendation

1. **Send the game's page now, and the demo the day 3.6.0 is out,** with no
   itch links or code box (2.1). Treat the demo making the fest as luck. The
   full Steam copy follows around 1 February.
2. **The Steamworks settings in 2.2:** overlay, Steam Input and Cloud off; no
   redistributables. Try the overlay on a real PC before switching it back on.
3. **GodotSteam in the launch build** (2.3), with the ownership check (2.4),
   asking Steam only when Steam started the game (2.5).
4. **Start with Windows stays direct** (2.5), and the first real update is
   tested through a beta branch before players get it.
5. **Achievements after launch** (2.6).

## 6. What waits on whom

| Who | What |
|---|---|
| Valve | The app exists; the reviews. |
| The developer | Section 2: 2.1 now, 2.3 to 2.5 by mid-January. Sending the game's page to Valve and checking the fest's opt-in. Creating the demo, the DLC and the builder account in Steamworks. The overlay test on a real PC (4.6). Sending the codes question to Valve (2.1). |
| Claude, now | Keep stage 1 merged up with 3.6 as it moves. The demo build, once 2.1 is decided. A draft of the codes question and the Steamworks settings checklist. The upload scripts (`tools/steam/`), without any login. |
| Claude, after 2.3 | GodotSteam in the Steam copies: fetched and fixed to one release, the ownership check, the packs as DLC, and later the book's milestones. |

## Appendix: detail for whoever works on the code

### A.1 The pieces

| Piece | What it does |
|---|---|
| `godot/export_presets.cfg`, preset "Windows Steam" | The player preset's filters and exe options exactly, plus the feature tag `steam`. Exports to `build-steam/`. `release.ps1`'s version bump covers it (it bumps every `file_version`). |
| `godot/edition.gd` (from the split) | `steam` makes `which()` "full"; `founder` is decided as for any copy. `mark_steam()` leaves `steam-copy.txt` beside the saves (called by `main.gd` `_decide_edition`, on the player's own saves only). |
| `installer/installer-v3.iss` | `SteamPlaysHere()`: with that file there, the itch uninstaller deletes nothing. `OwnCopyRuns()`: it closes the game only when the copy it removes is the one running (its exe can't be opened for writing). |
| `godot/updater.gd` | `var steam := OS.has_feature("steam")`. Under it `_ready`, `on_launch`, `check`, `_after_check`, `one_click`, `install` and `_save` do nothing, so `update.json` (the itch copy's) is never read or written. |
| `godot/gui/settings_pages.gd` `_update_rows()` | `u.get("steam") == true` gives the one Steam row (`get()`, as for other optional parts, so stub updaters in tests still work). |
| `godot/gui/settings_pages.gd` `privacy()` | The Privacy text; the Steam build's leaves out the daily GitHub check. |
| `godot/main.gd` `start_line()` | "Steam build" after the version. |
| `godot/second_launch.gd` `take_over()`, native `close_other_copies()` | The Steam copy, first thing in `_ready`, asks a copy running from another folder to close, through its main window, and waits for that process to end. The lock comes later, unchanged. |
| `godot/admin.gd`, `godot/gui/admin_page.gd` | Audit row `steam_build`; its Run sets `updater.steam`, stops a download, opens Settings > App. |
| `build-v3.ps1 -Steam` | Native DLL, export, rcedit, then the folder: `CritterOverlay.exe`, `critter_native.windows.template_release.x86_64.dll`, `THIRD-PARTY-NOTICES.txt`. Refuses any other file, Admin markers in the exe, or a ProductVersion other than `X.0`. Can't be combined with `-Admin`. No Inno Setup needed. |
| `.github/workflows/tests.yml` | The pack check loops over "Windows Desktop" and "Windows Steam". |
| `godot/steam_build_test.gd` | 56 checks, below. |
| `tools/soak/vm/steam_check.ps1` | The VM rows. |

The native DLL's C++ runtime is linked statically (`native/README.md`), so no
Visual C++ redistributable is needed. The single-instance mutex
`CritterOverlay.v3` is in the DLL, not the installer, so it is unchanged.

### A.2 `steam_build_test.gd`

- **Presets:** "Windows Steam" exists with `custom_features="steam"`; no other
  preset has the tag; player `""`, admin `"admin"`. Its include, exclude and
  export filters equal the player's (so `admin.gd`, `gui/admin_page.gd`,
  `*_test.gd` and `test_data/*` are left out); its options match key by key;
  it exports to its own folder.
- **Save folder:** no `project.godot` key is overridden for `steam`; the
  custom user dir is on and named "Critter Overlay".
- **Edition:** with `steam` and no saves, full and `founder == false` in
  `edition.json`; without it, free; with `steam` and an old save, Founder.
- **The mark:** the Steam copy leaves it once, and the installer script looks
  for it in that folder by that name.
- **Updater:** on a temp folder with a planted `update.json` (a pending
  3.6.0 → 9.9.9 update) and an old installer, and a TCP server standing in
  for GitHub:
  - the Steam updater reports nothing, tidies nothing, and checks, downloads
    or installs nothing;
  - the server hears nothing;
  - `update.json` is byte-identical afterwards.

  A plain updater on the same folder reads the file, reports the failed
  update, tidies the installer and reaches the server.

It fails on the code before the change (no preset; "Invalid access to
property or key 'steam'").

### A.3 `steam_check.ps1`

It runs on the VM as `tester` through `vm-run.ps1`, from a kit folder
holding:

- `steam\` (the three files);
- the previous release's installer, and this version's;
- the script itself and `reporting_copy.ps1`.

Arguments: `-Version`, `-From`, `-Tour`.

How it works:

- Its helpers are `release_check.ps1`'s.
- The tray row asks Windows for the icon's rectangle
  (`Shell_NotifyIconGetRect`) for each of the process's windows.
- The `updates` row serves a 9.9.9 release on `127.0.0.1:8899`.
  - The itch copy runs first, as the control: it must ask, and record 9.9.9
    in `update.json`.
  - Then `system.update_checked` is put back to 0 in `settings.json`, so an
    updater without the switch would ask at once.
  - Then the Steam copy runs on the same feed: it must make no request, and
    leave `update.json`'s hash and write time unchanged.
  - The Steam copy runs straight after the control because any later itch
    start rewrites `update.json` (Godot reads its numbers back as floats).
- The fresh PC's `quit` row also checks that no `updates` folder exists,
  which any updater without the switch makes on every start.

- The `left` and `own` rows let the itch copy's uninstaller show its message,
  read it, and press its button. The rest of the uninstall is silent.
- It uninstalls and clears everything at the end, also after an error.

Results go to `results.txt`; the last line is `STEAM CHECK PASS` or
`STEAM CHECK FAIL: ...`.

### A.4 GodotSteam in Godot 4.7

- **What ships:** two more files beside the exe, GodotSteam's library and
  Valve's `steam_api64.dll`. The `.gdextension` file goes inside the exe's
  pack, as ours does. `steam_appid.txt` is for testing only and must not ship
  ([Steam API](https://partner.steamgames.com/doc/sdk/api)).
- **Keeping it out of the other copies:** `build-v3.ps1 -Steam` copies a
  pinned, hash-checked release into the project, exports, and removes it
  again. As a second guard, the other presets' exclude filters name its
  folder. Tried on 4.7.2 with our own library in an empty project: an exclude
  filter took the extension out of the pack and out of Godot's list, and the
  pack started with no errors. (Leaving it out from an export plugin instead
  still gives errors:
  [the open fix](https://github.com/godotengine/godot/pull/123670). Godot 4.8
  adds a per-export switch.)
- **Using it:** the game checks the singleton exists before using it.
  `steamInitEx` returns a status rather than failing hard.
- **When to ask:** Steam's launch option can carry an argument (Steamworks,
  Installation > General Installation), so the game knows Steam started it.
  Without the argument it never calls `steamInitEx`, and uses the remembered
  answer (2.5).
- **Ownership:** use `BIsSubscribedApp(full app id)`, not `BIsSubscribed()`,
  which is always true under Steam DRM or `RestartAppIfNecessary`. Don't call
  `RestartAppIfNecessary` while start-with-Windows stays direct (2.5).
- **DLC:** `BIsDlcInstalled(dlc id)`, and the `dlc_installed` signal for a
  purchase mid-session.
