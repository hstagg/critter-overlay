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

- The demo needs to reach Valve early. Valve is taking up to 12 working days
  to review builds. A demo sent on 4 January could come back as late as
  20 January, after Desktop Companion Fest (14 to 18 January).
- The Steam overlay (Steam's own layer drawn over games) is the biggest
  unknown for a see-through app. It can be switched off in Steamworks with no
  code.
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

- the demo is sent to Valve on 4 January;
- Desktop Companion Fest runs 14 to 18 January;
- the Supporter Pack becomes Steam DLC from 1 February;
- the Steam launch is in early March.

### 2.1 Now: what the demo says about itch and codes

**Recommended:**

- The demo (the free edition) has no links to buy anything on itch.
- Its locked cards point to the game's Steam page ("wishlist"), not to itch.
- It has no code box.
- The full Steam copy also loses the itch buy link.
- The full Steam copy hides the code box until Valve says whether a Steam
  player may redeem a code bought on itch.
- Codes already redeemed on itch keep working in the Steam copy, because they
  are in the shared saves.

**Why:** Valve's rules say anything bought inside a Steam game goes through
Steam. We found no rule on links or codes from elsewhere (section 4.5), and
the demo is the first thing Valve sees.

**If no:** the demo goes as the free edition is today, with itch links and
the code box. It may pass review, or it may be sent back, which costs another
review of up to 12 working days.

**The trade-off:** Steam players can't buy the Supporter Pack until it is
Steam DLC (section 2.3).

**The work:**

- A demo build, made like the Steam copy: about a day.
- Changes to the Edition and codes tab and the lock lines under the Steam
  builds. These are the 3.6 session's screens, so it is done with that
  session or after 3.6.0 ships.
- **For the developer:** the question to Valve. Claude can draft it; he sends
  it from Steamworks support. We don't know how long Valve takes to answer.

**Needed by:** now, so the demo can go to Valve the day the demo app exists.
If the demo waits for 4 January it may miss the fest.

### 2.2 When the app and the demo exist: the Steamworks settings

These are settings in Steamworks, not code. All of them can be changed again
later.

| Setting | Recommended | Why | What it costs |
|---|---|---|---|
| Steam overlay | **Off**, for the game and the demo | Desktop companions' players report black or white boxes where the see-through window should be. One player fixed it by turning the overlay off. Ours is many small see-through windows. | Players lose Shift+Tab, Steam's screenshot key and Steam chat over the game. Achievement pop-ups and buying DLC from inside the game may need the overlay too (to check). A DLC "Buy" button can open Steam's own store page instead. |
| Steam Input | Off | We have no controller support for Steam to take over. | Nothing. |
| Redistributables | None | The game needs no Microsoft helper packages. | Nothing. |
| Steam Cloud (saves copied between PCs) | **Off for now** | With the start-with-Windows choice in 2.5, Steam rarely sees the game start or stop, so it would rarely copy. When the saves change outside Steam, Steam can ask the player which copy to keep, and the wrong answer loses progress. Valve also tests Cloud in its review if it is on. | Players with two PCs don't get their progress on both. Reconsider after launch if players ask. |
| Steam Deck | Not supported | Our see-through windows rely on Windows; on Steam Deck and Linux they are unreliable. | Probably set already with the store page. |

**Before switching the overlay back on:** try it on a real PC (section 4.6).
That needs Steam signed in on a PC that has the Steam copy, which is the
developer's own sign-in. It takes about half an hour.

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

- About three to five days of Claude's work: the build step, the ownership
  check, the packs as DLC, and tests.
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
  - A start before Steam is running (start with Windows, 2.5) can't ask yet.
  - So the game would trust the last time Steam said yes, for a set number of
    days, rather than lock out a paying player.
- **(c) Valve's DRM wrapper** (DRM: copy protection Steam wraps round the
  game). No code, but every start then goes through Steam, which undoes 2.5's
  recommendation. It is also untested with our kind of exe.

**If no to (b):** (a).

**Needed by:** with 2.3.

### 2.5 By mid-January: how the game starts with Windows on Steam

**(a) It starts itself directly, as now (recommended).** This is how
Wallpaper Engine avoids showing as "In-Game" all day.

- Friends don't see "In-Game" all day, and Steam counts no playtime for those
  runs.
- A player who starts it from Steam's Play button still shows "In-Game" until
  they quit the critters.
- **The catch:** Steam doesn't know a directly started copy is running.
  - Windows doesn't let a running program's files be replaced, so a Steam
    update while the critters run probably fails until the player quits them.
    Steam would show an error or try again; we don't know which.
  - An uninstall while they run may leave files behind.
  - Under (b) Steam knows the game is running and waits.
  - **To be proven** on the first real update, through a beta branch, before
    any player sees it.

**(b) Through Steam.** The start-up entry asks Steam to start the game.

- Friends see "In-Game" all day and playtime counts.
- Updates wait for the player to quit.
- If Steam isn't set to start with Windows, Steam starts first (its window,
  or its sign-in).

**If (a), and the update test shows a problem:** switch to (b), or have the
game restart itself when Steam has an update ready (needs GodotSteam).

**The work:** (a) is built. (b) is about half a day: the game already writes
its own start-up entry, and would write Steam's instead.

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

About five minutes a release, after launch.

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
| One copy at a time | Built into the game, not the installer, and unchanged. A Steam copy and an itch copy can't run together. Starting either while one runs opens Settings in the running one. |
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
- **The Steam copy still shows itch** in the Edition and codes tab: the
  Supporter Pack link and the code box. That waits on 2.1.
- **Start with Windows starts the game directly** (2.5). The last copy run
  takes over the entry, so after the Steam copy runs once, Windows starts the
  Steam copy.

### 3.5 How it was checked

- **Tests:** a new test file with 46 checks. It failed on the code before this
  change and passes after, and the whole test suite passes. It checks that:
  - the Steam build is set up like the itch build, apart from its tag;
  - the saves don't move;
  - the edition is full on Steam and unchanged elsewhere;
  - the updater does nothing on Steam, while the same calls without the tag
    behave as before.
- **The GitHub check** that the itch build carries no Admin page now checks
  the Steam build too.
- **On the test VM,** `tools\soak\vm\steam_check.ps1` runs the rows below.

| Row | What it shows | Result |
|---|---|---|
| `start` | The Steam copy starts from its folder as Steam starts it, says "Steam build", and makes a new save | (pending) |
| `tray` | Exactly one tray icon, at first start and after a restart | (pending) |
| `full` | Full with no code: the Studio opens and a 4th homemade critter is kept | (pending) |
| `second` | A second start exits and opens Settings in the first | (pending) |
| `quit` | Asked to close, it goes; started again, its save is there. After all those starts there is no updates folder, which the updater would have made | (pending) |
| `updates` | The itch copy asks a stand-in GitHub for updates. Then, with its "checked today" mark cleared so any updater would ask, the Steam copy never does, and leaves the itch copy's update notes alone | (pending) |
| `moved` | The Steam copy on the itch copy's saves: all kept, nothing locked | (pending) |
| `startup` | Where the start-with-Windows entry points afterwards (information only) | (pending) |
| `both` | With the itch copy running, the Steam copy won't start beside it | (pending) |
| `back` | The itch copy again, on the same saves | (pending) |
| `tour` | The settings tour on the Steam copy, with pictures | (pending) |

### 3.6 How a release would carry the Steam copy (a proposal, not built)

`release.ps1` is unchanged, so 3.6.0 ships as planned. Once the Steam app
exists, a release would add these steps after the installer's VM check:

1. Build the Steam copy with the same Windows library as the installer.
2. Run `steam_check.ps1` on the VM, about five minutes more.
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
project and Steam Community threads on 23 December 2026. Nothing was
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
- **Keeping it out of the itch and GitHub copies** takes care in our Godot
  version (appendix). Godot 4.8 makes it simpler.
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

- **The overlay** is added to any game Steam starts
  ([overlay](https://partner.steamgames.com/doc/features/overlay)).
  - Desktop Mate's and Character House's players report black or white boxes
    where the see-through window should be. In one thread, one player fixed it
    by turning the overlay off; others fixed it in other ways
    ([Character House](https://steamcommunity.com/app/4868310/discussions/0/573801622447232953/),
    [Desktop Mate](https://steamcommunity.com/app/3301060/discussions/1/594011662423440731)).
  - Ours is many small see-through windows, so it may be worse. Our guess,
    untested: Steam might draw a pop-up inside one 88-pixel critter.
  - The developer can switch it off for the whole game in Steamworks
    (Installation > General), with no code. Players can also switch it off
    for one game.
- **Steam Input:** Bongo Cat's developer told players to turn it off
  ([thread](https://steamcommunity.com/app/3419430/discussions/0/603024565119004311)).
  Our shortcuts don't go through Steam.
- **"In-Game" all day.** Started through Steam, the game shows as "In-Game"
  to friends and counts playtime the whole time.
  - Wallpaper Engine runs outside Steam so it doesn't, and shows "In-Game"
    only while its Workshop is open
    ([Wallpaper Engine help](https://help.wallpaperengine.io/en/steam/ingame.html)).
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
  GodotSteam. Without it, the demo and the game are two builds of the same
  code, each set by its tag. That works today and is what we would do first.
- **Uploading:** Valve's tool uploads the folder, and only what changed after
  the first time. A beta branch and "set live" are in the word list
  ([uploading](https://partner.steamgames.com/doc/sdk/uploading)).
- **Build review:** Valve installs the game through Steam on a clean machine,
  presses Play, and checks:
  - that it starts without crashing;
  - that it can be quit from inside the game (our tray's Quit should count);
  - that it matches the store page;
  - that Cloud and achievements work, if they are on;
  - that the developer has played the build through Steam in the last 7 days.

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
  - **Reviews:** store pages take "3 to 5 business days" by Valve's pages.
    Valve said in November 2026 that reviews of builds for unreleased games
    were taking up to 12 business days, with many sent back
    (press: [VGC](https://www.videogameschronicle.com/news/steam-says-its-running-behind-when-reviewing-pre-release-games-because-of-how-many-re-reviews-it-has-to-do/)).
    The editions plan applied the 12 days to the store page as well; Valve's
    pages don't settle which queue it is. Plan on 12, and allow a second
    round, since a build that fails goes back in the queue.
  - **The order:** store page, then build review, then Release, which is
    pressed by hand ([releasing](https://partner.steamgames.com/doc/store/releasing)).
  - **The earliest launch** is whichever comes last: 21 days after the fee,
    two weeks after the Coming Soon page went live, and a passed build review.
    For early March, the build review is the one to plan for.

### 4.5 Valve's rules on selling and codes inside a Steam game

- Anything bought **inside** a Steam game must go through Steam
  ([microtransactions](https://partner.steamgames.com/doc/features/microtransactions)).
- Steam keys may be sold elsewhere, as long as Steam buyers don't get a worse
  deal ([keys](https://partner.steamgames.com/doc/features/keys)).
- We found no rule that allows or forbids, inside a Steam game:
  - links to a shop elsewhere (the Supporter Pack's itch page);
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
  - On his own PC he would run this himself. About half an hour.
- **Valve's public test app, Spacewar (app 480).** Developers test GodotSteam
  against it before they have their own app
  ([SteamDB](https://steamdb.info/app/480/config)). It needs GodotSteam in a
  test build (2.3) and Steam signed in, as above.
- **Only the developer's Steamworks access can do the rest:** creating the
  app, the demo and the DLC, the builder account, the settings in 2.2, and
  the uploads.

## 5. Recommendation

1. **Send the demo first,** as early in January as the demo app allows, with
   no itch links or code box (2.1). The full Steam copy follows around
   1 February.
2. **The Steamworks settings in 2.2:** overlay, Steam Input and Cloud off; no
   redistributables. Try the overlay on a real PC before switching it back on.
3. **GodotSteam in the launch build** (2.3), with the ownership check (2.4).
4. **Start with Windows stays direct** (2.5), and the first real update is
   tested through a beta branch before players get it.
5. **Achievements after launch** (2.6).

## 6. What waits on whom

| Who | What |
|---|---|
| Valve | The app exists; the reviews. |
| The developer | Section 2: 2.1 now, 2.3 to 2.5 by mid-January. Creating the demo, the DLC and the builder account in Steamworks. The overlay test on a real PC (4.6). Sending the codes question to Valve (2.1). |
| Claude, now | Keep stage 1 merged up with 3.6 as it moves. The demo build, once 2.1 is decided. A draft of the codes question and the Steamworks settings checklist. The upload scripts (`tools/steam/`), without any login. |
| Claude, after 2.3 | GodotSteam in the Steam copies: fetched and fixed to one release, the ownership check, the packs as DLC, and later the book's milestones. |

## Appendix: detail for whoever works on the code

### A.1 The pieces

| Piece | What it does |
|---|---|
| `godot/export_presets.cfg`, preset "Windows Steam" | The player preset's filters and exe options exactly, plus the feature tag `steam`. Exports to `build-steam/`. `release.ps1`'s version bump covers it (it bumps every `file_version`). |
| `godot/edition.gd` (from the split) | `steam` makes `which()` "full"; `founder` is decided as for any copy. |
| `godot/updater.gd` | `var steam := OS.has_feature("steam")`. Under it `_ready`, `on_launch`, `check`, `_after_check`, `one_click`, `install` and `_save` do nothing, so `update.json` (the itch copy's) is never read or written. |
| `godot/gui/settings_pages.gd` `_update_rows()` | `u.get("steam") == true` gives the one Steam row (`get()`, as for other optional parts, so stub updaters in tests still work). |
| `godot/main.gd` `start_line()` | "Steam build" after the version. |
| `godot/admin.gd`, `godot/gui/admin_page.gd` | Audit row `steam_build`; its Run sets `updater.steam`, stops a download, opens Settings > App. |
| `build-v3.ps1 -Steam` | Native DLL, export, rcedit, then the folder: `CritterOverlay.exe`, `critter_native.windows.template_release.x86_64.dll`, `THIRD-PARTY-NOTICES.txt`. Refuses any other file, Admin markers in the exe, or a ProductVersion other than `X.0`. Can't be combined with `-Admin`. No Inno Setup needed. |
| `.github/workflows/tests.yml` | The pack check loops over "Windows Desktop" and "Windows Steam". |
| `godot/steam_build_test.gd` | 46 checks, below. |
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
- the previous release's installer;
- the script itself.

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

Results go to `results.txt`; the last line is `STEAM CHECK PASS` or
`STEAM CHECK FAIL: ...`.

### A.4 GodotSteam in Godot 4.7

- **What ships:** the GDExtension library, Valve's `steam_api64.dll` and a
  `.gdextension` file beside the exe. `steam_appid.txt` is for testing only
  and must not ship ([Steam API](https://partner.steamgames.com/doc/sdk/api)).
- **The problem:** leaving the files out of an export still leaves Godot
  listing the extension, which gives harmless start-up errors. Godot 4.8 adds
  a per-export switch
  ([proposal 9322](https://github.com/godotengine/godot-proposals/issues/9322)).
- **The 4.7 way:** `build-v3.ps1 -Steam` copies a pinned, hash-checked
  release into the project, exports, and removes it again.
- **Using it:** the game checks the singleton exists before using it.
  `steamInitEx` returns a status rather than failing hard.
- **Ownership:** use `BIsSubscribedApp(full app id)`, not `BIsSubscribed()`,
  which is always true under Steam DRM or `RestartAppIfNecessary`. Don't call
  `RestartAppIfNecessary` while start-with-Windows stays direct (2.5).
- **DLC:** `BIsDlcInstalled(dlc id)`, and the `dlc_installed` signal for a
  purchase mid-session.
