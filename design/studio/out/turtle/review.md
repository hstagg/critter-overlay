# The turtle, redrawn: review

**What this is.** Every move of the turtle drawn again from a solid model. The shell is now a real, hollow house: the head and legs go inside it,
and you can see it looking out from in there. It is the same turtle: same shell pattern, face and colours.

**Look at these first**

1. `before-after.png`: ten moves, today's drawing above the new one.
2. The film of the shell slamming shut and the three ways it peeks out.
3. The film of every move with its joins, then its scenes with others. The real size is in the corner.

Then `versions.png` (common, sprout, hatchling), `wear.png` (a hat, glasses and a scarf, going into the shell with it), `turnaround.png` (all round).

## Choices made, and what else there was

| Choice | Instead of |
|---|---|
| Stands and sits three-quarters on | the face flat to you, as today: nothing could go in or out of the shell |
| Its eyes shine in the dark of the doorway | today's shut shell with nothing inside |
| Three ways out: slowly, one eye first, or far too boldly and back in again | one way, the same every time |
| Rears up with its front paws on the wall, then walks its back feet up | today's body turned on end |
| Flies like a sea turtle, with flippers | paddling its legs |
| Goes up in its big jump as a shut shell and opens like a star | a plain hop |
| Slides to a stop on its shell after a throw, skipping twice | landing on its feet |
| Clothes go into the shell with the head | leaving the hat outside |
| Everything runs at 30 drawings a second but the slow breathing | 15 for the calm moves: smaller, but a judge saw it step |

## What the game must follow when it goes in

- **The feet say when it is carried.** `AIR` in `turtle_moves.py` gives the moment the feet leave the floor and the moment they find it, for
  picking up, putting down, taking off and landing. If the game lifts it before that, it squats in mid-air.
- Landing from flight (`fly_down`) must still be moving down when its feet touch: the drawing takes up the weight in one movement.
- In `sit_together` the one that arrives walks 104 units nearer by itself; after a `bump` it stays where its hop put it.
- How far each stands from the middle in a scene is the first number of the clip's note. The hatchling's are its own: read them from its clips.
- `dragon_ride`: its feet are the point the dragon's script carries, its size changes about its feet, and the script's `turn` is ignored. On the ground
  it goes its own way (`WAY` in `turtle_dragon.py`), 145 units further out, or its head hides the dragon's. It ends facing away.
- The shell is drawn a second time over its clothes (`-over.png`), whenever any of it is in front of its head. The game must lay it over them in every drawing that has one. Antennae
  and horns go on after it while the head is out and faces us. What hangs from a neck comes off while the neck is near the floor (`under` in
  `duckling_wardrobe.py`).
- `perch`, and the moves that start with it, are for sitting on something: its belly is the point that rests there.

## Numbers

| | Moves | Drawings | At real size | At three times |
|---|---|---|---|---|
| Its own moves | 62 | 2,873 | 18 MB | 46 MB |
| Its half of the scenes with others | 31 | 1,631 | 11 MB | 26 MB |
| **All, one version** | **93** | **4,504** | **29 MB** | **72 MB** |

These are loose pictures, one version (common). The sprout and the hatchling have shapes of their own, so each has a full set of its own of the same
number, all drawn.

## Not done, and known

- **None of this has been seen in the game.** These are drawings and films only.
- **Its head grows as it comes out of the shell.** Inside, it is drawn at 71 to 80 in a hundred of its size so that it fits the doorway, and it reaches full size
  over about 18 drawings of the slow peek, some of them already in the light. Turning its head changes the size by less than one in a hundred. Measured with
  `head_size.py`; left alone until the kitten's head is settled.
- In `mutual_groom` only one of the two washes the other, as in the whole cast's shared beats. Taking turns is proposed to the lead chat.
- **The hatchling's head shrinks more:** to a little over half its size inside its shell, because its head is so big. The same open question.
- Sixteen of the shop's hats and neck things are modelled so far (`wardrobe.png`). The rest are shared out among the chats.
- With its head in its shell it wears nothing round its neck, and what stands up from a hat goes as soon as the shell covers the top of its head.
- On the dragon it is drawn at 64 in a hundred of its size. That is the dragon's own script, as in the game today. It gets there over its whole walk in and
  back over its whole walk out.

## The last judge's words

A fresh judge, on the final films, passed every one of them: "It is still your turtle, but now a solid thing you can see from any side: it hides, peeks, walks, climbs,
jumps and flies with real weight, and you can tell what it is doing without being told. What is left is tiny and only shows when you look closely, such as a slightly
rough line under the chin, and none of it spoils a move."

The rough line was mended after this. The judge has not seen that. The judges looked at still frames in order, not at the game.

On the scenes, a judge who had not seen the moves: "The duckling and turtle scenes are ready to look at: they sniff nose to nose, stare each other down, invite each
other to play, bump and recover, and doze off together, and you can follow all of it without a word. Still imperfect: only one of them does the washing, the
head bump itself is very quick, and there are a few small slips, such as a flutter in the duckling's eye after the sniff and the turtle's paw sliding a little
as it gets up." The flutter was mended after this.

Every round and what was done about it: `rounds.md`.
