# Duckling: movement study

For the 3.7 movement pass. Part 1 is today's game, part 2 the animal, part 3 the spec to animate from, part 4 the joins and pose names.

## The short version

1. **At real size 1 unit is a third of a pixel** (`0.75 x 0.45 = 0.3375`; 246 units is 83 px). A move under about 9 units or 8 degrees can't be seen. Today's idles are mostly under that, which is why they look like stills.
2. **The head is the animal.** It is steady while the body swings under it. When the head does move, the body moves first or with it.
3. **It can't reach by bending its neck.** It reaches by turning the body under the head, dropping the whole head, or bringing the part to the head.
4. **Its legs only give 18 units (7%) of drop.** A crouch is sold by pitch, a shortened neck, wings clamping and wide feet, not by going down.
5. **Raised wings hit the head** (its underside is at about 70 units, the shoulders at 66). Wings go out to the sides, or up behind a head that has moved forward. Never straight up past the cheeks.

---

## 1. What it does today

The code draws two bodies: an upright front view (`sit`) and a side view (`walk`), with the same front-on face on both, plus a `loaf` body. Every change between them is a cut with a small squash. Lengths are from `behaviours.gd` unless noted.

### Idles (`species.gd`)

| Move | Seconds | Today | Weak because |
|---|---|---|---|
| stretch | 1.6–2.0 | One wing out to the side, 6 degree lean, a yawn | A wave, not a stretch. No leg, no reach, no tension |
| yawn | 0.9–1.2 | Tiny beak opens, eyes shut, head back 7 degrees | The beak is about 8 px wide; without the head and neck you can't tell |
| sit_and_look | 2–4 | Pupils drift 6 units | Looks like the resting pose. Real ducks turn the head, not the eyes |
| nap | 8–16 | Loaf body, eyes flicker, then shut | A cut to a different shape. Head stays bolt upright while asleep |
| wake_up | 0.6–0.9 | Two blinks, a small head shake | Reads as a blink |
| groom | 3.2–3.6 | Body puffs 12%, both wings flick at 3.5 Hz | Nothing is being cleaned. Reads as excited flapping |
| scratch | 1.2–2.0 | A wing tip rubs the cheek | A human gesture. Birds use a foot |
| ear_flick | 0.35–0.45 | Tuft rocks 30 degrees | Too small to see alone |
| sneeze | 0.6–0.8 | Head back 9, forward 8, grey puffs | Good idea, no weight in it |
| shake_off | 0.7–1.0 | Head rocks 14 degrees at 7 Hz, wings lift | Whole body moves as one card. No start or finish |
| look_at_cursor | 1.5–2.5 | Pupils and a 6 degree tilt | Fine but flat |
| listen | 1.0–1.6 | 7 degree tilt | Nearly right: needs to be 30 degrees |
| preen | 2.0–3.5 | Head slides 18 units and tips; far wing lifts | The beak never touches a wing. Reads as falling asleep |
| peck_ground | 1.0–1.5 | Cut to side view, body tips 18, head bobs | Best of today's. The beak misses the ground and the face looks at you |

### Shared moves

| Move | Seconds | Today | Weak because |
|---|---|---|---|
| walk | loop | 35–58 px/s, 15.4 px a cycle, so 2.3–3.8 cycles a second. Rock 2.5 degrees, tail 8 | Too quick to see steps, too small to be a waddle. Head sits 45 units ahead of the body, so it looks about to topple |
| turn round | instant | The picture is mirrored with a squash | A cut |
| sit | 2–6 | Breathing 3.4 s, lean 2.5 degrees | Sits as tall as it stands: no sense of sitting down |
| loaf, doze | 8–16 | Dozes after 2–5 s | See nap |
| dragged (`held`) | any | Whatever pose it had, sliding with the pointer | No reaction to being picked up |
| thrown, sliding | about 1–3 | The picture spins about its middle at 3–16 rad/s, slows, comes upright below 260 px/s | A spinning sticker |
| falling | none | There is no fall in the game: a gentle release settles on the spot. Only hops have gravity (1800 px/s²) | Nothing to land from |
| landing | about 0.5 | A squash spring | No feet, no bounce |
| dizzy | 2.4–3.2 | Head circles 12 degrees at 1.6 Hz, stars | Feet glued. Eyes switch open and shut |
| tickle | 1.6–2.2, extends | 6 degree wriggle at 3.2 Hz, beak open | Close; needs the body to curl and legs to go |
| climb | loop | Side view turned 90 degrees, head turned back upright | A walking duck stuck to a wall. Goes down backwards |
| hello | 1.2–1.5 | A 25 px hop at time 0, eyes shut happily | No crouch before the hop |
| hop (`poke`, pairs only) | 0.47 in the air | 49 px up | No crouch, no wings |
| dance (headphones) | 3–5 | 8 degree sway, 2 Hz | Slides on fixed feet |
| fly (aviator cap) | 3.5–5 | Floats 46 px up, wings still | It doesn't flap |
| celebrate (confetti crown) | 1.4–1.8 | Up to a 75 px jump, eyes shut | No wings, no crouch |

A click pops it, so `poke` is never a click.

### Pair scenes (`pairs.gd`)

| Scene | Seconds | Its half today | Weak because |
|---|---|---|---|
| sniff | 0.8–1.5 | Walks over, then `listen`; or `look_at_cursor` | Never leans in |
| stare_contest | 2–4 | `look_at_cursor`; the loser flicks its tuft | Both face the viewer |
| play_bow | 1.6–2.0 | `stretch`, then one hops | One wing out is no bow |
| mutual_groom | 3.2–3.6 | `groom` | Two critters flapping near each other |
| sit_together | 4–7 | Loafs | Don't touch or face each other |
| bump | about 0.5 | Squash, hop, turn | Nobody recoils |
| splash_play (otter) | 2–3 | `groom` | Nothing says water |
| panda_snuggle | 3–5 | `groom` | Not a snuggle |

It is never in `hedgehog_defence`, `kitten_tussle` or `near_miss`.

---

## 2. The animal

Marked **(k)**: common knowledge of ducks I could not back with a source I opened. Marked **(s)**: I saw only an abstract or search extract, not the full paper. Check film before leaning hard on either.

**Walking**
- Feet are down for a long time: in mallards the share of the stride each foot is planted falls from about 0.78 at a stroll to 0.68 at top walking speed (fit `0.84 - 0.29 x relative speed`; top 0.75 m/s). [Communications Biology 2024](https://www.nature.com/articles/s42003-024-06592-w)
- Faster still, they run without ever leaving the ground; the share never drops under half. (s) [PeerJ 2023](https://peerj.com/articles/15362)
- Duck feet point **inwards**, unlike a hen's. Heavier ducks step wider. Three-week-old farm ducks walk clumsily. [Biology Open 2016](https://journals.biologists.com/bio/article/5/8/1077/1723/Gait-in-ducks-Anas-platyrhynchos-and-chickens)
- X-ray work on ringed teal puts the waddle down to that inturned foot pushing the trunk sideways. Trunk angles are small: roll about 2, pitch 3, yaw 5.5 degrees. So a true waddle is mostly **sideways shift and yaw, with a little roll**. (s) [Provini 2012](https://hal-univ-tln.archives-ouvertes.fr/hal-01723822)
- Each leg works as a stiff strut the body vaults over: highest mid-step, lowest as feet swap. (s) [Usherwood 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2978950)
- Head: many birds hold the head still in space, then thrust it forward. Geese nod like this, thrusting for 52–64% of a half-stride and settling as the foot lands; one goose only. [Frontiers 2025](https://www.frontiersin.org/journals/veterinary-science/articles/10.3389/fvets.2025.1554240/full). I found nothing measured for ducklings, so keep the nod small.

**Looking**
- Eyes are on the sides and hardly turn, so a duck moves its whole head. To study something above it tips the head and uses one eye. (s) [Ducks Unlimited](https://www.ducks.org/conservation/waterfowl-research-science/a-birds-eye-view)

**Care of feathers**
- The standard work sorts duck "comfort movements" into shaking, stretching, cleaning, oiling, nibbling, washing and bathing, with a one-wing-and-leg stretch, a both-wings stretch, and a gape. (s) [McKinney 1965](https://brill.com/view/journals/beh/25/1-2/article-p120_5.xml)
- Preening is mostly nibbling a feather from base to tip, then stroking with the grain, with fluffing and shakes between. Oil comes from a gland above the tail root and is spread by bill and head. [Wikipedia, Preening](https://en.wikipedia.org/wiki/Preening)
- Gulls keep a dependable order: bathe, shake, oil, preen. (s) [Herring gull study](https://www.researchgate.net/publication/249575825_The_Patterning_of_Preening_and_Other_Comfort_Behaviour_in_a_Herring_Gull)
- One-wing-and-leg stretch: wing and leg on the same side slide back and down together, the bird balanced on the other foot. Both-wings stretch: neck low and forward, both wings arched up over the back. (k)
- Shake: runs through head, body and tail; the head turns furthest. In hummingbirds the head swings through more than 180 degrees and the body about 45, with the wings going against the head. (s) [Anna's hummingbird](https://pmc.ncbi.nlm.nih.gov/articles/PMC3306655). Bigger animals shake slower.
- Mallards wag the tail after 83–84% of landings, on dry land too: it tidies, like a full stop. (s) [Hailman and Baylis 1991](https://sora.unm.edu/node/51647). **Use it to end every big move.**
- Wing flap: stands tall, breast up, a few beats, folds with a shuffle, wags. (k)
- Scratching: ducks belong to the group that brings the foot up **under** the wing, which stays folded. (s) [Frontiers in Ethology 2025](https://www.frontiersin.org/journals/ethology/articles/10.3389/fetho.2025.1520935/full)
- Bathing: fluff, dunk and roll the breast, throw the head back so water runs into the cup of half-raised wings and tail, repeat, deeper each time. [Stanford Birds](https://web.stanford.edu/group/stanfordbirds/text/essays/Bathing_and_Dusting.html)

**Feeding:** quick runs of dabs with the bill low, not single stabs; the tail tips up as the front goes down. (k)

**Sleep**
- Ducks sleep with the head turned back and the bill under the shoulder feathers. (s) [Gadwall study](https://sora.unm.edu/sites/default/files/journals/condor/v102n02/p0307-p0313.pdf)
- They also rest with the head sunk on the breast; ducklings often just flop the head down. [LearnPoultry](https://learnpoultry.com/ducks-sleep/)
- Down: breast lowers, legs fold, a side-to-side shuffle to settle. Up: rump first, then the front, then a stretch. (k)

**Jumping and falling:** day-old wood ducklings climb the nest wall with sharp claws, pause at the edge, and leap with stubby wings out; they are so light they bounce and tumble unhurt. (s) [NWF](https://blog.nwf.org/2014/06/wood-ducklings-jump-but-dont-worry-they-bounce/), [Star Tribune](https://www.startribune.com/bill-marchel-how-i-got-this-photo-of-a-baby-wood-duck/301105601), [Ed Erkes](https://erkesphoto.com/wood-ducks/jump-day/). Feet spread wide in the air. (k)

**Swimming:** ducklings paddle with alternate feet and nearly double the stroke rate in a rush. (s) [Aigeldinger and Fish 1995](https://cob.silverchair.com/jeb/article-pdf/doi/10.1242/jeb.114140/2033272/jeb_114140.pdf). Useful for held and flying legs.

---

## 3. The spec

### 3.1 How to read the tables

- **L and R are the duckling's own left and right.** Walking to screen left, L is the near side. Facing you, L is on screen right.
- **Yaw:** 0 faces you, +90 faces screen left, 180 faces away. The game mirrors for the other way. Turning to its own left makes yaw smaller.
- **Pitch:** nose down is plus, and 0 is the STAND attitude. **Roll:** plus tips towards L.
- **Head angles are world angles**, not relative to the body.
- **H%:** height of the body's centre against standing, as a share of 246 units (1% = 2.5 units). Belly on the floor is -7.
- **Neck:** 0 pulled in, 1 fully out (26 units along the neck). Then, if needed, the head centre's move from its STAND place in units: `f` forward, `u` up, `l` towards L.
- **Wings:** `spread/raise/sweep`. Raise 0 folded down, 90 level. Sweep plus is forward. `fold` is 0/0/0. One value means both.
- **Feet:** `flat` means planted under it. Otherwise units forward / out / up.
- **Tail:** pitch up plus / wag towards L plus.
- **Eyes:** open, half, shut (soft down-curves), happy (up-curves), wide, tight (screwed shut).
- **Tuft:** degrees it lags, plus is backwards. **Fluff** 0–1: at 1 the body is 12% bigger and the head 4%.
- `–` means no change from the row above. A blank tuft or fluff is 0.
- Times are seconds at 24 fps. Frames are **unique drawings**; holds and repeats are free.

**Easing, unless a table says otherwise:** ease in and out between poses; a snap is 2–3 frames with no ease in. Overlap by one or two frames in this order: body, head, wings, tail, tuft. Every arrival overshoots by about 10%, and settles in 3 frames.

**Breath in a hold:** nothing with a hold over 0.5 s should be frozen. Alternate two drawings, body 2% different, every 8 frames, or loop the hold.

### 3.2 The three rests, and working numbers

Head radius 72. In STAND the head centre is 142 up and **28 forward** of the body centre (today's walk has 45 and looks nose-heavy). Body centre 62 up. Shoulders 42 out, 66 up. Beak tip is 80 from the head's centre and 21 degrees below its nose line. Feet 40 apart, turned in 12 degrees, set 12 forward of the body centre so the big head is over them.

| Pose | Body yaw/pitch/roll | H% | Head yaw/pitch/roll | Neck | Wings | Feet | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|
| **STAND** | 45/0/0 | 0 | 22/0/0 | 0.4 | fold | flat | 15/0 | open |
| **SIT** | 30/-12/0 | -7 | 14/0/0 | 0.3 f-14 u-15 | fold | toes peep out in front, 26 apart | 8/0 | open |
| **LOAF** (first half of nap) | 30/-6/0 | -8 | 16/8/0 | 0 f-10 u-34 | fold, elbows out 6 units | hidden | 0/0 | half |
| **NAP** (tucked) | 66/0/0 | -8 | -42/30/-14 | 0 f-18 u-36 l+8 | near wing 0.15/14/0, over the beak | hidden | -5/0 | shut, fluff 0.5 |

Why SIT is turned 30 degrees, not flat on: the face still looks at you, but a rump and tail appear behind it, so it is a solid thing at once. It also faces its partner in every pair scene for free. The face must stay the biggest, clearest thing in the picture.

SIT idle: one breath each 3.4 s; body 3% taller and 2% wider, head up 4 units two frames late. 8 frames played there and back. Blink 3 frames; best drawn as an eye patch placed from the head record so it works on every clip. Every 4–10 s a tail wag: +18, -18, +10, 0 in 0.4 s, on its own while all else is still (4 frames).

**How a big head reaches things**

| Target | What to do |
|---|---|
| The ground | Head centre drops to 75 up (u-67), f+45, pitch 48. Body tips 28 and slides back 14 to balance. The head's underside clears the floor by 3 units as the beak touches |
| Its own near wing | Head world yaw -40 while the body stands at +45. The beak lands on the wing's shoulder at pitch 32. The wing comes out 15 to meet it |
| Oil gland | **Keep the head where it is on screen and turn the body under it** to yaw 100, rump up. f-36 |
| Foot to cheek | Head rolls 35 and drops 22 towards the foot. The leg may be 1.25 times long; its top is in the down |

### 3.3 Joins

**J1 STAND to SIT**, 0.58 s, 12 frames. *It plumps down and wriggles into place.* Front three-quarter.

| t | Body | H% | Head | Neck | Wings | Feet | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|
| 0 | 45/0/0 | 0 | 22/0/0 | 0.4 | fold | flat | 15/0 | open |
| 0.12 | 42/8/0 | +1 | 20/14/0 | 0.5 f+6 | – | flat | 22/0 | looks at the floor |
| 0.29 | 36/-4/0 | -8.5 | 16/-4/0 | 0.1 f-10 u-30 | 0.25/25/0 | slide 10 forward | 0/0 | half |
| 0.38 | 32/-10/7 | -6.5 | 15/0/-3 | 0.3 f-14 u-13 | 0.1/8/0 | peep | 8/14 | open |
| 0.46 | 31/-12/-5 | -7 | 14/0/2 | – | fold | – | 8/-12 | – |
| 0.58 | SIT | | | | | | | |

The drop is fast (4 frames), the head arrives 2 frames after the body, tuft +25 on the hit. The two wriggles are the charm: keep them.

**J2 SIT to STAND**, 0.5 s, 11 frames. *Rump up first, then the head swings up and it steadies.*

| t | Body | H% | Head | Neck | Wings | Feet | Tail |
|---|---|---|---|---|---|---|---|
| 0.12 | 33/6/0 | -7.5 | 16/14/0 | 0.2 f+8 u-20 | 0.1/10/0 | drawn under | 0/0 |
| 0.25 | 40/24/0 | -2 | 20/16/0 | 0.4 f+22 u-14 | 0.3/35/-10 | flat | 35/0 |
| 0.38 | 45/-6/0 | +1.5 | 22/-6/0 | 0.6 f-4 u+6 | 0.1/10/0 | – | 10/0 |
| 0.5 | STAND | | | | | | |

**J3 SIT to LOAF**, 0.75 s, 10 frames. Head sinks in two steps: u-20 by 0.25, hold 0.2 with eyes half, u-34 by 0.75. Elbows come out as the head goes down, as if it is being poured. Fluff to 0.25.

**J4 LOAF to NAP**, 1.25 s, 18 frames. *It turns its head round and buries its beak in its back.*

| t | Body | H% | Head | Neck | Near wing (L) | Tail | Eyes |
|---|---|---|---|---|---|---|---|
| 0 | LOAF | | | | | | half |
| 0.29 | 36/-6/0 | -7.5 | 10/-8/0 | 0.5 f-8 u-8 | fold | 0/0 | open, sleepy |
| 0.62 | 54/-2/-4 | -8 | -34/4/-4 | 0.4 f-14 u-8 l+4 | 0.2/22/0 | 0/10 | half |
| 0.83 | 64/0/3 | -8 | -44/36/-16 | 0.1 f-18 u-30 l+10 | 0.25/24/0 | 0/-8 | half |
| 1.0 | 66/0/-2 | – | -40/24/-10 | – u-33 | 0.15/14/0 | – | shut |
| 1.25 | NAP | | | | | | shut |

It has to lift the head clear before turning: a ball can't roll through a shoulder. Poke, pull back, poke deeper: the 0.83 and 1.0 poses are a nuzzle. The body shuffles the last 30 degrees on its belly under the turn.

**J5 NAP to SIT (this is wake_up)**, 1.4 s, 18 frames. See wake_up.

**J6 STAND to WALK**, 0.17 s, 4 frames. Lean 5 forward and roll 7 onto the L foot, then the R foot leaves. Ends on walk frame 2. Body yaw 45 to 80 across it.

**J7 WALK to STAND**, 0.29 s, 6 frames. From walk frame 0 or 6: feet come level, body stops, head carries on f+12 then returns, tail pitch +12, one wag.

**J8 TURN round**, 0.42 s, 10 frames. *Head looks first, body patters after it.* From STAND: head yaw 22 to -22 by 0.21 s; body yaw 45 to 0 by 0.21, to -45 by 0.42. Feet take three tiny steps (lift 8, L R L). Roll 6 into the turn. **Eyes shut on the middle frame, which must be perfectly symmetrical:** the game mirrors the picture there, and the blink hides the eye highlights and tuft swapping sides.

**J9 HOP** (used by hello, play_bow, bump, celebrate, tickle's end). Take-off and landing share these poses:

| Phase | Body | H% | Head | Neck | Wings | Feet | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|
| Crouch, 0.17, hold 2 frames | 20/10/0 | -5 | 10/6/0 | 0 u-24 | 0.2/8/-25 | flat, 52 apart | 30/0 | wide or happy |
| Push, 1 frame | 20/-14/0 | +4 | 10/-10/0 | 0.9 u+10 | 0.8/70/-10 | toes only | -10/0 | – |
| Rise | 20/-10/0 | air | 10/-8/0 | 0.6 | 1/95/-15 | trail 20 below, webs folded | -20/0 | – |
| Top | 20/0/0 | air | 10/4/0 | 0.3 | 1/40/0 | tucked | 10/0 | – |
| Fall | 20/-6/0 | air | 10/12/0 | 0.5 | 1/100/-10 | reach down, 60 apart, webs wide | 25/0 | – |
| Land | 20/8/0 | -8 | 10/14/0 | 0 u-34 | 0.7/55/0 | flat, 60 apart | -10/0 | shut |
| Rebound, 0.13 later | 20/-4/0 | +2 | 10/-4/0 | 0.5 u+6 | 0.2/20/0 | flat | 20/16 | – |

Tuft: +30 back on the push, -25 up in the fall, +30 on landing. 13 frames. **The game launches at time 0 today; it needs to wait for the push frame (0.17 s).** Air time is the game's: 0.33 s for hello, 0.47 for a hop, 0.58 for celebrate.

### 3.4 Walk

*A round-headed child hurrying in wellies.* Best side-on; body yaw 80 with the head at 50 keeps the far eye in. 12 frames a cycle.

**Change the stride:** from 15 px to 22 px a cycle (65 units). That is 2.1 cycles a second at 46 px/s: quick, still countable. Each foot is down 8 frames of 12 and in the air 4, so both are down for 2 frames at each swap. On the ground a foot goes from +22 to -22 units; the drawing must move it exactly 5.4 units a frame.

L lands on frame 0, R on frame 6. R is in the air 2–5, L 8–11.

| Frame | Body yaw/pitch/roll | Shift to L | H% | Head yaw/pitch/roll | Head forward | L foot | R foot | Tail wag | Near wing |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80/2/-2 | -2 | -1.2 | 50/3/0 | thrusting, +2 | lands +22, toe up 15 | flat -11 | +4 | fold |
| 1 | 79/2/+3 | +3 | -0.8 | 50/2/0 | +7 | flat +17 | heel rising -16 | -2 | – |
| 2 | 77/1/+7 | +6 | +0.4 | 50/0/+1 | +10, now still in space | flat +11 | leaves -22, up 6 | -8 | 0.05/5/0 |
| 3 | 75/0/+9 | +8 | +1.2 | 50/-1/+2 | +5 | flat +6 | up 15 at -8, web folded | -13 | 0.08/8/0 |
| 4 | 74/0/+9 | +8 | +1.2 | 50/0/+2 | 0 | flat 0 | up 14 at +10 | -15 | 0.08/8/0 |
| 5 | 77/1/+5 | +4 | +0.2 | 50/2/+1 | -3 | flat -5 | reaching +22, up 5 | -10 | 0.04/4/0 |
| 6–11 | The same, L and R swapped: yaw 80/81/83/85/86/83, roll and shift and wag reversed | | | | same as 0–5 | | | | |

- The roll turns about the planted foot. Left alone, 9 degrees would swing the head 22 units; the neck takes out two thirds, so the head travels about 8 each side and stays level. A bell with the handle held still.
- Body leads, tail is 2 frames behind it, tuft 3 frames behind the head's thrust (12 degrees back).
- Eyes level and looking ahead. No beak movement.
- **Towards you:** yaw 0, head 0. Same numbers; the shift and roll carry it, so raise the shift to 11. Feet step slightly across. **Away:** yaw 180, head 180: the wagging tail is the star, raise wag to 20 and tail pitch to 25. **Three-quarter:** yaw 40 (head 25) and 140 (head 110).
- The game only walks sideways, with a slow drift up or down. Side, three-quarter towards and three-quarter away are enough in the app; front and back are for the turnaround and later.

### 3.5 Looking and small moves (from SIT, back to SIT)

**sit_and_look**, 2.4–3.6 s, 14 frames. *Something over there? No. Over here?* Head turns fast and stops dead, as birds do.

| t | Body yaw/pitch/roll | Head yaw/pitch/roll | Neck | Tail | Eyes |
|---|---|---|---|---|---|
| 0.08 | – | 14/6/0, a dip | 0.2 | – | shut, a blink on the turn |
| 0.25 | 33/-12/0 | 62/-4/0 | 0.7 | 8/0 | open |
| hold 0.7 | | tilt to 62/-4/12 at half time (3 frames) | | | |
| 1.05 | 30/-12/0 | 20/8/0, passing low | 0.3 | – | shut |
| 1.2 | 26/-12/0 | -30/-4/0 | 0.8 | – | open |
| hold 0.8 | | | | one wag | |
| 2.4 | SIT | | | | blink |

**listen**, 1.2 s, 9 frames. *"What was that?"* The head tilt is the whole joke: make it big. t 0.12: neck 0.7, head 14/-4/0, eyes wide, freeze 3 frames. t 0.29: head 6/0/**32**, f-4 l+12, so it tips over its own L shoulder; body roll -4 against it. Hold 0.35. t 0.7: snap the other way to 22/0/-28 in 4 frames. Hold 0.25. Back to SIT by 1.2. Tuft falls 20 to the low side, 3 frames late.

**look_at_cursor**, 1.5–2.5 s. A set of head poses rather than a clip, 3 frames each way:

| Pointer | Head yaw/pitch/roll | Neck | Note |
|---|---|---|---|
| Ahead (screen left) | 58/0/0 | 0.6 | |
| Behind (screen right) | -40/0/0 | 0.6 | body 24 |
| Below | 14/26/0 | 0.2 f+14 u-12 | |
| Above | -8/-6/**36** | 0.7 l+12 | **One eye turned up to it.** The real thing, and the cutest frame it has |
| Straight at it (pointer on the head) | 6/16/0, leaning back, body pitch -18 | 0.1 | eyes wide, looking up its own beak |

15 frames. The pupils still follow the pointer by up to 5 units on top. Lead with 1 frame of eyes.

**ear_flick (tuft flick)**, 0.6 s, 7 frames. *A fly on its head.* Too small to live on the tuft alone: head jerks 14/0/14 in 2 frames, back past to -8, eyes tight for 3 frames, tuft 35, -30, 20, -8, 0 at two frames each. In the stare contest this is the loser's twitch, followed by looking away (head yaw -30, half eyes, 0.4 s).

**yawn**, 1.6 s, 13 frames. *A sleepy yawn far too big for it.* Best at head yaw 25, where the open beak shows in profile against the cheek.

| t | Body | H% | Head | Neck | Wings | Eyes | Beak | Fluff |
|---|---|---|---|---|---|---|---|---|
| 0.21 | 30/-8/0 | -7.5 | 20/12/0 | 0.05 u-26 | fold | half | 0 | 0 |
| 0.5 | 30/-18/0 | -6 | 25/-20/0 | 0.8 u-2 | 0.15/15/-15 | tight | 0.6 | 0.2 |
| 0.67, hold 0.35 with a 1-unit tremble | 30/-20/0 | -5.5 | 25/-26/6 | 0.9 u+2 | 0.25/25/-25 | tight | 1 | 0.4 |
| 1.1 | 30/-10/0 | -7.5 | 16/14/0 | 0.1 u-24 | fold | shut | 0.2 | 0.1 |
| 1.25 | two small beak smacks, 0.3 then 0.2 | | | | | half | | |
| 1.6 | SIT | | | | | open | 0 | 0 |

Beak at 1 opens 45 degrees with the pink inside and tongue showing. Let it draw 25% bigger at full gape; a true-size one is lost at 83 px.

**sneeze**, 1.0 s, 12 frames. *Ah... ah... CHOO, and it surprises itself.* Head yaw 30, so the puff leaves to the side.

| t | Body | H% | Head | Neck | Wings | Tail | Eyes | Beak |
|---|---|---|---|---|---|---|---|---|
| 0.17 | 30/-15/0 | -6.5 | 28/-10/0 | 0.5 | fold | 8/0 | half | 0.2 |
| 0.25 | 30/-13/0 | – | 28/-6/0 | 0.45 | – | – | – | 0.1 |
| 0.46, hold 3 frames | 30/-22/0 | -5 | 30/-22/0 | 0.9 f-24 | 0.2/20/-20 | 0/0 | tight | 0.5 |
| 0.63, in 2 frames, puff here | 30/14/0 | -8 | 32/34/0 | 0.3 f+26 u-40 | 0.6/50/-35 | 40/0 | tight | 1 |
| 0.75 | 30/-6/0 | -6 | 26/-4/0 | 0.4 | 0.1/10/0 | 0/14 | wide, hold 5 frames | 0 |
| 1.0 | SIT | | | | | | blink | |

Rump and feet leave the floor by 6 units on the sneeze: the recoil is what makes it funny. Fluff 0.5 at 0.63, gone by 0.9. Tuft +35 back then -40 forward.

### 3.6 Nap and waking

**nap**, 8–16 s or until woken. J3, then LOAF for the present 2–5 s with slow blinks (0.35 s) and the head sagging: over 0.8 s it goes down 8 units and pitch +14, then jerks up in 3 frames, eyes open, once or twice (8 frames). Then J4 and NAP.

NAP loop: breath 4.6 s, body 5% taller, wing over the beak lifts 4 degrees, head rides up 5 units. 10 frames there and back. Every 12 s or so one eye opens for 0.6 s, looks at you, shuts (2 frames as an eye patch); ducks really do sleep this way.

It must read as asleep at real size: closed eye and blush on the near cheek clear of the wing, beak gone, body wide and low. If a cold viewer says "looking behind it", drop the head 6 more and hide more beak.

**wake_up** (J5), 1.4 s, 18 frames. *Up comes the head, all fluff, and it remembers where it is.*

| t | Body | H% | Head | Neck | Near wing | Eyes | Beak | Tuft, fluff |
|---|---|---|---|---|---|---|---|---|
| 0.25 | 66/0/0 | -8 | -42/30/-14 | – | 0.15/14/0 | half, one eye | 0 | 0, 0.5 |
| 0.5 | 58/0/0 | -7.5 | -36/-4/-4 | 0.6 u-6 | 0.2/18/0 | half | 0 | 15, 0.6 |
| 0.75 | 38/-8/0 | -7 | 14/-6/0 | 0.7 u-4 | fold | shut | 0.1 | -20 |
| 0.83–1.08 | small head shake, 4-frame cycle, yaw 14 +/- 20, roll -/+ 12 | | | | | shut | | +/-30, fluff falls to 0 |
| 1.17 | 30/-14/0 | -6 | 14/-6/0 | 0.8 | 0.1/10/0 | wide, two blinks | 0 | 0 |
| 1.4 | SIT, one wag | | | | | open | | |

From LOAF, start at 0.75. As a stand-alone idle (it was never asleep), play from 0.75 too. Seven times in ten the game follows waking with `stretch`: use J2 to get up.

### 3.7 Care moves (from STAND, back to STAND)

**preen**, 3.6 s (today 2–3.5), 34 frames. *It oils its beak at its tail, then combs its wing.* Body yaw 45: near wing and face both in view, because the head looks back across it.

| t | Body yaw/pitch/roll | H% | Head yaw/pitch/roll | Neck | Wing L | Feet | Tail | Eyes | Beak | Fluff |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.2 | 45/-4/0 | +1 | 22/-8/0 | 0.8 | fold | flat | 15/0 | open | 0 | 0 |
| 0.5 | 75/6/-5 | 0 | -36/0/0 | 0.8 f-20 u-2 | – | two small steps | 30/0 | half | 0 | 0.3 |
| 0.75 | 100/14/-6 | +1 | -42/34/-8 | 0.5 f-36 u-10 | – | flat | 45/-25 | shut | 0.2 | 0.4 |
| to 1.25 | rub the gland: head roll -8 to +10 and back, twice; tail answers +/-10 (4 frames looped) | | | | | | | | | |
| 1.5 | 70/4/0 | 0 | -40/4/0 | 0.8 f-18 | 0.2/18/0 | two steps back | 20/0 | half | 0 | 0.3 |
| 1.75 | 45/0/4 | 0 | -40/32/-6 | 0.4 f-10 u-10 l+10 | 0.55/48/10 | flat | 15/0 | shut | 0.3 | 0.4 |
| to 2.7 | nibble down the wing | | see below | | | | | | | |
| 2.9 | 45/-6/-3 | +1 | 0/-6/0 | 0.7 | 0.7/60/0 | – | 15/0 | open | 0 | 0.2 |
| 3.1 | wings shuffle shut: 0.3/25, 0.1/8, fold, two frames each | | 22/0/0 | 0.4 | | | wag +20, -20, +12, 0 | happy | | 0 |
| 3.6 | STAND | | | | | | | | | |

Nibble: beak starts at the wing's shoulder and travels 26 units to its tip in **three runs**. Each run is 3 fast nibbles (beak 0.35, 0.05; 2 frames each) while creeping along, then a long draw (4 frames, pitch 32 to 20, head pulling out and up 8 units), then back in. The wing lifts 6 on each draw. Only one run is drawn (10 frames) and repeated with the start moved, or simply repeated.

Short version for pairs and low budgets: skip 0.5 to 1.5 (no gland). 20 frames.

**groom**, 3.2 s, 24 frames. *It puffs up like a dandelion, stands tall, flaps, and settles.* This is the wing-flap-and-settle. Body yaw 18, almost flat on, so both wings show. It is not the preen; keep them distinct.

| t | Body | H% | Head | Neck | Wings | Feet | Tail | Eyes | Fluff |
|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 30/4/0 | -3 | 14/8/0 | 0 u-20 | 0.15/12/0 | flat, 48 apart | 10/0 | shut | 1, rising slowly |
| to 0.9 | hold, a 1-unit shiver, 2 frames looped | | | | | | | shut | 1 |
| 1.05 | 18/10/0 | -5 | 10/8/0 | 0 u-26 | 0.4/25/-20 | – | 30/0 | shut | 0.7 |
| 1.25 | 18/-24/0 | +5 | 10/-10/0 | 1 f-8 u+12 | 1/95/-15 | toes, up 5 | -15/0 | wide | 0.4 |
| to 2.1 | five flaps, 4 frames each | | head stays put, u+/-3 | | see below | | | happy | 0.4 |
| 2.25 | 18/6/0 | -4 | 12/8/0 | 0.2 u-20 | 0.5/40/0 | flat | 20/0 | shut | 0.2 |
| 2.4–2.7 | body roll 8, -6, 4 with a wing shuffle | -2 | 16/0/0 | 0.4 | 0.2/15 alternating, fold | – | 15/0 | open | 0 |
| 2.8 | wag, 5 beats of 2 frames: 24, -24, 18, -12, 0 | 0 | | | | | | happy | |
| 3.2 | STAND | | | | | | | | |

Flap: 1/95/-15, 1/60/+10, 0.8/15/+15, 0.6/50/-10. Down fast, up through a folded wing. Body rises 2% on each downstroke. Four frames of drawing for the whole 0.85 s.

**stretch**, 3.4 s (today 1.6–2.0; lengthen it), 30 frames. *Oh that's good. And the other bit.* Two stages. Body yaw 72 so the near wing and leg trail back in clear outline.

| t | Body | H% | Head | Neck | Wing L | Wing R | Foot L | Tail | Eyes | Beak |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | 60/0/-8 | -1 | 30/4/0 | 0.3 | fold | fold | heel lifts | 15/0 | half | 0 |
| 0.6 | 72/6/-10 | 0 | 44/-4/-4 | 0.6 f+8 | 0.6/35/-50 | – | back -25, sole up | 10/-20 | half | 0 |
| 0.95 | 72/10/-12 | +1 | 48/-8/-6 | 0.8 f+16 | 1/30/-80 | fold | back -46, up 6, web fanned | 0/-30 | shut | 0 |
| hold 0.45 | a slow last push: everything 5% further, 4 frames, then a 1-unit tremble | | | | | | | | shut | 0 |
| 1.65 | 60/0/0 | -1 | 34/0/0 | 0.4 | 0.3/20/-20 | fold | flat | 15/0 | open | 0 |
| 1.9 | 58/12/0 | -5 | 34/8/0 | 0.2 f+4 u-24 | 0.3/20/-30 | same | flat | 25/0 | half | 0 |
| 2.25 | 58/26/0 | +2 | 38/14/0 | 1 f+38 u-26 | 0.7/120/-45 | same | flat, on toes | 40/0 | shut | 0.3 |
| hold 0.4 | wings creep to 130, tremble | | | | | | | | shut | 0.6 |
| 2.8 | 45/-4/0 | -1 | 22/-4/0 | 0.4 | 0.3/40/0 | same | flat | 10/0 | open | 0 |
| 3.0 | wag 20, -20, 10, 0 | | | | fold, shuffled | | | | happy | 0 |
| 3.4 | STAND | | | | | | | | | |

In stage one the weight must go over the R foot before the L leaves (that is the -8 roll). In stage two the head goes forward and low **because the wings need the room**. Ease very slow in, hold, quick release.

**scratch**, 1.9 s, 16 frames. *An itch behind the cheek. One-legged and slightly unsafe.* Body yaw 38; the near (L) foot does it, coming up in front of the folded wing.

| t | Body | H% | Head | Neck | Wing L | Wing R | L foot | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|---|
| 0.17 | 38/0/-12 | 0 | 18/2/-4 | 0.4 | fold | 0.1/10 | heel lifts | 15/0 | open |
| 0.42 | 38/-6/-14 | -1 | 14/8/22 | 0.1 f-6 u-14 l+8 | fold, pushed back -15 | 0.5/45/0 out for balance | +14/50/45 | 0/-20 | half |
| 0.54 | 38/-8/-14 | – | 12/10/35 | 0 f-6 u-22 l+12 | – | – | at the cheek, 74 up | – | shut, blissful |
| to 1.3 | rub at 6 Hz: foot +/-9 units along the cheek, head roll 35 +/-5 against it, tuft +/-15, 4 frames looped | | | | | R wing 45 +/-6 | | | shut, beak 0.2 |
| 1.0 in it | one wobble: roll -14 to -4 and back, R wing to 80, eyes open wide for 4 frames | | | | | | | | |
| 1.5 | 38/0/-4 | 0 | 18/0/0 | 0.4 | fold | 0.2/15 | comes down with a pat | 15/0 | open |
| 1.65 | small head shake, one cycle | | | | | fold | flat | one wag | |
| 1.9 | STAND | | | | | | | | |

Foot orange over the yellow cheek is what makes it read. Splay the toes. Don't let the wing hide it.

**shake_off**, 1.4 s, 18 frames. *From head to tail, like a wet dog, then a wag to finish.* Body yaw 20.

| t | Body yaw/pitch/roll | H% | Head yaw/pitch/roll | Neck | Wings | Tail | Eyes | Fluff |
|---|---|---|---|---|---|---|---|---|
| 0.21 | 20/10/0 | -4 | 10/16/0 | 0 u-24 | 0.2/18/0 | 10/0 | tight | 0.6 |
| 0.29–0.46 | still, only a small roll 4 | -3 | twists first: +/-30 yaw, -/+18 roll | 0.3 | 0.3/25 | 0 | tight | 0.8 |
| 0.46–0.8 | 20 +/-14, roll +/-14, one frame behind the head | -2 | +/-38, -/+24 | 0.3 | 0.7/55, two frames behind, one up as the other drops | +/-25, three behind | tight | 1 |
| 0.8–0.96 | dying to a third | | still by 0.9 | 0.5 | 0.3/20 | +/-30 | tight | 0.5 |
| 1.0–1.25 | 20/-6/0 | +1 | 14/-4/0 | 0.6 | shuffle, fold | five fast wags +/-25 | open | 0 |
| 1.4 | STAND | | | | | | | |

6 Hz: a 4-frame cycle (one side, through, other side, through). The head stops while the tail is still going: that wave is the whole move. Feet planted wide (50). A few down fluffs flying off would help; droplets only when it has been wet. The smear between extremes should be drawn as a fuller outline, not blur.

**peck_ground**, 1.7 s (today 1.0–1.5), 17 frames. *Spots a crumb, tips over, dab-dab-dab, swallows.* Body yaw 58, head 52: the near eye and beak both visible.

| t | Body | H% | Head | Neck | Wings | Feet | Tail | Eyes | Beak |
|---|---|---|---|---|---|---|---|---|---|
| 0.17 | 52/-2/0 | 0 | 44/8/**20** | 0.6 | fold | flat | 15/0 | looks down with one eye, hold 4 frames | 0 |
| 0.42 | 58/20/0, slides back 10 | -1 | 52/36/0 | 0.8 f+36 u-46 | 0.1/10/-20 | flat, 46 apart | 38/0 | open | 0.4 |
| 0.5 | 58/28/0, back 14 | -2 | 52/48/0 | 1 f+45 u-67 | – | – | 48/0 | shut | 0, touches |
| 0.58 | 58/25/0 | – | 52/42/0 | u-57 | – | – | 42/8 | open | 0.4 |
| 0.67, 0.83 | dab again, each 8 units further forward or to one side | | | | | | wag -8, +8 | | |
| 0.9 | held down, 3 frames | | 52/48/6 | u-67 | | | 48/0 | half | 0.15 |
| 1.15 | 50/-8/0 | +1 | 36/-24/0 | 0.9 u+8 | fold | – | 5/0 | shut, happy | 0.5, then 0.1, 0.3, 0 |
| 1.35 | a gulp: neck 0.9 to 0.5 with a small breast bulge | | 24/-4/0 | | | | wag | happy | 0 |
| 1.7 | STAND | | | | | | | | |

Down in 2 frames, up in 2, one frame of contact. The feet never move. Tail up while the head is down is the seesaw that shows the weight.

### 3.8 Handled by the player

**held (dragged)**, in 0.17 s, loop 0.5 s, 5 + 12 frames. *"Oh! ...oh, all right."* It hangs under the pointer. Body yaw 15.

| t | Body | Head | Neck | Wings | Feet | Tail | Eyes | Beak |
|---|---|---|---|---|---|---|---|---|
| 0.08 | 15/-10/0, body 6% longer | 8/-10/0 | 0.9 u+10 | 1/80/0 | dangle 14 below, splayed | -30/0 | wide | 0.6 |
| 0.17 | 15/-4/0 | 8/8/0 | 0.5 | 0.5/45/0 | dangle | -20/0 | wide, looks down | 0.2 |
| loop | 15/-4/+/-5 | 8/6/-/+3 | 0.5 | 0.45/40 +/-8, L and R opposed | **paddles**: alternate, +16 to -16, webs open going back, folded coming forward | -20/+/-12 | open, calm after 2 loops | 0 |

Paddling the air is the duck's own answer to having no floor. Drag lag is best done in code: tilt the picture up to 14 degrees behind the pointer's speed on a spring. Without that, held looks pasted on.

**thrown and sliding**, loop 0.25 s, 2 + 6 frames. *A fluffy cannonball that has regretted this.* The game spins the picture, so draw one compact pose that reads at every angle. Body yaw 10, pitch 0; head 4/-6, neck 0.3; wings 1/90, beating +/-20 at 8 Hz out of step; feet spread 64 apart, webs fully open, kicking +/-6; tail fanned 20; eyes wide (tight above about 900 px/s); beak 0.7; tuft +40 backwards; fluff 0.3. Keep it within 12% of a circle or the spin wobbles.

**landing**, 0.7 s, 11 frames. *Bounces on its tummy, sits up, blinks.* Starts when the spin comes upright.

| t | Body | H% | Head | Neck | Wings | Feet | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|
| 0 | 20/-10/0 | +6 | 10/6/0 | 0.5 | 1/100/-10 | reach down and forward, 64 apart | 25/0 | wide |
| 0.08 | 24/14/0, squash 12% | -9 | 14/16/0 | 0 u-38 | 0.9/60/0 | shoot out in front | -5/0 | tight |
| 0.21 | 30/0/0 | +3, off the floor | 18/-6/0 | 0.6 u+8 | 0.8/80/0 | dangling | 15/0 | wide |
| 0.33 | 36/6/4 | -7 | 20/8/0 | 0.1 u-26 | 0.4/30/0 | flat, 54 apart | 0/0 | shut |
| 0.5 | 42/-2/-3 | +0.5 | 22/-4/0 | 0.5 | 0.1/8/0 | flat | 20/18 | blink |
| 0.7 | STAND, or straight into dizzy from 0.5 | | | | | | | |

A very gentle drop (no throw) skips the bounce: 0, 0.33, 0.5.

**dizzy**, 2.4–3.2 s, 22 frames. *The room is going round.* Body yaw 18. The game draws the stars.

In 0.25 s: feet 60 apart, wings 0.5/35 for balance, H -2, neck 0.5. Loop 1.0 s, 12 frames: the head centre goes round a 16-unit wide, 7-unit deep circle; head roll 16 sin, pitch 8 cos; body roll follows a **quarter turn later**, 10 degrees; every half turn one foot steps out 12 units to catch it, L then R. Eyes: half, lids at different heights, pupils circling 5 units the other way. Do not flick open and shut. Beak 0.2. Tuft trails 25. Last 0.7 s: circle shrinks to nothing, a pause of 4 frames with eyes shut, a snap head shake (one 4-frame cycle, +/-24), eyes wide, wings fold, wag, STAND.

**tickle**, 1.6–2.2 s and on, 4 + 8 + 6 frames. *Helpless giggling.* Any rest; goes to body yaw 12.

- In, 0.17 s: jolt. Neck 0.1 u-22, wings clamp shut (fold, 4 units closer in), feet together, eyes tight, beak 0.5.
- Loop 0.33 s, 8 frames: body roll +/-11 at 3 Hz with a sideways bend; head roll the other way +/-14 and tucking down onto the side being rubbed; one wing at a time flips 0.7/60 as that side opens; the opposite foot kicks 16 up; tail wag +/-28; beak 0.5 to 1 twice a loop; body bounces 2% twice a loop; fluff 0.3. Eyes happy.
- Out, 0.5 s: flops into SIT pose, chest heaving twice (4% each), eyes open sparkling, wag. It ends in SIT.

**climb**, loop, 12 frames. *Scrambling up with its toenails, as ducklings do in a nest hole.* Drawn upright on the wall rather than as a turned walk. Described for the wall at screen left, belly to it.

Body axis vertical, breast 12 units off the wall; body yaw 125, so we see its back, near wing and the side of the face; head yaw 105, pitch -28, looking up; neck 0.7. Wings 0.5/40 pressed flat to the wall, the near one patting with each pull. Feet on the wall below it, webs wide, claws in: one is planted for 7 of 12 frames while the other reaches 34 up past it. Two pulls a cycle, which matches the game's climbing surge: reach slow, haul quick. On the haul the body closes 6 on the wall, the head nods 8, the tail presses the wall as a prop (-40), roll swaps +/-8. Tuft hangs away from the wall. Eyes open and determined; every third cycle a foot slips 10 and catches (2 extra frames, wide eyes), if there is budget.

The game turns the walk picture by 90 degrees and turns the head back; with this clip it must not. Going down it backs down tail-first: play the loop in reverse with the head at yaw 60, pitch +15, looking over its shoulder (needs its own 12 frames; first version may simply reverse).

### 3.9 Bond and perks

**hello**, 1.5 s, 13 (hop) + 9 frames. *"It's you!"* Body yaw 12, face to the viewer. 0.12 s: neck shoots up to 1, eyes wide, freeze 3 frames. Then J9 with happy eyes (25 px). After landing, two quick bows, 0.21 s each: head pitch +22, u-16, then -10, u+6; beak 0.6 on each up as a peep; wings 0.3/25; tail wagging throughout +/-22 at 5 Hz. Finish looking at the pointer. Head pumping between friendly ducks is only loosely sourced, but it reads as a greeting to people at once.

**celebrate**, 1.6 s, 8 more frames on top of J9. *Hooray!* Crouch held longer: 0.29 s, H -6, wings swept back 50, eyes tight, quivering. The game shoots the confetti as it leaves the ground. On the way up wings 1/100; at the top (0.17 s) a star: wings 1/75, feet 70 apart, neck 0.8, beak 1, happy eyes, looking straight out. Falls on fluttering wings (the 4-frame flap from groom). Land, rebound, two excited stamps L R (foot up 14, roll +/-8), wag. STAND. Air time is 0.58 s.

**dance**, 3–5 s, 4 + 24 + 4 frames. *A proper little duck bop.* Body yaw 14. The beat is half a second; headphones on. One bar is 2 s: 24 drawings, held on twos where the pose sits.

| Beat | Body roll, shift | H% | Head | Wings | Feet | Tail |
|---|---|---|---|---|---|---|
| 1 | +12, +14 | -3 on the beat, +1 between | 10/6/-10, chin forward f+12 | L 0.6/50, R 0.2/15 | weight on L, R toe taps up 12 | -20 |
| 2 | -12, -14 | same | the same, mirrored | swapped | swapped | +20 |
| 3 | +12, +14, twice as fast double bob | -3, 0, -3 | 10/-10/-14, happy | both 0.7/70, elbows flap twice | L | -20, 20 |
| 4 | turns: body yaw 14 to -110, showing its rump, and back during beat 1 | 0 | stays on you, yaw -15 | tight | two patter steps | **shakes** +/-30, twice |

Dips land **on** the beat, 2 frames down, slow up. Head arrives 2 frames after the hips. Eyes happy on 1–3, open on 4 to look at you over its shoulder. Beak shut but for a peep on 4.

**fly**, 3.5–5 s, 7 + 12 + 8 frames. *A bumblebee: it shouldn't work, but it does.* Body yaw 40, head 20.

- Take-off 0.6 s: looks up (head pitch -18, 0.12 s), crouch as J9 but with three practice flaps in the crouch, then up on hard flaps, feet still running for 0.3 s.
- Loop: body pitch -22, so it hangs under its shoulders; neck 0.6; feet dangle 10 below and paddle slowly; wings the 4-frame flap at 6 Hz, 1/100/-15 to 1/20/+15; body rises 5 units on each downstroke, head 2. The game adds the slow bob. Every second or so roll +/-8 and look the other way. Eyes wide and thrilled, beak 0.2. Tuft +20.
- Down 0.6 s: flaps slow, feet reach 60 apart, then `landing` from 0.33.

The flap in the air must be faster and larger than the groom's or it will read as stretching. If 6 Hz strobes at 24 fps, draw the downstroke with a filled fan shape for one frame.

### 3.10 Pair halves

The partner stands on the side the duckling faces. "Partner" yaw means 70 for the head: near profile, still one good eye. **It never touches with the beak at less than 10 units' gap unless the partner's chat agrees the spot.**

**sniff.** *As the one who walks over:* 1.3 s, 10 frames, from STAND. Head low and forward in two cautious steps (f+16, hold, f+34, pitch 14, u-20), body yaw 62, pitch 14, back foot lifted ready to flee, tail 30. Three tiny beak dabs. Then a jump back of 14 units with neck 0.8, eyes wide, tuft -25, and a head tilt of 24. *As the one sniffed:* body leans back, pitch -16, head yaw 70, pitch 10, neck 0.1, eyes wide following the nose; blink; 6 frames.

**stare_contest**, 2–4 s, 12 frames. From STAND: body yaw 66, head 62, pitch 8, leaning in over 0.6 s (f+22), neck 0.8, half eyes narrowed, wings 0.15 held out like elbows. Hold. A tremble builds in the last second and fluff climbs to 0.6. Loser: the `ear_flick` twitch, blinks, looks away. Winner: chest out (pitch -14, neck 0.9), one wag.

**play_bow**, 1.9 s, 10 frames plus J9. *"Chase me."* Body yaw 62. Front down: pitch 30, head f+26 u-48, pitch -8, so it looks **up at the partner**, not at the floor (that is what separates it from pecking); rump high, tail 45 and wagging fast; wings 0.5/45/-20. Quick bob up and down again at 0.7. Hold with a wag loop. At 85% of the scene the first one hops: J9 hop.

**mutual_groom**, 3.4 s. Side by side at 58 px, about 172 units between centres. Use the preen's short version for one, and for the other: body yaw 62, head 66, pitch 18, f+24: nibbling the air by the partner's cheek with the nibble cycle, eyes shut (8 frames). The one being preened tips its head towards it (roll 20), eyes shut, fluff 0.5. Swap at half time if budget allows.

**sit_together**, 4–7 s. J1, then two shuffles sideways towards the partner (roll +/-8, 10 units each), LOAF, and lean: roll 9 towards the partner, head roll 14, resting. Gap is 56 px (166 units) and a head is 144 wide, so each has to give 11 units plus the lean to touch. Nap it if the scene is over 5 s, but with the LOAF face, not the tuck: turning away from a friend reads as sulking. 10 frames.

**bump**, 0.7 s, 6 frames plus J9. Walk frame, then in 1 frame: body stops, pitch -18, head carries on forward f+16 and squashes 6%, eyes tight. Recoil 20 units, wings 0.8/70, one foot up; sits back on its rump at H -8 for 5 frames, wide eyes, tuft -30; small head shake; J2 up; TURN. The hop is today's; if it stays, put it on the recoil.

**splash_play** (with the otter), 2.6 s, 24 frames. *Bath time.* Needs a shallow puddle and drops, agreed with the otter's chat; without water on screen it can't read.

| t | Body | H% | Head | Neck | Wings | Tail | Eyes |
|---|---|---|---|---|---|---|---|
| 0.25 | 45/8/0 | -5 | 30/6/0 | 0.2 | 0.3/25/0 | 10/0 | happy, fluff 0.6 |
| 0.46 | 45/28/0 | -5 | 36/46/0 | 1 f+45 u-66 | 0.5/40/-20 | 40/0 | tight |
| 0.67, in 3 frames, water arcs over its back | 45/-20/0 | -6 | 20/-30/0 | 0.8 f-16 u+4 | 0.7/70/-35, cupped | 45/0 | tight, beak 0.4 |
| 0.67–1.2 | body roll +/-10, wings beat the water in turn at 6 Hz | -6 | 20/-6/0 | 0.4 | 1/20 to 1/60 | wag +/-20 | happy |
| repeat once from 0.46, bigger | | | | | | | |
| 2.1 | shake_off from 0.29, with drops; STAND by 2.9 | | | | | | |

**panda_snuggle**, 3–5 s, 12 frames. The panda is far bigger: let the duckling be the one that burrows. Walks in to the last step, J1, turns its cheek (head roll 22 towards it, yaw 55), pushes twice (f+14, slow, with a wriggle of the rump), sinks to LOAF height, eyes happy then shut, fluff 0.5. At the end it opens one eye, checks the panda, shuts it. Touch point: its cheek 100 units up against the panda's side.

### 3.11 Clothes

- Hats: head roll never passes 40 or pitch 48, so the crown stays in the picture. In peck and the bow the crown faces the viewer: hats need a top view there.
- Face items: at head yaw past 55 only one lens shows. Keep holds under that.
- Neck items sit in the crease between head and body, which moves most in NAP, preen and peck. In NAP hide them under the head.
- Aviator cap, headphones and hoods hide the tuft, so no move may rely on the tuft alone.

---

## 4. Joins, pose names, budget

### Who leaves from where

| Rest | Moves |
|---|---|
| **SIT** | sit_and_look, look_at_cursor, listen, ear_flick, yawn, sneeze, wake_up, nap, tickle (ends here) |
| **STAND** | preen, groom, stretch, scratch, shake_off, peck_ground, hello, celebrate, dance, fly, dizzy, all pair scenes |
| **NAP** | only J5 |

The game sits it down after every act today. Instead: after a STAND move, stay in STAND, then walk or J1. If a STAND move is picked while it sits, play J2 first (0.5 s), which also serves as its anticipation.

Any rest may be interrupted by `held` (5 frames, a startle, so it can start from anything: the first drawing is a big change on purpose, and that is the one honest jump in the set). `tickle` and `bump` in have the same excuse: 2–3 frames from the nearest rest.

### Shared pieces

| Piece | Used by |
|---|---|
| J1, J2 | Every change between SIT and STAND, bump, sit_together, panda_snuggle, after a nap |
| J9 HOP: crouch, push, air, land, rebound | hello, celebrate, play_bow, bump, fly (take-off) |
| Landing from 0.33 | hop, throw, fly, drop |
| Tail wag (4 frames of tail only; a separate layer if the kit allows) | The end of nearly everything |
| 4-frame flap | groom, celebrate, fly, splash |
| 4-frame head shake | wake_up, dizzy, scratch, bump |
| Nibble cycle | preen, mutual_groom, sniff |
| Bow, front down | peck_ground, play_bow, splash_play (same body, different head) |
| Head turned back over the near side | preen, J4, NAP |

### Pose names

Rests: `STAND`, `SIT`, `LOAF`, `NAP`.
Walk: `WALK_0` to `WALK_11`, in views `side`, `q_front`, `q_back`, `front`, `back`.
Joins: `PLUMP`, `WRIGGLE_L`, `WRIGGLE_R`, `RUMP_UP`, `SINK`, `HEAD_LIFT_BACK`, `NUZZLE`, `TURN_MID`.
Hop: `CROUCH`, `PUSH`, `RISE`, `TOP`, `REACH`, `LAND`, `REBOUND`.
Looking: `LOOK_AHEAD`, `LOOK_BEHIND`, `LOOK_DOWN`, `LOOK_UP_ONE_EYE`, `LOOK_CROSS`, `TILT_L`, `TILT_R`, `ALERT`.
Small: `YAWN_IN`, `YAWN_FULL`, `SNEEZE_WIND`, `SNEEZE_OUT`, `SNEEZE_STARTLED`.
Care: `GLAND`, `WING_NIB_TOP`, `WING_NIB_DRAW`, `PUFF`, `TALL_FLAP_UP`, `TALL_FLAP_DOWN`, `STRETCH_SIDE`, `STRETCH_WINGS`, `SCRATCH_UP`, `SCRATCH_WOBBLE`, `SHAKE_L`, `SHAKE_R`, `SPOT`, `PECK_DOWN`, `PECK_UP`, `SWALLOW`.
Handled: `HELD_STARTLE`, `HELD_PADDLE`, `THROWN`, `BELLY_BOUNCE`, `DIZZY_1` to `DIZZY_4`, `GIGGLE_L`, `GIGGLE_R`, `CLIMB_REACH`, `CLIMB_HAUL`.
Perks: `STAR`, `BOP_L`, `BOP_R`, `RUMP_SHAKE`, `HOVER`.
Pairs: `SNIFF_IN`, `SNIFFED`, `STARE`, `BOW`, `LEAN`, `BUMPED`, `BATH_DUNK`, `BATH_THROW`.

### Frame budget

| Group | Unique frames |
|---|---|
| Walk: side, three-quarter front and back | 36 (+24 for front and back) |
| Rests: SIT 8, LOAF 8, NAP 10, wag 4, eye patches | 30 |
| Joins J1–J8 | 89 |
| J9 hop | 13 |
| Looking and small | 70 |
| Care: preen 34, groom 24, stretch 30, scratch 16, shake 18, peck 17 | 139 |
| Handled: held 17, thrown 8, landing 11, dizzy 22, tickle 18, climb 12 | 88 |
| Perks: hello 9, celebrate 8, dance 32, fly 27 | 76 |
| Pairs: sniff 16, stare 12, bow 10, mutual 8, together 10, bump 6, splash 24, panda 12 | 98 |
| **Total** | **about 640** |

A rough size, for planning only: drawn at twice real size and trimmed, a frame is about 150 x 175 px, or 105 KB unpacked, so 640 frames is about 65 MB for each version on screen. That is too much to hold at once. In order: load clips when first needed and drop them after; keep only walk, rests, joins and hop loaded (about 170 frames, 18 MB); load perk clips only with the item on. If cuts are needed, take the preen's gland stage (14), the dance's fourth beat (8) and the dizzy steps (6) first. Never cut a crouch or a hold.

### What the game will need (not part of this phase)

- Hops wait for the push frame before launching.
- Clips have in, loop and out parts, so random lengths stretch the loop.
- Stretch, preen and peck get longer than `behaviours.gd` allows today.
- The walk's cycle becomes 22 px. The turn plays before the picture is mirrored.
- Climb uses its own upright picture. Held gets a tilt from the pointer's speed.

### Check by eye first

The three likeliest to fail a cold viewer: **NAP** (may read as looking behind), **preen at the gland** (may read as biting its tail) and **stretch stage one** (may read as slipping over). Draw one still of each at 83 px and show it to someone before animating.
