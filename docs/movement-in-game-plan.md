# Putting the redrawn critters into the game

Status: **a plan, written 2026-12-24. Nothing here is built.** It follows stream B of `docs/release-3.7-plan.md`, where
every critter is being drawn again, turning in three dimensions, with the shared kit (`design/studio/kit.md`). This page
says how those drawings get onto a desktop, what they cost, in which order, and what the developer has to decide.

Section 1 is for the developer. The rest is for whoever builds it. "Drawn" means a critter played from the new pictures;
"puppet" means today's, built from SVG parts. Every number was measured on 24 December unless it says otherwise; section 9
says how, and what has not been measured.

## 1. In short

**The tests say it should work, and that the cost is download size, not speed.** Nothing has run in the game yet: step 1 proves it.

- The nine critters come to 25,400 pictures. Played the way the dragon is, ten critters would need about 490 MB of video memory,
  and over 600 at worst. The whole game uses 50 to 80 MB today.
- So this plan does something else: each critter keeps its pictures squeezed small, and opens only the few it is about to show.
  Ten critters then need under 5 MB between them.
- One picture serves every colour of a critter. The ginger, calico and snow kittens are one drawing with three sets of
  colours, picked as it is drawn.
- What is left is the size of the installer. It is about 49 MB with the dragon. With every critter, version and piece of clothing
  it becomes **about 180 MB or about 320 MB**, depending on how sharp the critters are when shown large. (Corrected on the evening of
  24 December from the first finished critter; the first estimate said 150 and 240. Section 2 says why.)

**What you decide,** the most important first (2 to 5 are answered; 1 and 6 are still open):

1. **How big may the installer get?** Every update downloads all of it.

   | Choice | Installer | What a player sees |
   |---|---|---|
   | A. Drawn at one and a half times real size | about 180 MB | Sharp on the desktop at the normal size, also on a laptop screen set to 150%. A little soft with Size turned well up, and in the big preview in the Shop and on a critter's page |
   | B. Drawn at twice real size | about 320 MB | Sharp in all of those, up to double size |

   I lean to A for the download, but it should be settled by eye: step 1 shows you both on your own screen. Changing it later costs computer
   time, not drawing.
2. **Do they arrive one at a time, or all together?** One at a time, a new kitten would stand beside an old rabbit. I
   recommend all nine in one release: they look right as a set, and a scene between two critters needs both halves new.
   **Decided, 25 Dec: all nine in one release.**
3. **Clothes.** Nobody should lose something they paid berries for, so I recommend that no release goes out until every item
   fits the new critters. About 37 of the 64 hats and clips can keep today's drawing. The other 27, and the 20 neck items,
   have to be made again so they can be seen from the side.
   **Decided, 25 Dec: no release until every item fits.**
4. **The three golden kittens and the four versions with a shape of their own** (lop rabbit, sprout and hatchling turtles,
   bamboo panda) are nearly half of what the critters add, since they cannot share the common one's pictures. Keep them all
   (recommended), or leave some as they are for now?
   **Decided, 25 Dec: keep them all, and draw them now.**
5. **May the pictures live in the public repository?** It would grow by 130 to 270 MB for good, and again whenever a critter is
   redrawn. I recommend yes, with each critter put in once, after you have approved it.
   **Decided, 25 Dec: yes, each critter once, after it has been approved.** Until then `godot/art/drawn/` stays ignored.
6. **Some moves got longer.** The kitten's hunt is 6.3 seconds, and 2.4 to 3.4 today. This is the question already in your
   review pack. It also touches the dragon's scene with the kitten, which is timed to the short hunt.

You will not have to judge any of it on paper: step 1 is a new kitten on your own desktop, in the Admin build, beside today's.

## 2. Size

### What there is

Common look of each critter, repeated pictures counted once. "Real size" is how large it stands on the desktop at the normal
Size setting, on a screen at 100%.

| Critter | Clips | Frames | Different pictures | Packed at 2x | Packed at 1.5x |
|---|---|---|---|---|---|
| Kitten | 71 | 2,722 | 2,534 | 8.1 MB | 4.5 MB |
| Rabbit | 84 | 2,715 | 2,487 | 7.7 MB | 4.0 MB |
| Hedgehog (quills to be redrawn; the counts should hold) | 82 | 2,599 | 2,378 | 5.5 MB | 2.8 MB |
| Otter | 77 | 2,293 | 2,157 | 7.7 MB | 4.4 MB |
| Squirrel | 70 | 1,997 | 1,824 | 6.5 MB | 3.3 MB |
| Panda | 91 | 2,944 | 2,764 | 11.1 MB | 6.2 MB |
| Unicorn | 88 | 2,788 | 2,738 | 11.7 MB | 6.4 MB |
| Duckling | 95 | 3,740 | 3,568 | 9.8 MB | 4.2 MB |
| Turtle | 93 | 3,615 | 3,105 | 9.7 MB | 4.5 MB |
| **All** | 751 | 25,413 | 23,555 | **77.7 MB** | **40.3 MB** |

The duckling, turtle, panda and unicorn were still being finished on the day, so their rows may move by a few per cent.

**These sizes are too low.** They were estimates. The kitten as the exporter packed it, with these same 71 clips, its other looks and
its second pictures, is 13.9 MB at 2x and 7.2 at 1.5x, where the rows here and below add up to 9.5 and 5.2: about 1.45 and
1.4 times as much. Its other looks cost nothing; it is the one look that weighs more. Fewer colours a clip would save a sixth to a third, but the
edges suffer (128 colours) or plainly show it (64). With `dance`, `fly` and `celebrate` it is 78 clips, 3,043 frames, 15.6 and
8.0 MB. The totals below are corrected by the same amount, and are still sums for eight critters that have not been exported.

**Not drawn yet,** and needed before anything ships, since players have paid for them (`PERKS` in `wear.gd`):

| Move | Comes from | Missing for |
|---|---|---|
| `dance` | Disco headphones | otter, squirrel |
| `fly` | Aviator cap | rabbit, hedgehog, otter, squirrel |
| `celebrate` | Confetti crown | otter, squirrel |

The kitten has all three (24 Dec), and the golden kittens all of the kitten's own moves and `lucky_wave`, the one the dragon's
hoard asks for. A move that goes round and round is three clips, `dance-in`, `dance` and `dance-out`; `ROUNDS` in `drawn.gd`
names them, and a flight's way in and out carry its height. The lop rabbit is drawn in 14 of its 56 own clips and none of its
scenes; the rest is drawing time, not new work.

### Versions and colours

A player meets only the looks in `species.gd` (Common, Rare, Epic, and the visitors' colours). The other folders, such as the
tuxedo and the longhair, exist only on the Admin page and are not part of this plan.

**Colouring one picture at run time works in the game, not only in the kit.** The colour of every pixel is replaced by a
number from 1 to 255, and a small table says what each number is in each look. A test joined six kitten looks (common, calico,
the calico's other side, grey tabby, tuxedo, snow) into one picture:

| | Size, against one look | Colours are off by (typical, worst hundredth), of 255 |
|---|---|---|
| Six kittens in one | 1.14 to 1.17 times | 3 and 7 to 20 |
| Seven unicorns in one | 1.05 times | 3 to 4 and 12 to 17 |
| Three hedgehogs in one | 1.03 to 1.11 times | 2 and 5 to 8 |

Outlines, eyes and stripes look the same as a picture made for one look. One fault shows at eight times real size: a faint edge of
the calico's patch on the snow kitten's forehead. The exporter should give the calico a picture of its own if that can still be seen
at real size. (The kit already colours one solved frame many times, so a new colour needs no new solving either way.)

These cannot share, because their shape or their shine differs: lop rabbit, sprout turtle, hatchling turtle, bamboo panda,
and the glitter, lynx and royal golden kittens. Seven more sets. The bamboo panda may not need one: its sprig could be a
picture laid over the common panda's by the frame record, as a hat is.

| | At 1.5x | At 2x |
|---|---|---|
| Nine common shapes | 40 MB | 78 MB |
| Their other looks, in the same pictures (about a tenth more) | 4 MB | 8 MB |
| Seven more sets (gold is half as big again a frame) | 39 MB | 75 MB |
| Second pictures, for a paw or tail in front of a hat | 2 MB | 5 MB |
| Clothes seen from every side (section 4) | 13 MB | 25 MB |
| **Added, by the first estimate** | about 100 MB | about 190 MB |
| **Added, corrected by what the kitten came to** | **about 130 MB** | **about 270 MB** |
| **Installer, from about 49 MB with the dragon** | **about 180 MB** | **about 320 MB** |

Today's nine puppets are 1.2 MB of SVG, so removing them saves nothing worth having.

### Memory

Four ways to keep the pictures, for the common looks at 2x. The desk is ten critters: eight kinds, two of them twice. The
figures come from playing an hour of it by the game's own rules (`critter.gd`'s modes, `behaviours.gd`'s chances and
rests), four times over.

| Way | Video memory, ten critters: usual, most | On disk |
|---|---|---|
| 1. The dragon's: a sheet a clip, full colour, let go after 60 s | 487 MB, 626 MB | 78 MB |
| 2. The same, let go after 20 s | 283 MB, 383 MB | 78 MB |
| 3. Sheets of numbers, coloured as drawn, 60 s | 91 MB, 118 MB | 78 MB |
| 4. **Strips of four pictures, unpacked as they are needed** | **2 to 5 MB** | **78 MB** |

- One dragon at a time can afford way 1: it holds a few of one critter's sheets. Ten critters of eight kinds cannot.
- Way 4 also ends the reading of sheets, about 45 a minute in way 1, up to 159 ms each, any of which can be late for its clip.
- A clip's packed bytes stay in ordinary memory while it is in use: about 10 MB for that desk.
- **The Collection** shows ten live critters at once. Resting, way 1 needs about 44 MB for them. Way 4 needs 2 to 3. Today's
  puppets are about 5 MB each by the note in `critter.gd`. So the Collection and the Behaviour Book get lighter.

**Why strips of four.** One picture at a time costs a third more on disk (104 MB against 78), since each starts its packing
from nothing. Four side by side come to the same as whole sheets, eight save another 7%. Lossless WebP saved 6% on 117 strips, not
enough for a second format. Four also means the graphics card
is given a new texture once every four pictures instead of every one.

## 3. How a drawn critter runs

### The files

One folder a shape, `godot/art/drawn/<shape>/`:

- `clips.json`: for each clip its ticks (how many thirtieths of a second each picture is held), whether it loops, the poses
  it starts and ends on, the path it travels, and per picture the frame record (head, crown, eyes, neck, paw, scruff, feet).
- `<clip>.bin`: the strips, each packed on its own with zlib. Godot reads Python's zlib as it is: 611 pictures came out
  the same, byte for byte. So no new tool and no new dependency.
- The colour tables, one a look for each clip (1 KB each).

A new `design/studio/kit_export.py` writes them from what the kit already saves. The kit's record has everything; the
exporter measures nothing itself.

### Drawing

One sprite, one strip as its texture, and a small shader that looks up the colour of the four nearest numbers and blends
those (numbers themselves cannot be blended). The next strip is unpacked ahead of time.

**If an old graphics card will not take the shader,** the same strip can be coloured by the processor through Godot's own PNG
reader, as the dragon's sheets are. That costs about six times the processor time and no more memory. It is the way out, not a
second system to build now.

**Tried on the test VM** (24 December, Godot 4.7.2, a small test project). The VM has no graphics card, so its processor does the drawing: the slowest
case a player can have.

| | Colours as they are | Numbers and a table |
|---|---|---|
| 60 critters drawn at real size from 2x pictures | 18 ms a frame | 70 ms a frame |
| 10 critters, each with a new picture every frame | | 12 ms |
| 25 critters, the same | | 21 ms (kitten), 30 ms (panda) |

- It draws correctly there. At the pictures' own size the two ways are the same to the last pixel. Shrunk to real size, 0.3% of the kitten's pixels
  and 8% of the hedgehog's differ by more than 16 of 255: its quills come out a little crisper. By eye, enlarged, neither looks wrong.
- Filling a new picture every frame added at most 2 ms a frame. Texture memory was 6 MB in all.
- **The colouring costs four times as much where there is no graphics card.** A frame has 33 ms, so ten critters fit easily and twenty-five only just.
  So step 1 also times a simpler shader (one look a pixel instead of four, which may be enough for 1.5x pictures), and the way above without a shader.
  On such a PC the game takes whichever is quicker. A real graphics card is not measured, but I expect no trouble there.

### What the critter chats say their drawings need

- **The way along comes from the clip** for hops, bolts, slides, bumps, climbs and getting on and off a wall, not from a steady speed.
- **Some moves end facing the other way** (`turn`, and the rabbit after a near miss), so the next clip starts mirrored.
- **Chains:** the otter's belly roll and slide, the panda's roll and the squirrel's acorn (fetch, nibble, turn, tuck) are a way in, a loop and a way out. The acorn is
  part of the squirrel's pictures.
- **Let go in the air:** `let-go` plays while it is already falling and is cut short if the floor comes first. The hedgehog rolls about 98 units as it lands.
- **Each critter has its own distance** from a wall, and its own `reach` to a partner, with a correction for some pairs.
- **The panda has a second snuggle** for low friends, and one for the dragon's fire.
- **Longer than today's times:** most small moves, by 0.3 to 0.9 s.
- **Check first with clothes:** on the back, curled up, the belly slide, climbing, facing away, and heads tucked against another critter.
- The exact numbers are in each critter's folder under `design/studio/out/`.

### What stays of `critter.gd` and `behaviours.gd`

A new `critters/drawn.gd` extends `critter.gd`, as `dragon.gd` and `kit/frames.gd` do, and is the only player for all nine. A
species file then holds what is its own: speeds, idles, sizes, its folder. `critter.gd` itself stays, since homemade critters
are built on it.

| Part of `critter.gd` | For a drawn critter |
|---|---|
| Modes and their timers (walk, sit, loaf, act), cooldowns, chances, `can_do`, `start_behaviour`, poke, naps | Stays as it is. Everything else in the game calls these |
| Building the rig, SVG textures, springs, `_behaviour_params`, `_apply`, legs | Not used. The clip has it all |
| Which clip, and the joins between poses | New, taken from the dragon's way: a change of mode waits until the picture has got there |
| `head_top_px`, `body_centre_px`, `hit_rect`, `region_rect`, `drawn_span` | The same names, answered from the record |

`behaviours.gd` keeps its chances and rests, but not its lengths: a drawn critter's move lasts as long as its clip. Today `duration_of`
asks the critter (`clip_length`) only for names that begin `clip:`, so "hunt" would still get 2.4 to 3.4 s. Every place that picks a
length has to ask instead: `duration_of`, `hello` in `main.gd`, `dizzy` in `host.gd`, `pairs.gd`, and the Behaviour Book's stage.

Eight to twenty clips a critter travel by their own path (18 for the kitten: the hunt goes 348 units, about 117 px). The player moves the
window by the path, stops at the screen's edges, and does not start such a clip without the room for it, as `dragon.gd` does.

### The clock

The kit already draws to the game's clock: every picture is held for a whole number of thirtieths. So nothing has to be converted
from 20 a second; that was the earlier plan. The player goes by time, not by counting frames, because the game does
not always run at 30: it is uncapped with a window of ours open, 10 while the user is away, and slower on a weak machine.

Walking goes by distance, as now, so feet stay where they are put at any speed.

### Clicks, holding, throwing, walls

- **Clicks:** today one box a pose. Now the box of the clip that is showing, from the record: one box a clip, not a picture,
  so the click-through hole in the window does not flicker.
- **Window size:** 240 px at normal size, which holds everything the kitten does. `floor_test.gd` checks each species' moves
  stay inside it. A critter that needs more has the dragon's `window` number.
- **Held:** `pickup`, `held`, `let-go` hang from the scruff, a point in the record. Today the critter keeps whatever pose it had.
- **Thrown:** the `air` clip, turned whole by `host.gd` as now, then `land`, then `dizzy` if it spun. `held` is also true during a throw,
  so the player must ask the host which it is. `frames.gd` does not, and shows its held picture in flight.
- **Walls:** the drawings already climb with the belly to the wall. So `host.gd` must not also turn a drawn critter on its side.
  The dragon has a way out of that, `edge_place()`; the drawn player uses the same one.

### Two critters together

Every scene in `pairs.gd` is drawn as two halves that start on the same tick, with each critter's own `reach`. The distance
between two is the sum of their reaches, at their sizes, instead of the one gap in `PAIRS`; the length is the clip's.

- Halves that only face each other (sniff, stare, bow) stay in two windows, as now.
- Halves that touch (tussle, washing, snuggle, sitting together, splash) are drawn in one window for that time. Two windows cannot have
  one critter's arm in front of the other and its body behind. `dragon_pairs.gd` already lends a partner to the dragon's window.
- **A drawn critter beside a puppet** (a homemade one) plays its half, and the puppet does today's move.
- **The dragon's ten scenes need work.** `dragon_pairs.gd` drives the partner by the old calls and by fixed times: `dragon_mouse` has the
  kitten hunt for 3.05 s and sneeze at 6.25 s, and the new hunt alone is 6.3 s. It also carries the partner into the dragon's own window.
  Recommended: the drawn critter gets short versions of the few moves those scenes use, and the scenes stay as approved.
- **The Behaviour Book** replays the real critters through the same calls, and picks its own lengths, so it needs the change above.

### What the drawings ask of the game that today's critters do not

From the chats that drew them, so that `drawn.gd` allows for it from the start:

- **Uneven steps.** The rabbit's hop covers ground by the clip's own amounts, still for part of each hop, and not at one speed.
- **A bolt with its own clip.** After `near_miss` the rabbit runs with `bound`, not a faster walk.
- **Time to change pose.** Sitting, standing and turning are clips now, and `hello` and `celebrate` crouch for 0.3 s before
  they leave the ground, so the jump in `critter.gd` starts later.
- **Where the wall is.** Each critter's paws are a different way ahead of its middle: rabbit 84 units, hedgehog 57.
- **Longer moves.** Hunt, ball_up, sneeze, listen, wake_up, sniff, hedgehog_defence, and the rabbit's freeze (2.3 s).
- **A landing expects a fall of a certain speed,** about 270 to 400 units a second. A small drop needs its own landing, or none.

### Everything else that touches a critter's parts

| Where | What it needs |
|---|---|
| `gui/critter_view.gd` (Collection, Shop, critter pages, welcome) | Fits by the record's box, not by each sprite's drawn area |
| `collection.gd` shadows of unmet critters | Their material sits on the whole view, so it should work as it is; check it |
| `aura.gd`, the royal kitten's floating crown | Hangs from `critter.head`, which drawn critters do not have. Give them that node, moved by the record |
| `head_height`, `_sprites`, `climbing` | Read from outside: dizzy stars and where pairs look; fitting a preview and the click-through; `host.gd` does not set `climbing` for a critter that uses `edge_place`, so the player must |
| `_kick_squash`, called by bumps and pokes | Does nothing without springs. The player answers it with the `bump` or `poke` clip |
| Opacity setting | The new shader must respect it; a test |
| `golden_kitten.gd` extends `kitten.gd` | Change them together, or give the golden one the old file until its turn |
| `gui/studio/canvas.gd`, `critters/kit/fixtures.gd` | Read today's kitten, otter and duckling SVGs. Those files stay when the puppets go |
| Tests on parts or poses: `wear_side_test`, `wear_draw_test`, `real_critter_test`, `collection_memory_test`, `critter_view_test`, `kit_test`, `dragon_pairs_test`, `tickle_test`, `gaits_test` | Rewritten for drawn critters; the old ones stay for what is still a puppet |

## 4. Clothes

There are 89 items and 719 drawings (64 head, 20 neck, 5 face; 45 of the drawings are side views), each fitted to one of today's heads.
They cannot simply be hung on a head that turns. How much it turns, from the records:

| Critter | Face within 20 degrees of you | Within 40 | Different views of the head, to 10 degrees |
|---|---|---|---|
| Kitten | 50% of the time | 78% | 42 |
| Rabbit | 61% | 89% | 31 |
| Hedgehog | 47% | 80% | 39 |
| Otter | 53% | 93% | 33 |
| Squirrel | 57% | 94% | 33 |
| Panda | 58% | 95% | 44 |
| Unicorn | 39% | 94% | 33 |
| Duckling | 39% | 76% | 61 |
| Turtle | 49% | 76% | 51 |

(Left and right counted as one view. "Of the time" is of all the clips played once each.)

So there are three kinds of item. The counts are my own sorting by name, to be checked against the drawings:

1. **Round hats, about 20** (beanie, party hat, wizard hat, crown of flowers). The same from every side. Today's drawing, hung
   from the record's crown, sized and tilted with the head.
2. **Small things worn at one spot, about 17** (daisy clip, plaster, feather). Today's drawing, moving with that spot on
   the head, narrower as it turns away and gone when it is behind.
3. **Things with a front, about 27 hats and the 20 neck items** (hoods, helmets, headphones, caps, scarves, ties). Modelled once as a
   solid and drawn by `kit_wear.py` for each view of each head, with the ears in front or behind as they should be. Proved on every
   critter with a hat and a scarf. For the kitten a view is about 1 KB and one to two seconds of drawing, 66 views with left and right.

**The five face items** are drawn onto each eye by the record, as the kit does now, so they cannot drift off it.

If everything in kind 3 is drawn in every view for every critter that can wear it, that is about 25 MB more on disk at 2x (36 items for all, about 11
for one kind only). Ten-degree steps may be finer than needed: measure 15 before drawing them all. Colours come from the same
kind of table, so dyes need no extra pictures. The order is by what players own most.

An item is ready when it has been seen on every critter in the turn, the walk and the nap. The contact sheet on the Admin page is the place for it.

## 5. Homemade critters and the Studio

They stay puppets, exactly as they are: their rigs, files, codes and saves do not change. `critter.gd`, `wear.gd`'s homemade
path and the SVGs the Studio uses as a guide all stay. They keep meeting the built-in critters in the four scenes they can join
now. Homemade critters made of frames (`kit/frames.gd`) are not moved to the new player either.

## 6. Order of work

**Step 0. Put 3.6 into `release-3.7`.** Done on 24 December (451ae3e). The drawn player builds on what the dragon added to
`host.gd`, `pairs.gd` and `main.gd`.

**Step 1. The kitten, end to end, in the Admin build only.** One chat.

1. `kit_export.py`, and the kitten's folder at 1.5x and at 2x.
2. `critters/drawn.gd` with its loader and shader, and `critters/kitten_drawn.gd`.
3. The Admin page gets "New kitten" and "New beside old", every move and scene by name, and a line with the time its pictures take.
4. Kitten and kitten scenes, three clothes (beanie, scarf, glasses), its three looks.

Only the Admin build may carry it. In `export_presets.cfg` that preset takes in `*.bin` (no preset does today), and both others, "Windows Desktop"
and "Windows Steam", leave the new art and scripts out, as they do `admin.gd`. The checks in `release.ps1` and `tests.yml` look for them by name.
The presets and `release.ps1` belong to the Steam chat, so the change is agreed with it. `species.gd` keeps today's kitten; only the Admin page swaps the script in, loaded by path.

*It is proved by:*

| Check | Passes when |
|---|---|
| A new `drawn_test.gd`, for any drawn folder | Every clip's pictures unpack; every clip starts and ends on a named pose; every mode, idle and scene of the species has a clip, and so do the perk moves, `hello`, `dizzy` and `tickle`; joins never cut; the box stays in the window |
| Existing tests | All pass, for puppets and homemade critters too |
| A critter's own work, ten kittens, same machine and moment | No more a tick than the puppet's (measured now: 133 microseconds a tick, the dragon 186) |
| Unpacking | Worst strip under 2 ms |
| Frame time on the test VM, ten of each, same build | No worse than ten puppets at the median and the 95th percentile |
| Frame time on a real graphics card | The Admin line, read by the developer. The VM cannot answer this |
| Video memory, ten critters and the Collection open | No more than the same with puppets |
| One hour on the VM (`hour_run.ps1`) | Memory flat, no errors |
| The settings tour | Every window on the screen as drawn |
| **The developer, with it on the desktop** | It is still the kitten, and every move makes sense on sight |

Before it starts, the Behaviour Book's pull request (hstagg/critter-overlay#232) is merged: it changes `pairs.gd`, `critter.gd` and the Admin page too.
Until the art is approved it is not in git, so on GitHub `drawn_test.gd` finds no folder. It then says plainly that it checked nothing.

**Step 2. Freeze what is shared.** The file format, `drawn.gd`'s calls and `drawn_test.gd`, merged and written up in
`design/studio/kit.md`. Nothing else starts before this, or five chats build on something that moves.

**Step 3. The other eight and the golden kitten, at once.** Section 7.

**Step 4. Scenes between species,** as both halves are in. Then the rest of the clothes.

**Step 5. The switch.** `species.gd` points at the drawn critters for everyone. The old scripts and most of the SVGs go in a later release, once nobody
needs the way back. The full release check on the built installer, both editions, and an update from the last release: it now
downloads three to five times what 3.6 does.

## 7. Five chats at once

| Chat | Owns, and nobody else edits |
|---|---|
| Kitten (lead) | Everything shared: `critters/drawn.gd` and its shader, `critter.gd`, `behaviours.gd`, `host.gd`, `pairs.gd`, `main.gd`, `species.gd`, `aura.gd`, `critter_view.gd`, the Admin page, `kit_export.py`, `drawn_test.gd` |
| Clothes (one chat, or the first to finish its critters) | `wear.gd`, `kit_wear.py`, and a folder of its own, `art/drawn/wear/<item>/`, for all ten heads |
| The dragon's | `dragon_pairs.gd` and `dragon.gd`, if a scene has to change |
| Steam | The export presets, `release.ps1`, `tests.yml` |
| Rabbit and hedgehog | Their two species files, their folders in `art/drawn/`, their design scripts |
| Otter and squirrel | The same for theirs |
| Duckling and turtle | The same |
| Panda and unicorn | The same |

- A species chat's pull request touches only its own files. If it needs a change in a shared one, it asks the lead for it.
- Species-only tests go in the species' own test file, never in a shared one.
- Clothes are split by item, not by species, in their own folder. More than one chat can draw items at once; only one edits `wear.gd`.
- **What breaks first is the lead,** with four chats waiting on it. So the lead has no critter to finish in step 3 but the golden kitten, and step 2 is
  not over until a second critter (the hedgehog: smallest set, and unlike the kitten) has run in the Admin build without a change to a shared file.
- A scene between two species belongs to the chat of the critter that walks over.
- One local test run at a time on the developer's PC (`run-tests.ps1` waits its turn); windowed runs on the VM, one chat at a time.

## 8. Risks

- **The repository grows by the size of the art, and again each time it is redrawn.** Its history is 174 MB today, and every look at
  2x would add about 270. So art is committed once, when the developer has approved that critter, in one commit a critter.
  Earlier builds take it from the drawing machine. If that is still too much, the art could be kept outside git; that is a new
  tool, so it would be asked first.
- **The update is a bigger download.** The updater resumes a broken download, so it is a wait, not a fault. itch and Steam send
  only what changed, if the files are not packed in a way that changes all of them; check when the first one is built.
- **Real graphics cards.** The pictures are swapped many times a second. The amount is small (a strip is about 120 KB) but
  only a real card says what it costs. That is why it is a line on the Admin page in step 1.
- **Two systems for a while.** Every change to `critter.gd` in that time has to be right for both. Keep the time between
  steps 1 and 5 short, and make no other changes there.

## 9. How it was measured, and what was not

- **Sizes:** the frames as they lay in the five chats' folders on 24 December, made smaller from the 3x drawings, repeated pictures
  once, 255 colours a clip. The exporter came out 1.4 to 1.45 times as big for the kitten (section 2).
- **The hour on a desk** is a simulation of the game's rules with those sizes, not a run of the game. It leaves out pairs, throws
  and visitors, which would add to ways 1 to 3 and nothing to way 4.
- **Unpacking:** Godot 4.7.2 with no window, on the developer's PC while it was busy with other work: about 0.2 ms a picture. Critters show
  8 to 12 pictures a second at rest, 18 to 25 acting and 30 walking, so ten of them all acting use about 5% of one processor core.
- **A tick** is the script's own time for one critter, in the same way: kitten 133 microseconds, otter 158, squirrel 193,
  unicorn 139, dragon 186.
- **Video memory today,** 49 to 78 MB, is from the soak run of 65 minutes in `docs/v3-soak-report.md`.
- **The seven extra sets, the clothes total and the installer total are sums from those numbers,** not files that exist. Gold was
  measured on ten clips.
- **Not measured:** anything on a real graphics card; the game with a drawn critter in it, since there is none; 1.5x against 2x by eye.
