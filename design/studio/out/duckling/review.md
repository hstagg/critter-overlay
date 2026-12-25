# The duckling, redrawn: review

**What this is.** Every move of the duckling drawn again from a solid model, so that it waddles, bends and flaps as one body. It is the same
duckling: same round head, three-feather tuft, blush, colours and line.

**Look at these first**

1. `before-after.png`: ten moves, today's drawing above the new one.
2. The film of every move with its joins, then its scenes with others. The real size is in the corner.
3. `versions.png` (common, brown, cygnet), `wear.png` (a hat, glasses and a scarf), `turnaround.png` (all round).

## Choices made, and what else there was

| Choice | Instead of |
|---|---|
| Sits and walks three-quarters on, its face turned to you | the face flat to you on a side-on body, as today: it cannot turn or bend like that |
| Waddles over wide-set feet, head nearly level | a rolling head: funnier for a second, tiring all day |
| Scratches with a foot, on one leg | today's wing to the cheek: ducks use a foot |
| Sleeps with its bill under a wing | the head sunk forward: safer, but it could be any bird |
| Wags side on, rump out | from behind, where its tail looked like a small fist |
| Runs up a wall flapping | today's body turned on end: ducklings do run up steep slopes like this |
| Falls over from a big throw, and sits up dizzy (`crash`, new) | the soft landing it uses for a small drop |
| Its first big jump turns right round | two of the same hop |
| Everything runs at 30 drawings a second but the slow breathing | 15 for the calm moves: smaller, but a judge saw it step |

## What the game must follow when it goes in

- **The feet say when it is carried.** `AIR` in `duckling_moves.py` gives the moment the feet leave the floor and the moment they find it, for
  picking up, putting down, taking off and landing. If the game lifts it before that, it squats in mid-air.
- In `sit_together` the one that arrives hops 84 units nearer by itself; after a `bump` it stays where its hop put it.
- How far each stands from the middle in a scene is the first number of the clip's note.
- `dragon_surf`: its feet are the point the dragon's script carries, its size changes about its feet, and the script's `turn` is ignored: every lean
  and the somersault are drawn. It waits 42 units further back than the script has it (`WAY` in `duckling_dragon.py`).

## Numbers

| | Moves | Drawings | At real size | At three times |
|---|---|---|---|---|
| Its own moves | 60 | 2,320 | 11 MB | 29 MB |
| Its half of the scenes with others | 29 | 1,602 | 8 MB | 19 MB |
| **All, one version** | **89** | **3,922** | **19 MB** | **48 MB** |

These are loose pictures, one version (common). Each of the other two versions adds about as much again.

## Not done, and known

- **None of this has been seen in the game.** These are drawings and films only.
- In `mutual_groom` only one of the two washes the other, as in the whole cast's shared beats. Taking turns is proposed to the lead chat.
- Sixteen of the shop's hats and neck things are modelled so far (`wardrobe.png`), by this chat for all three turtles and the duckling. The rest are shared out among the chats.
- What hangs from its neck is left off while it naps, or it would go through the floor.
- On the dragon it is drawn at 72 in a hundred of its size. That is the dragon's own script, as in the game today.

## The last judge's words

A fresh judge, on the final films, passed every one of them: "It is still your duckling, now solid 3D from the front, the sides and the back, and in these films its
moves are easy to read and join up without a cut. What is left is small polish: in a few places, such as turning round and waking up, its eyes still open or shut
in a single frame."

Those eyes were mended after this, by one rule for every blink. The judge has not seen that. The judges looked at still frames in order, not at the game.

On the scenes, a judge who had not seen the moves: "The duckling and turtle scenes are ready to look at: they sniff nose to nose, stare each other down, invite each
other to play, bump and recover, and doze off together, and you can follow all of it without a word. Still imperfect: only one of them does the washing, the
head bump itself is very quick, and there are a few small slips, such as a flutter in the duckling's eye after the sniff and the turtle's paw sliding a little
as it gets up." The flutter was mended after this.

Every round and what was done about it: `rounds.md`.
