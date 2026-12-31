# 3.6.0: the free/full split, the build plan

Status: **written 2026-12-13; the developer answered every question the
same day** (section 6). Building on `release-3.6`.
Nothing here is built. The what and why are in `docs/editions-plan.md`
(D36, D37); this file is the how, in build order, for its recommended
unlock (option A: one app, unlocked by a flag and an itch code).

## 1. Where it is built

`main` holds 3.5.0, not yet published, and the developer may publish it as
it is. So **no split code lands on `main`** until he says "3.5.0 is
published" or "skip 3.5.0, go straight to 3.6.0". Until then:

- One integration branch, `release-3.6`, cut from `main` and kept merged up
  with it. Each step below is its own pull request into it.
- Documents and plans (this file) may go to `main`.
- 3.6.0 is released from `release-3.6` once it is merged into `main`.

## 2. What the code showed that the editions plan missed

1. **There is no homemade-critter limit today.** Free's "3 at once" is new
   code, enforced where a critter is added (`Customs.add`, `add_folder`),
   not only on the page.
2. **The making routes have more doors than the cards.** The Studio opens
   from `main.open_studio()` (the Make card, Edit, a shared critter's
   shapes, the taskbar, two other callers in `main.gd`), the kit and frames
   screens from their `start()`. A lock on the cards alone leaves the other
   doors open, so each gate goes in the opener itself.
3. **Creator mode is a pack today, not an edition.** `creator_on()` needs
   the "creator" pack, which only a creator code gives. The editions plan
   puts creator mode in full. Reading it as: **every full player gets
   creator mode; the creator pack (the beret, 25,000 berries) stays
   creator-code only.** (Question 7.)
4. **Kind 3 is already used by a test code** (`later_pack` in `admin.gd`,
   test key only). The "full" code takes kind 3: that test code becomes the
   test full code, and the "kind this version doesn't know" test removes
   kind 3 from the store's `grants`, which it can already do. No new test
   key is needed.
5. **The VM check needs a real full code.** The player build trusts only
   the real key, so the release check's "a code unlocks it" row needs a
   kind-3 code signed with it (serials 1 to 100 are the developer's for
   testing). Only the developer can make one: `mint.py` needs his
   passphrase. It is kept on the VM, never in the repo (a code in a public
   repo is a free full edition for anyone).
6. **itch needs somewhere to sell the code**, as the Supporter Pack has its
   own page. That is the developer's to set up, with the external keys
   `mint.py batch --kind full` writes.
7. **There is no install date or first-run marker** in any save. Founders
   are found by the saves that exist (section 3, step 1), as the editions
   plan says.

## 3. The steps, in build order

Each step: a failing test first, then the code, its Admin control and audit
row in the same change, `.\run-tests.ps1` green, and for anything touching
start-up, saves or windows, the built installer on the test VM.

"Needs" names the open question (section 6) a step waits on. **Steps 1 to
6 wait on nothing but question 1 (A) and question 2 (the new file);** if A
is chosen, as recommended, they can all be built now.

### Step 1. The edition, and Founders (about 1 day)

- **What:** new `godot/edition.gd`, owned by `main`. It answers one
  question, `is_full()`, from: the Founder mark; a full or creator code in
  the codes store; the `steam` feature tag (later). And `which()`: "free",
  "full" or "founder", for About and Admin.
- **The Founder mark, a new save file: `user://edition.json`**
  (`{"version": 1, "founder": true|false, "decided": unix time,
  "by": "3.6.0"}`), written through `save_file.gd` like the others. **This
  is a save-format change**: a new file, beside `codes.json`, never inside
  `economy.json` or `settings.json`. Start over and Reset all never touch
  it, and going back a version leaves it in place.
- **Exactly once:** the first thing `main.gd` does on start, before
  anything can write a save, is: if `edition.json` exists, read it and stop.
  If not, look for a save from before the split: `settings.json`,
  `economy.json`, `codes.json` (each with its `.tmp` or `.bak`), any folder
  in `user://custom/`, or v2.0 data the app would import. Found: Founder.
  None: free. Either way write the file, so the question is never asked
  again. A free install never becomes a Founder by updating, and a Founder
  never stops being one.
- **Known gaps, accepted (editions plan, section 5):** someone could copy
  an old save folder in, or delete `edition.json` while keeping saves, to
  become a Founder. A copy of 3.5.0 installed but never started has no
  saves and comes up free.
- **Test:** new `edition_test.gd`: no saves gives free; each kind of old
  save gives Founder; v2.0 data gives Founder; the second start reads the
  file and does not look again; Start over and Reset all keep the mark; a
  damaged `edition.json` falls back to its `.bak`, and with neither it asks
  again; a newer file version is read and not written.
- **Admin:** a switch for this session: Free, Full, Founder (does not write
  the file), and "Forget the edition" (deletes `edition.json`, like Forget
  codes). Audit rows: "Free edition", "Founder", "Edition kept after Start
  over".
- **Risk: high.** It runs first on every start, for every player. A fault
  here locks a paying player out, or unlocks everyone. That is why it is
  proven on the built installer (step 6), not from source.
- **Needs:** question 1 (A), question 2 (the new file).

### Step 2. The "full" code kind (half a day)

- **What:** `codes.gd`: `FULL := 3`, `GRANTS[FULL] = {"edition": "full"}`,
  and `CREATOR` gains `"edition": "full"`. `codes.has_full()` for
  `edition.gd`. `mint.py` learns `--kind full`. The code box says "Full
  edition: thank you" when one redeems, and the held list names it.
- **Test:** `codes_test.gd`: a full code redeems and `has_full()`; a
  creator code gives full too; the old kind-3 test now checks a kind the
  store does not know with kind 3 removed from its `grants`; a full code
  survives a restart and Start over.
- **Admin:** "Paste a test full code" (the old kind-3 code). Audit row:
  "A full code unlocks the full edition".
- **Risk: low.** The codes system is built and tested; this adds one row.
- **Needs:** question 1 (A).

### Step 3. The gates (1 day)

- **What:** one check, `main.full()`, in each door: `main.open_studio()`,
  `kit_screen.start()`, `frames_screen.start()`, the Edit button of a
  shared critter, creator mode (`creator_on()`, the tray's "Call a
  critter"). Free's limit of 3 homemade critters in `Customs.add` and
  `add_folder`: a 4th is refused with a reason the page shows (step 4).
  Nothing already made is ever removed. Opening and adding a shared critter
  still work within the 3.
- **Test:** new `gates_test.gd`: free can't open the Studio, kit or frames,
  can't save a 4th, can still use a picture and open a shared critter; full
  and Founder can do all of it; a free player with 5 (from before, or an
  Admin switch) keeps all 5 and can't add a 6th.
- **Admin:** the step 1 switch drives these. Audit rows: "Free: Studio
  locked", "Free: 4th homemade refused", "Full: Studio opens".
- **Risk: medium.** Missing a door unlocks a paid feature; catching a wrong
  one locks a free one. The test lists every door.
- **Needs:** question 7 (creator mode for every full player).

### Step 4. The locks you can see (2 days)

Built from picture 30 (`design/ui-3.5/look/30-pick-settings-lock.png`):
the chip is `UI.chip("Full edition", c.acc_ink, c.chip_sel)` with a padlock
in `c.acc_ink`; "See what it does" is a `"bs"` button, "Get the full
edition" the `"bp"` one. No borders, no grey, no pop-ups.

| Where | File | What free shows |
|---|---|---|
| My critters › Make a critter | `gui/my_critters.gd` `_make`, `_way_card` | Three cards carry the chip, stay bright, and read "See what it does" |
| Each locked way, opened | `gui/my_critters.gd` (a new lock page) | The thing working (a Studio starter walking, the template, a frame critter), a few lines, "Get the full edition", "Have a code?" |
| Adding a 4th homemade | `gui/my_critters.gd`, the save panels | "Free keeps 3 at once. Remove one, or get the full edition." Nothing is deleted |
| A shared critter's Edit | `gui/my_critters.gd` `_detail` | Edit carries the chip and opens the lock page |
| Collection | `gui/collection.gd` `_card` | A full-only kind: silhouette, chip, its name (never "Not yet met") |
| A full-only kind's page | `gui/settings_pages.gd` `_critter`, `_versions` | Says what it is, the one button |
| Shop | `gui/settings_pages.gd` `_tile_item`, `_tile_prop` | Full-only tiles show the chip where the price would be |
| App › Creator | `gui/settings_pages.gd` `_system` | Visible to all, locked for free |
| App › About | `gui/settings_pages.gd` `_system` | "Free edition", "Full edition" or "Founder" |
| The codes tab | `gui/settings_pages.gd` `TABS`, `_settings` | Renamed "Edition and codes"; the edition line, the itch link (Steam's later), then the code box as now |
| First start as a Founder | `gui/onboarding.gd` or a note | A one-off thank-you |

- Every "Get the full edition" and "Have a code?" calls
  `main.open_settings("codes")`, the door 3.5.0 built.
- **Test:** `locks_test.gd` builds each page as free, full and Founder and
  checks the chip and the button are there or not; `ui_kept_test.gd`
  records the renamed tab; `palette_test.gd` covers any new colour name.
- **Admin:** an audit row per lock in the table, each with a Run that
  switches to free and opens the page.
- **Risk: medium.** Many files, all of them pages 3.5.0 just rebuilt; the
  settings tour on the VM walks every locked page in both themes.
- **Needs:** question 3 (the lock look), question 4 (Supporter Pack items).

### Step 5. Full-only species and Shop items, in the tables (half a day)

- **What:** an optional `"full": true` in a species row (`species.gd`
  `DATA`) and an optional edition field in the wear catalogue
  (`art/wear/catalogue.json`, read by `wear.gd`). Free never spawns a
  full-only species, never rolls one, and can't buy a full-only item; an
  item already bought is never taken away.
- **Test:** `economy_test.gd`: free rolls never land
  on a full-only kind; free can't buy a full-only item; full can.
- **Admin:** spawning reads the tables already; an audit row "Free never
  meets a full-only kind" (rolls a thousand times).
- **Risk: low**, as long as the economy save is not touched (it is not:
  the field lives in the tables).
- **Needs:** nothing. Built with a test-only entry until step 7 brings real
  ones.

### Step 6. The release check proves it (1 day)

New rows in `tools/soak/vm/release_check.ps1`, run on the built player
installer:

- **founder**: the `update` row's player data (3.5.0 installed with a
  player's settings and economy) updates itself to 3.6.0 and comes up as a
  Founder: the Studio opens, About says so, `edition.json` says so. Also a
  3.4.0 install, the version most players have, if the time allows (about
  three minutes more).
- **free**: the `fresh` row's install comes up free: Make a critter shows
  three locks, a 4th homemade is refused.
- **code**: on the fresh install, a real full code (kept on the VM, made
  by the developer) is redeemed; after a full quit and restart it is still
  full.
- `release.ps1` needs no change: it already refuses if any row fails.
- **Risk: low** to the game; it is the safety net for steps 1 to 3.
- **Needs:** question 8 (a real full code for the VM).

### Step 7. The two launch critters (about 5 days, the long pole)

Decided by the developer on 2026-12-15: **one mythical Legendary, the
dragon, and one new everyday species**, both full-only.

- **The dragon** is a Legendary visitor like the unicorn: one creature with
  secret colours (its script's `VARIANTS`), its own aura, never in groups.
  From now on the Legendary tier is for mythical creatures.
- **The everyday species** has its Common, Rare and Epic versions, each its
  own named critter. Which animal is still his to pick.
- **Its first visit:** when the full edition unlocks (a code, or a
  Founder's first 3.6.0 start), the dragon comes once, as a thank-you; after
  that it arrives at the normal odds and, since 3.7, about once a week too
  with the full edition (`edition.gd`). A flag in `edition.json` says it has
  come, so the thank-you comes once per PC. Test: `edition_test.gd` (once, and never
  for free). Admin: "Send the thank-you dragon"; audit row "The dragon
  comes once when full unlocks".
- A design session with the developer for each (`CLAUDE.md`, the design
  skill; the studio rounds in `design/studio/`), then the rig, the art,
  sounds, idles, and their Collection and Admin rows (these appear by
  themselves), marked `"full": true`.
- **Epic stays a version of a species.** Lesser mythicals as their own
  Epic creatures, and guest or sponsor critters as packs, are ideas for
  after the Steam launch, not 3.6.0.
- **Needs:** his yes on each design; the everyday animal.

### Step 8. The full-edition wardrobe (about 1.5 days)

- About 12 new items, about half full-only (editions plan 3.6), including
  clothes for the two new critters, and 1 showpiece. Drawn with the wear
  builder in `design/`.
- **Needs:** step 7, and his yes on the set.

### Step 9. Release (half a day)

- `README.md`, `release-notes-v3.6.md`, the built installer passing every
  row of the release check, then his go. Never published without it.

### Later, not built now

- **The Steam build:** an export preset "Windows Steam" with the `steam`
  tag (full by the tag; the updater off). Waits for his Steamworks account
  and question 6.
- **GodotSteam** for Steam DLC (question 6).
- **Measuring use** (question 9).

## 4. How long, and whether 4 January holds

| | Working days |
|---|---|
| Steps 1 to 6: the split itself, tested on the VM | about 6 |
| Step 7: the dragon and one species | about 5, after each design is agreed |
| Step 8: the wardrobe | about 1.5 |
| Step 9: release | about 0.5 |
| **Total** | **about 13** |

From 14 December to 3 January there are about 12 working days once
Christmas and New Year's Day are out, and the developer's own time over the
holidays is what the design sessions wait on.

**Honestly: the split (steps 1 to 6) holds 4 January easily. The two
species are the risk.** They hold only if both are named this week and each
design is agreed by about 19 December. If not, the choice is the
developer's: put 3.6.0 out on 4 January with one new species (or none) and
add the other in a 3.6.x, or move the itch sale a week to about 11 January,
still before the fest.

## 5. What the developer does

- Answer the questions in section 6.
- Make the itch page that sells the full-edition code (as the Supporter
  Pack's), and run `mint.py batch --kind full` for its keys once step 2 is
  merged.
- Make a few test full codes (serials 1 to 100) for the VM.
- The two design sessions.
- Test 3.5.0 and say which of the two release paths (section 1).

## 6. The questions, and his answers (2026-12-13)

Put to the developer and answered the same day.

1. How the unlock works: **A**, one app unlocked by a flag and a code.
2. The Founder mark in its own new file, `edition.json` (a save-format
   change): **yes**.
3. The lock as drawn on picture 30: **yes, as drawn**.
4. Supporter Pack items: **hidden until owned**, as now.
5. Which two new species: **a design session now**, one species at a
   time; nothing is drawn before he agrees each design.
6. GodotSteam and the Steam build's updater: **decide in February.**
7. Creator mode for every full player: **yes**. Creator codes keep the
   creator pack (the beret, 25,000 berries).
8. Real full codes (needs his passphrase): **after step 2** is built.
9. Measuring use: **no**.

Asked again once step 4 was built (2026-12-17):

10. The locks as built (pictures in `design/ui-3.6/locks/`): **right as
    built**.
11. Where "Get the full edition" sends a free player: **the itch.io app
    page for now**. It changes once the page that sells the code exists.

Asked on 26 December 2026, before the release:

12. Free players dressing their homemade critters and giving them a sound:
    **open to everyone**, as built. The editions plan had it in full.
13. Uninstalling: **the Founder mark and any codes are never deleted**,
    whatever the player answers (`DeleteData` in `installer-v3.iss`).
14. A save from a newer version opened by an older one: **the Collection
    keeps finds of a critter it doesn't know** (`fold_old_tiers`). From 3.6
    on; it can't cure 3.5.
15. Where the full edition is sold: **its own itch.io page**. Its address
    goes in `BUY` in `godot/gui/settings_pages.gd`.

So steps 1 to 6 have no open question left and are built now, on
`release-3.6`.

## 7. Release day, in order (written 2026-12-25)

Everything is on `release-3.6`. Four things need the developer, in this
order; the rest is one command.

1. **Test codes for the VM** (his passphrase). The release check stops
   without one, by design: its `code` row redeems a real code on a fresh
   free install.

       python tools/codes/mint.py batch --key KEYFILE --kind full --from 1 --count 3 --out CODEFILE --ledger LEDGER --to "test VM"

   One code goes in `C:\soak\full-code.txt` on the VM, and nowhere else.
2. **Codes to sell**, the same way, from serial 101, for the itch page.
3. **The itch page that sells them**, at $4.99, a page of its own. Its
   address goes in `BUY` in `godot/gui/settings_pages.gd` before the build.
4. **Read the two drafts** (`release-notes-v3.6.md` and the README), and say
   go.

Then: merge `release-3.6` into `main`, and from `main` run

    .\release.ps1 -Version 3.6.0 -Title "the dragon, and a full edition" -NotesFile release-notes-v3.6.md

It runs the tests and the VM check again, and publishes only if both pass.
The free edition's locks go live for every new player at that moment, so
the page in 3 has to be open first.

**Going without:** the second full-only species (question 5) and the
full-only wardrobe (step 8) are not made. The locks, the README and the
notes promise neither.
