# Squirrel: movement study and specs (3.7)

How a real squirrel moves, and what ours does about it, clip by clip. Facts from sources are
marked [n] (section 9). Anything unmarked about timing is a design choice made by eye.
Where I could find no measured figure, it says so.

## 0. Units, conventions, sizes

**Units.** HW = head width = **50.6 px** at size 100% (157 drawing units x 0.75 x `critter_scale` 0.43).
BL = body length without head = **0.60 HW = 30 px**. Hips `H` and chest `C` heights are in BL, as asked;
every other length is in HW. Multiply `H` and `C` by 0.60 to get HW.

**Axes.** The critter's own frame: x forward, y up, z to its left. This set is *left-handed*. If the
script's maths is right-handed, flip z once at the door, not move by move.
Today's art faces screen left. Facing screen left, its left side is the near side, so +z is
towards the player. Clips are drawn facing screen left; the game mirrors them.

**Angles.**

| Word | Meaning |
|---|---|
| body yaw, head yaw | 0 faces the player, 90 pure side in the direction of travel, -90 the other side |
| body pitch | spine from hips to chest: 0 level, 90 upright |
| arch | spine curve hips to neck: + rounded (gathered), - hollow (stretched) |
| head pitch | + nose up; relative to level, not to the body |
| head roll | + its left ear goes down |
| tail `th` | direction of a tail segment in the tail's plane: 0 straight back, 90 up, 180 forward over the back, negative down |
| tail `az` | direction the tail's plane leans: 0 in the body's midline, 90 straight out to its left |

**Paws.** FL, FR, HL, HR: fore/hind, its left/right. Facing screen left, L is near, R is far.
"Down" means planted: its place on the ground must not change until it lifts.

**Body sizes to keep** (measured from today's art; the 3D model needs one head for all views):

| Part | Size, HW |
|---|---|
| Head | 1.00 wide, 0.77 high, 0.86 deep including muzzle; widest at the cheeks, below the middle |
| Ears | 0.18 high, plus tufts 0.12; set 0.28 either side of the middle |
| Body, side on | 0.60 long, 0.40 deep, 0.42 wide |
| Body, sitting | 0.48 wide, 0.46 high |
| Leg, hip to sole | 0.22 |
| Hind foot | 0.27 long; fore paw 0.11 |
| Tail | 1.70 along the spine, up to 0.54 thick |

Today's side-on head is drawn 17% smaller than its front-on head. One solid head cannot be both.
Use the front-on size everywhere: the face is the character. The side view then gets a slightly bigger head than today.

**Real height.** It is not 100 px tall. Measured on today's frames at size 100%: sitting 75-78 px,
walking 79 px, walk 91 px wide. Every pixel figure below uses these.

**Lag shorthand.** "ears +60 ms" means the ears repeat the head's motion 60 ms later.

---

## 1. What makes it a squirrel

| # | The real animal | Ours |
|---|---|---|
| 1 | On the ground it alternates runs of leaps with upright, ears-up stops, sniffing the air [1][2]. | Two speeds only: going and stopped. Never a steady trudge. Starts in 0.25 s, stops in 0.15 s, then *holds still*. |
| 2 | Pausing while moving seems to serve watching for danger, in squirrels [3]. Chipmunk head-up pauses are about 0.4 s [3]. | Each stop has a reason: head comes up, eyes look, one tail flick. Shortest hold 0.4 s. |
| 3 | It bounds and half-bounds: hind feet together, fore feet one after the other [4][5]. Hind prints land ahead of and outside the fore prints [6]. | The dash is a full bound, both pairs working (6.1). Hind feet swing *outside* the fore paws. No trot, no alternating legs. |
| 4 | In small mammals' bounding gaits the spine bends in the up-down plane; that supplies about half the hind step [7]. | The body visibly bunches and stretches: arch +38 gathered, -12 stretched. Legs are tiny, so the back does the work. |
| 5 | The tail balances, steers, signals and can cover the body [1][2]. It is flexible in nearly every plane [1]. | The tail is never still for the same reason as the body: it always arrives late (section 4). |
| 6 | Tail signals: a small controlled arc (a "twitch") for many occasions, a bigger whip (a "flag": arc, circle, squiggle), linked with ground threats [8]. | Two sizes of flick. Small: `freeze_flick`, `tail_swish`. Big: `chitter`, `bump`. |
| 7 | Barks ("kuks", "quaas") go with tail movement; squirrels react most to both together [8][9]. | In `chitter` every bark has its own flick, fired from the same body jerk. |
| 8 | It holds food in both forepaws and rotates it while sitting [10]. Reds favour one paw [10]. | Paws meet at the chin. The nut turns in small jerks. Ours is left-pawed, always. |
| 9 | Rodents groom from the head towards the tail: small strokes at the nose, bigger ones over the head, then body and tail [11]. | `groom` goes nose, cheeks, over the ears, then pulls the tail round and combs it. |
| 10 | The hind foot turns to point backward, so it climbs and descends head first [1][12]. | Climbing hind feet splay out and back. Head-first descent is specced as an extra (needs one game change). |
| 11 | Falling, it steadies its head first, using the tail, then rotates the body to land [13]. | Order in `right_and_land`: eyes and head, tail whips the other way, body follows, feet reach. |
| 12 | Upright alarm: up on hind feet, paws held to the chest, tail up; ear tufts can stand up straight [2][14]. | The lookout: tall, thin, paws on chest, tufts vertical, utterly still between head snaps. |

The overall key: **a squirrel is made of holds**. Put stillness between quick moves. Even easing everywhere
gives an otter.

---

## 2. Hub poses and the list of clips

### 2.1 Hub poses

Every clip starts and ends on one of these. Four are places it stays; five are only passed through.

| Hub | Body yaw | Pitch | Arch | H, C (BL) | Head centre (x, y) HW | Head yaw, pitch | Paws | Tail |
|---|---|---|---|---|---|---|---|---|
| **STAND_SIDE** | 90 | 2 | +10 | .50, .52 | +.42, .65 | 78, 0 | all down: toes at H x -.10 z ±.13; F x +.17 z ±.09 | S over the back |
| **SIT_FRONT** | 0 | 78 | +14 | .25, .68 | +.10, .83 | 0, 0 | H flat, toes x +.18, z ±.17, turned out 20; F together on the tummy, y .36 | C to its left, tip behind the head |
| **UP_FRONT** | 0 | 88 | 0 | .55, 1.10 | +.08, 1.03 | 0, +4 | H flat, x +.14, z ±.13; F on the chest, y .58 | low prop behind, rising to its left |
| **NAP** | 60 | 0 | +55 | .30, .28 | +.36, .27 | 48, -12, roll +14 | all tucked under | over the back, tip across the nose |
| RUN | 90 | 14 | +38 | .55, .62 | +.36, .68 | 84, 0 | H down, toes +.04/+.06; F tucked, y .12 | low, swept back |
| CLIMB | 90 | 4 | +8 | .38, .38 | +.42, .62 | 80, +10 | all on the wall; H turned out 100 | trails, tip curls off the wall |
| HANG | 0 | 84 | -6 | .38, .88 | +.08, .80 | 0, -4 | all dangling | droops, then hooks up |
| AIR | 45 | 0 | +30 | .50, .50 | +.40, .55 | 40, 0 | all pulled in, 0.10 below the belly | big open C |
| SIT_NUT | 0 | 74 | +20 | .25, .66 | +.12, .81 | 0, -8 | H as SIT; F at the chin, y .56, x +.40 | as SIT |

Notes:

- **RUN does three jobs.** It is the dash at phase 0: hind feet just down, body bunched, fore paws up. The same shape is the
  crouch it launches from and the shape it stops in. So the dash is entered and left without any extra poses.
- STAND's head is at yaw 78, not 90. Showing a sliver of the far eye and cheek is what makes it solid. In the dash it goes to 84.
- The anchor (the game's `position.x`) is the body centre on STAND, and the middle of the sitting body on SIT. The hind feet
  step under the body between them (section 5), so the anchor never jumps.

### 2.2 Layers

SIT_FRONT and UP_FRONT are drawn as **two layers: tail behind, body in front**. In both hubs the tail stays clear of the head and
body (worked out in section 4.1), so it never needs to come in front. This means:

- the tail's idle runs at its own rhythm, so sitting does not repeat visibly;
- a small move (ear flick, yawn, look) needs body frames only, and the tail keeps living;
- `tail_swish` is a tail clip alone.

`F` in the table is a one-piece frame (tail included), `B` body layer, `T` tail layer.
A one-piece clip starts from the tail's rest shape. `tail_idle` rests for half of every 3.2 s, so idles wait for that. A poke, a grab or
a tickle does not wait: the worst jump is 3 px at the tail's tip.

Eyes are best as a third small layer placed from the frame record (open, half, shut, happy, squeezed, wide): blinks then cost nothing.
Counts below assume so. If the kit bakes eyes in, add about 40 frames for blinks.

### 2.3 Every clip

"Unique" is what costs memory. Loops played there and back, and holds, reuse frames. Clips driven by distance have no fps.
Priority: 1 = cannot ship without, 2 = needed for the full set, 3 = optional.

| Clip | When the game plays it | Length s | fps | Unique | Layer | Kind | From -> to | Pri |
|---|---|---|---|---|---|---|---|---|
| dash | mode walk, entering, leaving | 30 px | dist | 12 | F | loop | RUN -> RUN | 1 |
| launch | walk begins; end of a freeze | 0.25 | 20 | 5 | F | once | STAND -> RUN | 1 |
| stop | freeze, before a sit, a turn or a behaviour | 0.45 | 20 | 9 | F | once | RUN -> STAND | 1 |
| freeze_flick | during a freeze | 0.50 | 20 | 10 | F | once | STAND -> STAND | 1 |
| turn_round | `want_facing` changes while walking | 0.55 | 20 | 11 | F | once | STAND -> STAND mirrored | 1 |
| sit_down | walk to sit | 0.60 | 20 | 12 | F | once | STAND -> SIT | 1 |
| stand_up | sit to walk | 0.50 | 20 | 10 | F | once | SIT -> STAND | 1 |
| climb | on a side wall | 30 px | dist | 16 | F | loop | CLIMB -> CLIMB | 1 |
| sit_idle | mode sit (breathing) | 3.33 | 12 | 8 | B | loop | SIT -> SIT | 1 |
| tail_idle | under every B clip | 3.20 | 15 | 12 | T | loop | SIT -> SIT | 1 |
| look_fan | sit_and_look, look_at_cursor, sniff and stare partners, hello | scrubbed | 20 | 20 | B | scrub | SIT -> SIT | 1 |
| nap_in | nap, sit_together, going away | 1.60 | 15 | 24 | F | once | SIT -> NAP | 1 |
| nap_loop | mode loaf | 4.67 | 12 | 8 | F | loop | NAP -> NAP | 1 |
| wake | end of a nap | 1.20 | 15 | 18 | F | once | NAP -> SIT | 1 |
| pick_up_sit | grabbed | 0.30 | 20 | 6 | F | once | SIT -> HANG | 1 |
| pick_up_stand | grabbed on the move | 0.30 | 20 | 6 | F | once | STAND -> HANG | 1 |
| pick_up_nap | grabbed asleep | 0.40 | 20 | 8 | F | once | NAP -> HANG | 1 |
| hang | held | 1.07 | 15 | 16 | F | loop | HANG -> HANG | 1 |
| set_down | let go gently | 0.40 | 20 | 8 | F | once | HANG -> SIT | 1 |
| let_go | thrown | 0.20 | 20 | 4 | F | once | HANG -> AIR | 1 |
| tumble | sliding, thrown | 0.40 | 20 | 8 | F | loop | AIR -> AIR | 1 |
| right_and_land | slide slowing below 260 px/s | 0.90 | 20 | 18 | F | once | AIR -> SIT | 1 |
| hop_sit | clicked or poked | 0.80 | 20 | 16 | F | once | SIT -> SIT | 1 |
| hop_side | poked while walking | 0.70 | 20 | 14 | F | once | STAND -> STAND | 2 |
| stand_lookout: up_in | stand_lookout | 0.35 | 20 | 7 | F | once | SIT -> UP | 1 |
| stand_lookout: up_scan | | 1.05-2.25 | 20 | 6 | B | scrub | UP -> UP | 1 |
| stand_lookout: up_tail | | 1.60 | 15 | 8 | T | loop | UP -> UP | 1 |
| stand_lookout: up_out | | 0.40 | 20 | 8 | F | once | UP -> SIT | 1 |
| stretch | stretch; after most naps | 1.80 | 15 | 27 | F | once | STAND -> STAND | 1 |
| yawn | yawn | 1.07 | 15 | 16 | B | once | SIT -> SIT | 1 |
| wake_up | wake_up | 0.80 | 15 | 12 | B | once | SIT -> SIT | 2 |
| groom | groom, mutual_groom | 3.53 | 15 | 41 | F | once | SIT -> SIT | 1 |
| ear_flick | ear_flick, ambient twitch | 0.40 | 20 | 8 | B | once | SIT -> SIT | 1 |
| tail_swish | tail_swish | 0.80 | 20 | 16 | T | once | SIT -> SIT | 1 |
| sneeze | sneeze | 0.80 | 20 | 16 | F | once | SIT -> SIT | 1 |
| shake_off | shake_off | 1.00 | 24 | 24 | F | once | SIT -> SIT | 1 |
| listen | listen | 1.00-1.60 | 15 | 14 | B | in, hold, out | SIT -> SIT | 1 |
| chitter | chitter | 0.75, 1.08 or 1.42 | 24 | 18 | F | in, loop, out | SIT -> SIT | 1 |
| hello | bond greeting | 1.30 | 20 | 20 | F | once | SIT -> SIT | 2 |
| tickle | rubbed | 0.20 + loop + 0.25 | 20 | 21 | F | in, loop, out | SIT -> SIT | 1 |
| dizzy | after a spinning throw | 0.27 + loop + 0.53 | 15 | 24 | F | in, loop, out | SIT -> SIT | 2 |
| dance | perk | 0.27 + loop + 0.27 | 15 | 24 | F | in, loop, out | SIT -> SIT | 2 |
| fly | perk | 0.40 + loop + 0.40 | 15 | 24 | F | in, loop, out | SIT -> SIT | 2 |
| celebrate | perk | 1.60 | 20 | 24 | F | once | SIT -> SIT | 2 |
| sniff | pair, the one that walks over | 1.20 | 15 | 18 | F | once | STAND -> STAND | 2 |
| stare | stare_contest, both | 0.33 + loop | 15 | 11 | B | in, loop | SIT -> stare | 2 |
| give_in | stare_contest, the loser | 0.60 | 20 | 12 | B | once | stare -> SIT | 2 |
| play_bow | play_bow, both | 1.80 | 15 | 20 | F | once | STAND -> STAND | 2 |
| bump | bump | 0.90 | 20 | 18 | F | once | STAND -> STAND | 2 |
| sit_swap | facing changes while sitting | 0.55 | 20 | 11 | F | once | SIT -> SIT mirrored | 2 |
| mount | floor to wall | 0.45 | 20 | 9 | F | once | STAND -> CLIMB | 2 |
| dismount | wall to floor or ledge | 0.45 | 20 | 9 | F | once | CLIMB -> STAND | 2 |
| nut_take | handed a nut | 0.80 | 15 | 12 | B | once | SIT -> SIT_NUT | 2 |
| nut_turn | holding it | 0.80 | 15 | 12 | B | loop | SIT_NUT -> SIT_NUT | 2 |
| nut_nibble | eating | 0.60 | 20 | 12 | B | loop | SIT_NUT -> SIT_NUT | 2 |
| nut_tuck | puts it away | 1.00 | 15 | 15 | F | once | SIT_NUT -> SIT | 2 |
| creep | last steps to a partner | 18 px | dist | 12 | F | loop | STAND -> STAND | 3 |
| dash_toward | three-quarter, down the screen | 30 px | dist | 12 | F | loop | RUN -> RUN | 3 |
| dash_away | three-quarter, up the screen | 30 px | dist | 12 | F | loop | RUN -> RUN | 3 |
| descend | head-first down a wall | 30 px | dist | 16 | F | loop | CLIMB -> CLIMB | 3 |
| up_stamp | in the lookout | 0.50 | 20 | 10 | B | once | UP -> UP | 3 |
| nap_twitch | dreaming | 0.60 | 15 | 9 | F | once | NAP -> NAP | 3 |

**Total: 867 unique frames.** Priority 1: 495. Priority 2: 301. Priority 3: 71. (678 one-piece, 153 body, 36 tail.)

That is a lot for an app that runs all day. A trimmed frame of about 100 x 85 px is 34 KB uncompressed at size 100%, 136 KB at double size:
all 867 are roughly 29 MB or 118 MB, shared by every squirrel on the desk. Cuts, in the order I would make them:

| Cut | Saves |
|---|---|
| Leave out priority 3 | 71 |
| `mount`, `dismount`: go straight between `dash` and `climb` at phase 0 | 18 |
| `bump` uses `hop_side` | 18 |
| `hello` and `celebrate` share `hop_sit`'s landing | about 12 |
| Load the perk clips (dance, fly, celebrate) and the nut clips only when needed | 123 not in memory |

Before that, check `shake_off`, `chitter` and `stretch` by eye at 15 fps. Do not thin out `dash`, `stop`, `turn_round` or `sit_down`.

Three reuses cost nothing: `sit_and_look` and `look_at_cursor` run on `look_fan`; `mutual_groom` runs `groom` on both;
`sit_together` runs `nap_in`, `nap_loop`, `wake`.

**Lengths against `behaviours.gd`.** All sit inside the game's ranges, except these:

| Clip | Game | Asked for | Why |
|---|---|---|---|
| nap_in, wake | instant swaps | 1.60 and 1.20 s before and after the nap's own time | lying down cannot be a cut |
| freeze | 0.4-1.1 s | 0.7-1.6 s, counted from when the stop begins | the stop itself takes 0.45 s; the look needs 0.4 s after it |
| chitter | 0.8-1.5 s | 0.75, 1.08 or 1.42 s | whole barks only |
| stretch | 1.6-2.0 s | fixed 1.80 s | |
| groom | 3.2-3.6 s | fixed 3.53 s | |
| pair sniff | 0.8-1.5 s | fixed 1.20 s | |

---

## 3. The specs

Each table is key poses. Between keys use ease-in-out unless told otherwise. Values not mentioned stay as they were.
"SIT" in a cell means the hub's value. Tail cells: `base` turns the whole tail about its root (+ up and forward);
`curl` is added to every joint's bend (+ tighter); `az` swings it to its left (+). Section 4 adds the lag on top.

### 3.1 On the move

#### dash (12 frames, one stride of 30 px)
*It bounces along in quick low leaps, with its head flying level.* Full detail in section 6.

| Phase | Body | Head | Paws | Tail (th base / curl) | Face, ears |
|---|---|---|---|---|---|
| 0.00 | gathered: pitch 14, arch +38, H .55 C .62 | yaw 84, pitch 0, y .68 | H just down, F tucked | RUN | eyes ahead; ears back 8 |
| 0.17 | driving: pitch 16, arch +12, H .56 C .72 | y .69 | H flat, heels lifting; F reaching | base -6 | ears back 14 |
| 0.33 | push-off: pitch 10, arch -8, H .62 C .74 | y .70 | H toes leaving; F stretched ahead | base -8, curl -2 | ears back 16 |
| 0.42 | stretched flight: pitch 2, arch -12, H .66 C .68 | y .70 | none down; H trailing 40 behind vertical | base -4, curl -3 | ears back 14 |
| 0.50 | reach down: pitch -6, arch -6, H .66 C .58 | y .69, pitch +3 | FR (trailing fore) down | base +2 | ears back 10 |
| 0.62 | over the fore paws: pitch -10, arch +14, H .68 C .52 | y .67, pitch +5 | FR, FL down; H swinging forward, wide | base +7, curl +2 | ears forward 4 |
| 0.84 | gathered flight: pitch 2, arch +34, H .62 C .58 | y .68 | FL leaves; H passing outside F | base +6, curl +3 | ears 0 |

- Lags: chest follows hips by 0.08 of a cycle; ears follow the chest by 60 ms; tail per section 4.
- Bad if: legs alternate like a trot; the head bobs with the body; hind feet land behind the fore prints; the back stays flat (it becomes a toy on wheels).

#### launch (0.25 s, STAND -> RUN)
*It sinks, then is gone.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | STAND | STAND | all down | STAND | eyes flick ahead first |
| 0.10 | sinks back: H .40 C .44, arch +26, centre -.05 | yaw 84, y .58, pitch +4 | all down, elbows and knees folded | base +8 (dips forward: anticipation) | ears back 10, lids lowered a fifth |
| 0.15 | springs up at the chest: pitch 10 | y .63 | F leave the ground; H down | base +4 | |
| 0.25 | RUN, centre +.12 | RUN | H down, F tucked | RUN | |

- Easing: 0 to 0.10 ease-out, then ease-in: slowest at the bottom, fastest at the end.
- The game moves it 6 px in this 0.25 s at 65 px/s. Hind feet stay planted, so the body slides 0.12 HW ahead over them.
- After a freeze the game sets full speed at once (section 8): play the first 0.15 s *inside* the end of the freeze.
- Tail: root goes at once, tip still at STAND's place until 0.12 s. That stretch is the snap.
- Bad if: there is no dip, or the dip is a slow bow.

#### stop (0.45 s, RUN -> STAND)
*It hits the brakes. The tail did not get the message.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | RUN | RUN | H just down | RUN | |
| 0.05 | chest drops: pitch 4 | y .66 | F land together, x +.26, arms straight | still RUN | |
| 0.10 | runs over its paws: centre +.10, pitch -8, arch +22, H .62 C .42 | y .60, pitch +8 (stays level) | all down | base +14 | ears thrown forward 18 |
| 0.20 | recoils: centre -.04, pitch 6, H .46 C .56 | y .70 | all down | base +34, curl +3: whips up over the back | ears back 6 |
| 0.30 | centre +.01, STAND -.02 high | y .66, yaw 74 | FL makes one tiny step to +.17, then FR | base -8 | ears up |
| 0.45 | STAND | STAND | all down | base -3, settling into `freeze_flick` | eyes a tenth wider |

- The jerk is the joke: body stops by 0.10 s, head by 0.20 s, tail by about 0.8 s. The clip ends with the tail within 3 of rest.
- Bad if: everything stops on one frame, or the body eases to a halt like a car.

#### freeze_flick (0.50 s, STAND)
*Statue. Only the tail speaks.* Freeze = `stop`, hold 0.1-0.6 s, `freeze_flick` once or twice, hold, then `launch`.

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | STAND | STAND | all down | rest | |
| 0.05 | same | yaw 78 to 58 in 2 frames (one snap towards the player) | FR lifts .06 and stays up | small flick starts at the root | ears forward 10, eyes to the player |
| 0.05-0.40 | does not move, no breathing | holds 58 | FR held up | wave runs to the tip | one nose twitch at 0.25 |
| 0.50 | STAND | 78 | FR down | rest | |

- Bad if: the body sways. The held-up paw is what says "caught".

#### turn_round, sit_down, stand_up
Section 5 gives these footfall by footfall.

#### climb (16 frames, 30 px)
*Hitch, hitch, hitch up the wall.* Drawn in the wall's frame: x is up the wall, y away from it.
The game's climbing surge pulls **twice per gait cycle**, so the cycle holds two hitches: the first led by FL, the second by FR.

| Phase | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | gathered: arch +34, H .40 C .36 | yaw 80, pitch +10 | all on the wall, H just ahead of F prints | CLIMB, base +4 | eyes up the wall; ears back 12 |
| 0.12 | reaching: arch +4, chest +.12 | pitch +16 | FL at full reach x +.40, FR a paw behind; H hold | base 0 | |
| 0.25 | hauling, fastest | pitch +8 | F pull; H push, heels off | base -6, curl -2 | eyes narrowed a tenth |
| 0.40 | H hop up together, outside F | pitch +10 | F hold; H in the air y .08 | base +4 | |
| 0.50 | gathered again, FR to lead | | all on | | |

- The belly stays .08 HW off the wall: hug it. H toes turned out 100, soles flat.
- At least two paws hold at any time. No flight phase.
- Going down, the game mirrors it so it backs down tail first. Play the frames backwards then, or the paws pull the wrong way.
- Bad if: it looks like the dash turned on its side. The slow reach and quick haul are what show the weight.

#### mount, dismount (0.45 s each)
*Runs at the wall and is on it.* Mount: 0.00 STAND; 0.10 sinks; 0.20 chest pitches to 50, F plant on the wall at y .55; 0.30 H leave the floor
together; 0.40 H land under the chest, body squashed onto the wall (arch +34); 0.45 CLIMB. Tail lags the pitch by 120 ms and slaps the wall last.
Dismount is a drop: F touch the floor at 0.15, H at 0.25, squash C .40 at 0.30, STAND at 0.45.

- The game turns the critter 90 degrees in one frame at a corner. Draw `mount` in the floor's frame and turn after it. This needs the walk held for 0.45 s.
- Until then, going straight from `dash` to `climb` at phase 0 is the fallback.

#### entering
No clip. It dashes in from the side already at speed, starting at phase 0. Force one freeze within the first 200 px: arriving and stopping to look is its entrance.

### 3.2 At rest

#### sit_idle, tail_idle
*Breathing, thinking.* Body: 8 poses on a sine. C .68 to .71, tummy width +2.5%, head rises .015 and lags the chest by 0.25 s, paws ride the tummy.
Tail: 1.6 s at rest; then 1.6 s where joints 6-10 open by 3 each and close again, tip last, played there and back from 12 frames; `az` +4 at the widest.

- Bad if: the whole critter scales like a balloon, or feet move at all.

#### look_fan (20 frames plus SIT)
A grid of head turns. The game picks the frame; the head moves one step a frame at 20 fps.

| | yaw -60 | -40 | -20 | 0 | 20 | 40 | 60 |
|---|---|---|---|---|---|---|---|
| pitch +18 | x | x | x | x | x | x | x |
| pitch 0 | x | x | x | SIT | x | x | x |
| pitch -14 | x | x | x | x | x | x | x |

- Plus is the way it was travelling, where a partner stands. Minus is the side its tail is on.
- The body follows at a fifth of the head's yaw and rolls 2 away. At 60, the near shoulder rises .02. Paws and feet stay.
- Roll the head 0.1 x yaw: a turned head tips a little.
- Ears: the outer ear lags one frame (6 further back).
- **`look_at_cursor`**: aim yaw and pitch at the pointer, eyes first (50 ms), head after. Hold at least 0.35 s before another step: snaps, not tracking.
- **`sit_and_look`** (2-4 s): 0 to -40 (0.10 s), hold 0.7, to +40 (0.20 s) with a blink on the way, hold 0.8, to +20 up, hold 0.4, to 0.
  For shorter lengths drop the last look.
- Bad if: it pans smoothly. That is an owl or a security camera.

#### nap_in (1.60 s, SIT -> NAP)
*Turns once, folds up, and pulls its blanket over.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | SIT | SIT | SIT | SIT | lids half |
| 0.30 | leans forward: pitch 50, C .56 | y .70, pitch -14 | F reach down | base +4 | slow blink |
| 0.45 | yaw 20 | | FL, FR down at x +.30 | | |
| 0.75 | yaw 60, pitch 12, H .42 C .42 | yaw 52, y .46 | HR steps in, then HL | lags: still up behind | eyes shut |
| 1.00 | sinks: H .30 C .28, arch +45 | y .30, chin to the floor | fold under in order FR, FL, H | base +20: starts to come over | ears relax out 14 |
| 1.30 | arch +55 | roll +14, tucks towards the tail | tucked | joints 1-6 at NAP, tip still up | |
| 1.45 | NAP, .02 lower (a sigh) | | | tip lands across the nose | cheek squashes .03 |
| 1.60 | NAP | NAP | tucked | NAP | |

- The tail is the last thing to land, 150 ms after the chin. The sigh and the tip share a frame.
- Bad if: it melts straight down, or the tail is already in place when the body arrives.

#### nap_loop (4.67 s; 8 unique)
Back rises .035 HW on a sine, in for 40% and out for 60%. The tail rides the back with a 0.2 s delay. The tip lifts .02 with each breath out, off the nose.
The head does not move. `nap_twitch` (optional): one hind foot kicks twice, one ear flicks, the tail tip pats down.

#### wake (1.20 s, NAP -> SIT)
*One eye, then the tail comes off, then up.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | NAP | NAP | tucked | NAP | near eye opens half |
| 0.30 | same | lifts to y .36 | | joints 8-10 lift off the nose | ears up, one then the other (80 ms) |
| 0.55 | pitch 14, H .44 C .46 | y .56, yaw 40 | F straighten, planted x +.30 | uncurls from the tip back to the root | both eyes half |
| 0.85 | yaw 15, pitch 58 | y .76, yaw 10 | HR, HL step to SIT; F leave the floor | swings up behind, az to 60 | eyes open |
| 1.00 | pitch 82, C .72 (over-rises) | y .86 | F to the tummy | az 92 | blink |
| 1.20 | SIT | SIT | SIT | SIT | |

If the game rushes it (clicked asleep), play it at 1.8x and go straight into `hop_sit`.

#### wake_up (0.80 s, SIT)
*Where am I?* 0.00 lids shut; 0.13 half; 0.27 shut again; 0.40 open, then a quick small head shake: yaw 0, +14, -14, +8, 0 at 0.40, 0.47, 0.53, 0.60, 0.67. Ears flap 70 ms behind the shake.
Head sinks .03 at the start and pops up .02 over at 0.67.

#### sit_swap (0.55 s, SIT -> mirrored)
*Shuffles round and brings its tail along.* The face stays on the player; the bottom shuffles.
0.00 SIT; 0.10 leans to its right, body yaw -10, HL lifts; 0.20 HL down, lean left, HR lifts; 0.30 HR down, body yaw +10; 0.55 mirrored SIT.
The tail starts at 0.10, crosses behind the head at 0.30 with joints 6-10 hidden, and lands on the other side at 0.50 with an overshoot of az 6.
The tip never goes under the chin line. Bad if: the tail swaps without crossing.

### 3.3 In the hand and in the air

The game has no falling as such. A hop is thrown up under gravity (1800 px/s²). A thrown critter slides over the screen while the game spins it.
So "falling" is the second half of a hop, and "landing" is the end of a slide.

| Event | Take-off px/s | Time in the air | Height |
|---|---|---|---|
| hello | 300 | 0.33 s | 25 px, 0.49 HW |
| poke, bump, end of a play_bow | 420 | 0.47 s | 49 px, 0.97 HW |
| celebrate | up to 520 | 0.58 s | 75 px, 1.48 HW |

The game supplies the height. Draw the frames as if the feet were on the ground line; in the air, drive the frame by progress through the flight.

#### pick_up (0.30 s; asleep 0.40 s) -> HANG
*Whoops: up it goes, legs left behind.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.05 | stretches to 1.12 long | chin up 10 | F spring open; H still reaching for the floor | hub's shape | eyes wide at once; ears back 20 |
| 0.15 | yaw reaches 20, pitch 80 | yaw 10 | H leave last, toes pointing down | root drops, th1 -10 | mouth a small "o" |
| 0.30 | HANG | HANG | all dangle, F bent to the chest | HANG | eyes wide, ears level |

- The first frame must already look held: the pointer moves from frame 1.
- Asleep: eyes stay shut until 0.15 s, then pop open.
- Drawn by the feet: the game pins the feet point to the pointer's offset, so stretch upward, not down. There are 70 px (1.38 HW) of window below the feet. HANG's lowest point is the tail, 0.37 HW below them.

#### hang (1.07 s loop)
*Pedals twice, gives up, looks at you.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | HANG | yaw 0 | dangling | HANG | eyes wide |
| 0.13-0.53 | sways roll ±4, 1 cycle | counter-rolls 3 | H pedal: 2 cycles, ±25 swing, half a cycle apart; F paw the air at half that | swings against the legs: az ±8, 160 ms late | mouth shut, eyes to one side |
| 0.67 | still | pitch -8 | all go limp, sink .02 | droop | half-lid blink |
| 1.07 | HANG | 0 | | HANG | |

Bad if: it thrashes. It should look put out, not scared.

#### set_down (0.40 s, HANG -> SIT)
0.00 HANG; 0.05 H toes reach; 0.10 H flat; 0.17 squash: H .16 C .52, head y .74, tail still up (base -20); 0.27 over-rises to C .71, head y .85; 0.40 SIT with paws to the tummy.
Tail comes down 120 ms after the squash and overshoots 5. Ears flop forward 14 at 0.20.

#### let_go, tumble
*A furry ball with a comet's tail.* `let_go`: limbs and head snap in, tail opens to AIR, in 4 even frames, eyes squeeze shut.
`tumble`: the game does the spinning, so **do not draw a spin**. Draw a tight ball: limbs pumping in by .03 at 2.5 Hz, eyes squeezed, ears flat back 24.
The tail lags the spin: it trails with `curl -4`, and its tip whips ±10 once a loop. Body width and height equal within 10%, so it reads at any angle.

#### right_and_land (0.90 s, AIR -> SIT)
*Finds the floor with its eyes, then its tail, then its feet.* The slide takes 0.90 s to fall from 260 to 30 px/s, which is when the game turns it upright: play it over that.

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | AIR | AIR | in | AIR | eyes open, before anything moves |
| 0.15 | same | turns to level and to yaw 20 | in | whips the other way: az -40, base -30 | eyes on the floor |
| 0.35 | opens: arch 0, yaw 45 | level | H reach down, F forward, toes spread | swings back through 0 | ears up |
| 0.45 | H land, then F (50 ms) | | all down, x wide by .05, skidding with the slide | base +25 | squint |
| 0.55 | squash: H .28 C .30, pitch 0 | y .48 | all down | over the back, curl +3 | eyes shut |
| 0.70 | rises: yaw 15, pitch 60 | y .74 | F lift | falls back | eyes open |
| 0.90 | SIT | SIT, one shake ±6 | SIT | SIT | blink |

If the game then plays `dizzy`, join it at 0.90. Bad if: the body turns first and the head follows. That order is backwards.

#### hop_sit (0.80 s: 0.47 air, 0.33 land and settle)
*Eek! Straight up, all four feet out.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | the game lifts at once: no time to crouch, so frame 1 is already a stretch: C .78, thin 8% | pitch +8 | H toes still down (drawn long); F fly out sideways | SIT | eyes wide |
| 0.10 | stretched 1.10 | | H trailing straight down | base -14 (left behind) | ears flat back 16 |
| 0.23 top | gathered: arch +24, H .34 C .62 | 0 | H pulled up .08, F out | base 0, puffed 15% | happy, or squeezed when poked awake |
| 0.38 | feet reach | -6 | H down .04 | base +16 (floats up) | ears rising |
| 0.47 | lands; 0.52 squash H .15 C .50, wide 10% | y .72 | H flat, F down to x +.24 | base +20 | squeeze |
| 0.63 | over-rises C .72 | y .86 | F to the tummy | base -8 | ears flop forward 14 |
| 0.80 | SIT | SIT | SIT | SIT | blink |

The body bounces once, never twice.

#### hop_side (0.70 s, STAND)
The same from all fours: straight up, back arched +30 like a startled cat, all legs stiff and spread, tail puffed 20% and up (base +18).
Lands F 40 ms before H; squash H .34 C .34 at 0.52; STAND at 0.70.

### 3.4 Its idles

#### stand_lookout: the upright lookout (1.8-3.0 s)
*Something's out there. Up it shoots, and stands like a soldier.* In 0.35 s, scan 1.05-2.25 s, out 0.40 s.

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | SIT | snaps yaw 0 to +20 | SIT | SIT | eyes go first; ears up straight |
| 0.08 | dips: H .22 C .60 | y .78 | SIT | base +5 | |
| 0.22 | shoots up: H .58 C 1.16, thin 10% | y 1.07 | H toes only, heels .04 up; F swing down off the tummy | still SIT, being left behind | ears back 8 |
| 0.35 | UP, heels down | y 1.03 | F tucked on the chest, wrists limp | dropping to UP | ears vertical, tufts straight |
| scan | stands still. No breathing above .01 | yaw snaps (2 frames each) and holds: +40 for 0.5, -40 for 0.6, 0 for 0.4 with nose twitch, then +60 if there is time | F clasp and unclasp once | only the tip moves: joints 8-10 open and close 6, every 1.6 s | eyes lead every snap by 50 ms; ears turn 6 towards the look |
| out 0.00-0.15 | drops: C .60 at 0.15 | y .76 | F come down to the tummy | floats up, base +18 | half-blink on landing |
| out 0.40 | SIT | SIT | SIT | settles 0.3 s later | |

- It gets 0.20 HW (10 px) taller and 10% thinner. That silhouette change is the whole pose: at real size it must be seen in outline alone.
- The tail turns into a prop: root nearly on the floor, sweeping out to its left. It must not stay the C of SIT, or the pose reads as "sitting, zoomed".
- The scan stretches by lengthening holds, never by slowing snaps.
- Bad if: it rises smoothly (a lift), wobbles, or the paws dangle like a begging dog's. Paws on the chest.
- To see it, `stand_lookout` must be added to the squirrel's row in `species.gd`. Suggest it also answers a loud click nearby.

#### stretch (1.80 s, STAND)
*Front end down, bottom up; then the whole back ripples through.*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.00 | STAND | STAND | all down | STAND | |
| 0.20 | rocks back, centre -.06 | y .62 | FL walks to +.32, then FR (0.30) | base +6 | lids half |
| 0.55 | bow: pitch -16, arch -16, H .62 C .28 | y .40, pitch +14 | F flat ahead, toes spread at 0.60 | base +16, curl -4: tip opens, straining up | shut |
| 0.60-0.95 | holds, with a tremble: ±.006 at 5 Hz | mouth opens to a yawn, peak 0.80 | hold | tip quivers | ears back 20 |
| 1.15 | flows forward: centre +.08, pitch 12, H .44 C .60 | y .66, chin up 16 | F under the chest; HL then HR stretch out behind, soles up | base -12 | |
| 1.40 | arch -14 | y .70 | H toes at -.26 | wave goes down the tail | eyes open half |
| 1.60 | arch +16 (a small hump) | y .64 | HL, HR step in | base +5 | |
| 1.80 | STAND | STAND | all down | STAND | blink |

The hump travels from neck to hips to tail tip: each 120 ms after the last. It follows a nap, so the start is slow. Bad if: only the front half moves.

#### yawn (1.07 s, body only)
*A very big yawn for a very small squirrel.* 0.00 SIT; 0.13 chin dips -6; 0.33 opening, head pitch +12, y .86, chest C .72; 0.47-0.67 widest: mouth .16 HW wide, .20 high, tiny two top teeth, tongue curled; eyes shut; ears back 16, 60 ms late;
0.80 snaps shut; 0.87 two smacks (mouth ±.02); 1.07 SIT, slow blink. One paw comes up to .55 and half covers it, too late. Cheeks go *narrower* 4% when the mouth is long, then puff 5% on closing.

#### groom (3.53 s)
*Nose, cheeks, ears, and last of all the tail.*

| t | Frames | What happens |
|---|---|---|
| 0.00-0.40 | 6 | Paws to the mouth. One lick each (tongue on 2 frames). Head pitch -10, y .80. Eyes shut at 0.30. |
| 0.40-1.60 | loop of 6, 3 times | Small circles over the nose: paws y .60 to .70, half a cycle apart, .05 wide. Head nods 4 against them. |
| 1.60-2.27 | 10 | Both paws together from behind the ears down to the chin, twice (0.33 s each). Head pitch -18, y .76. Ears bend flat under the paws and spring up 80 ms after. Cheeks squash inwards 6%. |
| 2.27-3.20 | 14 | Eyes open, looks round at its tail (yaw -40). Paws reach to its left. The tail comes round to meet them: az 88 to 125, joints 5-10 come forward. It holds joint 7 to its chin and combs outward to the tip: two strokes of 0.3 s, fur flattened 30% under the paws, fluffing up 15% after. |
| 3.20-3.53 | 5 | Lets go. The tail springs back past SIT by az -8. Paws to the tummy. SIT. |

- The strokes are quicker than people draw them, but at 15 fps nothing should repeat faster than 2.5 Hz.
- In the tail part, the tail comes in front of the body: that part must be one piece. The rest may run on two layers.
- Mutual groom: same clip, body yaw 15 towards the partner if the budget allows.
- Bad if: paws rub air in front of the nose, as today's do. They must press: the face moves where they push.

#### ear_flick (0.40 s, body only)
*A fly.* Its left ear only. 0.05 ear out 26; 0.10 back 14; 0.15 out 18; 0.20 back 8; 0.30 rest. The tuft follows 40 ms late and bends another 15. Eye on that side squints 0.05-0.15. Head rolls -3 and back.
As the ambient twitch, play it at any time while sitting.

#### tail_swish (0.80 s, tail only)
*One big lazy question mark.* 0.00 rest; 0.15 root az +14 and base -8 (away first); 0.40 az -16, base +8, joints 5-10 still on the old side; 0.60 az +5; 0.80 rest. Wave root to tip in 0.22 s. The tip draws a flat figure of eight.
The tail stays behind the head: az never below 55 at joints 1-4.

#### sneeze (0.80 s; the puff comes at 0.44 in the game, at 55%)
*Ah... ah... tchk!*

| t | Body | Head | Paws | Tail | Face, ears |
|---|---|---|---|---|---|
| 0.15 | C .70 | pitch +8 | SIT | SIT | nose wrinkles, lids half |
| 0.30 | C .73 | pitch +16, y .87 (holds 2 frames) | F curl up to the chest | base -5 | eyes shut, mouth opening |
| 0.44 | snaps: pitch 58, C .52 | pitch -20, y .68, x +.22 | F down to x +.24 | whole tail jumps: base +22, puffed 20% | squeezed; ears thrown forward 24 |
| 0.55 | bounces back C .66 | pitch 4 | F lift | base -10 | ears back 10 |
| 0.70 | SIT | shake ±5 | tummy | settling | one eye, then the other |
| 0.80 | SIT | SIT | SIT | SIT | |

Down in 2 frames, up in 5. It moves *itself* back .04 HW with both feet: the sneeze is bigger than it is.

#### shake_off (1.00 s)
*From the nose to the tip of the tail, everything goes.* A grey squirrel shakes at about 15 Hz [15]. That is beyond the frame rate: use 6 Hz, 4 frames a cycle at 24 fps.
Head roll ±20 and yaw ±10 from 0.08 to 0.60, dying away. Body roll ±8, 60 ms after. Tail az ±14 at the root, 110 ms after, then down the tail by 20 ms a joint, still going at 0.90.
Loose parts go furthest: ears ±26, cheeks slide ±.04, both 50 ms behind the head. F held to the chest, H planted wide (+.03 each). Eyes shut. Fur puffs 15% at 0.70, then settles.
Draw each frame at an extreme or a crossing, never in between. Bad if: the whole critter rocks as one piece.

#### listen (1.0-1.6 s, body only)
*What was that?* In 0.33 s, hold, out 0.33 s. 0.05 both ears up straight; 0.13 its left ear swivels 20 outward; 0.20 head yaw -28, roll +12, y .85. Hold still, F lifted off the tummy .03.
In the hold: right ear swivels 16 out and back over 0.27 s (4 frames), eyes shift once. Out: a blink, then the head returns and overshoots 3.

#### chitter (0.75, 1.08 or 1.42 s)
*Tells you off.* In 0.17 s: leans forward, pitch 66, C .64, head x +.16 pitch -6, F fists on the tummy, ears back 14, brows down, tail base -10 (cocked).
One bark is 8 frames at 24 fps (0.33 s):

| Frame | Body | Head | Tail | Mouth, cheeks |
|---|---|---|---|---|
| 0 | cocked | -6 | base -10 | shut |
| 1-2 | jerks up: C .70, H +.01 | +6, y .86 | root fires: base +14 | open .12, cheeks in |
| 3-4 | falls C .63 | -2 | wave at joints 3-6 | shut |
| 5-6 | small second jerk C .66 | +2 | wave at 7-9 | open .07, cheeks puffed 6% |
| 7 | cocked | -6 | tip snaps, root already cocked | shut |

Out 0.25 s: SIT, with a small "hmph": chin up 6, eyes shut, then open.
The tail's jerk starts *with* the body's, on the same frame; the tip cracks 170 ms later. H stay planted. Bad if: tail and mouth run at unrelated speeds.

### 3.5 Perk and special moves

#### hello (1.30 s; the game hops it 25 px in the first 0.33 s)
*You're back!* 0.00 stretch up, ears vertical; 0.00-0.33 hop with arms thrown wide; 0.38 squash; 0.50 rises on its toes: C .80, head y .90, happy eyes; 0.50-1.00 both paws wave at y .62, three quick strokes, tail az ±12 at 3 Hz; 1.10 paws to the cheeks; 1.30 SIT.
Head yaw goes to the pointer within ±20. The hop and the wave are two beats: hold 2 frames between them.

#### tickle (0.20 in, 0.60 loop, 0.25 out)
*Helpless.* In: tips back, pitch 92, F clamp to the sides. Loop: body roll +10, -10, twice a loop; head rolls the other way 14; H kick up in turn .08; elbows pinned; a chest shake ±.012 on every frame; mouth open .14 with the tongue; eyes squeezed; cheeks up 5%.
Tail: base +10, curls round the tummy side (az 88 to 110) and flaps ±12, 120 ms late. Out: one last hiccup, C .72, then SIT.
The game extends it while rubbing goes on: leave only at the loop's frame 0.

#### dizzy (0.27 in, 0.80 loops, 0.53 out)
*The world has not stopped.* Loop: the head's centre draws a flat circle, .07 wide and .03 high; roll ±12, a quarter turn behind; the body circles at a third of that, 100 ms *before* the head; F out to the sides for balance; eyes half shut, crossed; ears each on their own delay (80, 140 ms).
Tail: a slow corkscrew, az ±15 with curl ±3, 200 ms late. H lift .02 in turn, never leave. Out: sits down hard at 0.13 (C .60), one head shake, SIT. The game draws the stars at the head's usual height: keep the head within ±.08.

#### dance (0.27 in, 1.07 loop, 0.27 out)
*Tail-led.* Two beats a loop. Beat 1: weight to its left, HR heel up, hips +.06, head roll -10, L paw up at y .70. Beat 2: mirrored. Drops C .60 on each beat, up to .74 between.
The tail goes the opposite way to the hips, az ±18, and lands exactly *on* the beat: it leads here, once. Happy eyes on each second beat. Out: arms wide, SIT.

#### fly (0.40 up, 0.80 loops, 0.40 down; the game floats it 46 px)
*A squirrel that has read about flying squirrels.* Up: tips forward to pitch 12, body yaw 35, all four paws spread flat (F x +.36 z ±.30, H x -.30 z ±.28), a thin tummy skirt of skin not drawn. Head up, yaw 15, delighted.
Loop: paws tilt ±6 as if steering, tail straight-ish out behind as a rudder (curl -8, az ±10, 150 ms late), ears streaming back 20. Down: H drop first, tail up as a brake (base +20), F fold, SIT with a soft squash C .60.

#### celebrate (1.60 s; the game jumps it up to 75 px for 0.58 s and throws confetti)
*Star jump!* Frame 1 is already a stretch, as in `hop_sit`. 0.10-0.45 a star: F up and out at y .95, H out .20, tail straight up (curl -8), puffed 15%. 0.58 lands, squash C .48.
0.72 up on its toes, both fists up; 0.80-1.30 two small bounces on the spot (heels only, .04), tail az ±14; 1.45 paws to the cheeks; 1.60 SIT. Eyes happy throughout, mouth open to 0.72.

### 3.6 With another critter

They stand 46-72 px apart, facing each other. It is on SIT (front) or STAND (side), so use yaw 40-60 for "looking at you".

#### sniff (1.20 s, STAND; the visitor)
*Leans in as far as it dares, bottom ready to run.*
0.00 STAND; 0.20 one step, FL to +.27, body long: centre +.05, arch -8; 0.40 neck out: head x +.56, y .54, pitch +6, H stay put, tail base -14 and stiff; 0.40-0.85 nose twitches 5 times (.012, 5 Hz), head creeps .02 a sniff; 0.90 jerks back .10 in 2 frames, ears back 14, tail flicks big; 1.20 STAND.
The partner half is `look_fan`: yaw 60, pitch -14, eyes on the nose.

#### stare, give_in
*Who blinks first.* In 0.33 s: head yaw 60, body yaw 14, leans .05 towards it, cheeks puffed 5%, ears forward 12, eyes a tenth wide. Loop (6 frames, 0.40 s): perfectly still but for a tremble, ±.004, and the tail's tip.
Give in 0.60 s: 0.05 lids drop to half; 0.10 a full blink and `ear_flick`; 0.20 head turns away to yaw -20, chin up; 0.40 one paw brushes the cheek; 0.60 SIT.

#### play_bow (1.80 s; the game hops the visitor at 85%)
*Chase me.* Uses `stretch` from 0.00 to 0.60 (9 frames shared), 0.15 s quicker, eyes open and shining, head yaw 60 to the player's side. Then instead of straining: 0.60-1.00 the bottom wiggles, hips z ±.05 twice, tail flags wide az ±22, 130 ms late;
1.10 pops up, all legs straight, F leave the floor .06; 1.25 bows again, lower; 1.50 springs back up: ready for the game's hop at 1.53; 1.80 STAND.

#### mutual_groom, sit_together
Reuse. In `sit_together`, start the second one's `nap_in` 0.4 s after the first: two critters folding in step looks mechanical.

#### bump (0.90 s, STAND; the game hops it 49 px at once, then turns it)
*Bonk.* 0.00 nose squashed: head x +.34, cheeks wide 6%, eyes squeezed; 0.05 thrown back, pitch 20, legs stiff, tail bottle-brush, puffed 30%; 0.05-0.47 in the air, arched; 0.47 lands F then H; 0.55 squash H .32 C .32; 0.65 head shake ±10; 0.80 stares, yaw 60, one flick; 0.90 STAND, then `turn_round`.

### 3.7 Holding and eating something

The nut is its own small sprite, placed by an anchor in each frame's record (x, y, turn, and whether paws are in front). So the same clips hold a toasted acorn, a berry or a gift.
Nut size: .20 HW. Tree squirrels have no cheek pouches [16]: ours hides it **in its tail** instead, which is funnier and uses the star.

| Clip | Time | What happens |
|---|---|---|
| nut_take 0.80 s | 0.00 SIT, sees it: eyes wide, head yaw to the giver (±40). 0.13 both paws out, x +.46 y .48, fingers spread. 0.27 leans, pitch 64. **0.33 contact**: hold 2 frames, the nut starts to follow the paws. 0.47 hugs it to its chest, ears up, whole body up C .72. 0.67 one sniff, pitch -14. 0.80 SIT_NUT. | The giver lets go at 0.40. |
| nut_turn 0.80 s loop | Three quick turns of 40, each 2 frames, then a 2-3 frame hold. L paw pushes over the top while R holds; they swap for the third. Eyes on the nut. Head roll ±4. | 120 a loop. A plain acorn turned about its long axis looks the same each time, so it loops. |
| nut_nibble 0.60 s loop | 3 bites at 5 Hz: jaw opens .035 and shuts; cheeks bulge 5%, left then right; nut and paws tremble .006; ears tremble 2. Every 4th loop stop and hold 0.4 s, look up at yaw 20, chewing with the mouth shut. | A few crumbs from the game, if any. Hot nut: one `nut_take` start, "ooh ooh", toss paw to paw. |
| nut_tuck 1.00 s | 0.00 SIT_NUT. 0.13 looks left, looks right (yaw ±30), checking. 0.40 body yaw -25, towards its tail; tail comes in, az 88 to 118, fur parting. 0.53 pushes the nut into joint 4 with both paws. 0.60 nut hidden. 0.67 two pats. 0.80 tail back with a fluff of 15%. 1.00 SIT, looking innocent, eyes up. | |

- Every held frame: the paws overlap the nut's edge by a third, and the chin is within .06 of it.
- Bad if: the nut slides in the paws, or floats a frame late.

---

## 4. The tail

A soft tube on a spine of 10 joints. Segment length .17 HW. It is a volume from every side: a fat teardrop section, never a ribbon.

### 4.1 Rest shapes

Radius of the fur at joints 1-10, HW: `.17 .21 .24 .265 .27 .255 .225 .19 .155 .125`. Section across the tail: 1.0 wide, 0.85 deep. Bone radius .04: the rest is fur.
The pale stripe runs along the *back* (outer) side, a third of the width, and turns out of sight as the tail twists.

| Hub | Root (x, y, z) | `th` joints 1-10 | `az` joints 1-10 | Top, back (HW) |
|---|---|---|---|---|
| STAND | -.29, .26, 0 | 50 58 70 85 103 124 147 171 195 219 | 5 all | 1.49, -.83 |
| RUN | -.27, .30, 0 | 14 20 30 45 64 86 109 133 157 180 | 3 all | 1.43, -1.21 |
| SIT, SIT_NUT | -.20, .14, .10 | 16 28 44 63 84 106 128 150 172 194 | 44 56 67 76 82 85 86 86 86 86 | 1.28, reaches .81 to its left |
| UP | -.18, .17, .08 | 6 15 28 45 63 83 104 126 149 172 | 44 54 63 71 77 81 83 84 84 84 | 1.30, reaches .93 to its left |
| NAP | -.36, .17, 0 | 84 108 131 153 173 189 201 210 216 220 | 0 -3 -8 -15 -23 -31 -38 -44 -48 -51 | about .90 with the fur squashed |
| CLIMB | -.29, .24, 0 | 16 14 16 23 34 48 64 82 100 117 | 4 all | 1.43, -1.49 |
| HANG | -.14, .12, .08 | -34 -27 -16 -1 17 38 60 83 106 128 | 44 53 61 68 73 76 78 79 80 80 | lowest -.37 |
| AIR | -.24, .30, 0 | 10 17 27 41 57 75 94 114 134 153 | 3 all | 1.52, -1.24 |

One segment's direction: `(-cos th cos az, sin th, cos th sin az)`. Add them up from the root.
Checked by adding them up: the largest bend between neighbours is 24 (limit 30); on STAND, RUN, SIT and UP every joint keeps at least 1.2 fur radii from the head.
In NAP the fur rests on the body and the back of the head, by design: squash it (4.4).

The bends near the tip are already 22-24, so **there are only 6 degrees of extra curl to spare**. Tails that whip by curling tighter will kink.
Whip by turning the root and by *opening* the curl, which has plenty of room. Clamp every bend to 28.

### 4.2 Lag

Joint `i` (1 at the root) repeats what the root does, `i x 22 ms` later: the tip is 220 ms behind. At 20 fps that is about 4 frames.
On top, each joint settles like a spring. Damping and speed fall towards the tip:

| | Damping | Speed (rad/s) | First swing past | Within 5% after |
|---|---|---|---|---|
| Root, joints 1-3 | .60 | 14 | 9% | 0.36 s |
| Middle, 4-7 | .52 | 11 | 15% | 0.52 s |
| Tip, 8-10 | .45 | 8.5 | 21% | 0.78 s |

Work it out in angles relative to the body, simulated at 120 steps a second, then sample. For a loop, run three loops and keep the third.
A one-shot clip has to end on the hub: fade the leftover swing to zero over its last 4 frames.

### 4.3 What each event does

| Event | Root | Travels as | Tip |
|---|---|---|---|
| Start of a dash | dips +8, then drops to RUN in 0.15 s | an opening: curl -4 a joint | stays put 0.12 s, then follows |
| Cruise | ±7 once a stride, highest when the fore paws carry it (phase .62) | wave, .10 of a cycle behind at the middle, .22 at the tip | ±12: a lazy S |
| Stop | +34 at 0.20 s | arrives rolling forward over the back | passes the head's crown line by no more than .05, back by 0.78 s |
| Turn round | yaw follows the hips 60 ms late | swings wide round the *outside* | last to cross, overshoots az 12 |
| Small flick | +12 in 80 ms, back in 120 ms, -4, rest | opening of 9 on three joints at a time, 22 ms a joint | snaps .08 HW, 0.20 s after the root |
| Big flick | +22 in 80 ms, back in 100 ms, -8, rest | the same, but shut again tighter by 4 | .16 HW |
| Landing | +20, 60 ms after the feet | rises then slaps down | touches rest twice |
| Alarm | +10 and stops dead | none | none, fur up |

I found no published timing for a real flick. The papers describe shape and meaning, not milliseconds [8]. These times are chosen so that the wave is visible at 20 fps.

### 4.4 The fur

- **Fast**: fur lies back. At full dash, radius x 0.88 and length x 1.04. On a flick, the three open joints go to x 0.90.
- **Against something** (nap, combing, wall): flatten to x 0.65 on the touching side and widen x 1.15 the other way. Keep the area within 5%.
- **Alarm**: radius x 1.30 in 2 frames, scallops 1.4 times deeper, back over 0.8 s from the root up. Used in `bump` (30%), `hop_side` (20%), `sneeze` (20%).
- **Scallops** are fixed to the spine: each tuft keeps its joint and its angle round the tube. They must slide round the edge as it twists, never flicker or be made anew each frame. Tufts lean 15 towards the tip, and up to 35 when swept.
- Fur settles 80 ms after its bone.

### 4.5 Turning to face the player

From STAND to SIT the hips turn 90 to its left. The tail's root swings away from the player, and the tail stays on the same side of the screen: the lag hides nothing and pops nothing.

1. The root follows the hips by 60 ms. Joints keep pointing where they were on the screen: relative to the body, `az` grows from 5 to about 60 by itself.
2. From 0.25 s it leans out to its left, to SIT's `az` 44-86, so the C shows beside the head as today.
3. The curl opens at joints 1-3 (th 50 to 16) while the tip closes in behind the head.
4. Draw order changes once: in STAND the tail is beside the body, so sort by depth. By body yaw 60 the whole tail is behind it: from there it is always the back layer.
5. The tip passes behind the ears, never between the eyes and the player.

Largest change of any joint between STAND and SIT is 83; over 12 frames, with the turn on top, it peaks at about 23 a frame.

### 4.6 The nap wrap

The tail goes up from the root, forward over the back, and falls down the near side (towards the player), tip in front of the nose.
Order: joints 1-4 come over first, as one slow roll of 0.5 s; joints 5-7 lie down on the back; 8-10 land last. It is a blanket being pulled up, not a rope being thrown.
Eyes and nose stay partly visible: the tip covers the nose's lower half and no more. Keep both shut eyes clear of it, or the nap is a brown loaf.

### 4.7 Limits to test for in the script

- Neighbours within 28; any joint within 30 of its last frame, in screen space.
- Centre line at least .6 of the fur radius from the head and body, except where flagged as resting.
- Filled area on the screen changes by less than 8% a frame, except on alarm.
- Loop: last frame to first no bigger a step than any other.

---

## 5. The turn, footfall by footfall

Ground places are in STAND's own frame: X forward, Z to its left (towards the player). HW.

| Foot | STAND | SIT | STAND, turned round |
|---|---|---|---|
| HL | -.10, +.13 | -.17, +.18 | +.10, -.13 |
| HR | -.10, -.13 | +.17, +.18 | +.10, +.13 |
| FL | +.17, +.09 | off the ground | -.17, -.09 |
| FR | +.17, -.09 | off the ground | -.17, +.09 |

It turns *towards* the player, always. It pivots over its hind feet: the front end is light, comes off the floor, and is swung round. HL is nearest the pivot and barely moves. HR is on the outside and takes the one long step (.41).

**Order: eyes, head, chest, hips, tail.** Each about 50 ms after the last.

### 5.1 sit_down (0.60 s, 12 frames)

| t | Yaw: head / chest / hips | Pitch | H, C | Feet | Tail |
|---|---|---|---|---|---|
| 0.00 | 78 / 90 / 90 | 2 | .50, .52 | all down | STAND |
| 0.05 | 60 / 88 / 90 | 0 | .46, .48 | all down; weight goes back | STAND |
| 0.10 | 40 / 80 / 88 | 10 | .42, .54 | FL lifts | base +4 |
| 0.15 | 24 / 66 / 84 | 24 | .38, .60 | FR lifts; both paws swing in to the chest | |
| 0.20 | 12 / 48 / 74 | 38 | .35, .64 | HR lifts | root starts round |
| 0.30 | 2 / 24 / 44 | 58 | .31, .69 | HR at the top of its step, y .06, passing outside HL | tip still on the old line |
| 0.35 | 0 / 12 / 26 | 68 | .28, .70 | HR down at its place | leaning out |
| 0.40 | 0 / 4 / 12 | 76 | .26, .71 | HL lifts for 2 frames, shuffles .09 | |
| 0.45 | 0 / 0 / 4 | 80 | .23, .66 | HL down; squash as the bottom lands | arrives, overshoots az +8 |
| 0.60 | 0 / 0 / 0 | 78 | .25, .68 | SIT; F settle on the tummy | SIT |

The head turns fastest, 20 a frame at most, and is on the player by 0.30 s: the player gets the face first. The head's centre moves on an arc: X +.42 to 0, rising from .65 to .85, then settles to .83.
Straight-line blending would shrink the neck; keep the head's distance from the chest constant.

### 5.2 stand_up (0.50 s, 10 frames)

Not the reverse. It looks, then drops onto its fore paws.

| t | Yaw: head / chest / hips | Pitch | Feet |
|---|---|---|---|
| 0.00 | 0 / 0 / 0 | 78 | SIT |
| 0.05 | 25 / 4 / 0 | 80 | eyes and head go where it is about to run |
| 0.15 | 58 / 34 / 14 | 60 | F leave the tummy, reach out and down |
| 0.25 | 74 / 66 / 40 | 26 | FL lands at +.17, +.09 |
| 0.30 | 78 / 80 / 62 | 10 | FR lands; HR lifts |
| 0.40 | 78 / 90 / 86 | -2 | HR down at -.10, -.13; HL shuffles back .09 |
| 0.50 | 78 / 90 / 90 | 2 | STAND. The tail arrives 0.2 s later: carry its swing into `launch` or hold |

C dips to .46 at 0.30 s as the fore paws take the weight.

### 5.3 turn_round (0.55 s, 11 frames)

*A quick spin on its heels, up through facing you.*

| t | Yaw: head / chest / hips | Pitch | Feet | Tail |
|---|---|---|---|---|
| 0.00 | 78 / 90 / 90 | 2 | all down | STAND |
| 0.05 | 58 / 86 / 90 | 4 | F push | |
| 0.10 | 34 / 72 / 84 | 18 | F leave together | root starts |
| 0.20 | -14 / 34 / 56 | 34 | HR stepping | |
| 0.25 | -34 / 12 / 34 | 38 | HR down at +.10, +.13 | tip still pointing the old way |
| 0.30 | -52 / -14 / 8 | 36 | HL lifts | behind the body, middle of the swing |
| 0.40 | -76 / -62 / -48 | 18 | HL down at +.10, -.13 | swinging out on the far side |
| 0.45 | -80 / -84 / -74 | 6 | FR lands at -.17, +.09 | |
| 0.50 | -78 / -90 / -88 | 0, C .46 | FL lands | overshoots az 12 |
| 0.55 | -78 / -90 / -90 | 2 | STAND | within 4 of rest |

- Fastest head step: 24 a frame. Fastest hips: 28. Both within the limit of 30.
- Draw all 11 frames. Mirroring the first half for the second would make the tail lead instead of lag.
- The game flips `facing` at the *end* of the clip. If it flips at the start, use the clip mirrored.
- From a dash it goes `stop` (first 0.20 s only is enough) then `turn_round`. Skipping the rest of `stop` needs the recoil at 0.20 s blended into frame 1, so give it two extra frames if it is used often.
- Bad if: it goes thin in the middle, like a card. Facing you, it must be as wide as SIT.

---

## 6. The gaits

### 6.1 The dash

**As drawn now: a full bound** (`dash()` in `squirrel_clips.py`). The first drawing, a half-bound at a 30 px stride, read as "only the back legs are moving". What follows this
paragraph was that plan, and is kept for its sources. The bound was stepped through picture by picture in film of a real squirrel ("Squirrel, snow and nut", Wikimedia
Commons, 26.0 to 27.7 s, about 0.36 s a bound):

- Both hind feet push together, chest high and rump low; one flight, stretched, fore paws reaching ahead and hind legs trailing.
- Both fore paws land together on straight legs, rump higher than the chest, and stay down while the hind legs are still behind.
- The back arches and the hind feet land ahead of where the fore paws were. The tail goes against the rump, about a beat late.

Ours: 12 pictures, 0.40 s a bound, 111 px/s as drawn. In pictures, hind feet down 11.5 to 5, in the air 6 and 7, fore paws down 8 to 10. The far foot of each pair is a third of
a picture behind the near one. `speed_range` in `squirrel_drawn.gd` is about 9% either side of the drawn speed.

A half-bound: hind feet nearly together, fore feet clearly one after the other. One stride = one cycle.

```
phase      0    .1   .2   .3   .4   .5   .6   .7   .8   .9   1
HR (far)   ################----------------------------------   0.00-0.32
HL (near)  -################---------------------------------   0.03-0.35
FR (far)   -------------------------############-------------   0.50-0.74
FL (near)  -----------------------------#############--------   0.58-0.84
in the air                  ^^^^^^^^                 ^^^^^^^^   0.35-0.50 stretched, 0.84-1.00 gathered
```

Striped squirrels at a steady run keep each foot down for about 0.42 of the stride [5]. Ours is shorter on purpose (0.32 hind, 0.25 fore), so the bounce shows.

**Stride and speed.** Stride **30 px = 0.593 HW** at size 100%. The phase must follow distance (`gait += |vx| dt / cycle_px`, as now), so feet cannot skate at any speed.
Set `cycle_px` to 30 x zoom; today's rig works out at 16.4.

| Speed px/s | Strides a second | One stride |
|---|---|---|
| 52 (slowest cruise) | 1.7 | 0.58 s |
| 65 | 2.2 | 0.46 s |
| 78 (fastest cruise) | 2.6 | 0.38 s |
| 104 (relaunch at 65 x 1.6) | 3.5 | 0.29 s |
| 125 (relaunch at 78 x 1.6) | 4.2 | 0.24 s |

**Where the paws go.** In the critter's frame, a planted paw slides backward at exactly the stride's rate: .0494 HW a frame of 12.

| Paw | Lands at x | Leaves at x | z | Print, from the start of the stride |
|---|---|---|---|---|
| HR toes | +.040 | -.150 | -.17 | 2 px |
| HL toes | +.060 | -.130 | +.17 | 4 px |
| FR | +.240 | +.098 | -.07 | 27 px |
| FL | +.270 | +.116 | +.07 | 31 px |

The next hind prints fall at 32 and 34 px: just past the fore prints (27 and 31), and outside them. That is the real track [6].
Swing: H lift .09 HW, passing at z ±.19, outside the fore paws. F lift .08, folded.

**Spine.** Arch swings between -12 (phase .42) and +38 (phase 0). Pitch between +16 (.17) and -10 (.62).
Hips to chest: .36 HW stretched, .26 gathered. Nothing else gives such short legs a stride this long.

**Height.** Real gravity at this size would lift it 1-2 px in each flight, which nobody would see. Lift the body .08 HW (4 px) in the stretched flight, .04 (2 px) in the gathered one.

**Head.** Level. Its height varies by .03 HW, against .13 for the chest. Counter-rotate the pitch: head pitch = -0.4 x body pitch, held within ±5. The eyes stay on a line.

**Tail.** Lower than standing, swept back, tip still curled. Section 4.3.

**Frames.** 12 a stride: 26 fps at 65 px/s, 50 at the fastest relaunch.

### 6.2 The start

A walk from rest gathers speed at 4/s in the game. At 0.25 s it is at 63% (41 px/s) and has moved 6 px. `launch` covers just that; `dash` takes over at phase 0.

### 6.3 The stop

The game eases down too, over about 0.8 s and 16 px. **For a bounding gait that is wrong**: the last half-stride plays in slow motion with all feet in the air.
Keep full speed until the phase next reaches 0 (at most 0.58 s), then set the speed to zero and play `stop`. The overrun is in the drawing. `_settled()` in `critter.gd` exists for hoppers and does the waiting for a sit. A freeze and a turn need the same.

### 6.4 The creep (optional)

For the last 40 px to a partner, or after a freeze: slow, low and careful. At 15-28 px/s the dash looks like hopping on the moon.
A four-beat walk, stride **18 px (.356 HW)**, each foot down for .68 of it:

```
HL 0.00-0.68   FL 0.25-0.93   HR 0.50-1.18   FR 0.75-1.43
```

Two or three paws always down. H .38 C .36, belly low; neck out, head x +.48 y .54, steady; arch ±4; shoulders rise .03 in turn; tail low and stiff (base -14, only the tip alive). Pause for 2 frames at phase .25 with FR in the air. The game would have to slow it down for this.

### 6.5 Up and down the screen (optional)

A roaming critter also drifts up or down the screen at up to 40 px/s: 30 degrees off level. `dash_toward` and `dash_away` are the same dash at body yaw 60 and 120. Use them when the drift is over half the forward speed. Pure towards and pure away never happen in the game today.

---

## 7. Optional extras

1. **Tail hug.** Held for more than 2 s, it stops pedalling, pulls its own tail up and hugs it. 14 frames.
2. **False burial.** Squirrels sometimes go through the motions of burying with nothing in the hole; about one burying in seven, in two populations [17]. It digs (F, 4 strokes at 5 Hz), pats, looks both ways, and leaves. Next day nothing is there. 24 frames.
3. **Foot stamp.** In the lookout, one hind foot stamps three times at 6 Hz, with a big flick on the last: `up_stamp`. Real reds stamp in quarrels [2][14].
4. **Peek.** On a wall, it freezes flat, then only the head comes round to look at the player, yaw 80 to 20. Climbing squirrels stop often [2]. 10 frames.
5. **Winter tufts.** Tufts grow large in winter and are gone by summer [2][14]. Ear tuft length by the month, between .06 and .16 HW. Costs nothing if tufts are a separate layer.

---

## 8. What the game would need

For the build after review. None of it is needed to draw the clips.

| Need | Why |
|---|---|
| Stop, freeze and turn only at gait phase 0; no easing down | 6.3 |
| In the last 0.15 s of a freeze, start `launch`; then set the speed | Today the relaunch is instant |
| Hold the walk while `stand_up`, `sit_down`, `turn_round`, `mount` play; flip `facing` at the end | They are 0.45-0.6 s long |
| `cycle_px` 30 x zoom | 6.1 |
| Pairs set `facing` directly when they begin: play `sit_swap` instead | It would pop |
| `stand_lookout` in the squirrel's idles, with an upright pose | It is not there today |
| Climbing down: frames backwards, or allow head-first (`descend`) | The game mirrors it so it backs down like a cat; a squirrel would not |
| Take the squash spring off frame clips | Squash is in the drawings; both together double it |

**Speed.** 52-78 px/s is 1.7-2.6 body lengths a second. Slow, for a squirrel. Once the clips are in, try cruising at 90-120 px/s with freezes every 1.2-3 s for 0.7-1.6 s: a little more ground covered, and far more squirrel. The strides then run at 3-4 a second. A feel change, so the developer's call.

---

## 9. Sources

Paraphrased; nothing copied. (a) = the page was read; (s) = only its abstract or a search summary was seen.

1. Squirrel locomotion, Wildlife Online (a): https://www.wildlifeonline.me.uk/animals/article/squirrel-behaviour-locomotion
2. Red squirrel, Wikipedia (a): https://en.wikipedia.org/wiki/Red_squirrel ; Mammal Society (s): https://mammal.org.uk/british-mammals/red-squirrel
3. Vigilance and intermittent locomotion in small mammals, 1998; the chipmunk pauses are from a 2004 paper (s): https://bio.research.ucsc.edu/~barrylab/McAdam/pdf/McAdam&Kramer.98.pdf
4. Gait of free-ranging and laboratory grey squirrels (s): https://par.nsf.gov/biblio/10078332
5. Striped squirrel locomotion (a): https://www.frontiersin.org/articles/10.3389/fevo.2021.636039/full . Its animals mostly used full bounds; half-bounds were 31 strides of 501. The half-bound is our choice: it is documented in grey squirrels [4], and split fore paws read better.
6. Squirrel bounding tracks (s): https://wildwoodtracking.com/quiz/bbq33/bbquiz33A.html
7. Spine movements of small mammals, 2006 (s): https://cob.silverchair.com/jeb/article/209/19/3925/16373/Sagittal-spine-movements-of-small-therian-mammals ; Limb kinematics of small mammals, 2002 (s): https://cob.silverchair.com/jeb/article/205/9/1315/8896/Basic-limb-kinematics-of-small-therian-mammals
8. Tail and voice alarms of grey squirrels, 2014, through its press coverage (s): https://sciencedaily.com/releases/2014/10/141021125943.htm ; https://news.miami.edu/as/stories/2014/10/unconventional-experimental-design.html
9. Squirrel vocalisation, Wildlife Online (a): https://www.wildlifeonline.me.uk/animals/article/squirrel-behaviour-vocalisation
10. Squirrel feeding behaviour, Wildlife Online (a): https://www.wildlifeonline.me.uk/animals/article/squirrels-food-feeding-feeding-behaviour
11. Rodent grooming sequence, from mice and rats, not squirrels (s): https://pmc.ncbi.nlm.nih.gov/articles/PMC4840777 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC552313
12. Hind foot reversal in climbing mammals (s): https://scilit.com/publications/2fcec4cd46cf84446c9ac593381ef34c
13. Tail use in squirrels' righting, 2021 (abstract read): https://openresearch.surrey.ac.uk/esploro/outputs/journalArticle/Inertial-Tail-Effects-during-Righting-of/99783399802346
14. Red squirrel dominance and aggression, Wildlife Online (s): https://www.wildlifeonline.me.uk/animals/article/squirrel-behaviour-dominance-aggression-territoriality
15. How mammals shake dry, 2012; table 1 read, grey squirrel about 15 Hz: https://hoogle.gatech.edu/Publications/Hu12-dog.pdf
16. Tree squirrels have no cheek pouches (s): https://mdc.mo.gov/magazines/xplor/2017-09/nut-jobs-seven-kinds-squirrels
17. Deceptive caching (s): https://www.nwf.org/Magazines/National-Wildlife/2008/Science-Sleuths-How-Squirrels-Hide-Nuts
18. Overlapping action, for the lag model (s): https://en.wikipedia.org/wiki/Follow_through_and_overlapping_action

**Not found:** stride length or rate for a red squirrel; the timing of a tail flick; joint angles on a climb; measured spine angles (the paper was closed to me); anything on squirrels' yawns and stretches. Those numbers are design choices.
