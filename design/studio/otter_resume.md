# Otter and squirrel: where the movement pass stands

For whoever picks this up next. Rules: `docs/release-3.7-plan.md`, section 5.

**Done**
1. Study and specs: `otter_moves.md` (746 pictures planned), `squirrel_moves.md` (867). Hubs, footfalls, timings, joins,
   the squirrel's tail, the game hooks each needs, sources.
2. Models: `otter_model.py`, `squirrel_model.py` on `otter_solid.py` (soft solids, ink by depth, face painted on the skin)
   with its inner loop in C (`otter_trace.c`, built by itself on first use). About a second a picture on a busy PC.
3. Turnarounds beside today's drawings: `python design/studio/otter_turnaround.py otter|squirrel BEFORE_DIR`. Seen only by
   their maker so far: no critic or judge has marked them.

3. The otter is moved onto the shared kit (`otter_model.py` needs `kit.py` and `kit_out.py`, PR 226). Until that is on
   `release-3.7`, run it with a folder holding both files on PYTHONPATH. `otter_turnaround.py otter` no longer works; use
   `otter_model.py OUT.png`. The squirrel is still on `otter_solid.py`.

**Next**
1. Merge `origin/release-3.7` once the kit is in. Re-render the otter's turnaround; check the bib is a closed oval and the smile shows.
2. Squirrel onto the kit. Its tail needs `limb(..., fluff=)`, asked of the lead on 23 Dec, and a stripe that faces the
   camera. If there is no answer, write both and send them for review; don't fork.
3. Test the face rule (rest at yaw 28 to 38, quick through 46 to 58) on both turning all the way; report to the lead, copy
   the overseeing session.
4. Core clips, P1 in the specs, 20 pictures a second for one-shots (the kit's rule replaces the specs' 15). Whole body
   along one path, not a blend of two poses. Then the loop in `docs/animation-critique.md`.
5. Delete `otter_solid.py`, `otter_trace.c`, `otter_turnaround.py` when the squirrel has moved.
6. `splash_play` was proposed to the duckling's chat; no answer yet.

**First critic on the stills (23 Dec), ruled**
- Defects, fixed on the kit otter: body a column and not a ball; no neck; pointed snout; tail end-on read as a third foot (now
  swept aside, look again at 270); ear a loose hook; far eye cut by the edge (the kit's rule).
- Defects still to fix on the squirrel: pointed snout (short and blunt, full cheek); head must be wider and the body smaller;
  sitting tail a slab over the back at 90 and 135 (root it at the middle of the rump); scallops must go over the tail's tip;
  mouth a zigzag at three-quarter; blush and mouth lost in profile.
- Overruled: "the tail changed sides". Today it is on that side after facing left.

**Corrections from the studies**
- Real sizes at zoom 1: the otter is about 126 px long side-on and 96 tall; the squirrel stands 75 to 79 tall.
- Today's side-on squirrel head is 17% smaller than its front one. One head now, at the front one's size.
- The game has no falling state, a click pops a critter, and the game spins a thrown one itself: never draw the spin.
- Sitting after facing left, the tail goes to the RIGHT of the picture.
- The game draws at 30 a second, so clips run at 15 (or 30, 7.5, 5), not 12, 20 or 24.
- For the developer to choose at the review: a faster squirrel (90 to 120 px/s with more freezes; 52 to 78 today).
