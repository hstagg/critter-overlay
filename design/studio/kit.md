# The movement pass's drawing kit: how every critter uses it

`kit.py` draws a critter built as soft solids into outlined frames in the house style, records where its
head, body and feet are on every frame, and checks the motion. Its own docstring says how it works and
why it was chosen. This page is the conventions every critter of the pass keeps, so the cast matches.
The kitten (`kitten_model.py`, `kitten_clips.py`, `kitten_review.py`) is the worked example.

## Your files

- `design/studio/<species>_model.py`: `build(pose, version)`, `palette(version)`, `faces_for(version)`,
  and optionally `shape_of(version)`. Rest poses as dicts at the top.
- `design/studio/<species>_clips.py`: each move as a function of u (0 to 1 through it) returning a pose,
  with its frame count, fps and whether it loops.
- `design/studio/<species>_review.py`: the review pack.
- Output under `design/studio/out/<species>/`. Frames go in `frames/`, films in `film/`: both are ignored
  at the top of the repo. To commit your handful of final sheets, put a `.gitignore` in your folder with
  `!*.png` (copy `out/kitten/.gitignore`), since `design/studio/.gitignore` leaves out every PNG.

## Keep these the same across the cast

| What | Value |
|---|---|
| Units | the rig parts' own (today's SVGs); the ground is y = 0; the feet point is the origin |
| Facing | +z forward, +x the critter's own left; `Camera(yaw=90)` is the game's side view, facing left |
| Camera | pitch 10 for every clip, so critters stand on the same ground |
| Review size | px = 1.0 (2.4 times real); real size is `kit.REAL` = 0.42 px a unit |
| Line, light, shade | the kit's defaults (`LINE`, `LIGHT`, `SHADE`); don't change them for one critter |
| Frame rate | 20 fps; 24 to 25 for fast moves (a pounce, a throw), 12 to 15 for slow loops (a nap) |
| Face | today's face drawing laid on the head with `Model.face`, so front on it is the approved face |
| Background | `kit.BOARD` (dark) for every sheet and film |

## A clip

- Every clip starts on the last frame of the clip before it and ends on the first of the next: a join is
  its own short clip, made with `kit.blend` between the two end poses and an ease, never a cut.
- A clip that travels moves the pose's `at`; the camera rides with it (the game's window does the same),
  and planted feet stay put in the world, which `check_slide` measures.
- Tails and ears trail: `kit.follow` over the frames, or a phase lag along the chain.
- Run `kit.report(name, records, loop)` on every clip and fix what it lists before anyone sees the clip.
  It checks feet that slide, volumes that change, the drawn area of the whole critter and its head, bones
  that turn more than 30 degrees in a frame, and a loop's last frame against its first.

## Rendering

- `kit.shoot_all(module, poses, camera, versions, workers=2)` draws a clip in every version, tracing once
  and painting each colour. On the developer's PC keep to two workers (it is short of memory).
- A frame takes about 3 to 7 seconds at review size, a few hundred MB at most.
- Faces are SVG drawings turned into pictures by Godot, once each, kept in `out/_kit_cache` by what is in
  them. On a machine without Godot, copy that folder with the run.
- The render host (the test VM's host; its name is in the overseeing session's notes, not here): eight
  idle cores but about 2 GB of free memory and 4 GB of disk, shared with the test VM and with a browser
  the developer keeps open. Its set-up is being tried; until this page says how, render here.
