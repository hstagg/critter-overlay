# What the otter and the squirrel can wear, clip by clip

Tried 24 December in every clip of both (83 of the otter's, 76 of the squirrel's): a bobble hat, round glasses and a scarf with an end that hangs.
`python design/studio/ottsq_wardrobe.py all otter|squirrel FOLDER [clip ...] [--wear item,item]` draws it again. Seen as drawings, not in the game.

**On the head and on the face: nothing has to come off, in any clip.** On its back, curled up, on its belly, on the wall and walking away, a hat stays on the
crown and glasses stay on the eyes (and are not drawn when the face is turned away).

**At the neck: only what hangs.** A collar, a bow tie or the ring of a scarf is right in every clip. An end, a tie or a pendant goes through the floor when
the neck is lower than it is long, so it gets shorter in about four steps as the neck comes down
(`ENDS`). Taken away in one step, it was seen to vanish.

| | Otter (neck under 42 units) | Squirrel (neck under 44 units) |
|---|---|---|
| All of the clip | nap, slide, belly-roll, stare_contest-a-loop | nap |
| Part of it | settle, wake, belly-roll-in, belly-roll-out, slide-in, stare_contest-a-out, play_bow-a, play_bow-b, stretch, splash_play-a | settle, wake, play_bow-a, play_bow-b, stretch |

**On the back (a cape, a sword): four shapes,** from a body that is upright to one that is level, and for a cape three
more on the way to lying down, with a shorter hem and its collar tucked under the chin. The poses a clip starts and
ends in say which (`level()` in `ottsq_wardrobe.py`), and a clip that goes between them passes through the other two. With only two shapes it snapped.
A cape or a sword goes with the body and not with the neck, which bows lower and leans more (`lie` in `FIT`). Its hem or tip still goes a few pixels
under the otter's floor (measured on every clip: a cape 5 on the way into slide and 3 in it, 4 in play_bow-a, 3 in play_bow-b and
stare_contest-a; a sword 3 in play_bow-b; the end of a scarf up to 4 in turn and play_bow-b). On the squirrel only the
pendant (4 in play_bow-b, 2 in settle, wake and the turned dash) and the sword (2 in play_bow-b) do. On its back (belly-roll) the otter cannot wear a cape or a sword at all: they would be under it. They should come off for that clip; the game has to do that.

**How it leans:** `kit_wear.seen` turns the kit's tilt, which is about the head's own nose, into a lean of the picture. A cape or a sword takes 0.4 of the neck's tilt.

**No hops:** a cape or a sword keeps its picture until it is 8 degrees out, and is moved by what the rounding leaves out (`steady` in `ottsq_wardrobe.py`). The game needs the same.

**Paws over clothes:** the model's `s.over` picks the paws that are saved again and laid over what is worn. It must not tip at rest: read it for every frame of every clip.

**Not the same from left and right (a feather, a sword, a hair clip, the end of a scarf):** the game mirrors a critter that faces left. Mirror the critter,
not the thing, or it jumps across at the end of every turn (`SIDED` and `mirrored()`).

**Worth knowing**

| Clips | What happens | What to do |
|---|---|---|
| groom (both) | the paws go over the face, and so over glasses and the edge of a hood | right as it is: the paws are on the sheet laid last |
| nut-take, nut-turn, nut-nibble, nut-tuck (squirrel) | paws and acorn in front of the chest hide a pendant or a tie | right as it is |
| nap (squirrel) | the tail lies over the neck | right as it is |
| climb (both) | nothing goes past the wall: measured with ten hats, the widest (the astronaut's globe) ends where the paws do | nothing |
| sit_together, mutual_groom (both) | a wide hat meets the friend's head | the one in front covers the other's; see the film `15-together` |
| walk-away, dash-away (both) | the head is further off than the neck, so its outline must not be cut out of a scarf or a cape | `kit_wear.lay` should cut only when the head is the nearer |
| everything with a hood (squirrel) | its ears stand up behind the hood; today's game hides them | the ears are in the picture, so hiding them needs a second set of drawings; I would leave them out in the open |

**How finely to draw the views.** Over every clip, for the head / the neck: every 5 degrees 90 / 141 pictures (otter) and 88 / 97 (squirrel); every 10 degrees 38 / 68 and
34 / 52; every 15 degrees 21 / 42 and 21 / 33. For a thing that is
not the same from left and right, count nearly twice that. The furthest a hat is then drawn from its true place at real size: 1.3, 2.6 and 3.9 pixels on the otter.
A viewer who was not told what differed put 15 degrees first and could not tell the three apart at real size: 15 is enough.
