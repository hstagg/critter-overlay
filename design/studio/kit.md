# The drawing kit: what the whole cast keeps

`kit.py` draws one pose, `kit_out.py` makes clips, records, checks, sheets and films. How each works is at the top of
its file. This page is the conventions, so that nine critters drawn in five chats look like one cast.
`out/kit/choice.png` shows why this way of drawing: today's kitten, then the kit's, large and at real size.

## The look

- **Units** are the old rigs' SVG units, feet on y = 0, y up. On the desktop one unit is `0.75 x critter_scale` pixels
  (`critter_scale` is in your script in `godot/critters/`): call `K.size(critter_scale)` once in your model. For the kitten
  that is 0.34, not the 0.45 this page said until 24 Dec: older "real size" sheets are a third too big. Take your critter's
  measurements from today's SVGs, less 2 units all round, since the kit's line lies wholly outside the form.
- **Put it beside today's, at the same size, before you go far** (`before_after.py` does the kitten). It showed the kitten's
  line too heavy, its ears too small and its shading too strong, all at once.
- **One camera**, 9 degrees down, never moved. A critter that looks at the player is pitched up a little to meet it.
- **One pen**, 3.2 units, which measures the same as today's 4 (theirs is drawn over the edge, ours outside it), warm brown, drawn from steps in depth. Never add an outline by hand. Where two parts should run
  together, melt them (`k`, or `into` and `kin`); where they should be separate, don't.
- **One light**, from above and in front, never from a side. Shade is subtle: these are flat, friendly drawings.
- **The face is the approved face.** Give today's face-on numbers to `Face`; at yaw 0 it is today's drawing. When a critter
  is side-on in body, keep its face turned to the player: yaw 28 to 38 is the sweet spot. Pass quickly through 46 to 58,
  where the far eye goes. Full profile is for a moment, never for a rest.

## Left and right

Draw everything facing **right** (yaw 90); the game mirrors it for left, as it does today. The light allows it. Two rules
make it seamless:

- The turn is drawn in full, from facing right through facing the player to facing left, and its last frame is the first
  frame in a mirror. The eye shines change sides behind a blink in the middle.
- A version whose markings differ from side to side (the calico) sets `handed=True` in its `Look`: the same solved frames
  are coloured twice, so it costs memory in the game but no new drawing.

## Quills, tufts and feathers

`s.spike(group, root, tip, width, n, bend)` draws one flat pointed leaf on the surface that faces `n`, and `s.fleck(...)` a
rounded pale one lying on it. A quill keeps its place on the skin from frame to frame; only its angle changes. Give the
group `plain=True` so that only the coat's outline gets a line. `s.line` and `Face(fine=...)` set a finer pen, for an animal
the game draws much smaller than the rest (the hedgehog: 2.7 and 0.6).

## Faces: what the first critics caught

- **The far eye** is drawn whole inside the face or not at all: the kit slides it in from the edge, and a sliver has no shine.
- **`grin=1`** opens the mouth as a wide smile with its corners up. A round open mouth (`grin=0`) is a yawn, a sneeze or a
  fright; used for play it looks alarmed. Raise the lower lids a little with it (`lid` about 0.1).
- **`light`**: a turn ends as its own mirror image, so set `light=-1` once the eyes are shut in the middle of it, or the big
  shine jumps across at the join. `kit_act.mirror` flips it for you.
- **Four feet, in order**: near hind, near fore, far hind, far fore, each a quarter of a stride after the last. A phase says how
  far on a foot is, so the *next* to land has the *larger* one: check the landings, not the numbers.
- **An eye that glows** (`Look(iris='#...', glow=True)`): the iris is an oval of light low in a dark eye, as in the game's first
  drawings of the snowy and white ones. Without `glow` it is a ring round the pupil.
- **A coat that shines** (`Look(finish=...)`) gets its normals turned by `scene.sun`: ease `sun` from 1 to -1 through a turn, or
  the sheen jumps to the other side at the join.
- **Never hold a half-shut eye.** Open, narrowed to about 0.2, or shut; pass the rest in one or two frames.
- **`tongue`** comes straight out of the mouth when the head is side-on, so a lick can be seen.
- **Nothing moves alone.** When a head turns on a sitting body, the chest follows by about a tenth, a little late, and the
  tail answers (`along` in `kitten_clips.py`). A held pose breathes.
- **Feet stay where they were put** through a crouch or a reach; if one has to move, it is lifted and set down (`planted`).

## Named poses

A clip starts and ends on one of these exactly (`check` measures it), and only here may the game change clips:

| Name | What it is |
|---|---|
| `stand` | side-on, facing right, weight on all feet, face to the player: the walk starts and stops here |
| `sit` | facing the player: today's sitting drawing |
| `loaf` | settled, awake (each critter's own way of lying down) |
| `nap` | asleep |
| `held` | hanging from the pointer |
| `air` | falling or thrown |
| `wall` | on the wall, head up |

A pose loops in place (breathing) as a clip of its own, whose frame 0 is the pose. Add your own names if you must; tell
the lead if another critter needs them.

A move that goes round and round in a pose of its own (a dance, a flight) is three clips: `dance-in`, `dance`, `dance-out`. The game
goes round for as long as the behaviour is given. A flight's paths are each from where the last one
ended: `fly-in` ends at its height, `fly` has the path (0, 0), `fly-out` ends at minus that height. The height is the game's, 46 px
at real size: in the critter's units, 46 over its `PX`.

## Time

The game draws 30 times a second, so a frame is held for a whole number of those ticks: anything else (20, 12) shows one
frame for longer than the next, and limps. `Clip(fps=...)` takes 30, 15, 10, 7.5, 6 or 5 and refuses the rest.

- **30** for whatever travels with its feet on the ground (at less, the feet slide with the window and snap back) and for
  whatever is quick: a leap, a shake, a landing.
- **15** for the rest of acting, and for a quick part inside it: `fast=[(from, to)]`, in seconds. The kitten's hunt is 85
  frames that way instead of 112.
- **10 to 5** for rests, with `fast` over a blink or an ear.

Write every time in seconds, never in frames. Ease with `keyed`, which never overshoots a key; make follow-through by giving
ears and tails a `lag`, and by adding a key past the pose. The frames' JSON says how long each is held (`ticks`).

## Acting

`kit_act.act(T, keys, steps, path, lag, over)` writes a move as body poses at times while the feet stay where they are put
down. Give `steps` for each foot that moves; everything else about feet follows. `over` lays breathing, a wiggle or a
blink on top. `kitten_clips.py` is 43 examples; the hunt uses all of it.

## Travelling

The developer, 31 December, of a squirrel whose feet did not slide at all: "our brains know that the legs are pushing off solid ground to
propel the squirrel forward and its not quite what we are seeing".

- **The legs do the moving.** `python gait.py squirrel_clips walk` asks six things of a clip that travels, side on: do the feet hold still on the
  ground, do the toes hold as the heel comes up, do the hind feet get well behind the hip, does the body gain speed only while a foot pushes, does it keep its speed while no foot is down, and is it still rising
  as the last foot leaves. With no clip named it takes every gait and the clips into and out of one. `--ticks` prints the speed, the rise and the
  feet that are down in every tick. Nothing is drawn. Do it before a gait is drawn.
- **The push is at the end of the step, behind the hip**, over the toes. That squirrel's hind feet landed far ahead of the hip and left as soon as they were
  under it: 15% of their stroke was behind it. The critters that looked right have half or more. And a foot is not done when its heel lifts: the toes
  stay where they are until it leaves the ground. If the swing forward starts while the paw is still low, it skims along the floor.
- **The path is not the speed.** A body that leans back or gathers itself up while its path runs on evenly slows down or surges on the screen, and
  in the air nothing could make it. Bend the path to the pose, or the pose to the path, until its middle coasts.
- **A flight is thrown.** Its top is in the middle of it. If the body is at its highest as the feet leave, it is let down through the air instead.
- **What it cannot see**: whether the legs look strong enough, whether the gait is the right one for the animal, or how it feels at real size.
  "Right" is the start of looking at the film, not the end.

## Changing pose

The developer, 31 December, of a kitten that went from sitting to lying: "it suddenly becomes fat and legs get absorbed into the body".
A change of pose is where a critter is believed or not. The kitten's loaf was its body stretched to nearly twice the width (`broad=1.9`).

- **An animal is as heavy lying as it is sitting.** `python transition.py kitten_clips lie-down` says how much body there is, without the
  head, in every tick, and by how much it comes or goes in a tenth of a second. `--all` for every clip that does not loop, `--sheet` for a strip of the pictures
  in between with the numbers under each. It draws nothing for the numbers. Do it before a clip is drawn, and look at the strip after.
  The outline of the whole critter does not show it: the kitten's stayed within 94 to 101%, for its head came down as its body blew up.
- **Mend the two poses first**, until they hold as much as each other. Width in a lying pose comes from the haunches and elbows that lie out to the sides, not
  from `broad`; the body goes lower because the chest comes down between the elbows.
- **Then `steady(model, pose, T)`** in the same file keeps the bulk even through the keys between, for any model with `fat`.
- **A leg folds, it does not melt.** It keeps its paw and its outline all the way: step the forepaws out, let the chest down, draw the paws in.
- **Four-footed and sitting, a hind leg is not a standing one**: heel on the ground behind the toes, knee up inside the haunch. From the front the forelegs stand together and
  only the hind toes show. (`heel` in `kitten_model.py`, `foot` in the rabbit's.)
- The speed of the outline and how much of the legs shows are printed to look at, not judged.

## Deep fur

`s.limb(..., rest=(start, length), fluff=(depth, period))` gives a chain of limbs one coat of rounded tufts, `period` apart
and counted from `start`, so they do not crawl as the tail bends. Put the chain in a group with `inner=` about twice the
depth, or every tuft gets a line of its own. Two more numbers, `fluff=(depth, period, puff, puff period)`, add bigger soft puffs under
the tufts, for a tail that is round lumps and not one tube: the squirrel's. Leave the puffs off a tail's last few joints, where they pinch it.

## A coat as one flat shape

`s.sheet(group, outline, z, strokes)` lays one flat piece over the solid, like a cut-out: `outline` is points (across, up) as the
viewer sees them, `z` its depth. It hides what is further back, has one line round it, and one tone if the Look gives its part one. The
solid underneath still says where the face, the paws and the back are. The hedgehog's coat is one: two hundred quills, each with an edge
and a pale tip, read as triangles, and one brown with a jagged edge reads as a coat (the developer, 31 December: "the spikes should be one shape").
Work the outline out from the solid in every pose, with a fixed number of points at fixed places along it, or it boils. What shows that the
animal turns are the `strokes`: small pale leaves whose places are on the animal, given to the sheet where the camera sees them.

## The record

`record()` writes, for every frame: `head` (x, y, z, size, yaw, pitch, tilt), `crown`, `eyes`, `body`, `feet` (x, y, z,
planted), `anchors` (`paw` that holds things, `mouth`, `scruff` to be picked up by, `tail`), and if the model gives them
`neck`, `chest` and `grip` (place, radius, yaw, pitch, tilt). All as the viewer sees it, from the critter's origin. A
frame that holds something puts its near paws in `scene.over`, which saves them as a second picture to lay on top. Do the
same for a paw or a tail that crosses the face, so a hat or glasses can go under it (`kitten_model.py`, just before the record).

## Versions

One solved frame, coloured once per `Look`. Markings are tests on places on the **resting** animal, so they stay on the fur.
Nothing may depend on screen position. Only a version with a different shape (a lop's ears) needs its own solve: a small
module with its own `SPECIES`, `model` and `LOOKS` that borrows the clips (`kitten_longhair.py`).

A `Look` also takes `lash` (the line of a shut eye: give a dark coat a light one, or it is lost), `star=True` (stars for
shines) and `finish`, a last pass over the colours that knows which way each point faces (`golden_model.py`: sheen, glitter).

## Clothes

`kit_wear.py`, and `kitten_wear.py` as the example. Hats and neck things are solids drawn once for every 10 degrees of turn
and hung by the record; glasses are put on each eye by the record. No clip is drawn again for them.

The record's `tilt` is about the way the head faces, so it is not an angle on the screen once the head has turned. `lay` and the
exporter put it right (`kit_wear.seen`): give them the record as it is. If you have turned its angles into the screen's yourself, mark
the record `leans=True`. A neck thing is cut by the head's outline only where the head is the nearer of the two.

`place` says where a thing goes and `lay` draws it there: a wardrobe with rules of its own changes `place`, so that the game has them too.

## Flat, hollow and dark

Off unless asked for (`out/kit/hollow.png` is the turtle using all three):

- `egg(..., cut=[(direction, how far, round)])` slices an egg flat: a sole, a rim. Give `round` a few units for a soft edge.
- `s.hollow(groups, centre, radii, R)` takes an egg out of whole groups. Where it comes through there is an opening with the
  pen round it; the walls are the part `inside`, for the `Look` to colour. A head pulled into it is hidden by it, face and all.
- `s.least = y` draws nothing lower than that on the screen: a critter in water. Slice its groups flat there too (`s.hollow` with a cut),
  so that it has an edge; `otter_river.py` `sink()` does both.
- `s.over_front = depth`, with `s.over`, saves only what is nearer than that depth: the front of the shell goes over a hat on a
  head that is drawn in, and the back of the dome does not.
- `s.gloom = [(groups, place, way out, depth, colour, most)]` darkens those groups the further they are behind `place`. Eyes
  are drawn afterwards, so their shines still show in the dark.

## Into the game: version 1, frozen 25 December 2026

What is in this section does not change under you. The files' format, the names a species file may use and what `drawn_test.gd` asks
are fixed; if something in them has to change, the lead changes it, tells every chat first, and moves the number (`FORMAT`). Things may be
**added**, if nobody's drawings, sheet or species file has to change for it. Ask the lead (the kitten's chat) rather than edit a shared file.

A critter is in the game when it has these, and all of them are its own chat's:

| File | What it is | In git |
|---|---|---|
| `design/studio/<shape>_game.py` | its game sheet: which clips, by which names, and what it wears. `kitten_game.py` is the plain one, `hedgehog_game.py` uses nearly everything | yes |
| `godot/art/drawn/<shape>/` | what `kit_export.py` makes of it | **not until the developer has approved it** |
| `godot/critters/<species>_drawn.gd` | the species file: a few lines, more if it does something no other critter does | yes |

The Admin page and `drawn_test.gd` find it by those names. There is no list to add it to, and only the Admin build carries any of it.

### Step by step

    python design/studio/kit_out.py <module> <every clip> --looks <every look> --zoom 3 --draw
    python design/studio/kit_export.py <shape>_game
    godot_console --headless --path godot --log-file <somewhere> --script res://drawn_test.gd -- <shape>
    .\build-v3.ps1 -Admin

`--clips walk,hunt` exports only those again (and what is worn, which hangs by every picture), and `--wear` only the things worn. On the Admin page, *New critters* turns the drawn ones on for
everybody, the list beside it picks the kind, and the buttons under it play its moves, its scenes, its perks and its climb, or put it beside today's.
The same from the command line: `-- --admin --admin-run=drawn:moves@hedgehog`.

### The game sheet

`SPECIES`, `SHAPE`, `CLIPS` and `LOOKS` are all a sheet must have. Everything else it may say is listed, with an example each, at the top of
`kit_export.py`. **Changing the sheet never makes a drawing out of date.** So do not rename clips in your modules: give their game names here.

- **Names.** A move has its behaviour's name (`species.gd`, `idles`); a scene's halves are `<scene>-a` and `<scene>-b` (`a` is the one that walks
  over), whole or in three clips: `<scene>-a-in`, `-a-loop`, `-a-out`. The rest: `stand-rest`, `sit-rest`, `loaf-rest`, `nap`, `walk`, `walk-start`,
  `walk-stop`, `turn`, `sit-down`, `stand-up`, `lie-down`, `loaf-up`, `fall-asleep`, `wake`, `pickup`, `held`, `let-go`, `air`, `land`, `wall-on`,
  `climb`, `climb-down`, `wall-off`, `look_at_cursor`, `tickle`, `dizzy`, `hello`, `celebrate`, `bump-a`, `bump-b`.
- **Poses** are what stop a cut, so every clip must say the pose it starts and ends on (`ENDS`, if the `Clip` does not). The game finds the
  way from any pose to any other through the joins. A clip that ends facing the other way says `back` (standing) or `back:bound` (in that pose): only `turn` need not.
  A clip with no pose at all is refused, but for `walk`, `look_at_cursor` and the bumps. A critter with no loaf, or a walk that starts from `stand` with no `walk-start`, is fine: leave the clip out.
- **A move that goes round and round** is three clips, `dance-in`, `dance`, `dance-out`, the middle one a loop. The game sees it from the names and goes
  round for as long as the behaviour is given (`behaviours.gd`), at least once. A move of one clip lasts as long as it is drawn.
- **A version with another shape** (a lop, a sprout) is a sheet and a folder of its own, and a row in the species file's `SHAPES`.
- **A coat with a patch on one side** needs its `-other` look too (`kit_out.look`): the game mirrors the picture to face left.
- **A half may start sitting or standing,** whichever it is drawn from: the one that walks over sits down first if its half does.
- **`REACH`** in the scenes' module is how far each stands from the middle; the game puts them exactly there.

### What it wears

The game does no working out of its own. The exporter asks, for every picture, which view of a thing is shown, where, leaning how far, and in which
layer, and writes that down. So any rule you have in Python (shorter ends when the neck is low, nothing on a shut ball, `steady`) goes into the
sheet's `hung()` or your wardrobe's `place()`, and is in the game as it is on your sheets. If you have overridden `lay()`, move what it decides into those two:

    def hung(wd, name, mod, clip, k, rs, left):      # picture k of a clip; rs: all its records
        return drawing's name, record to hang it by, layer, floor        # the last two may be left out; None: not shown

| Layer | What is on it |
|---|---|
| `UNDER` | behind the critter |
| `ON` | on it: collars, scarves, capes |
| (glasses) | on the eyes, by the record. `LENS` has their size, and how open an eye must be |
| `HAT` | hats, over the glasses |
| (its own `-over.png`) | a paw or a tail in front of what it wears, the front of a shell |
| `TOP` | over everything: antennae, a sprig |

`floor` cuts it off level at that height, with the pen along the edge. A thing in several pieces is several names in `WEAR`, the one behind first.
A thing in `SIDED` is asked for twice, the second time with the mirrored record, and keeps its own left and right when the critter faces left.

### The species file

    extends "res://critters/drawn.gd"

    const SHAPES := {"lop": "rabbit_lop"}

    func _define() -> void:
        species = "rabbit"
        speed_range = Vector2(42.0, 52.0)      # px a second at real size, near the speed it was drawn at
        super()

What else it may say (`ROW`, `SPEEDS`, `ALWAYS`, `TO_DRAW`, `VARIANTS`) and which calls it may answer for itself (`look_name`, `choose_pace`, `half_name`, `way_out`,
`_go_walk`, `_next_mode`, `_begin`, `_end_behaviour`, `start_behaviour`, `_aim`) are at the top of `drawn.gd`, under *What a species file says*. Anything else in that file may
change without a word. `todo` is the one variable worth knowing: a list of clips it plays before anything else, one after another, with the joins put in.

### What the test asks

`drawn_test.gd` takes every folder there is. For each: every picture unpacks at both sizes; every move, perk, scene half and join of that species is there, or on
`TO_DRAW`; there is a way from every pose to every other; no clip cuts to one that starts elsewhere; it stays inside its window, hat and all, at the top of its
highest jump; it climbs, is picked up, thrown, and comes down; two of them stand where the scene was drawn; what it wears hangs where the exporter said; ten of them cost no more
than the limit; and it lives half an hour, looking for a cut. It passes before a pull request. `TO_DRAW` is empty before it goes to players.

## Before anyone sees it

`python design/studio/kit_out.py <module> <clip>` must say `clean`, or you must know why not. `--dry` makes the same checks
from the poses alone, in seconds, before anything is drawn. `turnaround.py` draws the eight directions and the versions sheet. Then the plan's section 6.
`--quick` while working (about a second a frame); without it for anything you show.

## Drawing somewhere else

`--far` draws on a spare host (`kit_remote.py`): the same pixels, several times faster than a busy PC. The notes folder says
which host and how it is set up. 1,235 draft frames took 143 seconds there. For a script of your own:
`python design/studio/kit_remote.py out/<what to bring back> <script.py> [arguments]`. Everything heavy goes through `kit_out.gate()`, here and there.

## Motion: what the second critics caught

- **A step lands before the key it is meant for.** `act()` sends a foot to the first key at or after its landing time. A step that lands even 0.01 s late aims at
  the key after, and the foot jumps. The check now says `foot fl jumps N`.
- **A spring is one push.** Two eased keys, "coil" and "stretched", with a path that starts at the second make it stop in mid-push. Take the body from coil to
  stretch on one curve that gathers speed (`springing` in `kitten_clips.py`), and start the path with it.
- **A landing only ever slows down.** The first frame of a landing is the falling pose, still at full speed (`landing` in `kitten_clips.py`).
- `tight` over 0.5 shuts the eyes as > < for a knock (`kitten_model.py` shows how to pass it).
