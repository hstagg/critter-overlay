# Turtle: movement study

The study step (`docs/release-3.7-plan.md` section 5) for redrawing the turtle
from a 3D model. Section 3 is the part to animate from.

**The idea in one line:** it is a small slow person carrying a house. The house
never bends. Everything it feels shows in what comes out of the house, how far,
and how long it waits first.

## 0. How to read the numbers

- **Unit** = one unit of today's rig art. 1 unit = 0.34 px on screen at zoom 1.
  Standing height is 154 units, which is only **52 px**. A change under 6 units
  (2 px) cannot be seen. When unsure, go bigger or leave it out.
- **Yaw**: 0 = faces the viewer, 90 = side on facing screen left (as today's
  art; the game mirrors it), 180 = faces away. Turning to its own right is plus.
- **P** shell pitch, nose-down plus. **R** shell roll, its own left side down
  plus (near side down at yaw 90; viewer's right down at yaw 0). Degrees.
- **H** height of the shell, change as % of 154 units. 0 = standing, **-22 =
  plastron on the ground**, +9 = highest tiptoe. 1% = 1.5 units.
- **N** neck: 0 = out of sight in the shell, 0.15 = eyes in the dark, 0.35 =
  face level with the rim, 0.6 = half out, 1 = normal, 1.5 = long stretch.
- **Head** = yaw/pitch/roll in the world, not relative to the shell. The neck
  makes up the difference; keep head yaw within 60 of body yaw.
- **Legs** are its own left/right: LF, RF, LH, RH. At yaw 90 the left pair is
  near the viewer. `P` planted at home (60 fore/aft and 66 either side of the
  shell's centre). `f20`/`b20` forward/back, `o8` outward, in units. `L12`
  lifted 12. `E0.5` not bearing weight, half out of the shell (E0 = inside).
  `door` = forearm folded across the front opening.
- Planted feet stay still **in the world** while the shell moves over them.
  `shift` in the last column moves the shell over its feet.
- A row's time is when the pose is *reached*. Same pose on two rows = a hold.

**Floor test** (check by script): the rim's low edge must stay above ground.
`22 + H >= sqrt((62 sin P)^2 + (70 sin R)^2)`. The tables here pass it, to
within 3% (the plastron is slightly rounded, so it can rock).

## 1. What it does today

The lengths are from `behaviours.gd` and `pairs.gd`. "Before" frames:
`critter-soak\before-3.7\duckling-turtle\pick\turtle\common\`.

### Faults that run through everything

1. **The shell is rubber.** The shared squash spring (0.7 to 1.3) and the breath
   (3.5% taller) scale the whole body. A rigid shell is what makes it a turtle.
2. **The head is a sticker** in front of the shell. It never goes in or out; it
   shrinks (to 15%) in the tuck, so for some frames there is a tiny button face
   with shut eyes on the rim.
3. **The tail and hind legs do nothing.** The tail is painted onto the shell.
   Sitting, there are only two feet.
4. **The plod is a scuttle.** One full cycle covers 15 px, at 28 px/s, so it
   takes 0.54 s: nearly two strides a second. A real one takes one to three
   seconds. The feet lift 4 units, 1.3 px, so they appear to shuffle.
5. **Planted feet slide about 1 px.** The surge moves the body
   (`_gait_speed`) but not the gait phase (`_advance_gait`).
6. **It borrows a kitten's timing.** Most idles are over in a second or so. No
   anticipation, no holds, front face to side face in one frame.

### Its idles (all from the front view unless said)

| Move | Length | Weak because |
|---|---|---|
| stretch (side) | 1.6-2.0 s | Front legs poke forward, shell tips 4 degrees. The neck, the one thing a turtle can stretch, moves 14 units |
| yawn | 0.9-1.2 s | A small mouth appears; the head tips 7 degrees flat in the picture |
| sit_and_look | 2-4 s | Eyes slide 6 units, head 2. Looks like a still |
| nap | 8-16 s | Side on, head on the floor, eyes shut. Cosy, but arrives by a cut and the legs vanish |
| wake_up | 0.6-0.9 s | Two blinks |
| sneeze | 0.6-0.8 s | Head dips, puffs. No wind-up you can see |
| shake_off | 0.7-1.0 s | Whole drawing rocks at 7 Hz; on a 24 fps film that is noise |
| look_at_cursor | 1.5-2.5 s | Head tilts like a dial (roll) and never turns |
| listen | 1.0-1.6 s | It is an ear move. With no ears it is a 7 degree tilt |
| head_tuck | 2-4 s | See below. Weight 1 and a 120 s cooldown, so the signature is among its rarest moves |

**head_tuck today:** head shrinks and feet squash upwards together in 0.35 s,
shell drops 5 units. As the feet are gone but the shell has not come down, it
**hovers** about 30 units over the ground. Then the whole thing plays backwards
in 0.9 s. There is no fright, no thud, no looking.

### Shared moves

| Move | Length | Today and what is weak |
|---|---|---|
| walk | 3-8 s | Faults 4 and 5. Legs swing in diagonal pairs exactly together, duty 0.5: a trot |
| turn round | instant | Mirrors in one frame |
| sit | 2-6 s | Front view, standing, two feet. Good face. Not sitting |
| dragged | while held | No pose at all: frozen, blinking, mid-step |
| sliding / thrown | until it stops | The held drawing spins like a wheel in the plane of the screen. Off the screen above 3000 px/s |
| falling | - | There is none. Let go gently it stays where it is; the only air time is a hop |
| hop (`poke`) | 0.47 s | 49 px up, almost its own height. Light as a flea. From bump and play_bow (a click pops it instead) |
| landing | spring | Shell squashes |
| dizzy | 2.4-3.2 s | Leans side to side, feet leaving the ground. Stars do the work |
| climb | edge walkers | The walk turned 90 degrees, head upright on top of the shell's end. Feet hardly touch the wall |
| tickle | 1.6-2.2 s | Whole drawing tilts 6 degrees at 3 Hz with its feet in the air. Good open mouth |
| hello | 1.2-1.5 s | 25 px hop, eyes shut |
| dance (disco headphones) | 3-5 s | Leans 8 degrees at 2 Hz |
| fly (aviator cap) | 3.5-5 s | Standing pose slides up 46 px |
| celebrate (confetti crown) | 1.4-1.8 s | Standing pose jumps up to 75 px |

### Its half of the pairs

| Pair | Length | Today and what is weak |
|---|---|---|
| sniff | 0.8-1.5 s | Walking over it plays `listen`; approached, it plays `look_at_cursor`. Nobody sniffs |
| stare_contest | 2-4 s | Both look. The loser gives an ear flick, **which a turtle cannot do, so when it loses nothing happens** |
| play_bow | 1.6-2.0 s | `stretch`, then the one that walked over hops 49 px |
| mutual_groom | 3.2-3.6 s | The other washes, it looks on |
| sit_together | 4-7 s | Both nap, side by side, unaware |
| bump | instant | Both hop 49 px and turn away. No contact |
| panda_snuggle | 3-5 s | The panda washes, it looks on |

## 2. The animal

- **Footfall.** Hermann's tortoises always walked in a lateral sequence with
  diagonal couplets: hind, then the front of the same side, then the other hind.
  A front foot and the opposite hind swing nearly together, the front first.
  Duty factor averaged 0.69 to 0.78 in three animals
  ([Schmidt et al. 2016](https://journals.biologists.com/jeb/article/219/17/2693/15373/Shoulder-girdle-rotation-forelimb-movement-and-the)).
  Spur-thighed tortoises: 0.78 at any speed, one gait only, 0.35 to 0.98 strides
  a second and 7 to 11 cm a stride from 1.2 to 6 m/min, worked out from their fitted lines
  ([Ewart et al. 2022a](https://pmc.ncbi.nlm.nih.gov/articles/PMC9312080/)).
- **Support.** Heavy or cold giants keep three feet down; a moderate walk has
  moments on two opposite feet
  ([San Diego Zoo, behaviour](https://ielc.libguides.com/sdzg/factsheets/galapagostortoises/behavior)).
- **Not smooth.** Giants recover only 30% of their energy as a pendulum: each
  step is a fresh heave
  ([Zani et al. 2005](https://pure.psu.edu/en/publications/giant-gal%C3%A1pagos-tortoises-walk-without-inverted-pendulum-mechanic/)),
  about 2 cm up per step
  ([abstract](https://sicb.org/?p=34601)). In Hermann's the forward push peaks
  while a front foot swings; the body is slowest as a hind foot lands.
- **Sway.** Mean shell rotations in walking animals are typically 4 to 10
  degrees, and single turtle walks reach about 25. Roll is the biggest part in
  two of three species measured
  ([Sellers et al.](https://cronfa.swansea.ac.uk/Record/cronfa54311)). Those are
  water turtles; I found no such figures for a tortoise. The walk below uses 5.
- **Legs.** The hind legs are columns, the front ones flattened and
  shovel-like, and they cover the opening when drawn in
  ([San Diego Zoo, desert tortoise](https://ielc.libguides.com/sdzg/factsheets/deserttortoise/characteristics)).
  The front limb works out to the side: the foot lands far forward (55 degrees)
  and hardly passes behind the shoulder (Schmidt).
- **Going in.** The neck folds in one upright plane into an S and the head comes
  straight back between the shoulders
  ([Anquetin et al. 2017](https://link.springer.com/10.1038/srep42376)). The
  hiss is lung air pushed out by the limbs coming in, not a voice
  ([All Turtles](https://www.allturtles.com/turtle-hissing/)). Giants alarmed on
  their feet **drop flat**, with a blast of air; another defence is front low,
  hind legs straight, rump and shell tilted at the threat (San Diego Zoo).
- **Coming out.** No timed study found. Younger tortoises put their heads out
  sooner; the oldest stay motionless longest
  ([Discover](https://www.discovermagazine.com/worst-case-scenario-survival-handbook-for-tortoises-12347)).
  The order nose, pause, eyes, neck, feet comes from the brief and from
  keepers' accounts. So: the baby (Epic) version may peek sooner.
- **Stretching up.** When finches come to clean them, giants rise high on their
  legs and hold the neck out. Rank is settled by who can stretch the neck
  higher (San Diego Zoo). Both are gifts to us: see mutual_groom and stare_contest.
- **Smelling.** Gopher tortoises give a short nod or head reach of about 2 s at
  a smell, over 10 s of bobbing in courtship
  ([abstract](https://sicb.org/?p=11639)). Keep friendly bobs short: two or three.
- **Rest.** About 16 hours a day. Plastron down, legs limp, head on the ground,
  eyes shut (San Diego Zoo). Basking turtles hold legs and neck out straight,
  the "Superman pose" ([Popular Science](https://www.popsci.com/environment/why-turtles-bask-superman-pose/)).
- **Righting.** Always a sideways roll. Head waggle and leg swings start at
  once, at about 14 a second, five times walking rate; the body turns in a circle
  until a foot catches. 12.6 minutes on average, and never on a hard floor
  ([Ewart et al. 2022b](https://link.springer.com/10.1038/s41598-021-04273-w)).
- **Shell scratch.** Zoo keepers and owners report the hind end wiggling side
  to side when the shell is scratched
  ([Philadelphia Zoo](https://inquirer.com/news/turtle-tortoise-shell-scratcher-philadelphia-zoo-20200717.html)).
  Whether it is pleasure is argued over; for us it is.
- **Sneeze** is a tiny squeak ([All Turtles](https://www.allturtles.com/turtle-sneezing/)).
- **Climbing.** Tortoises from rugged ground are willing to drop off high steps
  ([2013 study of Hermann's tortoises](https://hal.archives-ouvertes.fr/hal-00746973)).
- **Not found in a source, so from judgement:** how it yawns, turns on the spot,
  paddles when lifted, climbs with its claws, and which end rises first. A zoo
  piece says giants
  [load the front legs, then push with the back](https://stories.sandiegozoo.org/?p=130104).

## 3. The moves

### 3.0 Rules for all of them

1. **The shell is one solid.** No scaling, ever: turn off the squash spring and
   body breath for it. Weight shows in the legs bending, the shell dropping and
   *rocking*: after any thud it rocks 4, -2, 1 degrees at 5 frames a swing.
2. **Order of parts.** Eyes, then head, then neck, then shell, then feet, tail
   last. At least 3 frames between each. The tail is the full stop: most moves
   end on it.
3. **In is fast, out is slow.** Head in: 3 to 4 frames. Out: 20 or more.
4. **One beat of nothing** before it reacts, about 0.3 s. That pause is the
   character.
5. **Hold what is funny**, not what is busy. Holds cost no frames.
6. **The front opening must exist.** An arch in the front rim 110 wide, 40 high
   with the plastron down, dark warm brown inside, a cream plastron lip below. A
   104 unit head cannot truly pass through it. Cheat by hiding, not shrinking:
   the head slides back at full size (0.88 at the least), the arch crops it, and
   it darkens to 55% by N 0.15. Through the arch you then see the band of the
   face with both eyes, which is the peek. Never again a tiny whole face.
7. **Eyes are a separate layer** (open, half, shut, arcs, wide; pupils moved by
   code) so blinks and holds need no drawings. In the dark show just the
   highlights first.
8. **Hats don't go in.** As the head withdraws, the hat sits down on the front
   of the shell above the arch and lifts off again on the head. It is a joke in
   itself, and avoids a hat through a rim. Glasses go in with the face.
9. No bend over 25 degrees a frame. The snap in moves the neck in depth, so it
   passes easily.

### 3.1 The rest poses

| Pose | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STAND | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose, tip down | open |
| SIT | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open |
| DOWN | 15 | 0 | 0 | -22 | 0.95 | 5/0/0 | E0.6 f16 o12 | E0.6 f16 o12 | E0.5 o10 | E0.5 o10 | out | open |
| NAP | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | shut |
| TUCK | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut |

- Changed on 24 Dec for the whole cast's rule (kit.md): standing and walking keep the face to the player, head yaw 34, not 72.
- **STAND** turns the face 18 degrees towards the viewer so the far eye just
  shows. The body stays at 90 while walking, or the feet would crab.
- **SIT** is the one change of pose. Today's is standing seen from the front.
  Now its rump is on the floor, its front legs prop it up and its hind feet stick
  out either side with the toes up, like a toddler. The front rim stays about
  where it is today, so face and outline match. Yaw 15, not 0: enough to show the
  dome is round, and it leans towards the way it faces. *Alternative: yaw 0,
  closer to today, flatter.*
- **NAP** is three-quarter instead of side on, so the sleeping face shows; cheek
  on the floor, one hind leg left out behind with its sole up.

**Breathing** (SIT 3.4 s, NAP 4.6 s, 8 drawings played there and back): neck
+/-0.03, throat out 4 units, legs slide 3 units in and out of their sockets. The
shell does not move. In a nap add a throat pump only.

**Fidget** in SIT, each 6 to 10 s: tail flick, or hind toes spread and close
(both 6 drawings), or weight from one front foot to the other (R +/-3).

### 3.2 Walk

*A heavy little thing hauling itself along, one foot at a time, in no hurry.*
Best at yaw 90. 24 drawings, 72 units a cycle, **3 units a drawing on average**.
Advance the frame by distance covered, never by time. At 1 s a cycle that is
24 px/s. *Choice: slow the range from 22-34 px/s to 18-28.*

First half (frames 0 to 12). Frames 12 to 24 are the same with left and right
swapped and the signs of R and of yaw's swing flipped.

| f | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 90 | 1 | -2 | -2 | 0.97 | 72/1/0 | P f24 | P b12 | P b8 | P f28 | left | open | 0 | RH lands, almost stopped |
| 3 | 91 | 0 | 2 | 0 | 0.95 | 72/0/0 | P f19 | P b17 | P b13 | P f23 | mid | open | 0 | leans onto its left: the wind-up |
| 5 | 90 | -1 | 5 | 1 | 1.0 | 72/-3/0 | P f13 | L2 b23 | P b19 | P f17 | mid | open | 0 | RF peels off, heel first |
| 7 | 88 | -2 | 5 | 1 | 1.08 | 72/-3/0 | P f4 | L12 b2 | L2 b28 | P f8 | right | open | 0 | LH lifts: two feet down, quickest |
| 8.5 | 87 | 0 | 2 | 0 | 1.12 | 72/-1/0 | P b3 | L10 f18 | L9 b4 | P f1 | right | open | 0 | head reaches; it starts to tip onto RF |
| 10 | 87 | 3 | -2 | -2 | 1.06 | 72/3/0 | P b8 | P f28 | L10 f18 | P b4 | right | open | 0 | RF **lands**, weight drops on it |
| 12 | 90 | 1 | 2 | -2 | 0.97 | 72/1/0 | P b12 | P f24 | P f28 | P b8 | right | open | 0 | LH lands: mirror of frame 0 |

- Duty 0.79: five drawings in the air, nineteen down. All four are down in
  frames 0-5 and 12-17. **Those windows are the only places it may stop.**
- Ground covered per drawing, frames 0 to 12: 1.4 1.6 2.2 2.8 3.4 4.0 4.4 4.6 4.2
  3.4 2.4 1.6 = 36. Put it in the frame record so the game moves the window by
  it, and planted feet cannot slide.
- Lifted feet rise fast, hang, then **stamp** in one drawing. Toes hang behind
  the ankle on the way up and flatten on landing.
- The head stays level while the shell sways: N and head pitch lag P by two drawings.
- **Start**: from STAND, 8 drawings: neck to 1.15 first, as if deciding, then
  the shell leans and RF goes. **Stop**: 8 drawings: last hind foot steps up
  level, shell rocks forward 3, back -1, tail flicks.
- Other angles use the same cycle: yaw 45 (24 drawings), 0 and 180 (24 each)
  only if the critter ever truly walks that way. The waddle reads best from 0
  and 180: raise R to 7 there. From behind, the tail swings and the soles show.

### 3.3 Turning round, and sitting down

*It looks over its shoulder, thinks, then shuffles its house round after its head.*

One set of drawings does three jobs. `T-IN` turns STAND (90) to yaw 15.
`T-OUT` turns yaw 15 to 90. Turning round = T-IN, a 6 drawing bridge from 15 to
-15, then T-OUT mirrored. 46 drawings of travel, 26 bought twice over by sitting
and standing.

**T-IN then rump down = STAND to SIT**, 1.4 s, 34 drawings (20 + 14):

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.20 | 88 | 0 | 2 | 0 | 1.05 | 24/-2/0 | P | P | P | P | loose | open | 0 | head goes first |
| 0.35 | 68 | 0 | 4 | 0 | 1.0 | 18/0/0 | P | L10 o14 | L8 | P | loose | open | 0 | first shuffle, RF and LH |
| 0.55 | 42 | 0 | -4 | 0 | 1.0 | 8/0/0 | L10 | P | P | L8 o10 | swings | open | 0 | second, LF and RH |
| 0.83 | 15 | 0 | 0 | 0 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | P | P | swings | open | 0 | square. End of T-IN |
| 0.95 | 15 | 2 | 0 | -2 | 1.05 | 5/3/0 | P f10 o8 | P f10 o8 | P | P | up | half | 0 | feels behind for the floor |
| 1.12 | 15 | -9 | 0 | -12 | 0.92 | 5/-3/0 | P f10 o8 | P f10 o8 | E0.4 f10 | E0.4 f10 | trapped | shut | 0 | **plonk** |
| 1.40 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | hind feet pop out to the front. SIT |

**SIT to STAND**, 1.3 s, 32 drawings (12 up, 20 T-OUT): shift f10 and P +3
over the front feet (0.2 s, the heave is visible: eyes shut), hind legs draw
under, rump rises past level (H +2) and settles at 0.5 s; then T-OUT as T-IN's
steps, **head leading again** (head 40 at 0.6 s, 72 at 0.9 s), arriving 1.3 s.

Shuffles are short and quick inside a slow turn: 5 drawings each, a stamp apiece.

### 3.4 head_tuck: the signature

*Something startles it, the house slams shut; then, bit by bit, it finds the
courage to look.* From SIT, returns to SIT. 4 to 6.5 s. Best at yaw 15: you must
see into the arch.

**It should happen more**: weight 2.5, cooldown 45 s (the hedgehog's `ball_up`
has 3.5 and 45). Pick an ending at random: A 50%, B 30%, C 20%.

**IN** (shared by all, 20 drawings, 0.95 s):

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.10 | 15 | -9 | 0 | -12 | 1.12 | 5/-6/0 | P f10 o8 | P f10 o8 | E0.7 f20 o14 | E0.7 f20 o14 | stiff | wide | 0.15 | jolts taller |
| 0.40 | 15 | -9 | 0 | -12 | 1.12 | 5/-6/0 | P f10 o8 | P f10 o8 | E0.7 f20 o14 | E0.7 f20 o14 | stiff | wide | 0.15 | **frozen.** The beat of nothing |
| 0.48 | 15 | -7 | 0 | -13 | 0.6 | 10/4/0 | P f10 o8 | P f10 o8 | E0.4 f10 | E0.4 f10 | stiff | shut | 0 | head shoots straight back |
| 0.56 | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0.4 f14 | E0.4 f14 | E0 | E0 | stiff | shut | 0 | legs gone, shell **drops** |
| 0.64 | 15 | 3 | 0 | -21 | 0 | 15/0/0 | E0.2 door | E0.2 door | E0 | E0 | stiff | shut | 0 | rocks forward; breath puffs out at both sides of the arch |
| 0.80 | 15 | -2 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | stiff | shut | 0 | doors meet in the middle; rocks back |
| 0.95 | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | still. The tail, forgotten, whips in last. TUCK |

The fall is 2 drawings, nothing eased. The three rocks do ease. The doors: right
forearm first, left over it, scales outward, toes down.

Hold TUCK 0.7 to 1.2 s. **Nothing moves.** (No breath: it is holding it.)

**A. The slow peek** (4.0 s; it looks before it commits a leg, and comes out in two pushes with its eyes open):

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | TUCK |
| 0.28 | 15 | 0 | 0 | -22 | 0.2 | 15/0/0 | E0 | E0 | E0 | E0 | in | shut | 0 | doors part. Dark inside |
| 0.36 | 15 | 0 | 0 | -22 | 0.2 | 15/0/0 | E0 | E0 | E0 | E0 | in | open | 0 | two eyes come on in the dark |
| 1.05 | 15 | 0 | 0 | -22 | 0.2 | 15/0/0 | E0 | E0 | E0 | E0 | in | open | 0 | hold; pupils left, 0.2 s, then right |
| 1.45 | 15 | -7 | 0 | -14 | 0.38 | 15/-4/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | the front lifts **like a lid**, nose to the rim, two sniffs (N +/-0.04) |
| 1.88 | 15 | -7 | 0 | -14 | 0.38 | 15/-4/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | hold. One blink |
| 2.20 | 15 | -7 | 0 | -14 | 0.64 | 4/-2/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | first push: nose and eyes past the rim |
| 2.46 | 15 | -7 | 0 | -14 | 0.66 | -2/-2/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | holds there, eyes one way |
| 2.86 | 15 | -7 | 0 | -14 | 0.95 | -20/0/0 | P f4 | P f4 | E0.2 | E0.2 | in | open | 0 | second push: head out sideways, looks one way |
| 3.22 | 15 | -7 | 0 | -14 | 0.98 | 38/0/0 | P f4 | P f4 | E0.3 f10 | E0.3 f10 | out | open | 0 | and the other |
| 3.56 | 15 | -9 | 0 | -12 | 1.08 | 5/-4/0 | L6 f12 o8 | P f10 o8 | E0.4 f16 o14 | E0.6 f20 o14 | flick | open | 0 | front feet step out one at a time |
| 4.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | arcs | 0 | all clear: small sigh, smile. SIT |

**B. One eye, then a second look** (3.9 s, 34 drawings plus A from 1.75 s):

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | TUCK |
| 0.25 | 15 | 0 | 0 | -22 | 0.2 | 28/0/12 | E0.2 door, slid 30 aside | E0 door | E0 | E0 | in | shut | 0 | one door slides open, like a letterbox |
| 0.35 | 15 | 0 | 0 | -22 | 0.25 | 28/0/12 | E0.2 door, slid 30 aside | E0 door | E0 | E0 | in | left eye wide | 0 | **one big eye** fills the gap |
| 1.00 | 15 | 0 | 0 | -22 | 0.25 | 28/0/12 | E0.2 door, slid 30 aside | E0 door | E0 | E0 | in | left eye wide | 0 | hold. Pupil left, up, then at **you** |
| 1.08 | 15 | 2 | 0 | -21 | 0.05 | 20/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | clap: shut again, a rock and a tiny puff |
| 1.80 | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | hold, longer than is comfortable |
| 2.40 | 15 | -7 | 0 | -14 | 0.38 | 15/-4/0 | P f4 | P f4 | E0 | E0 | in | half | 0 | the lid rises very slowly, both eyes narrowed |
| 2.75 | 15 | -7 | 0 | -14 | 0.38 | 15/-4/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | hold, a blink, then join A at 2.20 |
| 3.90 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |

**C. False start** (2.9 s, 24 drawings plus A): plays A to 1.75 at one and a
quarter times speed, whole head out, confident; pupils jump to the pointer;
**hold 0.35 s, eyes wide**; head snaps in (4 drawings, reuse IN 0.40 to 0.64 with
the shell already low). Hold 0.5 s. Then only the nose, sniff, sniff; and A from
1.40. *Extra, if there is budget: D. The legs come out and the shell stands and
takes two steps with no head. It stops. Turns to you. The head pops out.*

Easing for every "out": slow in, slow out, each stage slightly overshooting
(N +0.05) then easing back, as if it nearly dared more.

### 3.5 Nap, and waking

*It lets itself down with a sigh and its chin finds the floor.* SIT to NAP,
1.9 s, 32 drawings; asleep 8 to 16 s; yaw 40.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | half | 0 | SIT, lids heavy |
| 0.35 | 24 | -8 | 3 | -12 | 1.0 | 12/8/0 | P f10 o8 | L8 f14 o14 | E0.6 o14 | E0.6 o14 | behind | half | 0 | shuffles round on its rump |
| 0.70 | 40 | -6 | -2 | -14 | 1.05 | 26/14/0 | L8 f18 | P f10 o14 | E0.5 o12 | E0.5 o12 | behind | shut | 0 | nods; head drops |
| 0.85 | 40 | -7 | 0 | -13 | 1.1 | 28/-4/0 | P f18 | P f10 o14 | E0.5 o12 | E0.5 o12 | behind | open | 0 | catches itself |
| 1.15 | 40 | 0 | 0 | -22 | 1.0 | 30/2/0 | E0.6 f20 o10 | E0.6 f10 o14 | E0.5 b6 o10 | E0.5 o12 | out | half | 0 | front legs give way, slow: 7 drawings. Soft puff |
| 1.50 | 40 | 0 | 0 | -22 | 1.2 | 30/8/6 | E0.9 f24 o10 | E0.7 f10 o14 | E0.7 b18 o8 | E0.5 o12 | out | half | 0 | neck slides out, chin touches |
| 1.90 | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | shut | 0 | cheek rolls down, hind leg slides out behind. NAP |

Drop the caught-itself nod (0.70 to 0.85) one time in two. *Dream, once a nap,
8 drawings:* the near feet walk two tiny steps in the air, mouth twitches.

**Waking** (`wake_up`, NAP to SIT, 2.6 s, 34 drawings). *First one eye, then
the other, then the rest of it.*

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | shut | 0 | NAP |
| 0.30 | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | left open | 0 | one eye |
| 0.62 | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | twitch | left open | 0 | held: what's all this? |
| 0.72 | 40 | 0 | 0 | -22 | 1.12 | 30/2/6 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | twitch | open | 0 | then the other |
| 1.05 | 40 | 0 | 0 | -22 | 1.15 | 4/-12/-6 | E0.8 f20 o10 | E0.7 f12 o14 | E0.8 b16 o8 | E0.5 o12 | up | open | 0 | the head comes up and round to you |
| 1.32 | 40 | 0 | 0 | -22 | 1.15 | 4/-12/-6 | E0.8 f20 o10 | E0.7 f12 o14 | E0.8 b16 o8 | E0.5 o12 | up | open | 0 | looks |
| 1.50 | 34 | 0 | 0 | -21 | 0.9 | 18/6/0 | E0.85 f18 o9 | E0.7 f12 o14 | E0.6 o12 | E0.6 o12 | up | open | 0 | plants both front feet, gathers |
| 1.80 | 25 | -10 | 0 | -11 | 1.05 | 10/-6/0 | P f12 o8 | P f12 o8 | E0.6 f12 o14 | E0.6 f12 o14 | behind | open | 0 | **push**: front end up, too far |
| 2.10 | 15 | -8 | 2 | -13 | 1.0 | 5/2/0 | L5 f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | shuffles square |
| 2.60 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | flick | open | 0 | two slow blinks. SIT |

As an idle from SIT, `wake_up` makes no sense: drop it there and play it only
on waking. When something startles it awake, start at 1.15 s with eyes wide.

### 3.6 stretch

*The longest stretch such a short animal can manage, right down to one back
toe.* Yaw 90, STAND to STAND, 3.2 s, 44 drawings. Any waking may lead into it.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.35 | 90 | -3 | 0 | -5 | 0.75 | 74/6/0 | P | P | P | P | down | half | 0 | draws in and back (shift b12) |
| 0.60 | 90 | -1 | 3 | -5 | 0.85 | 74/2/0 | P | L8 f22 | P | P | down | half | 0 | one front foot walks out |
| 0.85 | 90 | 4 | -3 | -7 | 1.0 | 74/0/0 | L8 f22 | P f28 | P | P | mid | shut | 0 | and the other |
| 1.35 | 90 | 6 | 0 | -7 | 1.5 | 76/-14/0 | P f28 | P f28 | P | P | straight up | shut | 0 | rump high, neck **out and out** (shift f8) |
| 1.75 | 90 | 1 | 4 | -5 | 1.45 | 76/-10/0 | P f28 | P f28 | P | L14 b36 | up | shut | 0 | the far hind leg goes out behind, straight, toes spread |
| 2.25 | 90 | 1 | 4 | -5 | 1.5 | 76/-12/0 | P f28 | P f28 | P | L16 b40 | quivers | shut | 0 | hold, with a tremble: 2 drawings swapped, +/-1.5 units |
| 2.55 | 90 | 2 | 0 | -6 | 1.1 | 74/2/0 | P f28 | P f28 | P | P | drops | half | 0 | lets go all at once |
| 2.85 | 90 | 0 | 3 | -3 | 1.0 | 72/2/0 | P f28 | L8 | P | P | loose | half | 0 | front feet step home |
| 3.20 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | flick | open | 0 | LF home at 3.0; STAND |

Use the **near** hind leg instead (LH) if the far one hides behind the shell in
the model; it must be seen.

### 3.7 yawn

*A yawn far too big for it.* SIT, head turned to three-quarter so the mouth has
depth. 2.5 s, 34 drawings.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.35 | 15 | -7 | 0 | -13 | 0.8 | 15/8/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | half | 0.1 | sinks in, chin down: here it comes |
| 0.80 | 15 | -10 | 0 | -11 | 1.3 | 25/-24/0 | P f10 o8 | P f10 o8 | E0.8 f24 o14 | E0.8 f24 o14 | stiff | shut | 0.8 | neck climbs, mouth opens as it rises |
| 1.05 | 15 | -10 | 0 | -11 | 1.35 | 25/-32/4 | P f10 o8 | P f10 o8 | E0.8 f24 o14 | E0.8 f24 o14 | stiff | shut | 1 | widest; hind toes spread |
| 1.50 | 15 | -10 | 0 | -11 | 1.35 | 25/-32/-4 | P f10 o8 | P f10 o8 | E0.8 f24 o14 | E0.8 f24 o14 | stiff | shut | 1 | hold; only the head rolls 4 to -4 |
| 1.70 | 15 | -7 | 0 | -14 | 0.9 | 15/6/0 | P f10 o8 | P f10 o8 | E0.5 f18 o14 | E0.5 f18 o14 | behind | shut | 0 | **clop** |
| 2.10 | 15 | -11 | 0 | -15 | 0.95 | 8/2/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | half | 0.2 | smacks its lips twice |
| 2.50 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |

A turtle's mouth is a beak with no teeth: a wide pink wedge, small tongue flat
in the bottom.

### 3.8 Looking: look_at_cursor and sit_and_look

*Its head comes round after you, slowly, and stops exactly on you.* The game
picks the frame, so draw a **fan** rather than a clip. From SIT: head yaw -50 to
60 in steps of 10 (12 drawings) at pitch -4, and the same at pitch -26 for a
pointer above (12). 24 drawings. Pupils move in code for the rest.

- N by angle: 1.0 facing front, 1.12 at the ends (the neck must come out past
  the rim to turn). Past 40 degrees the shell leans after the head, R +/-3, and
  the front foot on that side bends.
- **Speed:** at most 90 degrees a second, 0.25 s of waiting before it starts, pupils
  jump first. Eased, 3 degrees of overshoot. Slowness is the joke: a pointer
  going back and forth is never caught.
- **look_at_cursor**, 2 to 3 s: follow; ends with one slow blink at you.
- **sit_and_look**, 3.6 s, all fan: pupils left, head to -40 (0.7 s), hold 0.6 s, a
  blink, pupils right, head to 50 (0.9 s), hold 0.6 s, back to 5 with N 1.05 and
  settle. Uneven holds, or it is a fan on a desk.

### 3.9 listen

*Did you hear that?* No ears, so it freezes and lends its whole head. SIT, 2.2 s,
20 drawings.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.15 | 15 | -11 | 0 | -15 | 0.9 | 5/2/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | wide | 0 | tiny duck; pupils go to the side |
| 0.50 | 15 | -9 | 0 | -12 | 1.3 | 25/-6/16 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | wide | 0 | neck up, head cocked |
| 1.05 | 15 | -9 | 0 | -12 | 1.3 | 25/-6/16 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | wide | 0 | dead still |
| 1.25 | 15 | -9 | 0 | -12 | 1.3 | 20/-6/-14 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | open | 0 | cocks it the other way, 5 drawings |
| 1.75 | 15 | -9 | 0 | -12 | 1.3 | 20/-6/-14 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | open | 0 | still |
| 2.20 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | drops | half | 0 | nothing. Sinks back. SIT |

### 3.10 sneeze

*A very small sneeze with a kick like a cannon: it blows its own head into its
shell.* SIT, 2.3 s, 30 drawings.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.25 | 15 | -11 | 0 | -15 | 1.1 | 12/-10/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | half | 0.2 | ah... |
| 0.45 | 15 | -9 | 0 | -12 | 1.05 | 12/-8/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | half | 0.15 | it nearly passes |
| 0.75 | 15 | -11 | 0 | -10 | 1.35 | 12/-26/0 | P f10 o8 | P f10 o8 | E0.7 f20 o14 | E0.7 f20 o14 | up | shut | 0.5 | AH... Hold 0.12 s |
| 0.92 | 15 | -4 | 0 | -16 | 1.3 | 12/18/0 | P f10 o8 | P f10 o8 | E0.4 f16 o12 | E0.4 f16 o12 | flung out | shut | 0.9 | **choo**: 2 drawings, puffs off the nose |
| 1.03 | 15 | -9 | 0 | -12 | 0.15 | 15/0/0 | P f16 o8 | P f16 o8 | E0.3 f10 | E0.3 f10 | stiff | shut | 0 | recoil: head shot into the arch, shell skids back 8 units |
| 1.50 | 15 | -11 | 0 | -15 | 0.15 | 15/0/0 | P f16 o8 | P f16 o8 | E0.4 f14 o12 | E0.4 f14 o12 | down | wide | 0 | hold. Two round eyes in the dark: who did that? |
| 1.90 | 15 | -11 | 0 | -15 | 0.8 | 5/0/0 | P f16 o8 | P f16 o8 | E0.6 f20 o14 | E0.6 f20 o14 | down | open | 0 | slides out |
| 2.30 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | flick | open | 0 | small sniff, front feet shuffle up. SIT |

### 3.11 shake_off

*It shakes itself like a dog, and the house goes on wobbling after it has
stopped.* SIT to SIT via all four feet. 2.1 s, 34 drawings.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.35 | 15 | 0 | 0 | -5 | 0.85 | 10/6/0 | P f10 o14 | P f10 o14 | P o10 | P o10 | down | shut | 0 | gets up, feet wide, head low |
| 0.48 | 15 | 0 | 0 | -5 | 1.1 | 40/4/14 | P f10 o14 | P f10 o14 | P o10 | P o10 | down | shut | 0 | the head starts alone |
| 0.60 | 15 | 0 | 9 | -5 | 1.1 | -15/4/-14 | P f10 o14 | P f10 o14 | P o10 | P o10 | right | shut | 0 | shell joins, always the other way from the head |
| 0.73 | 15 | 0 | -10 | -5 | 1.1 | 40/4/14 | P f10 o14 | P f10 o14 | P o10 | P o10 | left | shut | 0 | 4 a second: 6 drawings a cycle, played twice |
| 1.10 | 15 | 0 | 10 | -5 | 1.05 | -5/2/-8 | P f10 o14 | P f10 o14 | P o10 | P o10 | right | shut | 0 | biggest |
| 1.25 | 15 | 0 | -7 | -5 | 1.0 | 10/0/0 | P f10 o14 | P f10 o14 | P o10 | P o10 | left | open | 0 | the head has stopped, the shell has not |
| 1.50 | 15 | 0 | 3 | -5 | 1.0 | 10/-4/0 | P f10 o14 | P f10 o14 | P o10 | P o10 | right | open | 0 | pupils glance up at it |
| 1.65 | 15 | 0 | 0 | -5 | 1.0 | 8/0/0 | P f10 o14 | P f10 o14 | P o10 | P o10 | flick | open | 0 | the tail shakes last, by itself |
| 2.10 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | plonk (as 3.3). SIT |

### 3.12 tickle: the shell-scratch dance

*You found the spot: its back end takes over.* Rubbing the shell with the
pointer *is* scratching a tortoise's shell, so this must be the best reaction in
the game. Yaw 40, where face and rump both show. IN 0.25 s (6 drawings), loop
0.42 s (10) for as long as the rubbing lasts, OUT 0.7 s (14). Enter from SIT or
STAND: it is lively enough for a quick shuffle to take the turn.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.10 | 28 | -2 | 0 | -8 | 0.85 | 8/4/0 | P f14 | P f14 | P | P | up | wide | 0.2 | oh! |
| 0.25 | 40 | 5 | 0 | -4 | 1.25 | 15/-14/0 | P f14 | P f14 | P o10 | P o10 | up | arcs | 0.6 | rump **up**, chin up |
| 0.25 | 52 | 5 | 8 | -4 | 1.25 | 15/-14/10 | P f14 | P f14 | P o10 | L4 o10 | flung left | arcs | 0.6 | loop: hips one way |
| 0.35 | 40 | 5 | 0 | -1 | 1.35 | 15/-20/0 | P f14 | P f14 | P o10 | P o10 | mid | arcs | 0.8 | through the middle, high |
| 0.46 | 28 | 5 | -8 | -4 | 1.25 | 15/-14/-10 | P f14 | P f14 | L4 o10 | P o10 | flung right | arcs | 0.6 | hips the other way |
| 0.56 | 40 | 5 | 0 | -1 | 1.35 | 15/-20/0 | P f14 | P f14 | P o10 | P o10 | mid | arcs | 0.8 | middle. Loop to 52 |

OUT: the wiggle dies in two swings (yaw +/-6, +/-2), it stays with neck out and
eyes shut for 0.3 s hoping for more, opens one eye, sits. The front feet never
move: the shell swivels about them, and the hind feet patter. **The face stays
still while the body goes mad**; that contrast is the joke.

### 3.13 hello

*It knows you: up it comes, as tall as it goes.* Not a hop; it is too heavy, and
the finch pose says it better. SIT, 2.0 s, 32 drawings.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.20 | 15 | -6 | 0 | -15 | 0.7 | 5/4/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | up | wide | 0 | sees you, sinks |
| 0.50 | 15 | -4 | 0 | 5 | 1.4 | 0/-10/0 | P f10 | P f10 | P | P | up | arcs | 0.5 | **up** on all four toes |
| 0.75 | 15 | -4 | -6 | 4 | 1.25 | 0/2/8 | L46 f44 o26 | P f10 | P | P | wags | arcs | 0.5 | one foot up, a nod |
| 0.95 | 15 | -4 | -6 | 4 | 1.4 | 0/-10/8 | L70 f44 o38 | P f10 | P | P | wags | arcs | 0.6 | waves: toes up, down, up |
| 1.35 | 15 | -4 | -6 | 4 | 1.25 | 0/2/8 | L46 f44 o26 | P f10 | P | P | wags | arcs | 0.5 | second nod and wave |
| 1.60 | 15 | 0 | 0 | -4 | 1.0 | 5/2/0 | P f10 o8 | P f10 o8 | P | P | wags | arcs | 0.2 | foot stamps down |
| 2.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | sits. SIT |

If the bond move must hop for the game's sake, keep the window still and let H
do it.

### 3.14 dance

*Its head goes in and out on the beat.* Only a turtle can dance like this. Yaw
15, on all four feet, 2 beats a second. IN 5 drawings, loop 1.0 s (24), OUT is
the plonk from 3.3.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 22 | 0 | 6 | -7 | 1.3 | 12/0/10 | P f10 o8 | P f10 o8 | P | P | left | arcs | 0.2 | beat 1: head **out**, knees bent |
| 0.25 | 15 | 0 | 0 | 2 | 0.7 | 5/-4/0 | P f10 o8 | L14 f10 o14 | P | P | mid | shut | 0 | off beat: head in, up, one foot lifts |
| 0.50 | 8 | 0 | -6 | -7 | 1.3 | 0/0/-10 | P f10 o8 | P f10 o8 | P | P | right | arcs | 0.2 | beat 2: out the other side |
| 0.75 | 15 | 0 | 0 | 2 | 0.7 | 5/-4/0 | L14 f10 o14 | P f10 o8 | P | P | mid | shut | 0 | off beat |
| 1.00 | 22 | 0 | 6 | -7 | 1.3 | 12/0/10 | P f10 o8 | P f10 o8 | P | P | left | arcs | 0.2 | loop |

Every third loop, **the drop** (1.0 s, 18 drawings): everything in, DOWN on beat
1 (reuse the tuck's fall); two beats of a shut shell nodding, P +/-4; then all
six ends burst out at once on the beat, N 1.4, H 0. Reach each beat pose one
drawing early and hold it for three: a dance is poses, not waving.

### 3.15 fly

*It swims through the air like a sea turtle.* Yaw 65, P -10. IN 0.8 s (14), loop 1.33 s (24),
OUT 0.8 s (14). The game lifts it 46 px.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 65 | -10 | 0 | 0 | 1.3 | 58/-4/0 | E1 up 35 deg | E1 up 35 deg | E0.9 b36 | E0.9 b36 | straight | open | 0.2 | top of the stroke. Hold 3 drawings |
| 0.30 | 65 | -14 | 0 | 0 | 1.25 | 58/-6/0 | E1 level | E1 level | E0.9 b36 | E0.9 b32 | straight | open | 0.3 | press down: body lifts 4 px |
| 0.50 | 65 | -14 | 0 | 0 | 1.2 | 58/-6/0 | E1 down 40 deg, b10 | E1 down 40 deg, b10 | E0.9 b32 | E0.9 b36 | down | arcs | 0.4 | bottom |
| 0.90 | 65 | -8 | 0 | 0 | 1.3 | 58/-2/0 | E0.8 level, blade edge on | E0.8 level, blade edge on | E0.9 b36 | E0.9 b36 | up | open | 0.2 | slow recovery, body sinks 4 px |
| 1.33 | 65 | -10 | 0 | 0 | 1.3 | 58/-4/0 | E1 up 35 deg | E1 up 35 deg | E0.9 b36 | E0.9 b36 | straight | open | 0.2 | loop |

IN: crouch, wiggle, walk two steps faster than it has ever gone, and on the
second the feet miss the floor; it looks down, eyes wide, then arcs. OUT: glides
in P -12, hind feet touch first, runs one step, DOWN with a puff. Down strokes
quick, up strokes slow.

### 3.16 celebrate

*The jump of its life.* It goes up as a shut shell and opens like a star. Yaw 0
at the top. 2.2 s, 36 drawings. Air time is about 0.58 s at full size, so stretch
or hold the star to fit.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.35 | 8 | 3 | 0 | -17 | 0.6 | 5/8/0 | P f10 o8 | P f10 o8 | P o8 | P o8 | trembles | shut | 0 | crouch on four, winds right down. Hold 0.15 s |
| 0.60 | 0 | -6 | 0 | 9 | 1.2 | 0/-10/0 | P f10 | P f10 | P | P | down | shut | 0 | launch, legs straight |
| 0.70 | 0 | 0 | 0 | air | 0 | 0/0/0 | E0 | E0 | E0 | E0 | in | shut | 0 | everything in, on the way up |
| 0.84 | 0 | -8 | 0 | air | 1.4 | 0/-12/0 | E1.1 o30 up | E1.1 o30 up | E1 o24 down | E1 o24 down | out | arcs | 1 | **star** at the top; confetti |
| 1.10 | 0 | 0 | 0 | air | 1.2 | 0/0/0 | E1 o20 | E1 o20 | E0.8 | E0.8 | up | wide | 0.5 | falling, notices |
| 1.18 | 0 | 0 | 0 | -22 | 0.6 | 0/6/0 | E0.8 f10 o30 | E0.8 f10 o30 | E0.7 o26 | E0.7 o26 | up | shut | 0 | **belly flop**, legs flat out, puffs |
| 1.35 | 4 | 3 | 0 | -21 | 0.7 | 4/4/0 | E0.8 f10 o30 | E0.8 f10 o30 | E0.7 o26 | E0.7 o26 | drops | shut | 0 | rocks 4, -2, 1 |
| 1.75 | 10 | 0 | 0 | -22 | 1.3 | 5/-14/0 | E0.8 f10 o30 | E0.8 f10 o30 | E0.7 o26 | E0.7 o26 | wags | arcs | 0.8 | head up, beaming |
| 2.20 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | pushes up as in 3.5. SIT |

### 3.17 Hop and landing

Replace the 49 px flea hop with a **hup**: 8 px. Dips H -8 (0.12 s), front feet
off (P -8), then hind feet; lands front first (3 drawings, P +5, H -10), hind
0.08 s later, rocks once. 0.6 s, 14 drawings, STAND to STAND.
A true landing (from fly or a set-down) ends H -14 with knees bent, then up to
the pose in 6 drawings; from higher, the belly flop above.

### 3.18 Dragged

*You lift it and its legs just carry on walking. It hasn't noticed.* Yaw 25. It
hangs from the pointer by the shell, rear end heavy. IN 0.25 s (6), paddle loop
1.67 s (32), look-down 1.4 s (16), set-down 0.5 s (12).

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 25 | -10 | 0 | 6 | 0.7 | 15/4/0 | E0.8 | E0.8 | E0.8 | E0.8 | stiff | wide | 0.2 | IN: hoisted, legs drop out straight, head ducks |
| 0.25 | 25 | -10 | 2 | 0 | 1.1 | 18/0/0 | E1 f26 | E1 b16 | E1 b16 | E1 f22 | loose | open | 0 | loop starts, calm face, looking ahead |
| 0.67 | 25 | -10 | -2 | 0 | 1.15 | 18/-2/0 | E1 b2 | E0.8 f4 up | E0.8 b2 up | E1 b2 | sways | open | 0 | the walk's own cycle, slower, longer swings |
| 1.08 | 25 | -10 | -2 | 0 | 1.1 | 18/0/0 | E1 b16 | E1 f26 | E1 f22 | E1 b16 | loose | open | 0 | half way, mirror |
| 1.92 | 25 | -10 | 2 | 0 | 1.1 | 18/0/0 | E1 f26 | E1 b16 | E1 b16 | E1 f22 | loose | open | 0 | loop |

- **Look-down**, the first time at 1.9 s, then at random every 6 s: legs slow and stop;
  head pitches 45 down at N 1.3; hold 0.5 s, eyes wide; head comes up, looks at
  the pointer (at you), pitch -20; one blink; the legs start again.
- Dragged quickly (over 900 px/s): N to 0.35, legs to E0.4 clutching the rim,
  eyes shut. It is about to go in.
- The code may swing the finished picture +/-12 degrees about the pointer, on a slow spring.
- **Set-down:** H 0, all legs reach down E1.1 first and *feel* for the floor, take
  the weight (H -8), rise to STAND. Yaw 25 to 90 by T-OUT from its middle.

### 3.19 Sliding, thrown: the curling stone

*Head and legs in, and away it goes, spinning flat on its belly like a curling
stone.* This replaces the cartwheel. The shape turns about its upright axis, so
it is drawn, not rotated: TUCK shell at 24 yaws, 15 degrees apart. The game's
spin (3 to 16 radians a second) picks the drawing; `critter.rotation` stays 0.

- IN: from the clutch above, 4 drawings: ends snap in, H to -22 so it sits on
  the desk. Eyes: two highlights in the arch each time the front comes past.
- Leaning into it: R +5 towards the way it goes. At a bounce off the screen's
  edge, a 3 drawing jolt R 10 and back.
- **Hard throw off the screen**: the same drawings plus the game's own tumble, so
  it goes end over end. One foot out and waving on the last sight of it, if cheap.
- **Stopping** (1.2 s, 20 drawings): last half turn slows and stops **facing
  the wrong way** (yaw 140) one time in three, else 15. Rocks 4, -2, 1. Then
  legs one at a time, LF, RH, RF, LH, 4 drawings each, like a table being put
  up; H to 0; then the head, last. Into dizzy if it spun a full turn (it nearly
  always has), else SIT.

### 3.20 dizzy

*The world is still going round, and its head with it.* On all four, legs wide,
yaw 15. Loop 1.0 s (24) twice, OUT 0.9 s (16). Stars stay.

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -4 | 0 | -7 | 1.2 | 5/-16/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | half, apart | 0.1 | head at the top of its circle |
| 0.25 | 17 | 0 | 6 | -8 | 1.25 | 24/0/18 | P f14 o16 | P f14 o16 | P o14 | L5 o18 | right | half, apart | 0.2 | rolls round to one side, the shell a quarter turn behind |
| 0.50 | 15 | 4 | 0 | -8 | 1.3 | 8/18/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | shut | 0.1 | bottom |
| 0.75 | 13 | 0 | -6 | -8 | 1.25 | -14/0/-18 | P f14 o16 | L5 f14 o20 | P o14 | P o14 | left | half, apart | 0.2 | the other side, a foot gropes for the floor |
| 1.00 | 15 | -4 | 0 | -7 | 1.2 | 5/-16/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | half, apart | 0.1 | loop, 70% as big the second time |

OUT: it stops, decides it is fine, takes one step **sideways**, tips (R 9), and
plonks into SIT, blinks hard twice, shakes its head once. "Apart" = pupils
drifting opposite ways.

### 3.21 Climbing

*It is not built for this and does it anyway, one claw at a time.* Belly to the
wall, seen side on, head upright and turned 25 degrees to the viewer. In this
table yaw/P/R/H are measured from the **wall** as if it were the floor; the head
is in the world. Cycle 32 drawings, 72 units, 60% of walking speed.

| f | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 90 | 3 | 0 | -4 | 1.0 | 65/-6/0 | P f8 | P b28 | P b18 | P f18 | hangs | open | 0 | hanging on, all claws in |
| 6 | 90 | -4 | 3 | -2 | 1.25 | 65/-24/0 | P f6 | L12 f20 | P b20 | P f16 | hangs | open | 0 | looks up, **reaches** |
| 9 | 90 | -4 | 3 | -2 | 1.25 | 65/-24/0 | P f6 | L6 f38 | P b20 | P f16 | hangs | open | 0 | pats the wall: no; a bit higher |
| 11 | 90 | 0 | 0 | -4 | 1.1 | 65/-10/0 | P f4 | P f40 | P b22 | P f14 | hangs | open | 0 | hooks on |
| 14 | 90 | 4.5 | -3 | -5.5 | 0.88 | 65/0/0 | P b26 | P f10 | P f20 | P b16 | swings | shut | 0 | **haul**: the whole move happens in these 3 drawings, 30 units; LH hops up during it (L8 at f 13) |
| 16 | 90 | 3 | 0 | -4 | 1.0 | 65/-6/0 | P b28 | P f8 | P f18 | P b18 | swings | open | 0 | half way: mirror of 0 |

- The hooked front feet carry it: arms straight on the reach, bent on the haul.
  Claws show as three small nails.
- P up is the top of the shell coming away from the wall. That gap, and closing
  it, is where the weight is.
- **Slip**, once in about ten cycles, 1.3 s, 20 drawings: a front foot lets go,
  it slides down 20 units, legs scrabble in small quick steps, holds. Freeze
  0.4 s. Looks at you. Goes on as if nothing had happened.
- **Down** the wall it backs down, tail first: play the cycle backwards.
- The game turns the picture by 90 degrees; draw it upright so light and camera
  stay right, and leave out the turn for this critter.
- Corners: floor to wall 0.6 s, front feet up the wall first (P -45), hind
  follow. 14 drawings, reversed at the top.

### 3.22 Pairs

In every table the partner stands on the side it faces (screen left, yaw 90).
**Spacing**: the gaps in `pairs.gd` are measured between centres and suit two
front views. Side on, its nose is 56 px from its centre at N 1 (70 at N 1.4), and
a partner is about 22 px deep. So nose to nose needs 80 to 90 px where sniff has
46. Until gaps can differ by species, do pairs at yaw 45 to 60, which fits 58 or
more.

**sniff, walking over** (2.0 s, 28 drawings, STAND). *A long slow neck, and a
polite sniff.*

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.25 | 75 | 0 | 0 | -1 | 0.85 | 78/0/0 | P | P | P | P | up | open | 0 | draws back a little |
| 0.85 | 75 | 3 | 0 | -3 | 1.45 | 85/4/0 | P | L6 f8 | P | P | up | open | 0 | neck comes out, slowing; one foot off the ground, forgotten |
| 1.35 | 75 | 3 | 0 | -3 | 1.4 | 85/2/0 | P | L6 f8 | P | P | up | half | 0 | three nods, 6 degrees, 4 drawings each |
| 1.60 | 75 | 0 | 0 | 0 | 1.1 | 78/-4/0 | P | P | P | P | wags | arcs | 0 | approves |
| 2.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |

**sniff, being sniffed** (18 drawings): N 1 to 0.4 in 4 drawings as the nose
arrives, eyes wide, hold 0.4 s; then N 1.2 over 0.6 s to touch noses; arcs; back.

**stare_contest** (3 to 4.5 s). *Whoever has the longer neck wins.* That is truly how
giant tortoises settle it. Yaw 60 from STAND, head at 85, eyes narrowed (half).
N climbs in four jerks of 4 drawings with a 0.45 s hold after each: 1.0, 1.15, 1.3,
1.4, 1.5; at 1.3 the front feet go up on tiptoe (P -6, H 4); at 1.5 it trembles.
24 drawings.
- *Loses* (20 drawings): a hiss, puffs from the arch, and it **deflates**: N 1.5
  to 0.3 and H to -20 over 0.5 s; two eyes look out of the shell. It backs off
  one step, still in.
- *Wins* (10): eyes shut, chin up (-20), one slow nod. Tail flick.
- It needs a loser's move in the game in place of `ear_flick`.

**play_bow** (2.2 s, 30 drawings, yaw 65). *Bottom up, tail going: come on
then!*

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.20 | 70 | -4 | 0 | 2 | 1.1 | 72/-8/0 | P | P | P | P | up | open | 0 | rears up a little first |
| 0.40 | 65 | 13 | 0 | -7 | 1.2 | 74/-12/0 | P f26 o10 | P f26 o10 | P | P | up | wide | 0.3 | **slaps** both front feet down, chin near the floor |
| 1.30 | 65 | 13 | 5 | -6 | 1.2 | 74/-12/6 | P f26 o10 | P f26 o10 | P | P | wags | arcs | 0.5 | rump wiggles, R +/-5, tail twice as fast, 8 drawing loop |
| 1.55 | 65 | 13 | 0 | -7 | 0.8 | 74/-4/0 | P f26 o10 | P f26 o10 | P | P | up | open | 0.2 | a feint: head in... |
| 1.63 | 65 | 11 | 0 | -7 | 1.4 | 74/-14/0 | P f26 o10 | P f26 o10 | P | P | up | arcs | 0.7 | ...and out: boo! In place of the hop |
| 2.20 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |

**mutual_groom: the cleaning pose** (4.0 s, 40 drawings, yaw 55). *It stands up
tall, sticks its neck out and shuts its eyes: do me, please.* Giants do exactly
this for finches. The partner washes; the turtle is the one being washed. It
reads even if the partner only washes itself, and better if the partner can lick
its cheek or neck (ask the kitten's chat for a head turn towards it).

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.40 | 60 | 0 | 0 | -5 | 0.85 | 80/4/0 | P | P | P | P | loose | open | 0 | looks at the other; sinks |
| 1.20 | 55 | -3 | 0 | 9 | 1.5 | 62/-20/0 | P | P | P | P | up | shut | 0 | rises like a car on a jack, neck up and out |
| 1.60 | 55 | -3 | 0 | 9 | 1.5 | 50/-20/18 | P | P | P | P | up | arcs | 0.1 | offers a cheek. Hold |
| 2.30 | 55 | -3 | 0 | 9 | 1.5 | 74/-20/-18 | P | P | P | P | up | arcs | 0.1 | the other cheek. Hold |
| 2.80 | 55 | 0 | 5 | 5 | 1.4 | 62/-16/6 | P | P | P o6 | P o6 | wags | arcs | 0.4 | hips start to wiggle, R +/-5, from 3.12 |
| 3.30 | 55 | 0 | 0 | -8 | 1.0 | 68/4/0 | P | P | P | P | droops | half | 0 | melts: knees go, a long sigh |
| 4.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | flick | open | 0 | STAND |

**sit_together** (5 to 8 s, 30 drawings, then the nap's breathing). *It settles
beside a friend and lays its chin on them.* Yaw 60. Lowers as in 3.5 from 0.85;
the neck comes out to 1.35, head 80/0/14, chin on the partner's near paw or
flank at 24 units up; one eye opens to check on them, half, 0.6 s; shuts. The
partner may be asleep first; the turtle always takes 1 s longer. Ends by
withdrawing the neck *very* carefully (0.8 s), then waking from 1.15.

**bump** (2.4 s, 32 drawings, yaw 90). *Bonk. Its house shuts. Is it safe?*

| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.1 | 72/0/0 | P | P | P | P | loose | open | 0 | walking, noses meet |
| 0.06 | 90 | -4 | 0 | -5 | 0.3 | 90/0/0 | P | P | P | P | stiff | shut | 0 | head knocked straight in; shell shunts back 14 |
| 0.16 | 90 | 0 | 0 | -22 | 0 | 90/0/0 | E0 door | E0 door | E0 | E0 | stiff | shut | 0 | drops: thud, puffs |
| 0.40 | 90 | 0 | 0 | -22 | 0 | 90/0/0 | E0 door | E0 door | E0 | E0 | in | shut | 0 | rocks 4, -2, 1. Hold 0.4 s |
| 1.05 | 90 | -5 | 0 | -17 | 0.4 | 70/0/0 | P f4 | P f4 | E0 | E0 | in | open | 0 | lid up, eyes out, looks at the other, then at you |
| 1.45 | 90 | -5 | 0 | -17 | 0.4 | 70/0/0 | P f4 | P f4 | E0 | E0 | in | half | 0 | hold, blink |
| 1.90 | 90 | 0 | 0 | -5 | 0.9 | 72/6/0 | P | P | P | P | out | open | 0 | up; a small nod: sorry |
| 2.40 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND, then turns round (3.3) |

The other critter's half should wait for it, up to 1 s, looking down at the
shell. That look sells it.

**panda_snuggle** (4.5 s, 34 drawings, yaw 50). *It parks itself against the big
soft panda and disappears into it.* Shuffles 12 units closer, leans its shell on
the panda (R -7 with the far feet wide, H -10), neck out to 1.4, head 85/-8/20
up against the panda's arm; rubs its cheek up and down twice (pitch +/-8, 0.5 s
each), arcs; then N slowly down to 0.5, half in its shell, still pressed close,
eyes shut, smiling. Hold 1.2 s. If the panda's arm can come down over the shell,
that is the picture to aim for.

### 3.23 Perching (for the dragon's head)

*A limpet with a face.* The smallest shape that is still the turtle.

| Pose | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PERCH | 25 | -3 | 0 | -21 | 0.8 | 15/-4/0 | E0.7 f22 o4, toes hooked down | E0.7 f22 o4, toes hooked down | E0.4 o8, gripping | E0.4 o8, gripping | tucked | open |

- About 215 wide by 125 high, with feet hanging 14 below the plastron over the
  edge of whatever it sits on. The origin is the middle of the plastron, not the
  feet. Give it to the dragon as a point and a tilt.
- It leans against tilts: the shell takes 70% of the dragon's roll, the head
  none. The head stays level, like a hen's. Draw R at -15, 0, 15 (3 x 8 breaths).
- **Duck** (10 drawings): N 0.8 to 0.3, eyes shut, for a flap or fire.
- **Hold tight** (loop 8): N 0.35, all legs E0.9 clamped, P 4, for flight.
- **Enjoying it** (12): N 1.5 into the wind, chin up, eyes arcs, mouth 0.4.
- Climbing on and off: 3.21's reach and haul; off by sliding down, DOWN, a puff.

### 3.24 Extra: stuck on its back

*Not in the game today; a new move, so agree it first.* After a hard slide, one
time in five, instead of dizzy. 4.5 s, 60 drawings. Lies on its dome (R 180),
rocking, legs swinging in turn; holds and looks at you, upside down, N 1.2.
Three rocks, each bigger (R 180 +/-12, 20, 32), the head reaching out sideways
and pressing on the ground on the third; hangs on its rim at R 95 for 0.3 s; tips;
lands on its feet, thud, looks round to check nobody saw. A sideways roll over the
long axis, never end over end.

## 4. Joins, poses and frame count

### Shared pieces

| Piece | From - to | Used by |
|---|---|---|
| START, STOP | STAND - walk frame 0 or 12 | every walk |
| T-IN | STAND - yaw 15 standing | sitting down, turning round, dance |
| PLONK | yaw 15 standing - SIT | sitting, shake_off, hello, dance, dizzy |
| RISE | SIT - yaw 15 standing | standing up, shake_off, hello, dance |
| T-OUT | yaw 15 standing - STAND | standing up, turning round, set-down |
| FALL | any low pose - TUCK (0.40 to 0.95 of IN) | head_tuck, peek C, the dance's drop, throw IN; bump has its own at yaw 90 |
| LID | TUCK - N 0.38, front raised | peeks A, B, C, bump (at 90), stare's loser |
| OUT | A from 1.40 - SIT | peeks A, B, C, sneeze from 0.8 |
| PUSH-UP | DOWN - SIT (wake from 1.50) | wake_up, celebrate |
| ROCK | 4, -2, 1 degrees with the plastron down | every thud |

**Pose names needed:** STAND, SIT, DOWN, NAP, TUCK (the rests); SQUARE (yaw 15,
standing: the hub of the joins), PEEK (lid up, N 0.38), HIGH (H 9, N 1.5),
HANG (held), CLING (on a wall), PERCH; and per move STAR, BOW. All moves leave from
and return to STAND, SIT or NAP. Moves from STAND: stretch, hop, all pairs. From
NAP: waking. From SIT: the rest.

### Drawings

| Group | Clips | Drawings |
|---|---|---|
| Core, always loaded | walk 24, start 8, stop 8, sit down 34, stand up 32, turn bridge 6, SIT breath 8, fidgets 18, look fan 24 | 162 |
| Signature | tuck IN 20, A 40, B 34, C 24 | 118 |
| Sleep | down 32, breath 8, dream 8, wake 34 | 82 |
| Idles | stretch 44, yawn 34, listen 20, sneeze 30, shake 34 | 162 |
| Handled | drag 66, spin 28, stop 20, dizzy 40, tickle 30, hello 32, hop 14 | 230 |
| Climb | cycle 32, slip 20, corners 14 | 66 |
| Clothes moves | dance 47, fly 52, celebrate 36 | 135 |
| Pairs | sniff 46, stare 54, bow 30, clean 40, together 30, bump 32, snuggle 34 | 266 |
| Perch | 24, duck 10, hold tight 8, enjoying 12 | 54 |
| **All** | without the extras | **1275** |

Rough cost: a trimmed picture at zoom 2 is about 200 x 105 px, 82 KB in
memory, so all of it would be some 105 MB for one version: too much to hold at
once. Keep core and signature in memory (280 drawings, about 23 MB) and load the
rest when a move is chosen, then let it go. If it is still too much, draw the slow
moves on twos (12 a second): nap, stretch, yawn, listen, clean, together and
snuggle lose nothing by it. Never the walk, the snap in, the sneeze or the spin.

**Order to build in:** the five rests, tuck IN and A, walk, sit and stand, nap and
waking, drag and spin, tickle, then the others.

### What the game must allow

Not for this phase; so they are not a surprise later.

1. Lengths come from the clip, not `behaviours.gd`: nearly every move is
   longer (yawn 2.5 s for 1.1). Frame critters already have `clip_length`.
2. No squash, no body breath, no cartwheel and no 49 px hop for this critter.
3. head_tuck more often; `wake_up` only on waking.
4. The walk's ground cover read from the frame record.
5. A loser's move for stare_contest; species gaps for pairs; bump waits for it.
6. A slower walk (18 to 28 px/s) and climb (60% of that).

### Versions

- **Sprout** (Rare): the sprout is the only thing on the shell that bends. Let it
  lag the shell by 3 drawings, and stick up alone during a tuck, still swaying when
  all else is still. It is a tell.
- **Hatchling** (Epic): head 1.22, shell 0.84. The face will not fit the arch, so in
  a tuck its cheeks stay jammed in the opening at N 0.2. Better than a smaller
  head: it *thinks* it is hidden. It peeks sooner (holds at 60%).
