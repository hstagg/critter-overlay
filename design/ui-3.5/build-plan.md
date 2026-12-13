# UI 3.5: the build plan for layout C

The developer picked layout C on 11 Dec 2026 (`layouts.md`, section 8), and
asked for two things: that it is done well, and that changing the UI breaks
nothing in the game itself, the Critter Studio above all, which has only
just been made to work.

This plan is for the **layout** (where things live). The **look** is being
agreed alongside it and is applied as the last build step. The developer
said go on 12 Dec 2026; section 7 says how far the build has got.

## 1. What layout C touches, and what it does not

The window is one file that draws a sidebar and asks a second file to build
whichever page is showing. Layout C **re-homes the page builders that exist;
it does not rewrite them.** Today's Focus page becomes the Desk tab by
calling the same code under a new heading. Today's card of settings for one
critter is the same card, shown on that critter's page.

**Changed**

| File | What changes |
|---|---|
| `godot/gui/settings_window.gd` | The sidebar's list (Home, Collection, My critters, Shop, and Settings at the foot); the status card gains berries and the next gift; old page names keep working (below) |
| `godot/gui/settings_pages.gd` | A Settings page with tabs that call today's Focus, World, Sound and System builders; the code box moves to its own tab; Size and Opacity move to Desk; Sound's second per-critter grid goes; the Shop gains a Mine filter; the Critters page is removed and its per-critter card is shown on the critter's page |
| `godot/gui/collection.gd` | Cards can be clicked; a page for one kind of critter (versions, bond, outfit, treat, then its settings card) |
| `godot/gui/tray.gd` | Two labels: berries beside the gift countdown, and "costs" on the Spawn chip |
| `godot/main.gd` | Only the settings tour (`_tour`), so it walks the new tabs and a critter's page |
| `godot/admin.gd`, `godot/gui/admin_page.gd` | Audit rows and Run buttons for the new screens; page names in the existing rows' words |
| Tests | Below |

**Not touched**

- **The Critter Studio:** nothing in `godot/gui/studio/` changes, nor
  `godot/studio/`. Its two doors (Start building, and Edit shapes on a
  critter made there) are in `my_critters.gd`, and this plan leaves them
  as they are.
- **The critters on the desk:** `host.gd`, `critters/`, `behaviours.gd`,
  `pairs.gd`, `presence.gd`, the frame loop in `main.gd`.
- **Saves:** `settings.gd` and `economy.gd`. No setting is renamed, added or
  removed, so nothing is migrated. Every control writes the same key it
  writes today.
- **The windows themselves:** no new window, and no change to how the
  Settings window is shown, sized, minimised or painted. The rules in
  CLAUDE.md about showing windows are not in play for the layout.
- The native layer, the installer, the updater, the welcome, the notes, the
  report windows.

## 2. The safety net goes in first

Before anything moves, one change adds the checks that will catch a
mistake, recorded against today's layout so they start out passing:

1. **Nothing lost.** A headless test builds every page and writes down
   every control it finds by its words ("Start with Windows", "Nap after",
   and so on). After each later change it builds every page, tab and
   critter page again and fails if any control has gone missing. The few
   that are meant to go (Sound's repeated grid, System's pointer row, the
   bare number beside Shop) are listed by name in the test.
2. **Every old door still opens.** Notes, the tray, the update note and the
   Studio's "back to My critters" button open pages by name ("collection",
   "system"...). The old names stay as aliases (System opens Settings on
   the App tab, Critters opens the Collection). A test opens the window by
   every old name and checks a page is built.
3. **The Studio's doors.** A test presses Start building and Edit shapes on
   the My critters page and checks each asks for the Studio. `studio_test.gd`
   and the other 56 headless tests run unchanged on every change.
4. **The settings tour** learns each new tab and page in the same change
   that adds it, so the test VM compares every one with the screen itself.
5. **Every setting still saves.** For each tab, a test changes one control
   and checks the same key is written as today.

Then, for the release: the built installer goes through the test VM's
release check as always (an install with a player's data updates itself,
starts, quits and keeps its saves; the tour; no blank or black windows).
For this release I will add an hour's run on the VM with the Studio opened,
a critter built and saved, and the Settings window used throughout, and
read the log for errors before asking to publish.

## 3. The order

Each step is its own branch and pull request, with its test, and leaves
`main` working and releasable. Steps 3 to 5 are the ones the 3.6.0 work
builds on, so they come early.

| Step | Change | A player sees |
|---|---|---|
| 1 | The safety net (section 2) | Nothing |
| 2 | Small fixes: berries and next gift on the status card; the Shop's Mine filter; the tray's two labels; Sound loses its repeated grid | Four small improvements |
| 3 | The sidebar, and Settings with its tabs: Desk, World, Sound, App | The new list; settings behind one row |
| 4 | The codes tab, and one door to it that every lock in 3.6.0 can call | The code box in its own tab |
| 5 | One page per critter: Collection cards open it; the Critters page goes; Size and Opacity move to Desk | The merge |
| 6 | The look, once agreed | The new look |
| 7 | README, release notes, the release check and the hour's run | - |

**One thing to decide in step 4.** 3.5.0 comes out before the editions
exist, so a tab named "Edition and codes" would talk about something
players have not been told. I suggest the tab is **Codes and packs** in
3.5.0, and 3.6.0 adds the edition line and renames it. It is the same place
either way, so nothing moves.

## 4. Risks

| Risk | What guards against it |
|---|---|
| A setting is dropped or orphaned in the move | Check 1 and check 5 |
| A note, the tray or the Studio opens a page that no longer exists | The aliases, and check 2 |
| The Studio is disturbed | None of its files change; check 3; the Studio is in the tour and in the hour's run |
| The Shop is redrawn about twice a minute while you work (each berry). A berry count on the status card must not redraw the page under the player | The card's lines are updated in place, as its other lines already are; the existing `shop_keep_test.gd` holds the Shop still |
| A critter's page shows a live critter; the test VM draws without a graphics card, as some players' PCs do | Frame time measured on the VM before and after; the Collection already caps its live cards |
| The 3.6.0 work edits the same files from 13 Dec | Steps 3 to 5 land first; a note in the shared folder says what moves and names the one door locks should call |
| The page is too wide or tall at some window size | `settings_fit_test.gd` covers the new pages; the tour fails on any page cut off |
| Words elsewhere still name old pages (the welcome, help text, Admin rows, README) | A search for each old page name is part of step 5; README is updated in step 7 |

## 5. The date

As `layouts.md` said, C leaves nothing to spare before Christmas. Steps 1
and 2 need no design and can start at once. If care and the date pull
apart, this plan chooses care: 3.5.0 a few days late is still before 3.6.0
on 4 Jan, and `main` has the new layout for the 3.6.0 work either way.
Whether to hold the date instead is the developer's call.

## 6. Not in this plan

- **The Studio's own design.** It follows the usual shape of a drawing tool
  (layers, a tool rail, the canvas, colour, a preview) but has not been
  compared with real drawing apps, and no player has used it yet. That is a
  review of its own, kept apart from this change. In 3.5.0 the Studio only
  takes on whatever the look changes for every window (colours, corners).
- **Rounded corners and a shadow on the windows.** Offered in the look
  step. The Settings and Studio windows draw their own frame, so this means
  either asking Windows to round them (the native layer, a discuss-first
  item) or a see-through window that draws its own corners, which is the
  kind of change behind two past faults. It is decided separately and, if
  wanted, built last.

## 7. Progress

| Step | State |
|---|---|
| 1, the safety net | Built: `godot/ui_kept_test.gd`, with the list of 3.4.0's controls in `godot/test_data/ui_kept.json` |
| 2, the small fixes | Built, but for the status card, which came with step 3 |
| 3, the sidebar and Settings' tabs | Built |
| 4, the codes tab | Built |
| 5, one page per critter | Built |
| 6, the look | Built, in two changes: the colours and controls, then the lights |
| 7, the notes and the release check | The README and the notes are written; a test installer passes the release check and the hour's run; publishing is left |

**What step 1 checks.** The test builds every page of the Settings window
in every state it has (51 views: each critter's card, each stage of buying
in the Shop, each state of an update, My critters with and without
critters of your own, the admin build's extra rows) and:

- writes down every control by its words, 319 of them, and fails if one
  that was there in 3.4.0 can no longer be found;
- works every switch, slider, list and choice on the settings pages and
  fails if one no longer writes the setting it wrote in 3.4.0. That covers
  every setting the window can change except the two it cannot show
  without a second screen or a key press (which screen the critters live
  on, and the two shortcuts);
- opens Settings by every page name the code uses and fails if one shows
  nothing;
- presses Start building and Edit shapes and fails if either does not ask
  for the Studio.

It was tried on a broken copy first: with one button removed and one
switch writing the wrong setting, it failed on both.

A later step that takes a control away on purpose names it in the test's
`GONE` list, with the reason. One that renames a control records the list
again (the command is at the top of the test). Adding a control needs
nothing.

**What step 2 changed.**

- The Shop's filter has **Mine**: only what you own (the clothes that fit
  the critter being dressed, and your showpieces), and a line that says so
  when you own nothing yet.
- **Sound** is Pop sounds, Volume and Play through. Its list of every
  critter's sound switch has gone: each critter's switch and play button
  are on its card in Critters, as they already were. The test names the ten
  switches that went and checks another control still writes each one's
  setting.
- **The tray panel** shows the berry count whatever else it says (it used
  to show only when no gift was counting down), and the chip beside Spawn a
  critter reads "costs 30", not "30 berries".
- The test from step 1 also fails if any view is wider than its page.

**Moved to step 3: berries and the next gift on the sidebar's card.** The
sidebar is full to within a few pixels while it lists nine pages, so a new
line on its card would push the Pause button off the window. Step 3
shortens the list, and the card gains its line then. The bare number beside
Shop stays until that moment too.

**One file more than section 1 said.** To show the next gift on the card,
`main.gd` will give the window the minutes to the next gift along with the
other live numbers it already gives (one line in `status()`), so the tray
and the window count it the same way. Section 1 said only the settings
tour would change there.

**What step 3 changed.**

- **The sidebar** lists the game: Home, Collection, Critters, My critters,
  Shop. (Critters stays until step 5 gives each critter its page.)
  **Settings** is one row by itself at the foot, above Spawn now.
- **Settings is one page with four tabs:** Desk (what was Focus), World,
  Sound and App (what was System). Each tab is built by the same code that
  built the page, so every control is the one it was. Under the tabs, one
  line says what the tab holds.
- **The card at the top of the sidebar** has the berries and the minutes to
  the next gift. They are two lines, not the one line drawn in picture 8:
  "12,345 berries" beside "Next gift in 1 h 05 min" is wider than the card.
  The berries change in place; the page under the player is not redrawn.
  The bare number beside Shop has gone.
- System's row that only pointed at My critters has gone.
- Words that named the old pages say the new places (Home's Rare Hour line,
  two notes, one line in My critters, the Admin checklist).
- The settings tour walks each tab as a page of its own.

**Inside the code the four pages kept their names.** The Desk tab is still
"focus" and the App tab still "system", as their settings are
(`focus.max_out`, `system.theme`), so nothing that opens a page by name had
to change and there is no table of old names to keep right. "settings"
opens whichever tab was last shown.

**Checked by** `ui_kept_test.gd`: the sidebar's rows in order; all four
tabs offered on every tab, and each showing what its page showed; the
Settings row opening the tab last shown; the berries changing in place and
the gift line going when no gift is left; the sidebar never taller than the
window, the admin build's extra row included. Tried on a broken copy first
(the App tab showing Sound's contents, and the Settings row opening
nothing): 46 failures.

**Left for later, on purpose.**

- Comments in the code still say "World > Screen" and the like. They are
  swept in step 5, with the search for old page names section 4 promises.
- Nothing in the sidebar shows that an update is waiting (the second half
  of fault 6 in `layouts.md`). Layout C did not promise it. A mark on the
  Settings row would be an addition that moves nothing.

**What step 4 changed.**

- Settings has a fifth tab, **Codes and packs**, holding what was the Codes
  section of System: the box, what the last Redeem said, the line about the
  Supporter Pack, and the codes this computer holds. The name is the one
  section 3 suggested for 3.5.0; the developer has not said otherwise, and
  3.6.0 renames it when the editions exist.
- The App tab no longer has a Codes section. Creator stays on App, and the
  tray's Call a critter still opens it there.
- The Shop's "Have a code?" opens the new tab.

**The one door for locks.** Anything locked in 3.6.0 sends the player to
this tab, and to nowhere else: `open_settings("codes")` from `main.gd` (a
note, the tray), or `w.go("codes")` from a page of the window. The tab's
page name is "codes" and will not change when its words do.

**Checked by** `ui_kept_test.gd`: the tab is offered with the other four;
it holds the code box and Redeem, and the App tab does not; the Shop's
link opens it; every control the Codes section had in 3.4.0 is still
found.

**What step 5 changed.**

- **Each critter has a page,** opened by clicking its card in the
  Collection. It holds the critter itself; its name and how it walks; its
  bond, with what a bond is for said in words; a tile for each version of
  it, with that version's own picture and name once met and a shadow and
  its rarity until then (a Legendary visitor's tiles are its colours, and
  how many there are stays secret until it is met); what it is wearing,
  with **Dress up** into the Shop on that critter; a treat to call it; and
  every control the Critters page had for it, a row each: Visits your desk,
  How often it visits, Speed, Activity, Trail, Pop sound with its play
  button, and Reset. **Collection**, at the top, goes back to its card.
- **The Critters page and its row in the sidebar have gone.** The sidebar
  is Home, Collection, My critters, Shop, and Settings.
- **Size and Opacity** are on Settings, Desk, under the three pictures, in
  a section named Every critter.
- **Reset all critters** is a row of Settings, App, above Reset all
  settings.
- A homemade critter's card in the Collection opens it in My critters.
- The settings tour walks an everyday critter's page and a Legendary
  visitor's.

**One thing the merge made necessary: every card names its critter.**
Until now the Collection hid a critter's name until you met it ("Not yet
met"), while the Critters page named all of them from the first minute, as
the welcome does. With one list instead of two, a player who wants to
switch off or slow down a critter has to be able to find its card, so each
card now shows the name at once. What stays unseen until a critter is met
is its picture (a shadow), each Rare and Epic version, and a visitor's
colours. A card also says **Off** when its critter is switched off, as the
old picker did.

**One thing lost on the cards, said elsewhere.** A card is one button now,
so pointing at its hearts or its pips no longer shows their small notes
(what a bond is for; which tier a pip is). The critter's page says both in
words, which a note that only shows when pointed at never did for a player
who does not hover.

**Inside the code.** The page is "critter" and shows the window's chosen
critter (`open_settings("critter", "otter")`; `--open=critter:otter`).
"critters", the old page's name, opens the Collection. A full-only kind in
3.6.0 opens the same page and can explain itself there.

**The comments.** The code's comments that named the old pages ("World >
Screen", "System > Updates") now name the new places. Older plans under
`docs/` are left as they were written.

**Checked by** `ui_kept_test.gd`: each critter's page in every state it has
(every critter, switched off, the last one on, a treat bought, dressed,
every version met, a visitor met, the admin build's extra row); every
control of the old card found on the page and writing the setting it wrote
in 3.4.0; a card naming its critter met or not, saying Off, and opening
the page; Dress up opening the Shop on that critter; Collection going
back; a homemade card opening My critters; Size and Opacity on Desk; Reset
all critters on App; "critters" opening the Collection. Four controls are
named as gone, each with what does its job now (the sidebar's Critters
row, the picker's two "your own" tiles, and the Reset all critters button,
whose row's button is worded Reset). Tried on a broken copy first (the
page without its Pop sound row, and the cards hiding unmet names): it
failed on both. `settings_leak_test.gd` builds the page in place of the
old one and finds nothing left behind.

**On the test VM.** The settings tour, from source, passes with the two
new pages in it: 22 windows on the screen as drawn, no page cut off. Its
pictures caught what the headless tests could not: the tiles of versions
not yet met were drawn in full colour. A still picture swaps its view for
a plain image once drawn, and the image did not take the view's tint
(`critter_view.gd`); it does now. A visitor's seven colours stood three to
a row and made its page tall; the tiles are a little smaller and stand
four to a row.

**Frame time, as section 4 promised.** With the window open on a page, two
critters out, no graphics card, three runs each: the Critters page 33, 32
and 33 frames a second; a critter's page, which replaces it, 40, 39 and
38. The old page drew twelve live critters; the new one draws one, and up
to seven still pictures. The Collection is as it was: 26, 25, 26 before
and 25, 25, 25 after. It is the slowest page either way, which is older
than this work and is noted as a job of its own.

**What step 6 changed.** The look picked on 12 December, "Dusk with
lights" (`look.md`), in two pull requests.

*The colours and the controls.*
- `gui/palette.gd` holds the Dusk colours, dark and light. The window is
  purple, a group of settings is a soft panel, and a thing you can pick up
  (a critter's card, the status card) is one step lighter.
- `gui/controls.gd`: a control is a fill. Buttons, switches, tabs, sliders,
  chips and keys lost their outlines and lips; the main button keeps its
  lip, and only what is selected or typed into has an edge. Where a box had
  a border it still has one, in the fill's own colour, so every box kept
  its size and no page was laid out again.
- A group's heading is written as it is ("Its moves"), not in small
  capitals.
- A fresh install starts in the dark theme. A theme already saved is kept.

*The lights.*
- `gui/light.gd`, new. A critter you have met stands in a purple light:
  the Collection's cards, a critter's page and its version tiles, the
  Shop, My critters, the Desk tab's three pictures, Home's desk.
- A critter not yet met is a flat, paler shadow on a dark tile. It was a
  black tint, which can only darken: on the dark theme a new player's
  Collection looked empty. The shadow is the app's first shader, four
  lines long, and it runs on the test VM's fallback graphics.
- Home opens on the desk, in its light, with each critter's name under
  it. The two boxes that said again what the sidebar's card says
  ("Focused for", "On your desk") are gone; Rare luck stands beside Rare
  Hour and Recent sightings. Few critters stand large, seven still fit.
- The sidebar's card pictures the critters out, four at most, on every
  page.

- The welcome's pictures take the same light from the floor. Its third
  step says it with the light: working, the critters are lit; away, it
  is night.

**Where the lights are not.** The tray's menu, the notes and the report
window take the new colours from the palette but keep their own frames:
they float over the desktop, where an edge is needed. The importers'
preview panels and the Studio's tiles are flat.

**Checked by** `palette_test.gd` (new): every pair of words and ground in
`Palette.READS` reaches its contrast in both themes, the two tables name
the same colours, and every colour name the GUI's code asks for exists.
`light_test.gd` (new): the light is brightest where the critter stands and
has faded to its panel's colour by the corners; a critter drawn nearly
black shows where it stands; the shadow keeps a critter's shape and none
of its colours, and no page darkens a critter to make one; Home's desk
fits one to seven critters and repeats nothing from the sidebar's card.
`settings_fit_test.gd`: with the faces, a gift on its way and the admin
build's extra row, the sidebar is 698 px of the window's 760.
`ui_kept_test.gd` passes unchanged: nothing a player can press went.

**On the test VM.** The settings tour passes in dark and in light, before
and after the lights: 22 windows on the screen as drawn. The pictures show
the shadows and the lights drawn as designed there, the welcome's four
steps included. The tour keeps a picture of the Studio now, which takes
the new colours and nothing else.

**A dark critter in the dark theme.** A homemade critter drawn nearly
black (`#1E1A1A`) was put out on the desk and toured in both themes: on
Home, on its own page and on the sidebar's card it stands clear of the
light behind it.

**Frame time.** Window open, two critters out, no graphics card, 40
seconds each. The Collection: 25 and 26 frames a second before, 25 and 26
after. Home: 37 before, 37 after. The lights cost nothing that can be
measured; the Collection is still the slowest page, as it was.

**Step 7: the notes, the release check and the hour's run.**

- `release-notes-v3.5.md` is written, with a table of where each thing
  went. The README, Troubleshooting, the critter-making guide and the
  notices name the new places (Settings › App, not Settings › System).
- **A test installer passes the release check.** `main` as it stands, built
  as 3.5.0 with the version lines changed in the working copy only, went
  through `tools\soak\vm\release_check.ps1` on the test VM on 12 December:
  3.4.0 with a player's data updated itself to it and kept its data; it
  started, refused a second copy, quit, toured every window (21 on the
  screen as drawn, 905 captures with no black box), ended a failed start-up
  cleanly, brought critters and notes in with no window blank, came back
  from the taskbar eight times of eight, hid for a full-screen window, sent
  a crash report, and installed fresh. Every row passed.
- **The player build draws the look.** The tour's pictures from that
  installed copy show the shadows and the lights as the source run does.
  That was the open question about the shader: a release build on the
  VM's fallback graphics compiles and runs it.

- **The hour's run passes.** `tools\soak\vm\hour_run.ps1` (new), on the
  same installed copy, 12 December. The build made a critter in the Studio
  from a blank page with the scripted pointer and saved it. Then it ran for
  an hour with its window open while the real mouse went through every
  page, a critter's page from its card, the five Settings tabs and the
  wheel: 520 presses and 373 turns of the wheel, one or the other every
  three and a half seconds, with four minutes hands off in the middle. It
  ended by itself with exit code 0. Its window
  was there for every press, 34 critters arrived and 94 pairs played around
  it, and the log has no error of the game's. Memory was 600 MB at three
  minutes and 637 MB at the end (665 at the most), handles 475 and 491,
  threads level at about 74.
- **The look costs no memory.** The hour's 600 MB is the Shop and the
  Collection, kept once visited, with no graphics card to hold their
  pictures. Installed 3.4.0 against installed 3.5.0 on the VM, the window
  open on one page, twenty seconds in: Home 214 MB and 188, the Collection
  280 and 289, the Shop 499 and 504, Settings 178 and 176.
- **What the hour found: a tooltip costs one GDI object.** The count went
  from 50 to 215 over the hour and stood still while the mouse did. A
  second run did one thing at a time: twenty tips shown, twenty objects;
  the wheel over the cards, which brings a tip each turn, thirty; pressing
  rows, tabs and cards, and opening pages, none. It is the soak report's
  finding 4: Godot makes a region for every see-through window and never
  frees it, and a tooltip is one. The window pool cured that for critters
  and notes; the engine makes its own tips. 3.4.0 has the same fault, and
  3.5 has more to point at, a tip on every Collection card. The limit is
  10,000 objects in one run of the app, which at the hour's rate is sixty
  hours of pointing without a rest, so it is left as it is. The hour's run
  fails above 2,000, the soak's own limit.
- **And the wheel moved sliders.** The hour left the kitten's speed at its
  fastest in the run's settings file, though no press was aimed at that
  slider. Godot's sliders take the wheel unless told not to, while the
  page scrolls on, so reading down a page moved every slider that passed
  under the pointer a step. Every release had the fault; a critter's page
  puts two sliders in the middle of a page a player scrolls. Fixed in its
  own change: `K.slider` leaves the wheel to the page, and
  `slider_wheel_test.gd` holds it there. With the real wheel on the VM,
  from source: `main` changed the kitten's speed, the fix changed nothing.
- **The script's first verdict was a fail, and wrong.** It counted the two
  lines Godot logs because the VM has no sound device. `judge.ps1` has
  always set those aside; the script now does too, and a five-minute run of
  it as committed ends `HOUR RUN PASS`.
- **No outline on Home.** The tour's pictures from source showed a thin
  focus outline on the Home row while another row was chosen. The
  installed build does not: not in the hour's pictures, with the real
  mouse, and not when it opens on the Shop or on Settings with nothing
  pressed. Nothing to fix.

Nothing was published. `release.ps1` builds and checks again when the
developer gives the go-ahead.
