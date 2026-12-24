# The rabbit and the hedgehog

The new movement for both: what was made, what was chosen and what the game needs before it can play it. The studies of the
real animals are `rabbit_study.md` and `hedgehog_study.md`; the numbers live in `*_model.py`, `*_clips.py` and `*_scenes.py`.

**Not seen in the game.** Everything here was judged in films made from the frames, never in the game itself, and has no sound.

| | clips | frames | real-size pictures |
|---|---|---|---|
| rabbit, its own moves | 56 | 1,824 | 10.3 MB |
| rabbit, its half of the scenes | 28 | 891 | 4.9 MB |
| hedgehog, its own moves | 54 | 1,708 | 7.4 MB |
| hedgehog, its half of the scenes | 28 | 891 | 3.9 MB |

That is one version of each. A version is the same frames in other colours, except the lop, whose ears are its own.

## The sheets here

`rabbit-turn`, `hedgehog-turn`: today's drawing beside the new one, then the new one from eight sides. `rabbit-moves`,
`hedgehog-moves`: today's moves over the new ones. `rabbit-looks`, `hedgehog-looks`: every version, then clothes through a few moves.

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
    python design/studio/rabhog_film.py rabbit                       (or hedgehog, pals, rabbit-dressed, rabbit-lop, hedgehog-blonde ...)
