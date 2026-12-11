# UI 3.5: the build plan for layout C

The developer picked layout C on 11 Dec 2026 (`layouts.md`, section 8), and
asked for two things: that it is done well, and that changing the UI breaks
nothing in the game itself, the Critter Studio above all, which has only
just been made to work.

This plan is for the **layout** (where things live). The **look** is being
agreed alongside it and is applied as the last build step. No code is
written until the developer says go.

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
