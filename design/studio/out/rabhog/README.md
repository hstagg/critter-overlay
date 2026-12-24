# The rabbit and the hedgehog

The new movement for both: what was made, what was chosen and what the game needs before it can play it. The studies of the
real animals are `rabbit_study.md` and `hedgehog_study.md`; the numbers live in `*_model.py`, `*_clips.py` and `*_scenes.py`.

**Not seen in the game.** Everything here was judged in films made from the frames, never in the game itself, and has no sound.

| | clips | frames | real-size pictures |
|---|---|---|---|
| rabbit, its own moves | 59 | 2,000 | about 11 MB |
| rabbit, its half of the scenes | 28 | 891 | 4.9 MB |
| hedgehog, its own moves | 54 | 1,708 | 7.4 MB |
| hedgehog, its half of the scenes | 28 | 891 | 3.9 MB |

That is one version of each. A version is the same frames in other colours, except the lop, whose ears are its own: all 59 moves
and all 28 halves of scenes are drawn for it too. **The hedgehog has no `fly` yet**: it waits for the choice of its quills.

## The sheets here

`rabbit-turn`, `hedgehog-turn`: today's drawing beside the new one, then the new one from eight sides. `rabbit-moves`,
`hedgehog-moves`: today's moves over the new ones. `rabbit-looks`, `hedgehog-looks`: every version, then clothes through a few moves.

## Flying, for the aviator cap

The rabbit flies by its ears; the lop's look like wings. It tries them twice on the ground, crouches, and is up; opens its eyes and is
amazed. In the loop it sits on the air and paddles, and the fourth beat of the six is a poor one that it feels. It comes down under
two braking beats and drops the last of it, and the ears settle one after the other.

`fly-in` 1.87 s, `fly` 2.0 s and round again, `fly-out` 1.93 s; sit to sit. The clips carry their own way up (102 units, 46 pixels) in
`path`, so the game adds no lift and no bob of its own. The feet leave the floor at 0.97 s of `fly-in` and find it at 1.16 s of `fly-out`.

## What can be worn when

Tried by laying a hat, glasses and a scarf on nine pictures of every clip (`rabhog_wardrobe.py every`), and by measuring in every frame what goes
through the floor, the wall or the friend beside it (`rabhog_wardrobe.py fits`).

| | hat | glasses | round the neck |
|---|---|---|---|
| rabbit, every move and scene | stays on | stay on; the far lens goes when the far eye does | stays on; the end is cut at the floor |
| hedgehog, `ball-in`, `ball-in-walk`, `ball-rest`, `ball-peek`, `ball-out`, `held-ball`, `land-ball`, `hedgehog_defence-a` | stays on | off while either eye is hidden | off while it is shut: it is tucked in |
| hedgehog, seen from behind | stays on | hidden | off: the quills hide the neck |
| hedgehog, every other move and scene | stays on | stay on | stays on; the end is cut at the floor |

- **What hangs, touches the floor** whenever the neck is low: for the rabbit `nap`, `loaf-rest`, `stretch`, `freeze`, `bolt`, `play_bow`, `land-hard` and
  the ways in and out of them, by up to 30 units; for the hedgehog on all fours always. Cut level with the floor it looks as if it lies there.
- **A wide hat reaches over the friend** in `mutual_groom-a` (by 25 to 45 units), `sit_together`, `sniff`, `stare_contest` and `panda_snuggle-b` (up to 25).
  The one with the hat has to be drawn in front, or stand that much further off.
- **On a wall**, a wide hat goes 20 to 40 units into it during `wall-on`, and the bonnet 8 while climbing: draw the critter over the wall's edge.
- **A hood hides the hedgehog's nose** when it is side-on (`sniff`, `stare_contest`, `mutual_groom-a`). To be put right when it is drawn again.
- **The aviator cap has no flaps on the lop**: they cut its hanging ears in two.
- **A hat turns in steps of ten degrees**, and what sits at its front jumps by about 2.7 pixels at each. In `fly` the head is kept inside one step.

Drawn as solids for this, and to be seen from any side: the frog, dino and bear hoods, the flower bonnet, the garden hat, the scarf, the carrot
scarf, the daisy chain, the hedgehog's apple and its leaves (`rabhog_wardrobe.py`), and the otter and squirrel chat's aviator cap, headphones,
crown, baseball cap and bow tie on these two heads (`ottsq_wardrobe.py`). `rabbit-clothes` and `hedgehog-clothes` show them.

## What the lop does otherwise

The rabbit's clips with ears that hang, and in eleven of them the ears have something of their own to do (`rabbit_lop.py`): they float up as it
drops from a hop, lie down beside it asleep, swing out for the ear flick, are washed held further out, and swing clear of the foot that scratches.

## What was chosen, and what else it could have been

- **The hop is one bound, both hind feet together**, with a real rest between hops. Today's rocks on the spot. A run of short
  steps was tried in the study and left out: rabbits hardly ever do it.
- **The rabbit sits with four feet to the front**, as a sitting rabbit does, not on two flat hind feet with the front paws held up.
- **Fear is stone still first**, then a thump, then gone. Going at once is quicker to read but is any animal.
- **The hedgehog walks with its face turned to the player.** Today's walks in profile. In profile the face that sits is lost,
  and the long snout is a different animal's. It costs a little of "it is going somewhere".
- **The ball shuts completely.** Today's leaves one eye showing. Shut, the peek has something to give: the nose, then one eye,
  then the face. Leaving the eye out would be friendlier and duller.
- **A thrown hedgehog lands as a ball and rolls**; one that falls lands on its feet.
- **Glasses come off in the shut ball**, and are back when both eyes are out (`worn` in `rabhog_wear.py` has the rule). The hat stays on.
- **The rabbit washes one ear at a time**, both paws on it, apart from its face-wash.
- **The one being washed leans into it.** Leaning away, as it did at first, read as dislike.

## What the game needs

- The hop moves by its clip's own uneven amounts (`path`), not at a steady speed. The bolt has a bound of its own.
- Longer times than today: `ball_up` (in 1.4, rest 3.2, peek 1.6, out 1.8), `sneeze` 1.3, `listen` 1.7, `freeze` 2.3, `wake_up` 1.9,
  `tail_swish` 1.4, the hedgehog's `snuffle` 2.4, `hedgehog_defence` 3.6. A wind-up of 0.3 s before the jump of `hello` and `celebrate`.
- Time for the joins: sit 0.7, stand 0.6, turn 0.8.
- Landings expect the critter to arrive at falling speed, 20 units up for the rabbit and 16 for the hedgehog. `land-ball` rolls about 98 units.
- On a wall: the rabbit stands 84 units off it, the hedgehog 57.
- After `near_miss-b` the rabbit faces the other way and goes on with `bound`.
- **How far apart two stand.** Each half has a `reach` in its own units (0.45 pixels at real size for these two). Where they
  touch, one head's edge may be higher than the other's, so take this many pixels more off the distance
  (`rabhog_touch.py` measures it for any two critters):

| washer or left one, then the other | sniff | mutual_groom | sit_together | bump |
|---|---|---|---|---|
| rabbit, rabbit | -2.4 | 2.8 | -0.1 | -1.0 |
| rabbit, hedgehog | 1.3 | -5.4 | 3.0 | 2.1 |
| hedgehog, rabbit | 2.6 | 12.7 | 3.0 | 2.1 |
| hedgehog, hedgehog | -2.0 | 1.8 | 4.8 | -2.9 |

## Drawing it again

    python design/studio/kit_out.py rabbit_clips --zoom 1,3          (and rabbit_scenes, rabbit_lop, hedgehog_clips, hedgehog_scenes)
    python design/studio/rabhog_wardrobe.py turn rabbit OUT.png      (clothes from nine sides)
    python design/studio/rabhog_film.py rabbit                       (or hedgehog, pals, rabbit-dressed, rabbit-lop, hedgehog-blonde ...)
