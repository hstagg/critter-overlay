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
goes round until it has done three seconds; `ROUNDS` in `drawn.gd` lists them. A flight's paths are each from where the last one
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

## Deep fur

`s.limb(..., rest=(start, length), fluff=(depth, period))` gives a chain of limbs one coat of rounded tufts, `period` apart
and counted from `start`, so they do not crawl as the tail bends. Put the chain in a group with `inner=` about twice the
depth, or every tuft gets a line of its own. The squirrel's tail is `fluff=(10.5, 23)` and `inner=20`.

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

## Flat, hollow and dark

Off unless asked for (`out/kit/hollow.png` is the turtle using all three):

- `egg(..., cut=[(direction, how far, round)])` slices an egg flat: a sole, a rim. Give `round` a few units for a soft edge.
- `s.hollow(groups, centre, radii, R)` takes an egg out of whole groups. Where it comes through there is an opening with the
  pen round it; the walls are the part `inside`, for the `Look` to colour. A head pulled into it is hidden by it, face and all.
- `s.over_front = depth`, with `s.over`, saves only what is nearer than that depth: the front of the shell goes over a hat on a
  head that is drawn in, and the back of the dome does not.
- `s.gloom = [(groups, place, way out, depth, colour, most)]` darkens those groups the further they are behind `place`. Eyes
  are drawn afterwards, so their shines still show in the dark.

## Into the game

`kit_export.py` packs the clips for `godot/critters/drawn.gd`. The files go to `godot/art/drawn/`, which is **not in git until
the drawings are approved** and which only the Admin build carries. Draw every look at zoom 3 first:

    python design/studio/kit_out.py kitten_clips <every clip> --looks common,calico,calico-other,snow --zoom 3 --draw
    python design/studio/kit_export.py kitten_clips kitten_scenes --looks common,calico,calico-other,snow --wear kitten_wear:beanie=hat,scarf=scarf,glasses=glasses
    godot --headless --path godot --log-file <somewhere> --script res://drawn_test.gd

- A coat with a patch on one side needs its `-other` look too (`kit_out.look`): the game mirrors the picture to face left.
- The clip names are the game's: a move has its behaviour's name, a scene's halves are `<pair>-a` and `-b`, and the joins are
  the ones `JOINS` in `drawn.gd` lists. What a clip starts and ends on is what stops a cut, and the test plays an hour of
  life to look for one.
- `REACH` in the scenes' module is how far each stands from the middle; the game puts them exactly there.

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
