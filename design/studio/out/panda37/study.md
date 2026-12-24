# Panda movement study (3.7)

What the panda does, how the real animal does it, and the numbers to animate from.
[S1] and so on are sources, listed at the end of part 1. Anything marked *inference* is ours.

## 0. Units and shorthand (used in every table)

**H** = the sitting panda's height, ears included, today: 208 art units = **103 px** at zoom 1
(0.495 px per art unit). The "about 88 px" in the plan is the cast in general; the panda is the biggest.

| Mark | Meaning |
|---|---|
| `Y` | body yaw: 0 faces you, 45 three-quarter, 90 side-on facing screen-left, 180 away. Drawn facing left; the game mirrors it. |
| `CH` | height of the body ball's centre above the floor, in H |
| `P` | body pitch: 0 on all fours, +72 sitting slumped, +90 bolt upright, 180 flat on its back. Minus = nose down (a forward roll runs +72 to -288). |
| `R` | body roll: + leans to **its own** left. Facing screen-left, its left is the near side. Facing you, its left is screen-right. |
| `C` | spine curl, total over the back: + rounds it, - hollows it |
| `T N K` | head on neck: turn (+ to its own left), nod (+ up, - chin down), tilt (+ left ear to left shoulder). The face's direction on screen is `Y - T`. |
| `FL FR HL HR` | paws: front/hind, left/right. Positions are in H: `up` from floor, `out` from the midline, `fwd` ahead of the shoulder or hip. |
| `E` | ears: 0 as drawn, + pricked forward, - folded back. `EL` `ER` if they differ. |
| `eyes` | 1 open, 0 shut; "happy" = shut, curved up; pupils in px |
| `M` | mouth open, 0 to 1 |
| `Sq` | squash: height x Sq, width x 1/sqrt(Sq) both ways, volume kept |
| `A` | height off the floor in px; owned by the game (1800 px/s^2 gravity), **not** drawn into the frame |

Keys ease in and out unless a note says otherwise. "hold" means a moving hold: 1-2 degrees of drift, never frozen.

**Three rest poses. Every move starts and ends on one of them exactly.**

| Rest | Y | CH | P | C | Head centre | Head | Paws |
|---|---|---|---|---|---|---|---|
| **S** sit | 0 | 0.26 | +72 | 35 | 0.67 up | T0 N0 K0 | front: on the tummy sides, 0.17 up, 0.25 out, limp; hind: soles to you, 0.10 up, 0.21 out, toes up and 20 out |
| **W** stand | 90 | 0.30 | 0 | 8 | 0.56 up, 0.32 ahead | T+50 N-4 K0 | all flat, front toes in 20, hind in 8 |
| **N** nap | 90 | 0.24 | 0 | 12 | 0.42 up, 0.37 ahead | T+50 N-6 K0 | front: forward under the chin; hind: out behind, soles up |

## 1. The animal

What makes a panda a panda in motion, most important first:

1. **The rolling walk.** Both legs on one side move nearly together, the toes turn in, the head hangs low; zoos call it rolling, ambling or waddling, with a longer stride than other bears [S1]. Because one side's two feet carry it while the other side's swing, the whole barrel tips over the planted side. That tip *is* the walk. (The cause is our inference; it follows from the footfall timing.)
2. **Slow, and always on its feet.** No panda footfall timings were readable to us. Grizzlies are the stand-in: a lateral-sequence walk (hind, then the fore on the same side), stride time 1.7 - 0.45v s, each foot down for a share 0.76 - 0.12v of the stride (v in m/s), and 54-60% of the weight on the front legs [S2]. At a panda's stroll that is a foot down for about two thirds of the time. Bears skip the trot; they walk faster instead [S2, S3].
3. **Flat front feet.** The palm goes right down, and the false thumb is a weight-bearing pad under it [S4]. The hind foot is nearly flat too [S5]. So: flat, silent, heavy pats. No tiptoe, no springy ankle.
4. **Big front, short legs.** Barrel body, heavy shoulders and forelegs, legs short even for a bear, big round head [S5]. The researchers who filmed climbing cubs call the head the heaviest limb [S6]. The head leads and the body follows it.
5. **It sits like a person on the floor**, upright on its bottom with hind legs forward, which frees the front paws [S7]. The back slumps in a C (*inference*, from the look and the short lower back [S8]). It gets down by dropping its rump and rocking back; it gets up by rocking forward onto its front paws (*inference*).
6. **Eating.** Seated; hooks the stem to its mouth with a curved paw, pinches it against the false thumb, bites, and twists the paws to tear [S4]. It crunches in short bouts, chomp and swallow, rather than chewing on and on [S9].
7. **It falls over and doesn't mind.** Cubs roll, tumble, somersault and twist in play [S1]. A two-year-old's somersaults were a zoo news item [S10]; thick woolly fur cushions a cub's tumbles [S11]. It ends in a heap, not on its feet (*inference*).
8. **Sleep:** on its side, back or belly, sprawled or curled [S7]. A cub often slept on its back [S12].
9. **Climbing:** slow, 0.1-0.2 body lengths a second. The head swings side to side at about 0.4 Hz, and good climbers swing it twice as far [S13]; they press the head to the trunk as a spare limb while a paw is off [S6]. **Coming down:** rump first, as black bears do [S14]. We found no source for giant pandas; keep it, since the game already backs them down.
10. **Startled:** it rarely runs but will dash off [S1]. In the famous clip the cub's sneeze is one violent whole-body snap and the mother jolts, then sits a few seconds before going back to eating [S15]. A second cub blinked, went still, threw its head back, then sneezed [S16]. That is the shape to copy: long still wind-up, tiny explosion, long blank stare.
11. **Shy** is head turned away and dropped, at its strongest with the paws over the eye patches [S1]. Useful for losing a staring contest.
12. **Grooming** is scratching and licking [S17]. No source describes how a paw wash looks; ours is a cartoon.

**At 103 px:** toe angle, wrist and shoulder blade are 1-3 px. What reads is the tip of the barrel, the head's lag, the black limbs against white, and the two pink soles. Spend the motion there.

**Scale check (*inference*):** if H is a 60 cm cub, real gravity is about 1700 px/s^2; the game uses 1800. Real timing looks right. Do not slow the falls down to look heavy. Heavy is a long wind-up, a low jump and a long settle.

Sources:
[S1] San Diego Zoo Wildlife Alliance, behaviour: https://ielc.libguides.com/sdzg/factsheets/giantpanda/behavior
[S2] Shine, thesis on bear locomotion (grizzly gaits and forces): https://objects.lib.uidaho.edu/etd/pdf/Shine_idaho_0089E_10943.pdf
[S3] Shine et al. 2017, J Exp Biol 220:1322: https://sites.usc.edu/mcgowanlab/files/2023/02/JEB_Shine_GB_IDA_2017.pdf
[S4] Wang et al. 2022, Sci Rep, the false thumb: https://pmc.ncbi.nlm.nih.gov/articles/PMC9246853/
[S5] San Diego Zoo, characteristics: https://ielc.libguides.com/sdzg/factsheets/giantpanda/characteristics
[S6] IFLScience on the Georgia Tech and Chengdu climbing study: https://www.iflscience.com/why-are-some-pandas-great-at-climbing-trees-and-others-are-just-not-54635 (the head pressed alternately to each side: Science News, search summary only, page not opened: https://www.sciencenews.org/article/how-pandas-use-their-heads-extra-limb-climbing)
[S7] Smithsonian's National Zoo: https://nationalzoo.si.edu/animals/giant-panda
[S8] Russo and Williams, lumbar spine (search summary only): https://researchconnect.stonybrook.edu/en/publications/giant-pandas-carnivora-ailuropoda-melanoleuca-and-living-hominoid/
[S9] Skull study of both pandas (from a search summary; the exact paper was not opened, so treat as weak)
[S10] https://nationalzoo.si.edu/animals/news/pandastory-xiao-qi-ji-roll
[S11] https://nationalzoo.si.edu/animals/news/pandastory-tumbles-and-toys
[S12] https://nationalzoo.si.edu/node/15849
[S13] Climbing cubs, SICB abstracts: https://sicb.org/?p=43669 and https://sicb.org/abstracts/panda-cub-climbing-for-conservation/
[S14] National Park Service, black bears: https://www.nps.gov/articles/black-bears.htm (search summary only; one other site disputes it)
[S15] https://abcnews.go.com/blogs/headlines/2012/11/animals-theyre-just-like-us-sneezing-edition (search summary only)
[S16] https://mustsharenews.com/panda-cub-sneeze/
[S17] Zoo ethogram, Animals 2023: https://mdpi.com/2076-2615/13/15/2401 (search summary only)

### Build numbers the poses depend on

Measured from today's art (`panda_rig.py`, option 1), in H:

| Part | Size | Where |
|---|---|---|
| Head | ellipse 0.69 wide, 0.58 tall; make it 0.58 deep | centre always **0.41 from the body's centre**: straight up in S, 39 above level in W (today 45; the walk carries it lower), 26 above level in N. Today's three drawings all agree on 0.41. |
| Body | front 0.67 wide, 0.52 tall; side 0.71 long, 0.49 deep | an egg, 0.71 x 0.52 x 0.67, fits both |
| Ears | radius 0.09 | 0.28 either side of the head's middle, 0.22 above it, on the skull's top corners |
| Eye patches | 0.16 x 0.23, tilted 35, outer end low | 0.14 either side of the middle |
| Sole | 0.23 wide, 0.20 tall; pink pad 0.11 | |
| Tail | radius 0.05 | 0.35 behind the body centre, 0.12 above it |
| Legs | 0.06 of leg shows today | **raise the belly to 0.09 off the floor** and in W only let the body sag longer and shallower, 0.76 long and 0.42 deep, its back at the same height; otherwise no walk can read |

Joint ranges that every pose here stays inside:

| Joint | Range |
|---|---|
| Neck | T +-70, N +25 to -60 (chin on chest), K +-30. The centre distance may shorten 0.41 to 0.34 in a tuck; never lengthen past 0.43. |
| Spine | C -20 to +110 (ball), side bend +-15, twist shoulders against hips +-25 |
| Shoulder | fore-aft +75 to -40, out 0 to 100 (arms overhead: 150 up in S), in to 30 across the chest (paws meet at the face) |
| Elbow | 10 to 120 bend. Paw reach from shoulder: 0.12 to 0.33. |
| Wrist | +-50; toes in 20 at rest, 35 most |
| Hip | fore-aft +95 (sitting) to -45 (sprawled), out to 50 |
| Knee | 15 to 110. Hind reach from hip: 0.10 to 0.26. |

No joint may turn more than 30 degrees between frames: 600 degrees/s at 20 fps, 750 at 25.

## 2. Everything it does

"Now" is today's code. Frames = proposed seconds x fps. `in/loop/out` clips give three lengths.

| Move | Now | Proposed | fps | Frames | Starts, ends |
|---|---|---|---|---|---|
| Sit (rest loop) | breath 3.4 s; blinks each 2.5-6 s | 3.4 loop | 10 | 34 | S |
| Walk | 16 px, 0.55-0.8 s a cycle, 20-30 px/s | **30 px, 1.2 s a cycle at 25 px/s**, loop | 20 | 24 | W-phase 0 |
| Get up and go | cut | 1.4 | 20 | 28 | S to walk phase 0 |
| Stop and sit | eases 0.25 s, cut | 1.5 | 20 | 30 | walk phase 0 to S |
| Turn round | mirror flip | 1.5 | 20 | 30 | walk phase 0 to walk phase 0, mirrored |
| Nap | 8-16 s | 1.9 / 4.6 / 1.6 | 20/10/20 | 38+46+32 | S, N, S |
| Wake up | 0.6-0.9 | 1.4 | 20 | 28 | S |
| Stretch | 1.6-2.0 | 2.8 | 20 | 56 | S, S |
| Yawn | 0.9-1.2 | 2.2 | 20 | 44 | S |
| Sit and look | 2.0-4.0 | 3.4 | 15 | 51 | S |
| Look at cursor | 1.5-2.5 | 0.35 / hold / 0.4 | 20 | see 3.10 | S |
| Groom | 3.2-3.6 | 0.6 / 1.0 x2 / 0.7 | 20 | 46 | S |
| Ear flick | 0.35-0.45 | 0.5 | 20 | 10 | S |
| Sneeze | 0.6-0.8 | 2.0 | 25 | 50 | S |
| Shake off | 0.7-1.0 | 1.5 | 25 | 38 | S |
| Listen | 1.0-1.6 | 1.8 | 20 | 36 | S |
| Panda roll | 1.6-2.2 | 3.0 | 20 | 60 | S |
| Picked up, dragged, put down | sits rigid in the air | 0.4 / 2.0 / 0.7 | 25/15/20 | 10+30+14 | any, H-pose, S |
| Thrown or sliding | sits rigid, sprite spun 3-16 rad/s | 0.24 / 0.64 | 25 | 6+16 | hang, ball |
| Landing | cut upright | 0.9 | 20 | 18 | ball to S |
| Dizzy (after one full turn) | 2.4-3.2 | 3.0 | 20 | 60 | landing to S |
| Climb up, climb down | the walk turned 90 | 2.4 loop each | 15 | 36+36 | wall pose |
| Corners: floor to wall, wall to ledge, ledge to wall, wall to floor | cut | 1.0, 1.4, 1.4, 1.0 | 20 | 96 | |
| Hop | 49 px, 0.47 s | 24 px, 0.90 in all | 25 | 23 | S |
| Hello | 1.2-1.5, 25 px hop | 1.8 | 20 | 36 | S |
| Tickle | 1.6-2.2, longer while rubbed | 0.3 / 1.2 / 0.7 | 25 | 55 | S |
| Celebrate (confetti crown) | 1.4-1.8, up to 60 px | 2.0 | 20 | 40 | S |
| Dance (disco headphones) | 3.0-5.0 | 0.5 / 2.0 / 0.5 | 20 | 60 | S |
| Fly (aviator cap) | 3.5-5.0, 46 px up | 1.1 / 2.0 / 1.3 | 20 | 88 | S |
| Bow (scene) | the stretch | 2.2 | 20 | 44 | S |
| Snuggle (scene) | the groom, 3-5 s | 3.4 / 4.0 / 1.6 | 20/12/20 | 148 | S |

About 1,500 frames. If memory needs cutting, cut in this order: groom's second mirrored loop, corners, climb down (play up in reverse), then 15 fps for the slow holds.

**What it does today that the list above hides**

- **A click pops it.** It vanishes in particles and never hops. `poke()` hops only for a bump into another critter and at the end of a play bow it started. "Hop when clicked" is a hop when bumped.
- **There is no fall.** Let go and it stays where it was put. Throw it and it slides flat over the desktop, bouncing off all four screen edges, spinning, until it is under 30 px/s; over 3000 px/s it leaves the screen. Nothing drops to a floor. "Falling" is the thrown loop; "landing" is `_settle()`.
- Only edge-walking pandas climb. The game turns the rig 90 degrees onto the wall and mirrors it so its head is always up: down is rump first. The top is walked upright on a ledge.
- The snuggle, today, is the panda walking over and both critters washing.

**Its scenes:** sniff, stare contest, play bow, mutual groom, sit together (all with anyone), bump (with anyone), panda snuggle (its own), and the dragon's campfire on the 3.6 line. In bump and in the any-pair scenes it may be the one that walks over or the one waiting.

## 3. Specs

### 3.1 Sit: the rest loop (S, 3.4 s, 10 fps, loop)

Weight on the bottom and the backs of the thighs; the legs carry nothing.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | CH .260, C 35, Sq 1.00 | N0 | rest | eyes 1 |
| 1.4 | belly out .012, chest up .012 | up .010, N+1 (0.15 behind the chest) | front paws carried out .006 | |
| 1.7 | top of breath, small hold | | | |
| 3.4 | as 0 | | | |

Add separately in the game: blink 0.15 s; every 4-10 s one toe-wiggle (toes fan 12, 0.4 s, one foot); weight shift R +-3 over 0.8 s with K the other way 2.

### 3.2 Walk (side, loop, 24 frames)

Camera: side, face turned to you (T+50, so the face is at 40). Speed is locked to distance: one cycle = 30 px = 0.29 H, so 1.25 px a frame.

Phase `f` runs 0 to 1. Left is the near side.

| Foot | Down | Off |
|---|---|---|
| HL | 0.00 - 0.68 | 0.68 - 1.00 |
| FL | 0.18 - 0.86 | 0.86 - 1.18 |
| HR | 0.50 - 1.18 | 0.18 - 0.50 |
| FR | 0.68 - 1.36 | 0.36 - 0.68 |

Three feet are down most of the time. **Only the near pair carries it at 0.36-0.50, only the far pair at 0.86-1.00: those are the two tips of the waddle.**

| What | Value |
|---|---|
| Foot against its hip or shoulder, planted | +.098 to -.098, straight line, dead flat |
| Foot in the air | leaves heel first, highest at 40% of the swing: front .055, hind .035; eases in and *drops* the last .015 |
| Front paw path | swings inward .03 then out; toes in 20; lands on the outer edge, flat 2 frames later |
| CH | .300 + .012 cos(4pi(f - .43)): lowest as each front paw lands, highest over the two-foot tips |
| R | +5 cos(2pi(f - .43)): over the near side at .43, the far side at .93 |
| Shoulders, near side forward | 6 cos(2pi(f - .18)); hips 6 cos(2pi f) |
| Near shoulder hump | rises .015 at f .52 |
| Head N | -4, dipping 3 more at f .28 and .78 (a tenth of a cycle after each front paw) |
| Head K | -.6 x R, a tenth of a cycle late; T +50 +- 4 with the shoulders |
| Ears | +-4, .06 cycle behind the head. Belly sags .010, .12 cycle behind CH. Tail +-6. |
| Eyes | pupils 3 px towards where it is going; blink allowed |

Eight poses to block first: f 0 near hind lands; .18 near front lands, body lowest; .30 far hind passing; .43 tipped on the near side, highest; .50 far hind lands; .68 far front lands, lowest; .80 near hind passing; .93 tipped to the far side.

**Other views, same phases.** Towards you (Y 10): R becomes 7 and the body shifts .03 side to side over the planted feet; the front paws land on the midline, almost crossing. Away (Y 170): the bottom rolls against the shoulders, tail centred. Three-quarter (Y 45): R 6.

### 3.3 Get up and go (S to walk, 1.4 s, 20 fps)

Weight: bottom, then front paws, then all four. Y goes 0 to 90 as it tips.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | S | S | |
| .20 | P+80, C 28: rocks back first | N+4, T-25 (looks where it will go) | front lift .05; soles rise .03 | E+6 |
| .50 | Y 40, CH .27, P+38, C 45: falls forward | N-10 | FR down flat .22 fwd, FL reaching; hind knees fold in | eyes .8 |
| .65 | Y 55, P+18, Sq .95 | N-14, .08 s late | FL lands: soft double pat, .10 apart | blink |
| .95 | Y 75, CH .29, **P-12**: bottom goes up before the front | N-8, T+35 | hind feet push flat, one then the other | |
| 1.20 | W, CH .31, overshoots P-4 | N-2, T+50 | HL unloads | |
| 1.40 | walk f 0, half stride | walk | walk | E 0 |

The game may start moving it from 1.1 s.

### 3.4 Stop and sit (walk f 0 to S, 1.5 s, 20 fps)

Wait for f 0 to start: `_settled()` exists for this. The stop is a brake: the head carries on after the feet.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | walk f 0 | walk | walk | |
| .25 | CH .29, P-5, slides .02 on over planted front paws | N-10, carries forward .02 | front pair square and braced | |
| .45 | P 0, R0 | N-2, comes back | hind pair steps under, .06 fwd | E+4 |
| .75 | Y 60, CH .27, P+28: rump sinks | T+40, N+2 | front paws stay planted, arms straight | |
| .90 | Y 35, CH .235, P+45, **Sq .90: bottom hits** | drops .02, .05 s after | hind legs shoot out forward, soles up | blink; E-10 |
| 1.05 | Y 15, CH .27, P+60, Sq 1.03 | N-6 | front paws leave the floor | |
| 1.25 | Y 0, P+76 (rocks back), C 38 | N+4 | arms flop to the tummy; soles bob up .02 | E+3 |
| 1.50 | S | S | S; toes spread and close once | |

### 3.5 Turn round (1.5 s, 20 fps)

Pivots through facing you, so the face is never lost. Order: eyes, head, front paws, hips. Weight sits on the hind feet for the first half and on the front for the second.

| t | Body yaw (shoulders / hips) | Rest of body | Head | Paws |
|---|---|---|---|---|
| 0 | 90 / 90 | walk f 0, stopping | T+50 | |
| .20 | 88 / 90 | CH .29, P+2 | eyes lead, then T+66, N-6 | front braced |
| .45 | 58 / 78 | R+4, side bend 12 to its left | T+62 (faces you, a little past) | FL steps out .10 left |
| .70 | 20 / 45 | CH .295, R-3 | T+45 | FR crosses over; HR steps |
| .95 | -20 / 5 | R+4 | T+10 | FL steps again; HL steps |
| 1.20 | -62 / -45 | R-3 | T-30 | FR steps; HR steps |
| 1.50 | -90 / -90 | walk f 0 of the other facing | T-50 | HL closes up |

Six steps, none longer than .12. The far/near leg colours swap at Y 0. The last frame must equal the mirrored walk frame, which is lit and patterned the same way because the panda is symmetrical; the bamboo sprig and any lopsided clothes are not (see risks).

### 3.6 Nap (tummy): in 1.9, loop 4.6, out 1.6

| t in | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | S | S | eyes 1 |
| .40 | R+3 | N-14, drooping | | eyes .4 |
| .60 | R0 | N+3: jerks awake | | eyes .9 |
| 1.00 | Y 45, P+35, C 40 | N-8, T+20 | front paws pat down, .10 apart | eyes .5 |
| 1.35 | Y 80, CH .27, P+6 | N-10, T+45 | walk out .15 fwd, elbows fold | |
| 1.60 | Y 90, CH .225, Sq .93: belly down | still above the paws by .05 | hind feet slide out behind | eyes .1 |
| 1.75 | Sq 1.02 | chin lands on the paws; cheeks spread .02 | | shut |
| 1.90 | N | N | N | shut |

Loop 4.6 s, 10 fps: belly rises .018 over 1.9 s, holds .3, falls over 2.4. Head rides .008, 0.25 s late. One ear twitch (12, 0.2 s) at 3.1. Nothing else.

Out 1.6 s: .0-.3 one eye half opens; .3-.7 head lifts N+8, T+50; .7-1.1 front paws push, P+30, Y 45; 1.1-1.4 rump tucks and drops, Sq .95; 1.6 S with eyes .7 and one ear at -12. Wake-up or stretch follows.

### 3.7 Wake up (1.4 s, 20 fps, from S with eyes .7)

| t | Body | Head | Face |
|---|---|---|---|
| 0 | C 40 | N-6, K+5 | eyes .5, EL-12 |
| .25 | | N-9 | shut |
| .55 | | N-4 | eyes .6 |
| .75 | | T+14 | shut: a sleepy shake, three swings of 14, 10, 5 |
| 1.05 | C 33, P+75 | T0, N+3 | eyes 1.1, E+10 |
| 1.40 | S | S | |

### 3.8 Stretch (2.8 s, 20 fps)

Tips onto its paws, long bow with its bottom in the air, sits back. Three-quarter to side view. Weight on the hind feet and the elbows.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | | | |
| .50 | Y 45, P+15, C 40 | N-6 | front paws down | eyes .7 |
| .85 | Y 75, CH .29, P-8 | N-4, T+40 | hind feet flat | |
| 1.30 | CH .27, **P-24, C-15**; chest .10 off the floor | N+14, T+45 | front slide out to .30 fwd, toes spread | shut |
| 1.80 | hold, trembling 1 degree at 8 Hz; bottom sways R+-3 | N+18 | toes curl | M .9 at 1.55, shut by 1.95; E-14 |
| 2.15 | P-5, C 10 | N0 | front walk back, two pats | eyes .5 |
| 2.50 | Y 20, P+60, Sq .92: plops back | N-5 | hind legs flop forward | E-6 |
| 2.80 | S | S | S | eyes 1 |

If the game goes on to walk (it does 6 times in 10), leave at 2.15 for walk f 0 instead of sitting.

### 3.9 Yawn (2.2 s, 20 fps)

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | | | |
| .35 | C 40, breath in | N-6 | | eyes .6, M .1 |
| .95 | P+80, C 22, chest up .02 | N+16, K+5 | FR comes up to .40, not quite to the mouth | eyes shut, M 1, E-14 |
| 1.35 | hold, head trembles .5 | N+18 | toes curl | tongue tip out .02 |
| 1.60 | C 38 | N-6 (drops) | FR falls | M 0; smacks lips twice: M .15 at 1.70 and 1.85 |
| 2.20 | S | | | eyes .8, then 1 |

### 3.10 Looking: sit and look, look at cursor, listen

**Sit and look** (3.4 s, 15 fps): eyes go first by 0.1 s. T-32 N+2 at .45; hold to 1.2; pass through N-5 (arc the turn downwards); T+32 at 1.9; hold to 2.7, K+5 as if it saw something; S at 3.4. Shoulders follow 6 degrees, 0.12 s late.

**Look at cursor** (in .35, held while it lasts, out .4): nine head poses, T at -40, 0, +40 by N at -14, 0, +16, held in an S body; the game picks and blends to the nearest. Body leans R 3 towards it. Pupils carry the fine aim, 4 px at most. E+8. If only one can be drawn: a lean forward with curiosity, P+66.

**Listen** (1.8 s, 20 fps): .10 freezes mid-breath; .25 EL+18 snaps up, ER+10 at .32; .50 T-22 K-14, eyes up and aside; hold to 1.15 with one ear swivel -8 and back at .85; 1.35 K+4 T0, a blink: nothing there; 1.8 S. The freeze sells it.

### 3.11 Groom (in 0.6, loop 1.0 x 2, out 0.7; 20 fps)

Front view, both paws. Weight stays on the bottom; it slumps into its paws.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | | | |
| .30 | C 42 | N-12 (goes to meet the paws) | FR up to .50, .06 out, pads in | |
| .60 | C 44, P+70 | N-14 | both paws on the cheeks at .55, .14 out | eyes shut |
| loop 0 | R+2 | K+7 | FL drags down cheek .60 to .46; FR circles up | cheek pushed .015 |
| loop .5 | R-2 | K-7 | mirrored | the ear on the rubbed side folds -14 |
| out .25 | C 36 | N-4 | looks at its paw at .45 | eyes 1; one lick: tongue .03 |
| out .70 | S | S | paws flop to tummy .06 apart | E+5, back to 0 |

The paws are black on black patches. Keep the pink pads turned enough to show a sliver, and never cover both eyes and the nose at once.

### 3.12 Ear flick (0.5 s, 20 fps)

EL -22 at .08, +12 at .18, -10 at .28, +4 at .38, 0 at .5; head K-3 away at .12; blink .10-.25. One ear only.

### 3.13 Sneeze (2.0 s, 25 fps)

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | | | |
| .25 | still, breath stops | N+2 | | nose wrinkles up 1 px, twice; eyes wide 1.1 |
| .55 | P+78, C 28 | N+10 | paws lift .03 | eyes .5, M .2 |
| .72 | P+80 | N+8 | | a false stop: eyes .8 |
| .95 | P+85, C 22, chest up .025 | N+22 | paws .08, toes spread | eyes shut, M .5, E-16 |
| **1.07** | **P+56, C 60, Sq .88**; bottom hops 2 px | **N-26** | arms fly forward .12; hind feet kick up .06 | M .8, puff; E+20 |
| 1.20 | P+66, Sq 1.05 | N-10 | feet drop | E-12 |
| 1.35 - 1.75 | S, frozen | N0 | one paw still up | eyes 1.15, blank stare |
| 1.85 | | shake: T+6, -4 | paw drops | blink |
| 2.0 | S | | | |

.95 to 1.07 is three frames at 16 degrees a frame. The stare is the joke. Keep all of it.

### 3.14 Shake off (1.5 s, 25 fps)

Slow for its size: 4 swings a second, not 7. It starts at the nose and runs down.

t 0-.25: head N-10, T+12, paws press on thighs (brace). .25-1.05: head K swings +20, -20, +17, -13, +8, -4, one swing each .125 s. Chest R is .4 of the head, .06 s late; bottom .15 of the head, .12 s late. Ears .08 s behind the head, 1.3 x its angle, folding. Cheeks and belly slide .012 the other way. Eyes shut to 1.1. 1.05-1.3: stops, C 40, sways K+4. 1.5: S, E+6 then 0. At 25 fps the head averages 13 degrees a frame, about 20 at its fastest: no smears needed.

### 3.15 Panda roll (3.0 s, 20 fps): the forward somersault

Side view from .4 to 2.3, so the whole circle reads. It travels: **0.70 H (72 px) forward between .70 and 1.70**, recorded in the feet mark so the game moves it (and must check for the screen's edge). It is not a wheel spinning about its middle, which is today's fault. Whichever point is lowest is on the floor: crown, nape, back, bottom.

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| 0 | S | | | |
| .25 | P+76 | T-30, looks where it will go | wiggles its bottom: R+4, -4 | E+8 |
| .45 | Y 45, P+45, C 50 | N-10 | front paws pat down .20 fwd | |
| .70 | Y 80, CH .33, P-20, C 60 | N-38, T+15 | hind feet flat, pushing | eyes shut tight |
| .90 | Y 90, CH .42, P-68, C 85 | **N-58**, centre distance .35, crown on the floor | front paws either side of the head | |
| 1.05 | CH .47, P-105: balances here, 2 frames slow | tucked, nape next | hind feet leave, knees bent | E pressed |
| 1.25 | CH .31, P-160: goes over all at once | tucked | hind feet follow late, legs opening | eyes open, surprised |
| 1.45 | CH .25, P-200, Sq .94: on its back | T+20 (we see its face) | four paws in the air | |
| 1.70 | CH .27, P-262, C 50 | N-20 | hind legs swing down past the body | |
| 1.85 | Y 60, CH .245, **P-292**, Sq .92: sat | N-8 | legs flat out, splayed 45, soles up | |
| 2.05 | Y 35, P-272 (rocks forward) | N-14 | arms out for balance | eyes going round once |
| 2.30 | Y 10, P-294 (rocks back) | N+5, K+8 | | |
| 2.60 | Y 0, P-288 (= +72) | K-5 | arms up .10 | happy eyes, blush |
| 3.0 | S | S | S | |

The turn averages 14 degrees a frame at its fastest, about 22 once eased. Hats: the head is the lowest thing at .85-1.15; lift the figure by the hat's overhang, as `panda.gd` does now, with the lift eased in from .55 to .85 and out to 1.5.

### 3.16 Picked up, held, put down

Held from anywhere, but it always hangs the same way: as if scooped under the arms. Three-quarter front, Y 20.

| Clip | t | Body | Head | Paws | Face |
|---|---|---|---|---|---|
| pick up | 0 | S (or N, W: blend 3 frames) | | | |
| | .12 | Sq 1.10, P+85: stretched, bottom still down | N-10 (left behind) | arms pulled up to .62, .30 out | eyes 1.15, E-14 |
| | .28 | off the floor, C 12, Sq 1.08 | N-14, looks down at its feet | hind legs drop straight, .16 below the body | M .3 |
| | .40 | hang | N-8 | | |
| held | 0 - 2.0 loop | P+88, C 15; belly sags .02 | N-6 +-3, T slowly +-8 | arms out and limp, .58 up; legs swing fwd .04, back .04, near and far a third of a loop apart; toes hang | eyes 1, slow blink at 1.4 |
| put down | .15 | bottom touches, Sq .88 | N-12 | feet flop forward | blink |
| | .40 | Sq 1.03, P+75 | N+3 | arms fall | E+5 |
| | .70 | S | | | |

**Swing:** draw the held loop once; the game leans it with the pointer. Lean = -0.03 degrees per px/s sideways, 25 at most, on a spring of about 0.9 Hz that takes three swings to die. Legs lean 1.4 x the body, .1 s late. Turn it about the point it is held by, not its feet.

### 3.17 Thrown, sliding, landing

The game turns the whole picture (3 to 16 rad/s). **So the drawing must not rotate**: it is a ball that wobbles.

- Tuck in, .24 s, 25 fps: hang to C 95, N-45, head distance .35, four paws pulled in to .16 from the centre, eyes squeezed shut, E-20.
- Ball loop, .64 s, 25 fps: one paw pokes out .06 and back each quarter loop (FR, HL, FL, HR). Sq 1.04 / .97 twice a loop. Eyes open wide for 4 frames at .32. Outline fits a circle of radius .46 (47 px), centred where the game turns it (50 px above its feet at zoom 1).
- Under about 300 px/s the game brings it upright. Start the landing there, not at the stop.

**Landing** (.9 s, 20 fps): 0 ball, upright; .15 opens, P+60, soles lead, legs splay; **.25 bottom down, Sq .84**, CH .22, head N-22 at .32, cheeks and belly spread; .42 Sq 1.05, arms fly up .35; .60 P+78, one arm behind to prop, K+8; .90 S (or straight into dizzy from .60).

### 3.18 Dizzy (3.0 s, 20 fps)

Three stars circle over it (the game draws them, 5 rad/s, 34 px above the head's middle at zoom 1). Match them: one circle every 1.25 s.

| t | Body | Head: a circle, never side to side | Paws | Face |
|---|---|---|---|---|
| 0 | landing's .60 | | one paw propping | eyes rolling |
| 0 - 1.9 | hips still; chest circles R 8, P +-5, a quarter turn behind the head | N and K circle at 14, shrinking to 9 | both paws flat on the floor beside it, arms out .34 | pupils circle 3 px, out of step with each other; shut .3 s in every circle; M .2 |
| 1.9 | C 45, tips R+14 as if to go over | K+18 | FL slaps the floor to catch it | eyes wide |
| 2.3 | R-4 | K-6 | | shut, frown |
| 2.6 | R0 | shake: T+8, -6, +3 | paw to forehead .62 | |
| 3.0 | S | S | S | eyes 1 |

### 3.19 Climb (wall on screen-left, 2.4 s a cycle, 15 fps, loop)

Drawn upright on screen, not a turned walk. Y 100 (a little of its back shows), P+76, belly .03 off the wall, C 10. The head swings between facing us and facing the wall. Weight hangs from the front paws and pushes on the hind. Body centre .30 from the wall.

One cycle climbs .29 H (30 px). At the present 20-30 px/s that is 1.0-1.5 s, which scampers. **Ask for 0.5 x its walking speed on walls.**

| f | Body | Head | Paws |
|---|---|---|---|
| 0 | low, all four on | T+58, K-8: its far cheek meets the wall, face still to us | FL lets go |
| .15 | R-6 (off the reaching side) | **pressed on the wall: it holds on with its face** | FL reaches to .85 up from the feet, claws spread |
| .25 | | | FL plants; slides down .02, grips |
| .30 - .48 | **hauls up .145**, C 28: bottom hitches up last | comes off, N+8, swings T+58 to +22 | HR then HL shuffle up .145 |
| .50 | mirror of 0 | T+22, N-14: now the brow and near side of the crown press the wall | FR lets go |
| .50 - 1 | mirrored | swings back to T+58 during the second haul | mirrored |

Rise only in .30-.48 and .80-.98; still between. The head's full swing is 2.4 s, the cubs' measured 0.4 Hz. Face effort at each haul: eyes squeezed, M .15. E-8. Tail stub out.

**Down:** rump first, the same poses in reverse order, with these changes: T+35 N-20, peering past its own shoulder at the drop; hind foot feels for a hold (two pats at .10 and .16) before weight goes on it; each drop .145 falls in .12 s and stops with Sq .95.

**Corners** (20 fps):
- Floor to wall, 1.0: walk f 0; .30 front paws up the wall at .45, P+35; .60 P+70, hind feet step in; bottom wiggles; 1.0 climb f 0.
- Wall to ledge, 1.4: chin over the edge first (.30), both front paws hook over (.45), hind feet run on the spot (.5-.8, three kicks), tips over the edge onto its tummy (1.0, Sq .92), pushes up to walk f 0.
- Ledge to wall: turns its bottom to the edge, lowers one hind foot, feels about, slides over. Wall to floor: last .15 is a drop onto its bottom, then get up.

### 3.20 Hop (bump), hello, celebrate

A heavy hop is low with a long crouch. The game launches at t 0 today, with no crouch. **Each needs the launch moved to the marked time.**

**Hop** (.90 s, 25 fps): 0 S, startled eyes 1.15, E+15; .16 Sq .86, C 45, arms back; **.24 launch**, Sq 1.12, arms up .45, soles down; A 24 px at .40, everything lags: N-8 going up, legs trailing; **.57 lands**, Sq .82, N-20 at .62, arms slam down; .72 Sq 1.05; .90 S.
Launch speed 295 px/s x zoom gives 24 px and .33 s. (Now 420: 49 px.)

**Hello** (1.8 s, 20 fps):

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| .15 | C 25 | T to pointer (30 at most), N+6 | | eyes 1.1, E+14 |
| .40 | Sq .90 | N-4 | arms back | |
| .48 - .76 | bottom hops A 18 px | N+4 | FR starts up | happy |
| .80 | Sq .88 | N-10 | | |
| 1.0 - 1.5 | R-5 | K+10 | **FR waves at .72 up, .34 out: three waves of the wrist, 35 each way, elbow still** | happy, M .3, blush up |
| 1.8 | S | S | flops down | eyes 1 |

**Celebrate** (2.0 s, 20 fps; confetti goes off at .2 now, move it to the launch): .30 deep crouch Sq .82, C 55, fists by its chin, eyes shut; **.38 launch**; A 40 px at .59, arms flung up 150, legs starred 40 out, C-10, M .7, happy; **.80 lands**, Sq .80, soles bounce up; 1.0-1.7 rocks R+-8 at .35 s a side, arms still up waving, watching the confetti fall N+10; 1.85 arms drop, C 42, puffs out a breath; 2.0 S. A bare panda has 61 px over its head in its window, and under the confetti crown roughly 50 (from the note in `critter.gd`): 40 fits, but keep the game's cap.

### 3.21 Tickle (in .3, loop 1.2, out .7; 25 fps)

Tips onto its back and kicks, for as long as it is rubbed. Three-quarter, Y 25.

- In: .10 jolt, C 50, elbows clamp to its sides, E-10; .20 R+8; .30 rolls back to P+128, CH .24, bottom towards us, both soles up.
- Loop: P 128 +-5, twisting: shoulders R+10 while hips R-8, swapping each .30 s. Hind feet pedal, .12 up and down, twice a loop, out of step. Front paws bat at the tummy at .30 s each. Head N-12, K +-14 against the shoulders. Belly jiggles .012 at .15 s. Eyes squeezed happy, M .55-.95 with each laugh (.30 s); one gasp at .9: M 1, eyes open 3 frames.
- Out: .20 stops, limp, arms and legs drop open; .40 rolls up P+60 with a kick of the legs; .55 P+78; .70 S, two pants (M .4, .2), blush strong.

### 3.22 Dance (in .5, loop 2.0, out .5; 20 fps)

Sat down. A bottom-shuffle suits it better than standing. 120 beats a minute: a beat is .5 s; 4 beats a loop.

- In: K to the beat twice, ears up, eyes closing.
- Loop, each beat: weight drops onto one cheek of its bottom, R +9 / -9, landing **on** the beat, Sq .95 for 2 frames then up; the free side's foot lifts .05, sole wagging. Head K the other way 10, .08 s late, and nods N-8 on each beat. Arms: beats 1 and 2, FR then FL punches up to .70; beats 3 and 4, both roll round each other at the chest. Happy eyes; open on beat 3.
- Out: last beat points one paw up, K+12, holds .2, drops to S.

### 3.23 Fly (in 1.1, loop 2.0, out 1.3; 20 fps)

Comic: something this round should not fly. `A` is the game's (46 px now; keep it).

- In: 0-.5 flaps its arms, 3 flaps, each bigger (out .30 to .42), straining, bottom heavy; .5-.75 rises 6 px, sinks 3; eyes shut; .75-1.1 opens one eye: it is up. Tips Y 45, P+20, legs trail behind.
- Loop: lies on the air, P+8, C-12, arms out .40 like wings, banking R +12 / -12 once a loop, the arms with it; feet paddle .04; ears back -16; head N+10, T+40; delighted, M .3. Bob A +-5.
- Out: 0-.4 legs swing down, looks down N-18, eyes wide; .4-.8 flaps hard while sinking; .85 bottom lands Sq .88; 1.3 S, E+8, looks at its own paw.

### 3.24 Scenes

"Partner" side is screen-left; mirror as needed. Its own right side is then the near one to the partner.

| Scene | The panda's half |
|---|---|
| **Sniff**, sniffing (.8-1.5 now; ask 2.0) | Y 45. Leans in P+58, neck out to .43, N-6. Nose twitches in bursts of three (1 px, .1 s each) at .5 and 1.1. Pulls back .06, blinks, K+10. Being sniffed: goes still, eyes slide to the partner, C 40, N-6, one ear -10; relaxes at the end. |
| **Stare contest** (2-4) | Y 45, P+66, head low N-10 (a lowered head and a stare is the real threat [S1]). Moving hold, creeping .03 closer. Eyes narrow to .75; wobble at 60%. Winner: slow blink, C 30. **Loser: turns its head away T+40, drops it N-16, and puts one paw over an eye patch [S1]**, .6 s. |
| **Play bow** (1.6-2.0; ask 2.2) | Y 90 to the partner: .45 front paws slap down .25 fwd, chest to .10, P-20, bottom up; .6-1.4 bottom wags R+-6 at 2 Hz, E+12, eyes 1.1, N+12; 1.5 springs back to sit. If it started the scene, the hop follows. |
| **Mutual groom** | Now: washes itself (3.11). Better: leans in P+62 and nibbles the partner's cheek, small bites M .15 at 4 Hz, two bursts, eyes half shut; then offers its own cheek K-14. |
| **Sit together** (4-7) | S, then the nap in and loop. Better: stays sat, slumps C 50 and nods off sitting up; the chin sinks N-20 over 2 s, jerks up at 60%, sinks again. |
| **Bump** | Walking: head stops first, N-12, C 40, body piles up behind (Sq .92 along its length), bounces back .05; plops onto its bottom (3.4 from .75); blank blink .4 s; the hop; turns away. |
| **Dragon campfire** (3.6 line, 8 s) | Stands 118 px from the fire. 0-2.4 s watches, leaning in; about 2.5 s, when the flame stops, hello; from 3.9 s dozes 7 s. Use: watch = curious lean P+64, N-6, pupils on the flame; hello with both paws held out to the warmth instead of the wave; doze = the sat-up doze above, not the tummy nap, which would face its bottom to us and its chin to the fire. |

### 3.25 Leaving, and tier moves

It walks off, or fades where it is. No clip needed. Bamboo version: once in every three looks it bites the sprig instead: FR up to the stem, T-6, crunch three times (M .3, .22 s each, cheeks out .015), stem jerks down, gulp N-6. [S4, S9]

## 4. panda_snuggle

A big slow friend shuffles up, leans on you, and falls asleep on you.

The panda always does the walking. The partner waits. Drawn with the **partner on screen-left**, so the panda leans to its own right: R and K are negative.

### The panda's half (in 3.4, loop 4.0, out 1.6)

| t | Body | Head | Paws | Face |
|---|---|---|---|---|
| -1.5 - 0 | stop and sit (3.4), facing you, 14 px short of the partner | | | |
| 0 - .5 | S | eyes first, then T-45, N-4 | | E+10; looks, hopeful |
| .5 | R+6 (weight off the near cheek) | T-30 | FR and FL press the floor | looks front, all innocence |
| .75 | **shuffles 7 px over**, plops, R-4, Sq .94 | K+4 | soles bob | |
| 1.0 - 1.3 | the same again: 7 px. Now touching at the hip | glances T-35 | | |
| 1.6 | freezes .2 s | | | eyes 1.1 |
| 1.9 | **R-8, C 45: leans in. Contact.** | K-6 | FR slides across its tummy | |
| 2.3 | R-9, sinks CH .25 | K-18, N-6: cheek comes down on the partner | FL folds on its tummy | eyes .5, blush up |
| 2.55, 2.85 | | | FR pats the partner twice, .03 lift | happy |
| 3.0 - 3.4 | one deep breath in .025, out .035: melts, C 50 | K-20, N-8 | paws limp | eyes shut, M a smile |

**Loop, 4.0 s, 12 fps.** Belly rise .018, 1.7 s in, 2.3 s out. The head rides on the partner's breath, not its own. At 2.0-2.6 a nuzzle: K-20 to -24 and back. One toe-wiggle at 3.2. Weight: 70% on its bottom, 30% on the partner. If the partner were taken away it would fall over, and it should look so.

**Out, 1.6 s:** .25 one eye opens; .5 K-6, N+2, R-4; .8 R 0, T-40, looks at the partner; 1.0 one touch of noses, or a nod if heights differ (N-8, back by 1.2); 1.6 S. Then get up and go the other way.

Ask for a fixed 9.0 s (one loop) or 13.0 (two), in place of 3 to 5.

### What any partner must do

| Item | Rule |
|---|---|
| Place | sat, level with the panda's floor line, feet not moving from -1.5 s to the end |
| Facing | the front view if it has one. If it is only drawn side-on, **facing away from the panda**, its back or flank to it. The game now turns it *towards* the panda: that must change for this scene, or it cannot look out at the fire. |
| Gap at the start | the touching gap below **+ 14 px**; the panda closes it |
| 0 - 1.6 | notices: eyes to the panda at .3, back to the front by 1.2. Does not lean. |
| 1.9 - 2.1 | takes the weight: tips **away** 4, dips 2%, settles back over .3 s |
| 2.1 - 2.8 | leans **towards** the panda by the angle below; head tilts to meet the cheek by 2.5 |
| 3.0 - 3.4 | eyes shut on the panda's breath out |
| Loop | still. Breath 4.0 s, the same length and phase as the panda's, chest .012 |
| Out | eyes open .4, straight by .8, looks at the panda .8 - 1.2, rest by 1.6 |

Heights and gaps, from today's hit boxes, to be trimmed by eye on a still. px at zoom 1:

| Partner | Touching gap, centres | It leans | The panda's R / K | Where the panda's cheek lands |
|---|---|---|---|---|
| kitten | 64 | 10 | -8 / -18 | crown, about 62 up |
| rabbit | 59 | 8, near ear folds | -8 / -18 | crown between the ears, about 60 |
| duckling | 57 | 8 | -8 / -18 | crown, about 64 |
| squirrel | 67 (tail on the far side) | 10 | -9 / -20 | crown, about 60 |
| otter | 66 | 6 | -5 / -12 | temple to temple, about 70 |
| unicorn | 62 (horn away) | 5 | -5 / -12 | cheek on its neck, about 58 |
| another panda | 72 | 8 | -8 / -10 | temple to temple, about 70 |
| hedgehog | 55 | 3 | -13 / -24, C 55 | cheek over it, about 46: hovers a hair above the spines, one wince at 2.4, then settles |
| turtle | 69 | 0 | -13 / -24, C 55 | on the shell, about 46 |

Three versions of the panda's lean cover them: **level** (R-5 K-12), **over** (R-8 K-18), **down** (R-13 K-24). Draw "over" first.

**Overlap.** Each critter has its own window and we cannot say which is in front. Either keep the overlap to 6 px and no paw round the partner, or lend the partner into the panda's window between its near and far layers, as the 3.6 dragon scenes do ("lent"). The second is far better: the panda's near arm (FR) can go round behind it. Design for lent; check it still reads at 6 px.

### Room for the campfire

- Order along the floor, screen-left to right: **dragon, fire, partner, panda**. Both critters sit turned to the fire, so it is in front of them, and the panda is behind, keeping the other's back warm.
- Fire's middle: 72 px beyond the partner's outer edge, on the same floor line (the space the 3.6 scene leaves between the fire and the panda's edge). From the panda's centre: touching gap + partner's half width + 72, about 170 px for a kitten.
- Keep from the partner's outer edge to 150 px beyond it, and 150 px up, clear of paws and props.
- The dragon arrives during the loop. Order: lands; both heads turn to it within .5 s (panda T-35, one eye open); flame; at first light both blink and lean 3 away; faces turn to the fire (the face's direction 25-35 on screen, still two eyes showing); eyes half shut; loop again.
- So draw a second loop, **snuggle-fire**: same body, face at 30, eyes .4, pupils 3 px to screen-left, FR held out to the warmth .10 at 1.5-2.5 s. Light comes from screen-left, low: leave the rim to the game or a separate layer, not in the frames.

## 5. Extra beats, and what goes wrong

**Beats worth adding, best first**

1. *Nap on its back*, one nap in three: P 180, four paws limp in the air, one hind foot twitching. It is what cubs do [S12], and pink soles read at any size.
2. *The late plop*: once in four, stop-and-sit misses: it sits, tips slowly back to P+110, feet up, rocks upright, pretends nothing happened.
3. *Toe-hold*: sat, it catches a hind foot in both front paws, looks at it, lets go.
4. *Roll it again*: one roll in five starts, stops balanced on its crown for .5 s, and flops sideways instead.
5. *Bamboo crunch* for the common panda too: pulls a stem from behind its back, three crunches, drops the rest. (A new move: needs a name, an Admin row and a page.)
6. *Back scratch* on the screen's edge: stands with its back to the wall, bobs up and down, eyes shut. Bears rub; the wall is already there.
7. *Double take*: walks past the pointer, stops, and only its head comes back.
8. *Nodding off* mid-look when you have been away a while: chin sinks, jerk, stare.

**What most often looks wrong**

| Move | Risk | Check |
|---|---|---|
| Walk | reads as a toy sliding: no tip, or the tip at the wrong time | Body over the near pair at f .43. Turn the legs off: the waddle must still show. |
| Walk | paired legs look like a camel's glide | keep the front paw .18 of a cycle behind the hind; three feet down between tips |
| Walk | black legs merge | lighter near-leg edge, .02 gap between near and far; far legs darker (#2E282B) |
| Turn | the head shrinks or the body thins through the front | measure outline area: within 6% of W's and S's blend |
| Turn, mirroring | bamboo sprig, a side-worn hat or one-paw pose jumps to the other side at the end | end the turn with it on the correct side for the mirrored picture; the sprig passes across the mouth at Y 0 |
| Get up, sit | body lifts by magic | there must be a frame with weight on the front paws and P below 0 |
| Sit | becomes a ball on two discs | thighs must show as lumps between tummy and soles |
| Roll | a spinning coin | contact point must travel along the floor; two slow frames on the crown, then fast |
| Roll, thrown | head goes through the body in the tuck | distance .34 at least; chin into the chest fur, chest gives |
| Nap | a black and white puddle | keep the back's hump and one ear clear of it; chin visibly on the paws |
| Groom | covers its face, so nothing reads | one eye or the nose always clear |
| Sneeze | too quick to see, as now | 1.0 s of wind-up and the stare |
| Shake, dizzy | side to side like a wiper | shake travels down the body; dizzy is a circle |
| Hop, celebrate | weightless | low height, real gravity, head lands .05 s after the bottom |
| Held | a cut-out on a string | arms up and legs down on the first frame; belly sags |
| Thrown | double spin, or feet stay out | never rotate in the drawing; fits the circle |
| Landing | snap from tilted to upright | the game's righting must finish before the drawing opens |
| Climb | a walk on its side | body upright on screen, still between hauls, cheek on the wall |
| Dance | bounces like a rabbit | weight falls on the beat, not rises |
| Fly | a sticker sliding up | it tips onto its tummy; arms bank with the body |
| Yawn, laugh | mouth is a hole on a flat face | muzzle lengthens .02 as it opens, chin drops, cheeks lift the blush |
| Snuggle | two critters side by side, not touching | partner gives under the weight at 1.9; panda visibly off balance |
| All | even timing | every move here has one hold and one fast part: keep both |

**Needs the game's side later** (nothing here changes code): the launch time inside hop, hello and celebrate; the roll's travel; slower climbing; a stop on walk phase 0; corners; lengths longer than today's; the partner's facing in the snuggle. The head, body and feet marks on every frame serve hats, stars, confetti and clicks.
