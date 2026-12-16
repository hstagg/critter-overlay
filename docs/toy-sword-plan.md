# Toy sword: plan

**Outcome (16 Dec):** option B was built: the sword alone, in the `neck`
slot, tier large. The contact sheet is `design/wear/sword/sword-sheet.png`
(`python design/wear/sword_sheet.py design/wear/sword`). The shield was
dropped: on the five two-faced critters walking side-on it floated in front
of the snout, and fixing that needs neckwear to get side drawings (game
code). Homemade critters wear the sword too: `wear_draw.gd` must draw every
catalogue item (`wear_draw_test.gd`), so it was ported there.

Asked for on 16 Dec 2026 for a "we defend your desktop" reel. The reel can
only show what the game has, so the sword ships first. Target: **3.5.0**
(the UI update, before Christmas) if it is on `main` by about 20 Dec, else
3.6.0 (4 Jan).

## How clothes work now

Every item is one SVG per species, drawn by `design/wear/build.py` in the
species' head frame, and hung on the head pivot (`critter.gd wear()`). So it
rides every pose the head is in: sitting, walking, climbing, thrown, napping.
There are three slots, one item each: `neck`, `face`, `head`. On the
critters with two faces (hedgehog, turtle, squirrel, otter, unicorn),
neckwear is moved by each pose's `shift` and `k`. No item touches a paw:
no rig has a "paw" anchor, and the paws are different parts in every pose
(`paws`, `groom-arm`, legs while walking, wings on the duckling, none on
the turtle when sitting).

## Options

**A. Held in a paw: a new `held` slot on the paws.** Reads best while
sitting. But it needs a paw anchor per species per pose (9 rigs x sit,
walk, loaf, climb, thrown, groom), new code in every rig, and some
species have no paw to hold it (turtle sitting, duckling's wings). Days of
rig work with Windows-runtime risk, and too late for 3.5.0. Not now.

**B. Upright beside the face, in the `neck` slot (recommended).** A little
wooden toy sword stood up beside one cheek: hilt and crossguard just below
the chin line, blade rising past the cheek, tipped out a little. It is
drawn in the head frame like any neckwear, so it rides every pose with no
rig change: sitting it reads as held up at the chest; walking, climbing and
thrown it reads as raised. Combines with the Knight's helmet (head slot)
for the reel; only scarves and collars can't be worn with it.

**C. Slung over the shoulder, in the `neck` slot.** A strap across the
chest, hilt over one shoulder. Reads as "armed", not "holding", and the
hilt would draw over the cheek (clothes draw on top of the head).

**B with its own `held` slot** instead of `neck`: lets it go with a scarf
too, but adds a slot to `wear.gd SLOTS`, `_place_wear_on()`, and the Shop's
slot filter in `gui/settings_pages.gd`, which the 3.5.0 UI update is
rebuilding. Not worth the clash for one item; can come later with A.

## The shield

Drawn in the same item as a small round wooden shield at the other side of
the chest ("Toy sword & shield"), if the contact sheet shows it doesn't
cover too much of the face or body on the small heads (otter, turtle).
Otherwise the sword ships alone. A separate shield item would need a slot
of its own (both would be `neck`), so it is one item or none.

## Files

- `design/wear/items_large.py`: `toy_sword(m)`, drawn from the head metrics
  (`cx`, `rx`, `chin`, `eye_y`), in the house style: warm brown outline
  (`LINE`), a pale wooden blade with a rounded tip, a red crossguard, a
  wrapped grip, a gold pommel. Toy-like, not a weapon. Main colour for dyes:
  the crossguard.
- `godot/art/wear/toy_sword/<species>.svg`, `catalogue.json`, `dyes.json`:
  written by `python design/wear/build.py`.
- No game code: the Shop and Admin read the catalogue, so it appears in both
  by itself (CLAUDE.md, Admin rule). The audit's clothes rows cover it.
- Tier **large** (1,500 berries), like the Knight's and Viking helmets.
- Homemade critters: not drawn for them (it isn't in `wear_draw.gd IDS`),
  as with the newest items. A follow-up if wanted.

## Checks

1. A contact sheet of every species wearing it, sitting, walking and
   napping, made with the side-sheet tools (Godot rasterises the SVGs, no
   window), sent to the marketing orchestrator before it is built in.
2. `.\run-tests.ps1`.
3. On the test VM (never a windowed run on the dev PC): the admin build from
   source, every species wearing it through sit, walk, climb, throw and nap.

## Risks

- Beside a cheek it may cover an ear or the blush on the wide heads
  (kitten, panda); fixed per species by the metrics, checked on the sheet.
- Walking side-on, the two-faced critters move neckwear by `shift`: the
  sword may land oddly on the profile. If so, a side drawing
  (`items_side.py`) or a per-species tweak.
- It is a sword: drawn soft and round, a toy, so it reads as play.
