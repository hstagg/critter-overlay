# Unicorn: movement study and move specs (3.7)

For the person animating it. Section 0 is the measuring system; read it first.
Numbers marked **[S#]** come from a source listed in section 6. Everything
else is inference: animator's judgement, or geometry worked out from today's
rig. All leg angles below were solved with a two-link leg, so the feet reach.

## 0. Units, directions, skeleton

**Units.** 1 u = one SVG unit of today's rig = **0.33 px** on screen at zoom 1
(0.75 x 0.44). Time is in seconds.

**Frame.** Side view. `x` is forward (+ = the way it faces), `y` is up from the
ground, and x = 0 is the middle of the barrel. The game's feet point (`base_pt`)
is at **x = 33**, between the front hooves. To today's art (facing left):
`X = 183 - x`, `Y = 270 - y`.

The feet point sits under the *front* hooves in every pose. Sitting, standing,
lying and turning can therefore all join without the picture sliding: keep the
front hooves home and move the hindquarters.

**Suggested skeleton.** It keeps today's outline but lengthens the wheelbase 7 u
and raises the belly 10 u. Today only about 20 u of leg shows, too little to
read a gait.

| Part | Value (u) |
|---|---|
| Barrel | centre (0, 58), half-length 54, half-height 28; belly 30 off the ground |
| Shoulder pivot S / hip pivot H | (32, 57) / (-32, 60) |
| Foreleg | shoulder to knee 28, knee to fetlock 17.6, fetlock to sole 13 |
| Hindleg | hip to stifle 18, stifle to hock 20, hock to fetlock 15, fetlock to sole 13 |
| Hooves | about 22 long, feathering 26-28 wide; left and right 18 apart |
| Neck | base (44, 74) to head centre, length 60. Standing: 55 deg, head centre (78, 123) |
| Head | one head for every view. Today's front head is 64 x 56 and the side head 50 x 44 (half sizes), so pick one, about 58 x 51 |
| Horn | 44 long, leaning 16 deg forward of the crown |
| Ears | 22-24 long and clear of the forelock by at least 8. Today they are almost hidden and cannot act |
| Tail root | (-50, 74) |

**Leg angles.** Measured from straight down; + swings the lower end forward.
- `Sh` shoulder-to-knee, `Kn` knee bend (0 straight, + folds the hoof back;
  never negative), `Fe` fetlock (- = sunk under load, + = toe curled back).
- `Hi` hip-to-stifle, `Ho` hock bend (standing is 35).
- **Stifle, hock and hind fetlock fold together** [S6]. Drive the hindleg with
  one number: stifle bend = `Ho` + 20. Never fold one of them alone.
- **The foreleg is a strut, the hindleg a spring** [S2]. On the ground keep `Kn`
  at 0-8 and let the shoulder pivot slide up or down inside the barrel (up to
  4 u) to take the difference. The hock does the squashing.

| Joint | Standing | Working range | Hard limit |
|---|---|---|---|
| Sh | 0 | -15 to +60 | -25 to +90 |
| Kn | 6-12 | 0 to 100 | 0 to 135 (lying) |
| Fe (fore) | -36 | -50 to +60 | -75 to +100 |
| Hi | +20 | 0 to +60 | -35 to +100 |
| Ho | 35 | 15 to 90 | 0 to 130 (sitting) |
| Back, bend or arch | 0 | +-4 | +-10 |

**Head and face.**
- `N` neck angle above horizontal. `P` nose pitch (+ up). `R` tilt.
- `Y` yaw: 0 = face to the viewer, 80 = profile.
- **Yaw rule:** hold at Y <= 50 (both eyes clear) or Y >= 75 (one eye). Between
  the two the far eye is a sliver on the outline; cross that band in 2 frames.
- Ears `E`: +20 pricked, +5 rest, -15 turned out sideways (sleepy or listening
  behind), -40 back. Flat pinned ears mean anger [S11]; never use them.
- Eyes: `1` open, `.5` soft, `^` happy shut, `u` asleep.

**Footing shorthand.** N/F = near/far side, F/H = fore/hind: `NF` is near fore.
A foot written `(+6, 12)` is 6 u ahead of its home spot and 12 u up. Homes are
x = 34 (fore) and x = -32 (hind). `dy` is barrel height against standing.

---

## 1. The animal

**What makes a small horse read as a horse**

1. **Footfall.** Walk is four even beats, hind then fore on the same side, never
   airborne [S12]. Trot is two beats on diagonal pairs with a float between [S2, S12].
2. **The walk rocks, the trot bounces.** In walk the withers are highest over a
   single upright foreleg and lowest when both forelegs share the weight [S3].
   The hind end does the same a quarter-stride later, so withers and croup
   see-saw and the middle of the barrel glides (inference from the footfall). In
   trot the whole barrel drops and springs together.
3. **The head nods in walk, twice a stride**, about three times as far as the
   withers (9.1 against 3.2 cm in real horses) [S4]. In trot it is carried
   quietly [S12]. A nodding trot looks lame.
4. **The hind end pushes, the front end props** [S2]. Every start, jump and rear
   begins with the croup sinking and the hind feet coming under.
5. **Folding legs.** The knee folds the hoof back; the hock folds it forward and
   up under the belly. They bend opposite ways. This is the quickest tell
   between a horse and a dog on stilts.
6. **A stiff back.** Only a few degrees of bend at any gait [S8]. Grace comes from
   the neck, the tail and timing, never a cat-like spine.
7. **Going down is front first:** feet gathered, head low, forelegs folded, then
   the rump [S9]. **Getting up is also front first:** head up, forelegs out, a
   dog-like sit, then the head is thrown down and forward to swing the rump
   up [S10].
8. **Ears and tail talk.** Ears point where it is attending; one each way is
   divided attention; loose and slightly back is drowsy [S11]. A raised tail is
   excitement [S11], and playing foals carry it high [S13].

**A gift from the game's own order.** `critter.gd` goes nap -> sit -> stretch or
walk. That is exactly how a horse rises, dog-sit included. Sitting is rare in
real horses [S14], but here it is the halfway house of getting up, so it is
honest as well as recognisable.

**What the foal adds:** a head heavier than its balance can manage, legs that
arrive slightly late, sudden bursts, and embarrassment afterwards.

**What "Legendary" adds**, in the movement itself, before any sparkle:
- **It floats.** The cruising gait is a collected trot with a long hang, not a
  scurry. Everyday critters patter.
- **Quiet between, clean attack.** Fewer moves, each with a real preparation and a
  held picture at the top. Hold the best pose 0.3-0.5 s.
- **It finishes later.** Mane and tail settle 0.4-0.7 s after the body stops.
- **Upright carriage.** Neck 5-10 deg higher than an ordinary foal's; tail root
  lifted whenever it moves.
- **It lands without sound:** toe reaches, fetlock sinks, body follows.
- The joke is the gap: majestic for two seconds, then a sneeze.

---

## 2. Everything it does in the game

Durations are today's, in seconds, from `behaviours.gd`, `critter.gd`,
`pairs.gd` and `host.gd`. "Clip" is the suggested length; **bold** means today's
range is too short for the move and needs a longer one. `REGISTRY` durations are
shared by every species, so give the unicorn its own clip length and leave the
shared range alone.

| Move | When | Today | Clip | Today it is |
|---|---|---|---|---|
| Walk | modes last 3-8 s, 42-58 px/s | stride 19 px | loop | puppet legs, small bob |
| **Trot (new)** | cruising | - | loop | - |
| Start / stop | each walk | speed eases at 4/s: stops in 0.6 s and 12 px | 0.45 / 0.60 | nothing |
| Turn | `want_facing` flips below 3 px/s | instant mirror | 0.70 | a flip and a squash |
| Sit | 2-6 s between moves | breath 3.4 s, sway +-2.5 deg | in 0.65, loop 3.4, out 0.55 | front-facing still |
| Nap (`loaf`) | 8-16 s; no limit when you are away | breath 4.6 s, asleep after 2-5 s | in 0.9, loop 4.6, out 0.8 | body swap |
| `wake_up` | idle, or 30% after a nap | 0.6-0.9 | 0.9 | two blinks |
| `stretch` | idle, or 70% after a nap (1.8 s) | 1.6-2.0 | 2.0 | tip forward |
| `yawn` | idle | 0.9-1.2 | **1.7** | mouth opens |
| `sit_and_look` | idle | 2.0-4.0 | in, hold, out | eyes drift |
| `look_at_cursor` | idle, and most scenes | 1.5-2.5 | live aim | head +-6 deg |
| `listen` | idle; also its "sniff" | 1.0-1.6 | 1.4 | head cocks (no ears drawn) |
| `tail_swish` | idle | 0.6-0.8 | **1.1** | tail swings |
| `sneeze` | idle | 0.6-0.8 | **1.2** | snap forward |
| `shake_off` | idle | 0.7-1.0 | **1.3** | 7 Hz wobble |
| `prance` | its own idle | 1.0-1.4 | **1.9** | 16 deg tilt and a 36 px hop |
| `hello` | bonded, pointer near | 1.2-1.5, hop 25 px / 0.33 s | 1.5 | hop |
| Hop (`poke`) | after a bump, end of play_bow | 49 px, 0.47 s in the air | 0.18 + air + 0.30 | squash hop |
| Clicked | - | bursts at once | - | see below |
| `tickle` | rubbed; extends while rubbed | 1.6-2.2 | in, loop, out | wriggle |
| Dragged | held | as long as held | in 0.25, loop 1.6 | sitting pose |
| Thrown | gentle slides, hard leaves the screen | spin 3-16 rad/s | loop 0.8 | sitting pose, spun |
| Falling | only the way down from a hop | gravity 1800 px/s2 | in the hop | - |
| Landing | end of a hop, or a slide stopping | squash spring | 0.30 / 0.50 | squash |
| `dizzy` | after a full turn thrown | 2.4-3.2, 3 stars | in 0.3, loop 1.26, out 0.6 | head circles |
| Climb | side walls only | two surges a cycle | loop | rig turned 90 deg |
| `dance` | disco headphones | 3.0-5.0, sway 2 Hz | loop 1.0 | sway |
| `fly` | aviator cap | 3.5-5.0, 46 px up, 0.8 s ramps | loop 1.33 | floats sitting |
| `celebrate` | confetti crown | 1.4-1.8, up to 75 px / 0.58 s | 1.7 | jump, eyes shut |

Always on: blink 0.14 s every 2.5-6 s (0.35 s while lying), ear twitch 0.25 s
every 4-10 s (nothing is drawn for the unicorn today), weight shift every 2-6 s.

**Three facts about the code that change the drawing**
- **A click does not hop it.** `host.pop()` hides it at once and throws particles.
  The hop is `poke()`, called by the scenes. The hop spec covers `poke()`; if a
  click ever gets a wind-up, use its first 0.18 s.
- **Nothing falls down the screen.** A throw slides or flies off. "Falling" is only
  the second half of a hop or float.
- **`_launch()` leaves the ground on the first frame**, with no wind-up. Every jump
  needs its launch delayed (0.18-0.30 s, given below), or the crouch plays in
  mid-air. Likewise `_go_walk()` starts moving at once, so the way out of sitting
  must hold the walk back 0.55 s.

**Its scenes** (gap is feet to feet at zoom 1)

| Scene | Seconds | Gap | Today | Proposed |
|---|---|---|---|---|
| `sniff` (walker) | 0.8-1.5 | 46 px | plays `listen` | breath-and-touch, 3.22 |
| `sniff` (other) | 0.8-1.5 | 46 | looks at it | look, ears pricked, small lean back then in |
| `stare_contest` | 2.0-4.0 | 70 | looks | still as marble; loses with a snort (it has no `ear_flick`) |
| `play_bow` | 1.6-2.0 | 72 | `stretch`, hop at 85% | the court bow, 3.8 |
| `mutual_groom` | 3.2-3.6 | 58 | looks fondly | withers nibble, 3.22 |
| `panda_snuggle` | 3.0-5.0 | 52 | looks fondly while the panda washes | cheek lean, 3.22 |
| `sit_together` | 4.0-7.0 | 56 | naps | nap; last 0.8 s of settling leans to the partner |
| `bump` | instant | 64 | squash, hop, turn | recoil, small hop, turn, 3.13 |

---

## 3. Specs

### 3.0 Pose library

Feet are sole positions in frame coordinates (not offsets). `c` is barrel
centre. Angles are the solved result, near leg first.

| Pose | c, pitch | N, head centre | Forefeet; Sh / Kn / Fe | Hindfeet; Hi / Ho / Fe |
|---|---|---|---|---|
| **STAND** | (0,58), 0 | 55, (78,123) | (34,0) (30,0); 0/12/-37, -9/0/-34 | (-32,0) (-37,0); 20/35/-25, 12/30/-33 |
| **REST** | (0,57), +1.5, roll 3 to the resting side | 40, (90,112) | as STAND | (-32,0) and toe-tip (-26,1); 24/44/-24, 36/12/66 |
| **SIT** | (3,40), +33 | 88, (33,138) | (34,0) (30,0); 4/15/-36, -5/5/-35 | (-2,0) (-6,0); 97/129/47, 87/138/37 |
| **HALF-SIT** | (-2,49), +16 | 70, (57,133) | (34,0); 5/15/-35 | (-14,0) (-10,0); 69/94/24, 73/88/28 |
| **LIE** | (-2,26), 0 | 60, (72,94) | folded, (22,4) (28,4); 52/130/13, 63/116/47 | folded, (-10,3) (-14,3); 72/115/-33, 63/116/-47 |
| **DOZE** | as LIE | 5, (102,47), chin on the ground | as LIE | as LIE |
| **KNEEL 1** | (-3,49), -14 | 15, (102,69) | (4,3) (34,0); 5/54/50, 35/106/-101 | (-26,0); 32/45/-13 |
| **KNEEL 2** | (1,41), -24 | 30, (100,68) | (14,4) (20,4); 31/121/6, 44/117/27 | (-22,0); 34/57/-11 |
| **PROP** | (-1,31), +18 | 75, (52,118) | (50,0) (34,0); 50/90/-90, 31/105/-104 | (-6,3); 81/125/-24 |
| **THROW** | (6,44), +12 | 25, (101,94) | (36,0); 15/68/-72 | (-14,0) (-10,0); 58/109/13, 66/106/21 |
| **STRETCH** | (-16,45), -18 | 20, (87,67) | (58,0) (62,0); 67/41/-29, 53/0/-7 | (-32,0) (-37,0); 40/47/-10, 35/49/-15 |
| **COURT BOW** | (-15,43), -22 | 5, (91,47) | out (62,0), folded (10,5); 70/35/-25, 55/109/41 | (-32,0) (-38,0); 38/48/-12, 31/50/-19 |
| **GATHER** | (0,51), +6 | 75, (58,130) | (34,0); 13/47/-59 | (-20,0); 50/77/5 |
| **LEVADE** | (-4,64), +40 | 105, (4,163) | (30,56) (25,60); 68/80/77, 67/98/70 | (-14,0) (-9,0); 61/90/16, 67/84/22 |
| **CROUCH** | (0,50), -1 | 48, (84,110) | (35,0); 19/71/-87 | (-28,0) (-32,0); 33/68/-19, 27/67/-25 |
| **LAUNCH** | (0,59), +10 | 65, (66,137) | (34,18); 31/32/69 | toes (-40,0) (-44,0); 31/55/41, 26/51/41 |
| **TUCK** (air) | (0,56), +4 | 58, (75,126) | (36,26) (32,22); 58/81/67, 51/82/49 | (-34,20) (-38,16); 64/103/104, 53/94/93 |
| **LAND** | (0,53), -3 | 50, (83,112) | (38,0); 23/64/-74 | (-28,0); 29/52/-21 |
| **HANG** (held) | (0,60), -4 | 62, (73,126) | (30,6) (26,9); 29/59/0, 29/65/9 | (-34,6) (-30,10); 34/42/44, 44/46/69 |
| **SPLAY** | (0,54), 0 | 45, (86,112) | (46,0) (24,0); 21/37/-55, 7/53/-51 | (-22,0) (-46,0); 37/54/-13, 12/50/-13 |
| **KICK** (air) | (0,58), +6 | 62, (70,131) | (44,30) (40,26); 64/64/90, 51/54/92 | (-84,42) (-80,38); -32/65/43, -22/72/53 |

The bent knees in CROUCH, LAND and THROW are the one place a loaded foreleg
bends. In COURT BOW, straighten the outstretched leg by sliding it to x = 70 if
the drawing allows.

**Camera.** Three-quarter front = body yaw 35, head Y 8 (all sitting moves). Side =
body yaw 80, head Y 78 (moving). Away = body yaw 125. Camera about 15 deg above
the ground, so far hooves sit 4-5 u higher on the page. Use the same model and
timing for every view.

**Defaults.** Bodies ease in and out. A key marked "snap" gets no ease in.
Overlap: hips, then barrel +0.03 s, neck +0.06, head +0.09, ears +0.12, hair
later still. Every way in and out starts and ends on SIT, STAND or a named gait
phase, with hair at that clip's resting values.

### 3.1 Walk (loop)

- **View** side; also three-quarter towards and away for steep drifts.
- **24 frames a stride, played by distance. Stride 48 u = 16 px**, so the feet hold.
- **Use it slow:** 24-34 px/s (0.47-0.67 s a stride). At today's 42-58 px/s these
  short legs would take three strides a second, a scurry. Proposal: walk for
  approaches, first and last steps and sleepy moods; trot for cruising. This
  changes how it travels, so clear it before the game code.

Footfall (share of stride, 0 = near hind lands). **Duty 0.62**: real walk
measures 0.61 [S1]. Lateral order [S12].

| Foot | Lands | Mid-stance | Lifts |
|---|---|---|---|
| NH | 0.00 | 0.31 | 0.62 |
| NF | 0.25 | 0.56 | 0.87 |
| FH | 0.50 | 0.81 | 0.12 |
| FF | 0.75 | 0.06 | 0.37 |

Three feet down for 0.12, then two for 0.13, four times over. Never fewer than two.

Leg cycle (each leg's own phase, 0 = it lands). Foot = offset from home, height.

| Phase | Forefoot | Sh | Kn | Fe | Hindfoot | Hi | Ho | Fe |
|---|---|---|---|---|---|---|---|---|
| 0.00 | +15, 0 | +12 | 6 | -24 | +15, 0 | +34 | 37 | -16 |
| 0.17 | +7, 0 | +3 | 6 | -34 | +7, 0 | +25 | 34 | -27 |
| 0.33 | -1, 0 | -4 | 6 | -36 | -1, 0 | +16 | 27 | -31 |
| 0.50 | -9, 0 | -3 | 6 | -2 | -9, 0 | +23 | 45 | +9 |
| 0.58 | -13, 0 | 0 | 6 | +25 | -13, 0 | +23 | 39 | +34 |
| 0.67 | -18, 2 | 0 | 11 | +32 | -17, 2 | +21 | 37 | +39 |
| 0.75 | -11, 8 | +21 | 38 | +43 | -10, 7 | +34 | 53 | +59 |
| 0.83 | +7, 7 | +38 | 48 | +21 | +7, 6 | +47 | 55 | +49 |
| 0.92 | +17, 3 | +32 | 38 | -18 | +17, 3 | +44 | 47 | +12 |

Planted feet move back at a constant rate, exactly ground speed. No ease.

Body (g = stride phase):

| g | dy | Pitch | Head height | Head P | Roll |
|---|---|---|---|---|---|
| 0.06 | 0 | **+2.0** (withers up) | -2.3 | -3 | +1 |
| 0.18 | 0 | 0 | 0 | 0 | +1.5 |
| 0.31 | 0 | **-2.0** (croup up) | +2.3 | +3 | +1.5 |
| 0.43 | 0 | 0 | +0.8 | +1 | 0 |
| 0.56 | 0 | +2.0 | -2.3 | -3 | -1 |
| 0.68 | 0 | 0 | 0 | 0 | -1.5 |
| 0.81 | 0 | -2.0 | +2.3 | +3 | -1.5 |
| 0.93 | 0 | 0 | +0.8 | +1 | 0 |

- Head: peaks 0.03 after the croup. Head lowest over a single foreleg follows from
  the finding that nod timing loads the foreleg in single support [S4], and is
  inference in that exact form. N 52 +-3.
- Weight: over the diagonal under the barrel; hips drop 1-2 u on the swinging side.
- Ears flop +-3 a beat late, with one turning out every third stride. Eyes 1.
- Hair: section 4, walk row. Tail root +10, swaying once a stride.

### 3.2 Trot, the floating gait (loop, new)

- **View** side, plus three-quarter towards and away. **24 frames, by distance.
  Stride 89 u = 29 px**: 0.59 s at 50 px/s, 0.51 at 58, 0.70 at 42.
- **Duty 0.36**, at the light end of the 0.35-0.42 measured in collected trot [S2].
  Two floats of 0.14; a real one floats about 9% of the stride in all [S2], so this
  is about three times life. That is the Legendary part.

| Pair | Lands | Mid-stance | Lifts | Then floats |
|---|---|---|---|---|
| NH + FF | 0.00 | 0.18 | 0.36 | 0.36-0.50 |
| FH + NF | 0.50 | 0.68 | 0.86 | 0.86-1.00 |

Land the hindfoot one frame *after* its forefoot at most; better together.

| Phase | Forefoot | Sh | Kn | Fe | Hindfoot | Hi | Ho | Fe |
|---|---|---|---|---|---|---|---|---|
| 0.00 | +16, 0 | +13 | 6 | -23 | +16, 0 | +29 | 22 | -21 |
| 0.08 | +9, 0 | +5 | 6 | -32 | +9, 0 | +29 | 42 | -22 |
| 0.17 | +1, 0 | -2 | 6 | -39 | +1, 0 | +24 | 50 | -26 |
| 0.25 | -6, 0 | -5 | 6 | -21 | -6, 0 | +23 | 51 | -8 |
| 0.33 | -14, 0 | -1 | 6 | +22 | -14, 0 | +19 | 30 | +28 |
| 0.42 | -18, 2 | -5 | 0 | +35 | -17, 1 | +13 | 16 | +30 |
| 0.50 | -18, 8 | +18 | 53 | +22 | -17, 6 | +25 | 47 | +51 |
| 0.58 | -11, 14 | +40 | 86 | +18 | -10, 11 | +42 | 74 | +72 |
| 0.67 | 0, 14 | +57 | 98 | +10 | +1, 10 | +55 | 83 | +74 |
| 0.75 | +11, 11 | +60 | 89 | -5 | +11, 8 | +58 | 75 | +55 |
| 0.83 | +18, 7 | +48 | 67 | -24 | +18, 5 | +50 | 56 | +24 |
| 0.92 | +18, 3 | +27 | 31 | -27 | +18, 2 | +35 | 30 | -7 |

The knee opens at up to 32 deg a frame here. With fewer than 24 frames it pops.

| g | dy | Pitch | Head height (own) | Hair |
|---|---|---|---|---|
| 0.00 / 0.50 | +1.9, falling | +1 | +1 | rising against the body |
| 0.18 / 0.68 | **-3.0** | +1 | -1.5 | ringlets at their highest |
| 0.36 / 0.86 | +1.9, rising | +1 | +0.5 | dropping |
| 0.43 / 0.93 | **+3.0**, hang 2 frames | +1 | +1.5 | ringlets lowest, tail tip up |

- N 62, P -6 (poll highest, nose just ahead of vertical). Head pitch +-1 only.
- Weight: even over the working diagonal. Slight uphill pitch, never downhill.
- Ears +15. Eyes 1, a soft smile. Tail root +30, streaming.
- **Prance step (for show and `dance`)**, at 0.8-1.0 s a stride, nearly on the
  spot: duty 0.42, contact +-9, forefoot lift 24, hind 15. At phase 0.67: Sh 69,
  Kn 127, Hi 60, Ho 106. dy +-3.5, pitch +3, N 70. Passage in life has a shorter
  float than trot (5%) and piaffe has none [S2], so **lower speed means higher
  knees, not more air**.

### 3.3 Start, stop, and between gaits

| Clip | s | Keys |
|---|---|---|
| **stand -> trot** | 0.45 | 0.00 STAND. 0.10 croup sinks (dy -3, pitch +3), N +6, tail root +20. 0.22 FF + NH lift, weight on FH + NF. 0.45 lands at trot phase 0.00. Travels about 9 px |
| **trot -> stand** | 0.60 | Two versions, from phase 0.00 and 0.50; the game waits up to half a stride (15 px). 0.00 diagonal lands. 0.12 dy -4, hind feet 8 u further under, pitch +4. 0.28 the other diagonal walks in, half stride. 0.42 last forefoot closes, pitch -2. 0.60 STAND. Tail and mane swing forward past rest at 0.45, settled by 1.0 |
| **stand -> walk** | 0.35 | 0.00 N drops 6, weight to NF. 0.12 NH lifts first. 0.35 lands at walk phase 0.00 |
| **walk -> stand** | 0.45 | the two swinging feet close at 0.20 and 0.35; one nod at 0.40 |
| **walk <-> trot** | one half stride | enter the trot as NH lands (walk 0.00); leave it at 0.50 into walk 0.50 |

24 fps. All travel by distance, so give each a `path`. The game stops from
50 px/s in 12 px, less than half a trot stride. That is why the stop is its own
clip and not a slowed trot.

### 3.4 Turn round (0.70 s, 24 fps, 17 frames)

A turn about the forehand. The face swings past the viewer while the
hindquarters walk round behind. The front hooves stay on the feet point, so no
sliding. Flip `facing` on the last frame.

| t | Body yaw | Head yaw | dy, roll | Feet | Face, hair |
|---|---|---|---|---|---|
| 0.00 | +80 | +78 | 0, 0 | STAND | ears +10 |
| 0.10 | +76 | +45 | -2, 0 | NH unweights | far ear leads to the new side |
| 0.22 | +50 | +10 | -1, 3 inwards | NH steps across behind FH, lift 7 | blink |
| 0.35 | 0 | -35 | 0, 0 | forefeet step up and down on the spot, lift 5 | mane still pointing the old way |
| 0.48 | -45 | -60 | -1, -3 | FH steps wide, lift 7 | tail whips, 40 deg behind |
| 0.60 | -74 | -78 | -2, 0 | last hindfoot closes | mane swings past, +12 |
| 0.70 | -80 | -78 | 0, 0 | STAND | hair settles to 1.1 s |

Head leads by 30-40 deg, tail trails by 40. Weight on the forehand throughout.
**Alternative for a turn out of a trot:** a rollback on the haunches (GATHER at
0.18, forehand off the ground 14 u, 0.55 s). Grander, but the feet point moves
64 u, so it needs a `path`.

### 3.5 Sit

**View** three-quarter front. **Loop** 3.4 s at 12 fps (41 frames). Weight 60%
haunches, 40% forelegs.

**In (stand -> sit, 0.65 s, 24 fps)**

| t | Body | Neck, head | Legs | Ears, eyes, hair |
|---|---|---|---|---|
| 0.00 | STAND, yaw 80 | N 55, Y 78 | home | +5, 1 |
| 0.12 | dy -1, pitch -2 | N 48, Y 60: looks where it will sit | hind feet begin to step in | tail swings aside, or it sits on it |
| 0.30 | HALF-SIT, yaw 60 | N 70, Y 30 | hind soles at -14 and -10 | ears out -10, eyes .5 |
| 0.45 | SIT 4 u low, yaw 42 | N 84, P -5, Y 12 | haunches spread 6 u | feathering puffs out |
| 0.55 | SIT +1.5 | N 90, P +3 | - | ears pop to +15, eyes 1 |
| 0.65 | SIT, yaw 35 | N 88, Y 8 | - | mane settles by 1.0 |

**Loop**

| t | Chest | Head | Other |
|---|---|---|---|
| 0.0 | +0 | dy 0 | tail tip curled round the near hoof |
| 1.5 | +1.2 u, +2% width | dy +2.0, a beat late | - |
| 1.9 | hold | +2.2 | tail tip lifts 6 u, curls |
| 3.4 | 0 | 0 | back down |

The game adds blinks and weight shift: +-2.5 deg lean about the front hooves,
head countering by half.

**Out (sit -> stand, 0.55 s):** a real rise. 0.00 SIT. 0.12 N 96, P +6, a breath
in. 0.26 **THROW**: head down and forward to N 25, rump leaves the ground, dy of
H +15 (snap). 0.38 hindlegs straighten, pitch -3, croup 3 u too high. 0.55 STAND.
Hold the walk until 0.50. The head throw is what lifts the rump [S10]; without it
the rump levitates.

### 3.6 Nap

**View** three-quarter front, body yaw 45. Head faces the viewer, Y 15.

**In from sit (0.9 s, 24 fps):** 0.00 SIT. 0.15 N 60, sniffs the ground, eyes .5.
0.35 NF knee folds and goes down (fold to 90, then 130). 0.50 FF follows; chest
drops to y 40. 0.65 **LIE**, chest 3 u low, forelegs folded. 0.78 rebound +2.
0.90 LIE, one long breath out.

**In from standing (1.2 s, 24 fps; for `go_to_sleep` out of a walk):**

| t | Pose | Notes |
|---|---|---|
| 0.00 | STAND | |
| 0.25 | hind feet step 10 u under, N 10 | gathering, nose to the ground [S9] |
| 0.50 | KNEEL 1 | one knee down, croup still high |
| 0.70 | KNEEL 2 | both knees; hold 2 frames. This picture says "horse" |
| 0.95 | LIE, rump 4 u low, roll 5 | rump rolls down to the far hip; not a drop |
| 1.20 | LIE | tail floats down last, 0.25 s after the rump |

**Settling, then asleep.** The game sleeps 2-5 s in. LIE to DOZE takes 1.0 s: N 60
sinks to 30 at 0.45, **catches itself back to 42 at 0.60**, then to 5 at 1.0. Eyes
.5, then 1 for one frame at the catch, then `u`. Chin lands and squashes 3 u.

**Loop** 4.6 s at 10 fps (46 frames). Chest +1.8 u and +3% width at 1.9 s; out by
4.0; still until 4.6. Head rides +0.8. Ears out sideways -15; near ear flicks
once at 3.2 s (10 deg, 0.2 s). Forelock lifts 2 u on each breath out. The horn dims
and glows with the breath if the glow is its own layer. Awake version (before
DOZE): same body, N 60, eyes .5.

**Out (0.8 s to SIT):** 0.00 DOZE. 0.15 head up to N 75, eyes .5, one ear +15.
0.35 PROP, NF out. 0.50 FF out. 0.80 SIT. The game then plays `stretch` or
`wake_up`. Rising through a sit is the real order [S10].

Alternative kept for a rare variation: flat on its side, legs out, for a foal
fully asleep. It needs its own way in, and the head is bigger than the body, so
the picture is hard to read.

### 3.7 Wake up (0.9 s, 24 fps, on SIT)

| t | Head | Ears | Eyes |
|---|---|---|---|
| 0.00 | N 82, P -8, R 4 | -15 both | `u` |
| 0.18 | - | near ear up to +10 | .3 |
| 0.32 | P -10 | - | `u` again |
| 0.48 | N 88, P 0 | far ear up | .6 |
| 0.60 | R -7, then +6 at 0.70 | flop 0.05 late | shut during the shake |
| 0.90 | N 88, R 0 | +10 | 1; forelock lands over one eye |

Out: a puff from the lower lip blows the forelock back (optional, 0.2 s).

### 3.8 Stretch, and the bow

**`stretch`: 2.0 s, side view, STAND to STAND, 24 fps moving, hold at 12.** Coming
from SIT, play the way out first (0.55 s).

| t | Body | Neck, head | Feet | Face, hair |
|---|---|---|---|---|
| 0.00 | STAND | N 55 | home | 1 |
| 0.18 | dy +2, pitch +3 | N 66, P +5 | NF lifts | ears +10: a breath in |
| 0.32 | hips back 5 | N 45 | NF lands at 58 | - |
| 0.46 | hips back 10 | N 35 | FF lands at 62 | eyes .5 |
| 0.70 | **STRETCH** | N 20, P +12, chin along the leg | hocks straighten | eyes `^`, ears -15 |
| 0.70-1.25 | sinks 2 u more, a 1 u tremble at 8 Hz for the last 0.2 | mouth opens to 0.6 at 1.0, shut by 1.25 | - | tail root rises to +55, tip quivers |
| 1.45 | pitch -6 | N 50 | NF steps home | - |
| 1.62 | dy +2 | N 60 | FF steps home; **one hindleg trails out behind, toe pointed, to x -58** | that leg is the charm |
| 2.00 | STAND | N 55 | home | ears +10, hair by 2.4 |

Weight: hind feet. Croup is the highest point of the body all through the hold.

**Court bow (`play_bow`, 1.6-2.0 s):** same timing, but only NF goes out; FF folds
under to a kneel at 0.60. **COURT BOW** held 0.70-1.35, tail raised, near ear
forward, eyes `^`. The horn sweeps down in an arc and stops level, turned 20 deg
aside so it never points at the partner. Up through GATHER at 1.45, then the hop
the scene calls at 85%.

### 3.9 Yawn (1.7 s, 24 fps, on SIT)

| t | Neck, head | Mouth | Eyes, ears |
|---|---|---|---|
| 0.00 | N 88 | 0 | 1 |
| 0.25 | N 82, P -6 | lips part | .5, ears out |
| 0.55 | N 98, P +22 | 0.6 | `^`, ears -25 |
| 0.75 | P +26, R +5 | 1.0, upper lip rolls | `^` |
| 1.00 | P +24, R -6 | 0.9, jaw slides 3 u the other way | small tear |
| 1.25 | P +8 | 0.2 | `^` |
| 1.40 | P -5, chews once | 0 | .5 |
| 1.70 | N 88 | 0 | 1, ears +5 |

Chest rises 2 u to 0.75, then drops. The forelock falls back off the forehead at
0.75: the one time you see the whole face. The jaw slide is inference.

### 3.10 Sit and look; look at the pointer; listen

**`sit_and_look`** (in 0.35, holds, out 0.35). First look: ears go at 0.00 (+20,
turned 30 deg), eyes at 0.05, head at 0.12 to Y -35 by 0.35. Hold 0.6-1.2. Second
look the other way crosses with a blink and a 4 u dip in the arc. Chest follows by 4
deg. Draw 5 head yaws (-40, -20, 0, 20, 40) for the hold.

**`look_at_cursor`** needs live aim, so draw a grid: head yaw -40 to +40 in 5 steps
by pitch -20, 0, +20, pupils moved by code for the rest. Ears lead by 0.08 s. When
the pointer is close and low, N drops 15 and it goes cross-eyed at the nose.

**`listen`** (1.4 s): 0.00 SIT. 0.08 **near ear snaps to the sound** (snap, 3 frames).
0.20 head up, N 94, stops dead; breath held. 0.35 far ear follows. 0.55 R +10. 0.55
to 1.05 total stillness except the near ear hunting +-8 deg. 1.05 ears split, one
forward and one back. 1.40 SIT with a breath out. The stillness is the move. Any
drift in the body ruins it.

### 3.11 Tail swish (1.1 s, 24 fps, on SIT)

Root leads: 0.00 rest. 0.10 root +8 the wrong way. 0.28 root -28, tip still going the
wrong way. 0.42 tip whips through, 45 deg past. 0.60 root +16. 0.80 root -6. 1.10
settled. Hips roll 1.5 deg with it, and the head glances back at 0.25 (Y +20 towards
the tail). Swishing hard and fast means irritation [S11], so one long stroke and
one echo.

### 3.12 Sneeze, and shake off

**Sneeze (1.2 s, 24 fps, on SIT)**

| t | Head | Face | Body, hair |
|---|---|---|---|
| 0.00 | N 88 | nostrils twitch | - |
| 0.22 | N 94, P +10 | eyes .5, upper lip wiggles | chest +2 |
| 0.42 | N 98, P +18 | eyes `^`, mouth 0.3, ears -20 | held 3 frames: the false hope |
| 0.54 | N 66, P -22 (snap, 2 frames) | mouth 0.5, puff | dy -4, forehooves hop 3 u |
| 0.62 | N 62 | - | forelock and ringlets fly forward 35 deg; tail kicks up 30 |
| 0.80 | N 92, P +4 | **eyes wide, 1.15** | hair swings back over |
| 1.20 | N 88 | 1, a small embarrassed smile | settled |

A spark or a few stars from the horn tip at 0.56.

**Shake off (1.3 s, 30 fps, STAND, three-quarter front).** Large animals shake at
about 4-5 Hz, starting at the head [S15]. **Use 5 Hz, not today's 7:** 6 frames a
cycle at 30 fps; 7 Hz strobes.

| t | Head roll | Shoulders | Rump | Tail |
|---|---|---|---|---|
| 0.00 | 0, N 40, feet spread 6 u | 0 | 0 | rest |
| 0.15 | +-22 begins | - | - | - |
| 0.30 | +-26 | +-8 begins | - | - |
| 0.50 | +-20 | +-9 | +-7 begins | - |
| 0.75 | +-8 | +-6 | +-9 | whips +-30 |
| 0.95 | stopped, N 60 | +-2 | +-4 | +-35 |
| 1.30 | N 55, ears pop to +15 | 0 | 0 | settles; mane is twice as fluffy for 0.5 s |

Ringlets stay 90 deg behind the head and swing out level at each end. Hooves planted.
Eyes `^`.

### 3.13 The hop: anticipation, air, falling, landing

Used by `poke` (49 px, 0.47 s), `hello` (25 px, 0.33 s), `celebrate` (up to 75 px,
0.58 s). T is time from leaving the ground; A is air time. 30 fps, STAND, side or
three-quarter. Feet and dy are relative to the hop height.

| t | Pose | Notes |
|---|---|---|
| T-0.18 | STAND | |
| T-0.06 | CROUCH | croup sinks 3 u more than the withers; N 48; ears -10; hair floats up 5 |
| T | LAUNCH | hind toes last to leave; pitch +10; hair dragged down |
| T + 0.3 A | TUCK | knees up; ears -15 |
| T + 0.5 A | TUCK, dy +2 | hang: pitch 0; hair weightless and spread, the widest silhouette |
| T + 0.8 A | **falling**: pitch -5, forelegs reach (40,4), hinds trail (-36,8) | hair streams up 40 deg; eyes on the ground |
| T + A | LAND | forehooves one frame first |
| +0.07 | dy -7, both ends down | fetlocks at their lowest, Fe -70 |
| +0.18 | dy +2 | ringlets hit bottom and stretch 10% |
| +0.30 | STAND | tail still settling to +0.6 |

**Bump:** 0.00 meets; head pushed back to N 80, ears -30, eyes shut. 0.10 sits back
on its hocks, dy -5. 0.18 small hop backwards. Lands, blinks twice, then a step
aside with great dignity.

**Settling after a throw (0.50 s):** the game has it upright by then. 0.00 HANG at the
ground, feet spread. 0.10 dy -9, legs splayed 8 u. 0.25 dy +2. 0.50 STAND, or
straight to SPLAY if `dizzy` follows.

### 3.14 Hello (1.5 s, 30 fps, STAND three-quarter front, body yaw 45)

0.00 ears snap to +20 at the pointer, eyes 1.1. 0.10 CROUCH. **0.20 leaves the ground**
(25 px), lands 0.53. 0.65 head toss: N 55 to 85, P -15 to +20, forelock flips.
0.80 whinny: mouth 0.5, a 2 u quiver at 9 Hz, eyes `^`. 1.05 NF paws once: hoof to
(48,14), touches down at (46,0), **drags back** to (24,0), then home. 1.30 leans to
the pointer, N 45. 1.50 SIT or STAND. Real pawing is a drag back towards the
body [S16]; without the drag it is a wave.

### 3.15 Prance (its own idle, 1.9 s, 30 fps)

Side view, body yaw 72, head Y 45 so both eyes show. If it must fit today's 1.4 s,
cut the hold to 0.15 and drop the second foreleg stroke.

| t | Pose | Neck, head | Forelegs | Tail, mane |
|---|---|---|---|---|
| 0.00 | STAND | N 55 | home | rest |
| 0.18 | dy -2, pitch -3 | N 42, P -8 | weight on them | root 0: dips before it lifts |
| 0.36 | **GATHER** | N 75 | knees soft, push off | root +20 |
| 0.52 | pitch 24 | N 92 | leave together, fold | mane pours back |
| 0.68 | **LEVADE**, pitch 43 | N 107 | folded, knees level | root -10: it hangs and sweeps the ground |
| 0.68-1.10 | hold, pitch 40 +-1.5, hocks breathe 2 u | N 105, P +6, eyes 1 then `^` | alternate strokes: one opens (Kn 98 to 45) as the other folds, 0.21 s each | ringlets swing in, then settle |
| 1.24 | pitch 22 | N 80 | reach | mane lifts |
| 1.38 | LAND, pitch -4 | N 48 | NF then FF 0.04 later | tail kicks up +50 |
| 1.52 | croup bounces 8 u, hind feet clear by 3 | N 60 | planted | - |
| 1.68 | dy +1 | N 66: head toss | - | forelock flips |
| 1.90 | STAND | N 55 | home | settled at 2.4 |

A levade is about 30-35 deg with the haunches deeply bent and forelegs tucked; a
pesade is nearer 45 [S17]. This is 40, because the head is so large.
**Balance:** hind soles at -14 and -9, so the head centre must stay within 20 u of
them. That is why N passes 100. A levade with the neck forward topples.

### 3.16 Tickle (extends while rubbed)

Horses scratched in the right spot stretch the neck and work the upper lip as if
grooming back [S11]. That is the joke. On SIT, three-quarter front, 24 fps.

- **In 0.20:** ears -15, N 75, R +12 towards the rub, eyes `^`.
- **Loop 0.64 (16 frames), two giggles:**

| t | Body lean | Head | Face | Legs |
|---|---|---|---|---|
| 0.00 | +5 | R -9, N 78 | mouth 0.5 | NF lifts to (38,10) |
| 0.16 | 0, dy -3 | N 72 | mouth 1, **upper lip twirls**, out 5 u | down |
| 0.32 | -5 | R +9, N 78 | mouth 0.5 | FF lifts to (34,8) |
| 0.48 | 0, dy -3 | N 72 | mouth 1, lip the other way | down |

Tail thumps on each dy -3; ears flop 0.06 s late; ringlets bounce, one apart.
- **Out 0.45:** falls still, one late giggle (dy -2 at 0.2), eyes open, looks up for
  more, ears +20.

### 3.17 Dragged (held)

**In 0.25, loop 1.6 s at 15 fps (24 frames), no out:** it leaves into thrown or
settle. HANG, three-quarter front, body yaw 50. The hand is wherever it was
grabbed, so there is no scruff pinch.

- In: 0.00 eyes 1.15, ears -20, legs snatch up to TUCK. 0.12 legs drop past HANG by
  6 u. 0.25 HANG.
- Loop: legs paddle slowly in diagonal pairs, feet +-5 along and +-3 up, half a cycle
  apart, like something swimming. Body roll +-3 at the loop rate. Tail hangs
  straight down, root -30, tip sways +-8. Ringlets hang plumb.
- Fast drags: lean the whole picture up to 12 deg against the travel and drive the
  hair spring from the pointer's speed. Eyes look the way it is going.
- After 4 s it relaxes: eyes .5, legs stop paddling, a sigh.

### 3.18 Thrown and spinning

One loop, 0.8 s at 15 fps (12 frames), three-quarter front. The game turns the
picture at 3-16 rad/s about the middle of its window, 50 px (151 u) above the feet:
the forehead, not the belly. **Draw no rotation.** To make it tumble about its own
middle, raise the pose about 60 u in the frame and ease back down in the settle.

Keep it round: TUCK with the head drawn in, N 70, P -20, chin to knees. Hair
streams **outwards**, away from the centre, not down. Eyes wide, small `o` mouth;
at low spin they turn to `^` (it is having fun). Loop: forelegs and hindlegs
alternate +-4 u, ears trail and flutter 5 deg.

A hard throw uses the same loop, legs a little longer. No panic: it is a gift of a
flight.

### 3.19 Dizzy

STAND to **SPLAY**, three-quarter front, 24 fps. The first steps of a newborn foal.

- **In 0.30:** legs go out one at a time, NF, FH, FF, NH, 0.07 apart. dy -4.
- **Loop 1.26 s, 30 frames, one lap of the stars** (the game turns them at 5 rad/s, so
  the head follows them round):

| t | Head | Body | Legs |
|---|---|---|---|
| 0.00 | R +12, 8 u to the right | lean -4 | FF knee buckles, Kn 53 to 75 |
| 0.32 | N 38, low | lean 0, dy -3 | recovers |
| 0.63 | R -12, 8 u left | lean +4 | NH hock buckles, Ho 50 to 75 |
| 0.95 | N 54, high | dy 0 | recovers |

Head circles; body answers 0.15 s later the other way. Ears hang and swing, one each
way. Eyes: spirals, or one `^` and one `.5`. Horn tip draws the biggest circle.
- **Out 0.60:** legs collect at 0.15 and 0.30, a short 5 Hz shake (3 cycles), eyes 1 at
  0.45, STAND or SIT.

### 3.20 Climb (side walls)

Up the wall = forward. **Gravity pulls towards the tail**, so mane and tail stream
backwards along the wall and never hang to its belly side.

- Side view, 24 frames by distance. The game surges twice a cycle (speed x 0.35 to
  1.65, fastest at phases 0.25 and 0.75), which fits a **diagonal climb**: pairs as
  the trot, duty 0.55 with no float, contact +-18, stride 65 u = 22 px.
- Each half: 0.00-0.12 forefoot reaches (+24, 16 off the wall), body waits. 0.12 hoof
  sets, fetlock sinks. 0.12-0.38 the opposite hind drives (Ho 85 to 25) and the
  barrel surges. 0.38-0.50 slows; next knee lifts.
- Body 4 u closer to the wall than standing, pitch +4 into it, croup dropped 4.
- Head: crown up the *screen*, face to the viewer (Y 15, both eyes), carried ahead of
  the shoulders. The game already keeps the head upright today; keep that.
- Ears -10. Tail root 0, streaming back, tip swinging +-10 a beat late.
- Magic: each hoof lights a small print on the wall that fades in 0.4 s. A pony
  walking up a wall makes no sense; one treading on light does.
- **Down:** the game backs it down tail-first. Play the loop in reverse at 0.8 speed,
  head looking over its shoulder (Y -35).
- In and out at corners: STAND, 0.25 s, first forefoot goes onto the wall.

### 3.21 Celebrate, dance, fly

**`celebrate`: a capriole (1.7 s, 30 fps).** In life: a leap, forelegs tucked, hind legs
kicked straight out behind at the top, all four landing together [S17]. Confetti
fires in the first 0.2 s, so it is surprised into it.

| t | Pose | Notes |
|---|---|---|
| 0.00 | STAND, looks up | ears +20, eyes 1.15 |
| 0.12 | GATHER | |
| 0.24 | CROUCH, dy -10 | tail root -10 |
| **0.30** | LAUNCH, pitch +20 | leaves the ground |
| 0.44 | TUCK, pitch +12 | |
| **0.56-0.66** | **KICK**, pitch +4 | the picture: hind legs straight back, hair weightless, eyes `^`. Hold |
| 0.76 | TUCK, pitch -2 | hind legs whip back under |
| 0.88 | LAND | all four within one frame |
| 0.98 | dy -9 | |
| 1.15 | dy +2, head high N 78 | tail flagged +50 |
| 1.15-1.55 | two tiny prance steps on the spot | mouth 0.6, eyes `^` |
| 1.70 | SIT or STAND | |

Under the crown there may be less than 75 px of room; the game shortens the jump,
so tie the keys to air time, not to seconds.

**`dance` (3-5 s): the prance step on the spot.** In 0.4, **loop 1.0 s, 24 frames: two
diagonal beats at 120 bpm**, out 0.4. Three-quarter front, body yaw 40. Legs from the
prance step in 3.2, duty 0.52 so one pair is always down. Beat (0.00, 0.50): dy -3,
opposite knee at its highest (24 u). Between: dy +2. Body roll +-5 towards the
standing side, croup +-6 the other way, head R -+6. Head nods *up* on the beat.
Every second loop swap in a crossed foreleg step. Eyes `^` on beats 2 and 4. Tail
swings once a bar, 90 deg behind.

**`fly` (3.5-5 s, 46 px up).** The game lifts it over 0.8 s and lowers it over 0.8.
- In 0.8: CROUCH 0.12, LAUNCH 0.22, then the legs find the gallop by 0.8.
- **Loop 1.33 s at 24 fps (32 frames), twice the game's 1.5 Hz bob: a slow gallop on
  air.** 0.00 gathered: all feet within 20 u under the belly, back arched +5, N 66.
  0.33 forelegs open, NF (62,28), FF 0.08 behind. **0.66 stretched:** NF (62,28), FF
  (54,24), NH (-62,16), FH (-56,14), back hollow -4, N 50, hold 3 frames. 1.00 hinds
  swing under. Pitch +6 as the forelegs open, -4 as they fold. Hair streams level
  back, a slow wave travelling root to tip once a loop.
- Weight: none. No fetlock sinks, no foot stops. Soft ends to every stroke.
- Out 0.8: gallop slows to TUCK at 0.4, feet reach, LAND at 0.8, dy -4 only.

### 3.22 Scene moves

Reach, from the feet point: standing, the muzzle is 95 u (31 px) ahead; with N 25 it
is 115 u (38 px). At `sniff`'s 46 px gap, raise the neck to N 75 (muzzle 25 px) or the
nose goes through the partner.

**Sniff (1.4 s).** Horse greetings go nose first. STAND side view. 0.00 N 70, ears +20.
0.30 stretches to touch range, weight stays *back* (hips -4). 0.45-0.85 three quick
breaths: nostrils, 1 u at 5 Hz. 0.95 **starts: head back 10 u, ears split, eyes 1.15**.
1.15 leans in again, softer. 1.40 a breath out that stirs the partner's fur.
Optional 1 in 5: flehmen, head up P +30, upper lip curled right back, held 1.0 s.
Foals do it within hours of birth [S18], and it is the silliest face a horse has.

**`mutual_groom`: the withers nibble (3.2-3.6 s).** Horses groom each other with the
front teeth, starting on the crest and working to the withers [S16]. In 0.5: STAND,
side, N 25 to 35, chin comes over the partner's shoulder; one step if needed. Loop
0.8 s: jaw 5 small nibbles at 7 Hz (1.5 u), then 0.1 s pause, muzzle moves 4 u along.
Ears out -15, eyes .5 and sinking, near hind goes to REST after 1 s. Out 0.4: lifts
away with a wisp of fur on its lip. Partner leans in 3 deg. If the partner is small,
groom the top of its head.

**`panda_snuggle` (3-5 s).** The panda sits and washes. The unicorn sits, body yaw 50
towards it, lowers N to 60 and lays its **cheek**, not its chin, on the panda's
crown: horn past the far side. In 0.6. Loop 3.4 s on the panda's breath. Eyes `u`
after 1.2 s, ears out, tail curls round towards it. Out 0.5. If they cannot touch
(different heights), keep a fond look: N 78, R 8, slow blinks at 1.0 and 2.2 s, a low
nicker (lips quiver 0.3 s). Agree the contact point with the panda's chat.

**`stare_contest`.** Listen's stillness with N 92, ears +20, nostrils wide, no blink.
At 60% a tremble in the lower lip. If it is the one that gives in: a snort, a shake
of the forelock, looks away as if it had not been playing.

**`sit_together`.** The nap clips. In the last 0.8 s lean 4 deg to the partner and let
the head droop that way. Tail lies over the near hoof.

### 3.23 Frames, for the memory budget

| Group | Frames (one view) |
|---|---|
| Walk 24, trot 24, climb 24 | 72; walk and trot towards and away add 96 |
| Starts, stops, turn | 11 + 2 x 15 + 9 + 11 + 17 = 78 |
| Sit in, loop, out | 16 + 41 + 14 = 71 |
| Nap in x2, doze, loop, out | 22 + 29 + 24 + 46 + 20 = 141 |
| Sitting idles (3.7, 3.9-3.12) | about 22 + 41 + 25 + 34 + 27 + 29 = 178 |
| Look grid | 15 |
| Stretch, bow | 48 + 45 = 93 |
| Shake, hop, hello, prance | 39 + 28 + 45 + 57 = 169 |
| Tickle, held, thrown, settle, dizzy | 32 + 30 + 12 + 12 + 52 = 138 |
| Celebrate, dance, fly | 51 + 44 + 70 = 165 |
| Scenes | about 120 |

About 1,240 in one view, before the 96. First cuts: loops of the sit and nap at 8 fps
with doubled frames, and the dance swap. Seven colours should share one drawing with
a palette each.

---

## 4. Mane and tail

Treat both as **soft volumes on a chain**, not strands. Outline one mass; stripes and
curls ride on it.

**Rest shape**
- **Tail:** 5 segments of 16, 16, 16, 14, 12 u from (-50, 74). Directions, measured
  from straight back, + up: +20, -15, -50, -80, -100. Then a ringlet of 1.25 turns,
  radius 9, curling forward. Widths 10, 17, 19, 15, 10. Tip clears the ground by 4 u
  (today it hangs below the hooves). Sitting: the same chain laid round to the near
  hoof.
- **Mane:** one roll along the crest, 14 u thick, moving with the neck. **Three
  ringlets** each side, hinged at the crest at 0.42, 0.68 and 0.90 of its length,
  hanging 14-18 u, each a corkscrew that can stretch 0.92-1.10.
- **Forelock:** two lobes hinged at the horn, 16 u each. Must never cover both eyes.
- **Feathering:** a cuff on each fetlock with one spring.

**Spring, per joint** (angle `a`, rest `r`, sideways acceleration of its root `g` in
u/s2, length `L`):

`a'' = -w2 (a - r - parent) - 2 z w a' - g / L`, with `w = 2 pi f`, stepped at 1/120 s
as `critter.gd` does.

| Joint | f, Hz | z | w2 | 2zw | Limit, deg |
|---|---|---|---|---|---|
| Tail 1 (root; mostly keyed) | 3.6 | 0.60 | 512 | 27 | 15 |
| Tail 2 | 3.0 | 0.55 | 355 | 21 | 20 |
| Tail 3 | 2.4 | 0.50 | 227 | 15 | 25 |
| Tail 4 and 5 | 2.0 | 0.45 | 158 | 11 | 30 |
| Ringlets | 3.2, then 2.9 and 2.6 | 0.40 | 404 | 16 | 35 |
| Ringlet stretch | 4.5 | 0.35 | 800 | 20 | 0.92-1.10 |
| Forelock | 4.0 | 0.50 | 632 | 25 | 25 |
| Feathering | 6.0 | 0.60 | 1421 | 45 | 15 |
| Ears | 5.0 | 0.50 | 987 | 31 | 20 |

z of 0.5-0.8 is the usual lively range and 0.3 is bouncy [S19]; hair is allowed just
under it. Today's tail is one 1 Hz spring at z 0.47, which is why it wags like a
paddle.

**Hand-keyed equivalent.** Each joint repeats its parent, later and larger. The lags
below come from those springs:

| | Tail 1 | Tail 2 | Tail 3 | Tail 4-5 | Ringlets | Forelock | Feathering |
|---|---|---|---|---|---|---|---|
| Lag behind the body, s | 0.07 | 0.08 | 0.11 | 0.12 | 0.08 | 0.06 | 0.04 |
| Share of a walk stride (0.57 s) | 0.12 | 0.14 | 0.19 | 0.21 | 0.14 | 0.10 | 0.07 |
| Share of a trot stride (0.59 s) | 0.12 | 0.14 | 0.17 | 0.19 | 0.14 | 0.10 | 0.07 |

So in trot the ringlets are near their highest as the body is at its lowest, and the
tail tip moves against the body. That opposition is the "flow".

**Amplitude, degrees either side of rest**

| | Tail root lift | Root / middle / tip | Sideways (once a stride) | Ringlets | Stretch | Forelock |
|---|---|---|---|---|---|---|
| Sit, nap | 0, -40 | 0 / 1 / 3 | 0 | 1 | 1% | 1 |
| Walk | +10 | 2 / 4 / 7 | 5 | 6 | 3% | 3 |
| Trot | +30 | 4 / 9 / 14 | 3 | 14 | 8% | 7 |
| Prance step | +45 | 4 / 8 / 12 | 3 | 12 | 8% | 6 |
| Rear | -10 | hangs plumb, +-6 | 0 | 15 back | 5% | 12 back |
| Air, top of a hop | +20 | spread +25% width | 0 | 25 out | 0 | 15 up |
| Landing | +50 | 10 / 20 / 30 | 0 | 35 down | 10% | 20 |
| Fly | +15 | wave of 12, root to tip once a loop | 0 | 20 back | 4% | 10 |

**Making it join**
- Loops: run the spring for four strides and keep the last one. It then meets itself.
- One-shot clips: start the spring from the previous clip's end values. Finish with the
  body still for 0.4-0.7 s while the hair lands, blending its last 0.2 s into the next
  loop's first frame.
- Between neighbouring joints never more than 30 deg. Clamp, then smooth the chain.
- Keep each mass within +-4% of its area from frame to frame.
- Gravity is towards the bottom of the *screen*, except in the climb (towards the
  tail) and the thrown spin (outwards).

---

## 5. Extra beats, and what goes wrong

**Beats worth having, best first**
1. **Hoof-lights in the trot.** A print of light under each landing diagonal, gone in
   0.4 s. Its own small layer, in the variant's colour, behind the body.
2. **Horn answers feeling:** dim with sleep, a wink on `hello`, a spark on the sneeze.
3. **Resting a hindleg** in long stands: REST, hip dropped, toe tipped [S20], swapping
   sides after 5-8 s. The most horse-like still there is, and nearly free.
4. **The forelock falls over one eye** and is puffed away.
5. **Double-take after the levade:** grand picture, then checks the pointer was watching.
6. **Flehmen**, rare, after a sniff.
7. **Foal zoom:** once in a while a trot breaks into two canter bounds, tail flagged,
   then stops as if nothing had happened.
8. Starry night and neon only: the tail tip leaves a few slow stars.

Leave out: rolling (big head, short legs, horn in the ground), hind-hoof ear
scratching (the hoof falls 20 u short of the head), teeth scratching at the flank
(the neck is too short), wings, and rainbows.

**Risks, by move**

| Move | What usually looks wrong | Check |
|---|---|---|
| Walk | becomes a slow trot (diagonals landing together); feet skate | beats at 0, .25, .50, .75; planted foot moves with the ground |
| Trot | head nods, so it looks lame; no true float; knees swing straight like a toy | head +-1.5 u; no foot down at .43 and .93; Kn above 85 |
| All legs | hock bending like a knee; far legs copying near legs | stifle = hock + 20; far pair half a stride off |
| Start, stop | feet slide the last 5 px | the stop is a clip with a `path` |
| Turn | flat flip; face changes size; mane swaps sides | head area within 4% at every yaw |
| Sit | reads as a dog, or as standing | haunch round and low, hooves clear in front, long neck |
| Sit out | rump levitates | head throw comes before the rump lifts |
| Nap in | a straight drop, like a lift | knees, pause, then rump |
| Doze | huge head seems to sink into the floor | chin at y 0-2, squash 3 u |
| Stretch | reads as falling or eating | croup highest, forelegs straight, tail up |
| Listen, stare | drifting | body still to the pixel |
| Shake | strobing | 5 Hz, 30 fps, head first |
| Hop | crouch in the air; same pose up and down | launch delayed; pitch + going up, - coming down |
| Prance | topples; reads as "being frightened" | head over the hind feet; ears forward; eyes happy |
| Held | looks hanged or dead | slow paddling, roll, looks about |
| Thrown | drawn spin adds to the game's spin; body swings on a string from its forehead | no rotation in the art; pose raised to the turning point |
| Dizzy | reads as drunk swaying | splayed legs, buckling knee |
| Climb | hair hanging into the wall; a horse lying down | hair to the tail; face upright |
| Celebrate | hind kick reads as attacking | nobody behind it; eyes `^`; forelegs tucked |
| Dance | piaffe slides or hovers | a pair is always down |
| Fly | paddling like a swimmer | gathered and stretched shapes clearly different |
| Scenes | horn through the partner's face | horn passes the far side, or head turned 20 deg |
| Hair | one stiff paddle; or noodles | tip lags 0.12 s; volumes hold; ringlets one at a time |
| Clothes | hat fights the ears and horn | hats sit behind the horn's base and follow the head record; test at N 5 and N 107 |

---

## 6. Sources

Read = the page or its full text was opened by a fetch tool. Seen = only a search
extract or an abstract; check it before quoting it to anyone.

| # | Fact used | Source | |
|---|---|---|---|
| S1 | Duty: walk 60.6%, trot 44.2%; trot stride 0.63 s | https://pmc.ncbi.nlm.nih.gov/articles/PMC7576586 | Read |
| S2 | Collected trot duty 35-42%, float 9%; passage 5%; piaffe none; fore struts, hind springs | https://pmc.ncbi.nlm.nih.gov/articles/PMC6826507 | Read (in part) |
| S3 | Walk: withers low in foreleg overlap, high at mid-stance, twice a stride | https://pmc.ncbi.nlm.nih.gov/articles/PMC6160136 | Read |
| S4 | Walk head travel 9.1 cm against withers 3.2 cm, two cycles a stride; nod timing loads the foreleg in single support | https://pmc.ncbi.nlm.nih.gov/articles/PMC5136594 | Seen |
| S5 | Walk: head and croup rise together, opposite to the withers. Supports 3.1; the extract's paper could not be identified | search extract only | Seen |
| S6 | Stifle, hock and hind fetlock flex together | https://research-portal.uu.nl/en/publications/how-the-horse-moves-2-significance-of-graphical-representations-o/ | Seen |
| S7 | Walk knee flexion moderate (carpus 147 deg flat walk, 136 fox trot, 180 = straight) | https://cambridge.org/core/journals/comparative-exercise-physiology/article/forelimb-kinematics-of-the-flat-walk-and-fox-trot-of-the-missouri-fox-trotter/8797CB966201C36402CABEF4BC4E2D99 | Seen |
| S8 | Back pitch 3-4 deg in trot in hand | https://doi.org/10.1371/journal.pone.0251144 | Seen (abstract) |
| S9 | Lying down: circles, gathers feet, head low, front first. A popular site, not veterinary | https://scienceinsights.org/how-to-make-a-horse-lay-down-without-force/ | Read |
| S10 | Rising: breastbone, head up, forelegs out, dog-sit, head thrown down lifts the rump | https://equusmagazine.com/behavior/eqrolling3410-10373 | Seen |
| S11 | Ears, tail, lip gesture when scratched | https://en.wikipedia.org/wiki/Horse_behavior | Read |
| S12 | Walk order LH LF RH RF; trot diagonal, steadier head | https://en.wikipedia.org/wiki/Horse_gait | Read |
| S13 | Playing foals carry the tail high | search extract, horse-care sites | Seen |
| S14 | Dog-sitting is uncommon in horses | https://horsesidevetguide.com/drv/Observation/426 | Seen |
| S15 | Shake about 4-5 Hz in bears and dogs; starts at the head. No horse figure found | https://pmc.ncbi.nlm.nih.gov/articles/PMC3481573 | Seen |
| S16 | Pawing drags back; mutual grooming with incisors, crest to withers | https://www.petmd.com/horse/behavior/why-do-horses-paw-the-ground and https://equimed.com/health-centers/behavior/articles/mutual-grooming-in-horses-you-scratch-my-back-ill-scratch-yours | Seen |
| S17 | Levade 30-35 deg, pesade about 45, capriole | https://en.wikipedia.org/wiki/Airs_above_the_ground | Read |
| S18 | Flehmen posture; foals within hours of birth | https://madbarn.com/flehmen-response-in-horses/ | Read |
| S19 | Spring damping ranges | https://masterallarts.pages.dev/learn/threejs-from-zero/s3-05-procedural-animation/ | Read |
| S20 | Resting one hindleg on the toe while the other locks | https://en.wikipedia.org/wiki/Stay_apparatus | Seen |

**Not found, so judged:** swing-phase joint angles for ponies or foals; the timing of a
yawn, sneeze, flehmen or lying down in seconds; how long a levade is held; foals
scratching with a hind hoof; anything measured on hair. All leg angles in section 3
are solved from this skeleton, not measured from an animal.
