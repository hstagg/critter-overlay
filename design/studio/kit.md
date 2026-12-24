# The drawing kit: what the whole cast keeps

`kit.py` draws one pose, `kit_out.py` makes clips, records, checks, sheets and films. How each works is at the top of
its file. This page is the conventions, so that nine critters drawn in five chats look like one cast.
`out/kit/choice.png` shows why this way of drawing: today's kitten, then the kit's, large and at real size.

## The look

- **Units** are the old rigs' SVG units: 0.45 screen pixels each at zoom 1, feet on y = 0, y up. Take your critter's
  measurements from today's SVGs, less 2 units all round, since the kit's line lies wholly outside the form.
- **One camera**, 9 degrees down, never moved. A critter that looks at the player is pitched up a little to meet it.
- **One pen**, 4 units, warm brown, drawn from steps in depth. Never add an outline by hand. Where two parts should run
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

## Time

20 frames a second unless a move needs otherwise (a nap is fine at 10). Ease with `keyed`, which never overshoots a key;
make follow-through by giving ears and tails a `lag`, and by adding a key past the pose.

## The record

`record()` writes, for every frame: `head` (x, y, z, size, yaw, pitch, tilt), `crown`, `eyes`, `body`, `feet` (x, y, z,
planted), `anchors` (`paw` that holds things, `mouth`, `scruff` to be picked up by, `tail`), and if the model gives them
`neck`, `chest` and `grip` (place, radius, yaw, pitch, tilt). All as the viewer sees it, from the critter's origin. A
frame that holds something puts its near paws in `scene.over`, which saves them as a second picture to lay on top.

## Versions

One solved frame, coloured once per `Look`. Markings are tests on places on the **resting** animal, so they stay on the fur.
Nothing may depend on screen position. Only a version with a different shape (a lop's ears) needs its own solve.

## Flat, hollow and dark

Off unless asked for (`out/kit/hollow.png` is the turtle using all three):

- `egg(..., cut=[(direction, how far, round)])` slices an egg flat: a sole, a rim. Give `round` a few units for a soft edge.
- `s.hollow(groups, centre, radii, R)` takes an egg out of whole groups. Where it comes through there is an opening with the
  pen round it; the walls are the part `inside`, for the `Look` to colour. A head pulled into it is hidden by it, face and all.
- `s.gloom = [(groups, place, way out, depth, colour, most)]` darkens those groups the further they are behind `place`. Eyes
  are drawn afterwards, so their shines still show in the dark.

## Before anyone sees it

`python design/studio/kit_out.py <module> <clip>` must say `clean`, or you must know why not. Then the plan's section 6.
`--quick` while working (about a second a frame); without it for anything you show.

## Drawing somewhere else

`--far` draws on a spare host (`kit_remote.py`): the same pixels, several times faster than a busy PC. The notes folder says
which host and how it is set up. Everything heavy goes through `kit_out.gate()`, here and there.
