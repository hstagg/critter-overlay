# UI 3.5: the map

Everything a player can see or do in Critter Overlay 3.4.0, read from the code
on 2026-12-11, and everything the plans say is coming. It is organised by the
game's things (a critter, clothes, berries...), not by today's pages, so the
layout work in `layouts.md` can ask "where should this live?" without today's
answer getting in the way. A one-page version is in `summary.md`.

How to read it:

- **How often** is an estimate. The game sends no usage data, so each rating
  is reasoned from what the action is for: **daily** (most days the app runs),
  **now and then** (weekly to monthly), **once** (set up and forgotten, or a
  rare event).
- **Where today** names the page and section in 3.4.0. "The window" is the
  main window the tray calls Settings.
- **Clicks** are counted from the window already open on Home, or from the
  tray icon where that is the quicker way.
- Developer-only things (the Admin page, test flags) are left out.

Contents: 1 the surfaces · 2 the game's things · 3 every setting · 4 what is
coming · 5 actions ranked by how often · 6 what the map shows.

---

## 1. The surfaces today

| Surface | What it is | How a player gets there |
|---|---|---|
| The desktop | Critters, their auras, trails and clothes; showpieces | Always there while the app runs |
| Tray icon | Kitten face: awake, paused (grey, pause badge) or napping (zz). Tooltip: version and "N critters out", "paused" or "napping" | Windows' notification area |
| Tray panel | A small card above the icon: status, focus time, gift countdown, then Spawn, Pause, Collection, Stay on the desktop, Settings, Quit | One click on the tray icon (left and right click do the same) |
| Notes | Small cards, bottom right of the main screen, up to three, six seconds each | They appear by themselves |
| The window | 1100 x 760, a sidebar and nine pages: Home, Critters, My critters, Focus, World, Sound, Collection, Shop, System | Double-click the tray icon; tray panel > Settings or Collection; clicking a note; starting the app a second time |
| Critter Studio | A second, larger window for building a critter from shapes | My critters > Make a critter > Start building; or Edit shapes on a critter made there |
| Welcome | Four steps, shown once | First run, and after Start over |
| Report windows | "Report a problem" and the crash report | System > Help > Report; by itself after a crash |
| Dialogs | Confirm boxes (reset, start over, delete, buy a showpiece), Credits, Privacy, file pickers | From the pages |

The window's sidebar is on every page: the app's name and version, a status
card (Gathering, Paused or Napping; focus time; "2 of 8 critters out"; a bar
and "Next critter in 20 min"), the nine pages, then **Spawn now · 30 berries**
and **Pause critters** at the foot. Three pages carry a small badge: My
critters (how many, or "New"), Collection ("2/26") and Shop (the berry
count). The sidebar has no room left: with the Admin page as a tenth row the
rows are already drawn smaller to fit.

Pictures of all of these, numbered, are in `today/`: sheet 1 and 2 are the
window's pages from the settings tour on the test VM, sheet 3 is the tray
panel, notes, welcome and Studio.

---

## 2. The game's things

### 2.1 A critter on the desk

One visitor, walking about in its own see-through window.

| A player can | How often | Where today | Clicks |
|---|---|---|---|
| Watch it: it walks, sits, naps, grooms, plays with others | daily | The desktop | 0 |
| Pop it (a click): squeak, sparkles, it leaves; adds to its kind's bond | daily | The desktop | 1 |
| Pick it up, move it, throw it (a hard throw sends it off the screen; a spinning one leaves it dizzy) | daily | The desktop | drag |
| Tickle it (rub the pointer over it) | now and then | The desktop | rub |
| See who is out right now | daily | Tray tooltip (a count); tray panel (a count); sidebar card (a count); Home (a count, heads, and a picture of the desk with names of the rare ones) | 0 to 1 |
| Call one in for 30 berries (Spawn now) | daily | Tray panel; sidebar foot; Home; a shortcut key if set | 2 from the tray |
| Hide them all (Pause), bring them back | daily | The shortcut (Ctrl+Shift+P); tray panel; sidebar foot; Home | 0 with the key |
| Drop a file on it to make a critter | once | The desktop | drag |

It shows: its kind and version by how it looks, a glow for Rare, Epic and
Legendary, a trail, its clothes. It shows no name, no label and no menu:
right-click and double-click do nothing on a critter.

### 2.2 A kind of critter and its versions

Eight everyday kinds (kitten, rabbit, duckling, hedgehog, turtle, squirrel,
otter, panda), each with a Common, a Rare and an Epic version that is its own
named critter (Kitten, Calico kitten, Snow kitten). Two Legendary visitors
(unicorn, golden kitten) with secret colours: seven and three.

| A player can | How often | Where today | Clicks |
|---|---|---|---|
| See which versions they have met, how many times, and the bond | daily | Collection: one card per kind, three pips, "Seen N", two hearts | 1 |
| Learn a version's name | daily | Only in notes, the sightings diary and Home's desk picture. The Collection card shows pips, not names or pictures of the versions | - |
| Switch a kind off or on ("Visits your desk") | now and then | Critters > pick it > toggle. Also the welcome, step 2 | 3 |
| Set how often it visits (Seldom to Constant) | now and then | Critters > pick it | 3 |
| Set its speed and its activity | once | Critters > pick it | 3 |
| Pick its trail | once | Critters > pick it | 3 |
| Switch its pop sound off, or hear it | once | Critters > pick it; and again on Sound > Every critter (the same switch twice) | 3 |
| Dress it | now and then | Shop > pick it in the row of chips | 2, then the item |
| Buy it a treat so it is the next to visit (40 berries) | now and then | Shop > Treats (below the dressing room) | 2 |
| Put its settings back | once | Critters > Reset kitten; Critters > Reset all critters | 3 |

The same ten kinds are listed in four places, each list doing one job: the
Critters picker (settings), the Collection cards (progress), the Shop chips
(clothes) and the Sound grid (sound). The Collection cards cannot be clicked.

### 2.3 Homemade critters

A critter the player made or was given. Four kinds by how it was made:
Shapes (built in the Studio), Drawn (parts drawn in a drawing app), Animated
(a GIF or frames), Picture (one image that slides along). There is no limit
on how many.

| A player can | How often | Where today | Clicks |
|---|---|---|---|
| See them all, filter by kind | now and then | My critters (a grid). Also a "Homemade" shelf at the foot of the Collection, and a "Your own" tile on Critters | 1 |
| Make one: Build from shapes, Draw in your own app, Bring an animation, Use a picture | now and then | My critters > Make a critter (four cards) | 2 |
| Add one from someone: paste a code, open a `.critter` file, or drop a file on the window or a critter | now and then | My critters > Make a critter > Got one from someone? | 2 |
| Open one: switch it on or off, spawn it free, set how often, size, speed, pop sound (its own sound file too) | now and then | My critters > the critter | 2 |
| Dress one (Drawn ones, and Animated ones with a marked head) | now and then | Its page > Open the Shop | 3 |
| Edit it (opens the Studio or the right importer) | now and then | Its page | 3 |
| Share it: copy its code, save it as a file | now and then | Its page > Share | 4 |
| Copy it, delete it | once | Its page | 3 |

Each way of making one has its own screens inside My critters (the picture
editor, the drawing page with joints and "What it can do", the animation
page with moves and head marks). These are complete and recent (3.3.0), and
this is the one part of the game that already works as "a list, then one
page per thing with everything about it".

### 2.4 Critter Studio

The window for building a critter from shapes: a start page (17 starters,
four blank bodies), then layers on the left, a tool rail, the canvas, colour
and a live preview on the right, and Save. It has its own shortcuts, tips
and dialogs. It is reached only through My critters. Its layout was designed
and approved in November and is not in question here; the look (step 3)
covers its frame.

### 2.5 Clothes, dyes and outfits

88 clothes (hats, neck, face) at 50, 250 or 1,500 berries, four perk items
at 20,000, seven dyes at 50 each per item. Everything owned can be worn by
every kind; each kind keeps its own outfit, one item per slot.

| A player can | How often | Where today | Clicks |
|---|---|---|---|
| Try something on a critter | daily, once berries build up | Shop: pick the kind, click a tile | 3 |
| Buy it (no confirm) | now and then | Shop > Buy for N | 4 |
| Put on or take off something owned | now and then | Shop: find its tile among all 88 (sorted dearest first; no "mine" filter), then Wear it | 4, plus scrolling |
| Dye an owned item | now and then | Shop > the item > Colour | 5 |
| See what a critter is wearing | now and then | Shop > pick the kind | 2 |
| Receive one: in a focus gift, or brought by a visitor | now and then | A note says so; the item is then in the Shop marked "Yours" | 0 |

### 2.6 Showpieces

Beds and houses that stand on the taskbar; critters sleep in them when the
player steps away. Three at 8,000 berries, one in the Supporter Pack.

| A player can | How often | Where today | Clicks |
|---|---|---|---|
| Buy one (asks first) | once each | Shop > Showpieces | 4 |
| Put it out or away | now and then | Shop > Showpieces > the tile; or right-click it on the desktop > Put away | 4, or 2 |
| Move it | now and then | Drag it on the desktop | drag |

### 2.7 Berries, gifts, treats and Spawn now

Berries are the only currency and are only ever earned: one a minute of
focus, focus gifts at 25, 50, 90 and 150 minutes, first finds, completing a
kind, a new player's early gifts, and a few for coming back from a break.

| A player can | How often | Where today |
|---|---|---|
| See how many berries they have | daily | The Shop's badge in the sidebar (a bare number) and the Shop's header. Not in the tray panel, whose "30 berries" chip is the Spawn price |
| See when the next gift comes | daily | Tray panel only ("Gift in 8 min" and a bar). Not in the window |
| Spend them: clothes, dyes, treats, showpieces, Spawn now | daily to now and then | Shop; Spawn now in the tray, sidebar and Home |
| Learn how they are earned | once | A tooltip on a button in the Shop, and the Shop's subtitle |

### 2.8 Luck, rarity and Rare Hour

Each arrival may spend a "roll" banked by focus time. Luck (x1.0 to x3.0)
grows over a session and makes Rare and better likelier. The day's first
visitor is always Rare or better. Rare Hour doubles the odds for one hour a
day at a time the player picks.

| A player can | How often | Where today |
|---|---|---|
| See their luck | daily | Home > Rare luck |
| See when Rare Hour is, or that it is on | daily | Home card; tray panel while it runs; a note when it begins |
| Pick Rare Hour's start, or switch it off | once | World > Rare Hour |
| Switch rarity off altogether (a calm mode) | once | World > Rarity |
| Choose which arrivals get a note | once | World > Rarity > Rare sighting notes |

Nothing in the window explains rolls, or what luck does beyond "Grows the
longer you stay". The first-visitor rule is told only by its own note.

### 2.9 The desk: focus, away, pause and full-screen

| A player can | How often | Where today |
|---|---|---|
| See the state: gathering, paused, napping; time focused; next arrival | daily | Tray icon and panel; sidebar card; Home (the same facts three times in the window) |
| Pause and resume | daily | Shortcut; tray panel; sidebar foot; Home |
| Set how busy the desk gets: start with, one more every, at most | now and then | Focus > While you work |
| Set when they nap, and when they tidy away | once | Focus > When you step away (nap also in the welcome) |
| Hide them in full-screen apps | once | Focus > While you work |
| Choose arrivals on a timer instead, and its group sizes | once | Focus > How critters arrive; Focus > Timer arrivals |
| Solo walkers along the screen's edge | once | Focus > Solo walkers |
| Size and opacity of every critter | now and then | Critters > Everyone |
| Day and night pacing, how lively, pair play | once | World > Living world |
| Keep them behind app windows (Stay on the desktop) | now and then | World > Living world; tray panel |
| Pick the screen they live on (two or more screens) | once | World > Living world |

### 2.10 The Collection

The game's goal: meet every version. 26 slots at the start (24 everyday, and
one "?" for each Legendary visitor until met), 34 once every colour is known.

| A player can | How often | Where today |
|---|---|---|
| See progress: "2 of 26 found", counts by tier, the newest find | daily | Collection (top card); the badge in the sidebar; the tray panel row |
| Browse kinds, filter All, Found or Missing | daily | Collection |
| Read the sightings diary (Rare and better, newest first, 50 rows) | now and then | Collection (foot); Home shows the newest three |
| Jump to the kind a note was about | daily | Click the note |
| Stop recording | once | System > Collection > Record what you meet |
| Wipe it | once | System > Start over (everything goes) |

It shows a gold frame and a "keeper" chip for a completed kind, and bond
hearts. Nothing on it can be clicked.

### 2.11 Notes

| Note | When | Clicking it | Can be switched off? |
|---|---|---|---|
| A sighting ("A Calico kitten has arrived") | A Rare or better arrival | Opens the Collection at that kind | Yes: World > Rarity > Rare sighting notes |
| Rare Hour has begun | Once a day | Closes it | Only by switching Rare Hour off |
| A gift (focus gifts, early gifts) | At the focus milestones | Closes it | No |
| Welcome back | After a short break | Closes it | No |
| Collection: every kitten met | A kind completed | Closes it | No |
| Bond | A kind's bond grows | Closes it | No |
| A present | A visitor brought an item | Opens the Collection | No |
| Not enough berries | Spawn without 30 | Closes it | No |
| Update notes (ready, out, updated, could not update) | From the updater | Does what it says | System > Updates > Off |
| Thank-you notes for codes; Saved, from the Studio; From v2.0 | Once each | Closes it | No |

All notes are held back while paused or while a full-screen app is showing.

### 2.12 Codes, packs and editions

| A player can | How often | Where today |
|---|---|---|
| Paste a code and redeem it | once | System > Codes (fifth section down); the Shop's "Have a code?" link jumps there |
| See what this PC has unlocked, and copy a code to keep it | once | System > Codes |
| Find out what the Supporter Pack is | once | One line and a link under the code box |
| Use creator mode (creators only): call any everyday critter | now and then, for creators | System > Creator; tray panel > Call a critter |
| See they are a supporter | once | About: "Supporter: thank you." |

Pack items are hidden from the Shop until owned, then marked with the pack's
name where the price would be.

### 2.13 Sound

| A player can | How often | Where today |
|---|---|---|
| Switch pop sounds on or off | now and then | Sound > Master |
| Set the volume | now and then | Sound > Master |
| Pick the speakers | once | Sound > Master > Play through |
| Hear or silence one kind | once | Sound > Every critter; and Critters > the kind |

A whole page for three controls and a grid that repeats another page.

### 2.14 The app itself

| A player can | How often | Where today |
|---|---|---|
| Start with Windows | once | System > Startup; the welcome |
| Change the pause shortcut; set a spawn shortcut | once | System > Shortcuts |
| Theme (match Windows, light, dark) | once | System > Display |
| Animation detail (detailed, simple) | once | System > Display |
| Check for an update, install one, choose how updates arrive | now and then | System > Updates (ninth section of eleven); the update note. Nothing in the sidebar or tray shows that one is waiting |
| Report a problem; copy diagnostics; open the logs | once | System > Help |
| Reset all settings; Start over | once | System > Reset and quit |
| Quit | now and then | Tray panel; System > Reset and quit |
| Read the credits and the privacy note; open the help page | once | System > About |
| Move, minimise, maximise or close the window (Esc closes) | daily | The title bar |

System also holds a row that only points at My critters ("Custom critters"),
left from 3.3.0 for one release.

### 2.15 The welcome

Four steps: Hello there; Who should visit? (kinds on or off); They gather
while you work (nap after); You're all set (where the tray icon is, the
pause shortcut, Start with Windows). It cannot be opened again except by
Start over.

---

## 3. Every setting

Every key in `DEFAULTS` (`godot/settings.gd`), where the player changes it,
and how often (estimate).

| Setting | Default | Where today | How often |
|---|---|---|---|
| Size of every critter | 120 px | Critters > Everyone | now and then |
| Opacity | 100% | Critters > Everyone | now and then |
| Per kind: visits your desk | on | Critters > the kind; welcome | now and then |
| Per kind: how often it visits | Normal (kitten Often) | Critters > the kind | now and then |
| Per kind: speed, activity | average, normal | Critters > the kind | once |
| Per kind: trail | none | Critters > the kind | once |
| Per kind: pop sound | on | Critters > the kind; Sound > Every critter | once |
| How critters arrive (gather or timer) | gather | Focus > While you work | once |
| Start with | 2 | Focus > While you work | now and then |
| One more every | 10 min | Focus > While you work | now and then |
| At most | 8 | Focus > While you work | now and then |
| Pause in full-screen apps | on | Focus > While you work | once |
| Nap after | 3 min | Focus > When you step away; welcome | once |
| Tidy up after a long break | 1 hour | Focus > When you step away | once |
| Timer: new group every, smallest, largest | 5 min, 5, 10 | Focus > Timer arrivals | once |
| Solo walkers; one every | on; 10 min | Focus > Solo walkers | once |
| Day and night pacing | on | World > Living world | once |
| Behaviour frequency | 1.0x | World > Living world | once |
| Pair interactions | on | World > Living world | once |
| Stay on the desktop | off | World > Living world; tray panel | now and then |
| Screen | main | World > Living world (two or more screens) | once |
| Rarity tiers | on | World > Rarity | once |
| Rare sighting notes | Rare and up | World > Rarity | once |
| Rare Hour; starts at | on; 15:00 | World > Rare Hour | once |
| Pop sounds | on | Sound > Master | now and then |
| Volume | 50% | Sound > Master | now and then |
| Play through | Windows' default | Sound > Master | once |
| Pause shortcut | Ctrl+Shift+P | System > Shortcuts | once |
| Spawn shortcut | not set | System > Shortcuts | once |
| Theme | match Windows | System > Display | once |
| Animation detail | detailed | System > Display | once |
| Record what you meet | on | System > Collection | once |
| Automatic updates | Download for me | System > Updates | once |
| Creator mode | on | System > Creator (creators only) | once |
| Start with Windows | (Windows holds it) | System > Startup; welcome | once |

No page for: the odds (Admin only), whether the welcome has been seen, when
updates were last checked, which update note was dismissed, whether the
Studio's tips have been seen.

---

## 4. What is coming

From `docs/editions-plan.md`, `docs/codes-plan.md`,
`docs/custom-critters-build-plan.md` and `docs/v3-launch-plan.md`. The layout
has to have a place for each without moving anything later.

| Coming | When | What the player sees | Has a home today? |
|---|---|---|---|
| Free and full editions | 3.6.0, 4 Jan | Locked things are visible, marked, and explain themselves when opened. No pop-ups | Each lock sits on its own thing, below |
| "Full edition" chip on three of the four ways to make a critter, and a page showing what each does | 3.6.0 | My critters > Make a critter | Yes |
| A note at the fourth homemade critter (free keeps three) | 3.6.0 | My critters | Yes |
| A lock on a shared critter's Edit button | 3.6.0 | That critter's page | Yes |
| Full-only kinds in the Collection: a silhouette, a lock, the name | 3.6.0 (two new kinds for the Steam launch) | Collection | Yes, but the grid then mixes "not met" with "locked" |
| A lock where the price would be on full-only Shop items | 3.6.0 | Shop | Yes |
| Creator mode shown locked | 3.6.0 | System > Creator | Yes, but hidden today unless a creator code is held |
| "Free edition", "Full edition" or "Founder" | 3.6.0 | About | Yes |
| **Get the full edition** (the one button on every locked page: Steam, or itch and a code) | 3.6.0 | - | **No.** Nothing says where it leads |
| A full-edition code | 3.6.0 | The same code box | Buried: fifth section of System |
| The Founder thank-you | 3.6.0 | A one-off note | Its form is open |
| Supporter Pack items: shown locked, or hidden until owned | open (editions plan, 3.4) | Shop | Open |
| Seasonal packs; a view of the packs you own | after the Steam launch | - | **No** |
| The Supporter Pack on Steam | Feb 2027 | - | No |
| More kinds, more clothes, more showpieces | each release | Collection, Shop | Yes: both grids grow |
| Choosing which notes appear (launch plan, P4) | open | - | No: one switch sits under World > Rarity |
| A language picker | if Steam's traffic calls for it | - | No |
| Roam every screen | later | World > Screen | Yes |
| A Steam build with no updater | with Steam | System > Updates (the row goes) | Yes |
| Try clothes in the Studio | left out so far | Studio preview | Yes |
| A credits line about AI help | with the store page | Credits | Yes |
| A Workshop or gallery | only if makers ask | - | No |

---

## 5. Actions ranked by how often

Estimates, as above.

**Daily**

1. Watch, pop, drag, throw (the desktop).
2. Glance: who is out, time focused, the next gift, berries, luck, Rare Hour.
3. Read a sighting note; click it to see the find.
4. Pause and resume.
5. Look at the Collection's progress.
6. Open the Shop and try things on.
7. Spawn now.

**Now and then**

8. Buy clothes; change an outfit; dye; buy a treat.
9. Switch a kind on or off, or change how often it visits.
10. Change how busy the desk is (at most, one more every); size; opacity.
11. Sound on or off; volume.
12. Make, edit or share a homemade critter.
13. Put a showpiece out or away.
14. Stay on the desktop, on or off.
15. Install an update.
16. Quit.

**Once**

17. The welcome. Start with Windows. Shortcuts. Theme. Detail. Screen. Speakers.
18. Redeem a code (once per purchase; for itch buyers of the full edition it
    is the first thing they do).
19. Nap after; tidy up; full-screen pause; timer arrivals; solo walkers.
20. Day and night; behaviour frequency; pairs; rarity off; note level; Rare
    Hour's start.
21. Per-kind speed, activity, trail and sound.
22. Record what you meet. Reset. Start over. Report a problem. Logs. Credits.
    Privacy.

---

## 6. What the map shows

Plain observations; the ranked faults and the candidate layouts are in
`layouts.md`.

- **The window is the game, not its settings.** Three of the nine pages are
  where the player plays (Home, Collection, Shop) and one is where they make
  things (My critters). The tray calls the whole window "Settings".
- **The daily pages sit at the bottom of the list.** Collection and Shop are
  seventh and eighth, under Focus, World and Sound, which are set once.
- **One kind of critter is spread over four pages** (2.2), while a homemade
  critter has one page with everything on it (2.3).
- **The currency has no steady place.** Berries show as a bare number on the
  Shop's row; the next gift shows only in the tray.
- **The same facts repeat.** Focus time, critters out and the next arrival
  are on the sidebar card and again on Home; Spawn now and Pause are in the
  sidebar and again on Home; the per-kind sound switch is on two pages.
- **System has eleven sections**, and the two that matter most from 3.6.0
  (Codes, and whatever "Get the full edition" leads to) are in the middle of
  it or do not exist.
- **The sidebar is full.** A tenth page already means smaller rows.
- **Rarity is explained nowhere and set in three places** (Home shows luck
  and Rare Hour; World sets rarity, notes and Rare Hour; Critters mentions
  it under Trail).
