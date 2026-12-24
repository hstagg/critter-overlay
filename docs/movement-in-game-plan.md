# Putting the redrawn critters into the game

Status: **a plan, written 2026-12-24. Nothing here is built.** It follows stream B of `docs/release-3.7-plan.md`, where
every critter is being drawn again, turning in three dimensions, with the shared kit (`design/studio/kit.md`). This page
says how those drawings get onto a desktop, what they cost, in which order, and what the developer has to decide.

Section 1 is for the developer. The rest is for whoever builds it. "Drawn" means a critter played from the new pictures;
"puppet" means today's, built from SVG parts. Every number was measured on 24 December unless it says otherwise; section 9
says how, and what has not been measured.

## 1. In short

**It works, and it costs download size, not speed.**

- The nine critters come to 25,400 pictures. The dragon's method would need about 490 MB of video memory with ten critters
  out, and over 600 at worst. The whole game uses 50 to 80 MB today.
- So this plan does something else: each critter keeps its pictures packed, and unpacks only the few it is about to show.
  Ten critters then need under 5 MB of video memory between them, less than today.
- One picture serves every colour of a critter. The common, calico and snow kittens are one drawing with three sets of
  colours, picked as it is drawn.
- What is left is the size of the installer. It is about 49 MB with the dragon. All the critters, in every version a player
  can meet, make it **about 135 MB or about 215 MB**, depending on how sharp they are when made large.

**What you decide,** the most important first:

1. **How big may the installer get?** Every update downloads all of it.

   | Choice | Installer | What a player sees |
   |---|---|---|
   | A. Drawn at one and a half times real size (recommended) | about 135 MB | Sharp at the normal size, also on a laptop screen set to 150%. A little soft when Size is turned up as well |
   | B. Drawn at twice real size | about 215 MB | As sharp as today at every setting up to double |

   I recommend A, and showing you both on your own screen before the rest are packed. It is a setting in the exporter, so
   changing your mind costs some hours of a computer's time and no drawing.
2. **Do they arrive one at a time, or all together?** For some months a new kitten could stand beside an old rabbit. I
   recommend all nine in one release: the set is what looks good, and scenes between two critters need both halves new.
3. **Clothes.** Nobody should lose something they paid berries for, so I recommend that no release goes out until every item
   fits the new critters. About 37 of the 64 hats and clips can keep today's drawing. The other 27, and the 20 neck items,
   have to be made again as solid shapes, because they look different from the side.
4. **The three golden kittens and the four versions with a shape of their own** (lop rabbit, sprout and hatchling turtles,
   bamboo panda) are nearly half of the size in question 1, since they cannot share the common one's pictures. Keep them all
   (recommended), or leave some as they are for now?
5. **Some moves got longer.** The kitten's hunt is 6.3 seconds, and 2.4 to 3.4 today. This is the question already in your
   review pack.

You will not have to judge any of it on paper: step 1 is a new kitten on your own desktop, in the Admin build, beside today's.

## 2. Size

### What there is

Common look of each critter, repeated pictures counted once. "Real size" is how large it stands on the desktop at the normal
Size setting, on a screen at 100%.

| Critter | Clips | Frames | Different pictures | Packed at 2x | Packed at 1.5x |
|---|---|---|---|---|---|
| Kitten | 71 | 2,722 | 2,534 | 8.1 MB | 4.5 MB |
| Rabbit | 84 | 2,715 | 2,487 | 7.7 MB | 4.0 MB |
| Hedgehog | 82 | 2,599 | 2,378 | 5.5 MB | 2.8 MB |
| Otter | 77 | 2,293 | 2,157 | 7.7 MB | 4.4 MB |
| Squirrel | 70 | 1,997 | 1,824 | 6.5 MB | 3.3 MB |
| Panda | 91 | 2,944 | 2,764 | 11.1 MB | 6.2 MB |
| Unicorn | 88 | 2,788 | 2,738 | 11.7 MB | 6.4 MB |
| Duckling | 95 | 3,740 | 3,568 | 9.8 MB | 4.2 MB |
| Turtle | 93 | 3,615 | 3,105 | 9.7 MB | 4.5 MB |
| **All** | 751 | 25,413 | 23,555 | **77.7 MB** | **40.3 MB** |

@@COUNTS@@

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
| **Added** | **about 85 MB** | **about 165 MB** |
| **Installer, from about 49 MB with the dragon** | **about 135 MB** | **about 215 MB** |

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
from nothing. Four side by side come to the same as whole sheets, eight save another 7%. Four also means the graphics card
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

@@GPU@@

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

`behaviours.gd` keeps its chances and rests. A drawn critter answers with its clip's own length, which `clip_length` already
does for the dragon, so its `dur` numbers stop mattering for drawn critters.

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
- **A drawn critter beside a puppet** (a homemade one, or the dragon's partners) plays its half by the old calls: the dragon's scripts drive the
  partner through `start_behaviour`, `_go_walk` and `_go_loaf`, which all still work.
- The Behaviour Book replays the real critters, so it needs nothing of its own beyond the same calls.

### Everything else that touches a critter's parts

| Where | What it needs |
|---|---|
| `gui/critter_view.gd` (Collection, Shop, critter pages, welcome) | Fits by the record's box, not by each sprite's drawn area |
| `collection.gd` shadows of unmet critters | Their material sits on the whole view, so it should work as it is; check it |
| `aura.gd`, the royal kitten's floating crown | Hangs from `critter.head`, which drawn critters do not have. Give them that node, moved by the record |
| Opacity setting | The new shader must respect it; a test |
| `golden_kitten.gd` extends `kitten.gd` | Change them together, or give the golden one the old file until its turn |
| `gui/studio/canvas.gd`, `critters/kit/fixtures.gd` | Read today's kitten, otter and duckling SVGs. Those files stay when the puppets go |
| Tests on parts or poses: `wear_side_test`, `wear_draw_test`, `real_critter_test`, `collection_memory_test` | Rewritten for drawn critters; the old ones stay for what is still a puppet |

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

If everything in kind 3 is drawn in every view for every critter that can wear it, that is about 25 MB more on disk (36 items for all, about 11
for one kind only). Ten-degree steps may be finer than needed: measure 15 before drawing them all. Colours come from the same
kind of table, so dyes need no extra pictures. The order is by what players own most.

An item is ready when it has been seen on every critter in the turn, the walk and the nap. The contact sheet on the Admin page is the place for it.

## 5. Homemade critters and the Studio

They stay puppets, exactly as they are: their rigs, files, codes and saves do not change. `critter.gd`, `wear.gd`'s homemade
path and the SVGs the Studio uses as a guide all stay. They keep meeting the built-in critters in the four scenes they can join
now. Homemade critters made of frames (`kit/frames.gd`) are not moved to the new player either.

## 6. Order of work

**Step 0. Put 3.6 into `release-3.7`.** The drawn player builds on what the dragon added to `host.gd`, `pairs.gd` and
`main.gd`. A trial merge today had no conflicts. After 3.6.0 is out, by the overseeing session.

**Step 1. The kitten, end to end, in the Admin build only.** One chat.

1. `kit_export.py`, and the kitten's folder at 1.5x and at 2x.
2. `critters/drawn.gd` with its loader and shader, and `critters/kitten_drawn.gd`.
3. The Admin page gets "New kitten" and "New beside old", every move and scene by name, and a line with the time its pictures take.
4. Kitten and kitten scenes, three clothes (beanie, scarf, glasses), its three looks.

The player build must not carry it: the art and script are left out in `export_presets.cfg`, as `admin.gd` is, and `release.ps1`'s check
looks for them. `species.gd` keeps today's kitten; only the Admin page swaps the script in, loaded by path.

*It is proved by:*

| Check | Passes when |
|---|---|
| A new `drawn_test.gd`, for any drawn folder | Every clip's pictures unpack; every clip starts and ends on a named pose; every mode, idle and scene of the species has a clip; joins never cut; the box stays in the window |
| Existing tests | All pass, for puppets and homemade critters too |
| A critter's own work, ten kittens, same machine and moment | No more a tick than the puppet's (measured now: 133 microseconds a tick, the dragon 186) |
| Unpacking | Worst strip under 2 ms |
| Frame time on the test VM, ten of each, same build | No worse than ten puppets at the median and the 95th percentile |
| Frame time on a real graphics card | The Admin line, read by the developer. The VM cannot answer this |
| Video memory, ten critters and the Collection open | No more than the same with puppets |
| One hour on the VM (`hour_run.ps1`) | Memory flat, no errors |
| The settings tour | Every window on the screen as drawn |
| **The developer, with it on the desktop** | It is still the kitten, and every move makes sense on sight |

**Step 2. Freeze what is shared.** The file format, `drawn.gd`'s calls and `drawn_test.gd`, merged and written up in
`design/studio/kit.md`. Nothing else starts before this, or five chats build on something that moves.

**Step 3. The other eight and the golden kitten, at once.** Section 7.

**Step 4. Scenes between species,** as both halves are in. Then the rest of the clothes.

**Step 5. The switch.** `species.gd` points at the drawn critters for everyone. The old scripts and most of the SVGs go in a later release, once nobody
needs the way back. The full release check on the built installer, both editions, and an update from the last release: it now
downloads two or three times as much.

## 7. Five chats at once

| Chat | Owns, and nobody else edits |
|---|---|
| Kitten (lead) | `critters/drawn.gd` and its shader, `kit_export.py`, `drawn_test.gd`, `host.gd`, `pairs.gd`, `species.gd`, `critter_view.gd`, the Admin page; both kittens |
| Rabbit and hedgehog | Their two species files, their folders in `art/drawn/`, their design scripts |
| Otter and squirrel | The same for theirs |
| Duckling and turtle | The same |
| Panda and unicorn | The same |

- A species chat's pull request touches only its own files. If it needs a change in a shared one, it asks the lead for it.
- Species-only tests go in the species' own test file, never in a shared one.
- Clothes are split by item, not by species: one chat models an item, and draws it on all ten heads. Three chats can do that at once.
- A scene between two species belongs to the chat of the critter that walks over.
- One local test run at a time on the developer's PC (`run-tests.ps1` waits its turn); windowed runs on the VM, one chat at a time.

## 8. Risks

- **The repository grows by the size of the art, and again each time it is redrawn.** Its history is 174 MB today, and every look at
  2x would add about 165. So art is committed once, when the developer has approved that critter, in one commit a critter.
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
  once, 255 colours a clip. The final exporter should come out the same or a little smaller.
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
