# Otter and squirrel: where the movement pass stands

For whoever picks this up next. Rules: `docs/release-3.7-plan.md`, section 5.

**Done**
1. Study and specs: `otter_moves.md` (746 pictures planned), `squirrel_moves.md` (867). Hubs, footfalls, timings, joins,
   the squirrel's tail, the game hooks each needs, sources.
2. Models: `otter_model.py`, `squirrel_model.py` on `otter_solid.py` (soft solids, ink by depth, face painted on the skin)
   with its inner loop in C (`otter_trace.c`, built by itself on first use). About a second a picture on a busy PC.
3. Turnarounds beside today's drawings: `python design/studio/otter_turnaround.py otter|squirrel BEFORE_DIR`. Seen only by
   their maker so far: no critic or judge has marked them.

**Next**
- When the shared kit (the kitten's chat) is on `release-3.7`: merge it, move both models onto it, drop `otter_solid.py`.
- Then the core clips in the specs' order (P1), a helper per critter, and the loop in section 6 of the plan.

**Known faults in the stills**
- Otter: the body is narrower than today's round one seen from the front; the nose should be today's rounded triangle, not
  an oval; the back line has faint corners; the walk should keep today's head turned 35 to 40 degrees towards the player.
- Squirrel: ear tufts smaller than today's; sitting, the head hides too much of the tail (swing or move it out by about
  20 units); the haunch wants its own ink line, as today; the mouth is broken up at three-quarter; the hind feet should
  splay wider when it sits.

**Corrections from the studies**
- Real sizes at zoom 1: the otter is about 126 px long side-on and 96 tall; the squirrel stands 75 to 79 tall.
- Today's side-on squirrel head is 17% smaller than its front one. One head now, at the front one's size.
- The game has no falling state, a click pops a critter, and the game spins a thrown one itself: never draw the spin.
- Sitting after facing left, the tail goes to the RIGHT of the picture.
- The game draws at 30 a second, so clips run at 15 (or 30, 7.5, 5), not 12, 20 or 24.
- For the developer to choose at the review: a faster squirrel (90 to 120 px/s with more freezes; 52 to 78 today).
