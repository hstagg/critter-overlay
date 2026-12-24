"""Written by turtle_moves.py from turtle_study.md: change it there."""
TEXT = """\
# Turtle: movement study



## 0. How to read the numbers



## 1. What it does today


### Faults that run through everything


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


## 3. The moves

### 3.0 Rules for all of them


### 3.1 The rest poses

| Pose | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STAND | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose, tip down | open |
| SIT | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open |
| DOWN | 15 | 0 | 0 | -22 | 0.95 | 5/0/0 | E0.6 f16 o12 | E0.6 f16 o12 | E0.5 o10 | E0.5 o10 | out | open |
| NAP | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | shut |
| TUCK | 15 | 0 | 0 | -22 | 0 | 15/0/0 | E0 door | E0 door | E0 | E0 | in | shut |




### 3.2 Walk



| f | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 90 | 1 | -2 | -2 | 0.97 | 72/1/0 | P f24 | P b12 | P b8 | P f28 | left | open | 0 | RH lands, almost stopped |
| 3 | 91 | 0 | 2 | 0 | 0.95 | 72/0/0 | P f19 | P b17 | P b13 | P f23 | mid | open | 0 | leans onto its left: the wind-up |
| 5 | 90 | -1 | 5 | 1 | 1.0 | 72/-3/0 | P f13 | L2 b23 | P b19 | P f17 | mid | open | 0 | RF peels off, heel first |
| 7 | 88 | -2 | 5 | 1 | 1.08 | 72/-3/0 | P f4 | L12 b2 | L2 b28 | P f8 | right | open | 0 | LH lifts: two feet down, quickest |
| 8.5 | 87 | 0 | 2 | 0 | 1.12 | 72/-1/0 | P b3 | L10 f18 | L9 b4 | P f1 | right | open | 0 | head reaches; it starts to tip onto RF |
| 10 | 87 | 3 | -2 | -2 | 1.06 | 72/3/0 | P b8 | P f28 | L10 f18 | P b4 | right | open | 0 | RF **lands**, weight drops on it |
| 12 | 90 | 1 | 2 | -2 | 0.97 | 72/1/0 | P b12 | P f24 | P f28 | P b8 | right | open | 0 | LH lands: mirror of frame 0 |


### 3.3 Turning round, and sitting down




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



### 3.4 head_tuck: the signature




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



### 3.5 Nap, and waking


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | half | 0 | SIT, lids heavy |
| 0.35 | 24 | -8 | 3 | -12 | 1.0 | 12/8/0 | P f10 o8 | L8 f14 o14 | E0.6 o14 | E0.6 o14 | behind | half | 0 | shuffles round on its rump |
| 0.70 | 40 | -6 | -2 | -14 | 1.05 | 26/14/0 | L8 f18 | P f10 o14 | E0.5 o12 | E0.5 o12 | behind | shut | 0 | nods; head drops |
| 0.85 | 40 | -7 | 0 | -13 | 1.1 | 28/-4/0 | P f18 | P f10 o14 | E0.5 o12 | E0.5 o12 | behind | open | 0 | catches itself |
| 1.15 | 40 | 0 | 0 | -22 | 1.0 | 30/2/0 | E0.6 f20 o10 | E0.6 f10 o14 | E0.5 b6 o10 | E0.5 o12 | out | half | 0 | front legs give way, slow: 7 drawings. Soft puff |
| 1.50 | 40 | 0 | 0 | -22 | 1.2 | 30/8/6 | E0.9 f24 o10 | E0.7 f10 o14 | E0.7 b18 o8 | E0.5 o12 | out | half | 0 | neck slides out, chin touches |
| 1.90 | 40 | 0 | 0 | -22 | 1.15 | 30/6/10 | E0.9 f24 o10 | E0.7 f10 o14 | E1 b30 o8 | E0.5 o12 | limp | shut | 0 | cheek rolls down, hind leg slides out behind. NAP |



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


### 3.6 stretch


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


### 3.7 yawn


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


### 3.8 Looking: look_at_cursor and sit_and_look



### 3.9 listen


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


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -11 | 0 | -15 | 1.0 | 5/0/0 | P f10 o8 | P f10 o8 | E0.6 f20 o14 | E0.6 f20 o14 | behind | open | 0 | SIT |
| 0.10 | 28 | -2 | 0 | -8 | 0.85 | 8/4/0 | P f14 | P f14 | P | P | up | wide | 0.2 | oh! |
| 0.25 | 40 | 5 | 0 | -4 | 1.25 | 15/-14/0 | P f14 | P f14 | P o10 | P o10 | up | arcs | 0.6 | rump **up**, chin up |
| 0.25 | 52 | 5 | 8 | -4 | 1.25 | 15/-14/10 | P f14 | P f14 | P o10 | L4 o10 | flung left | arcs | 0.6 | loop: hips one way |
| 0.35 | 40 | 5 | 0 | -1 | 1.35 | 15/-20/0 | P f14 | P f14 | P o10 | P o10 | mid | arcs | 0.8 | through the middle, high |
| 0.46 | 28 | 5 | -8 | -4 | 1.25 | 15/-14/-10 | P f14 | P f14 | L4 o10 | P o10 | flung right | arcs | 0.6 | hips the other way |
| 0.56 | 40 | 5 | 0 | -1 | 1.35 | 15/-20/0 | P f14 | P f14 | P o10 | P o10 | mid | arcs | 0.8 | middle. Loop to 52 |


### 3.13 hello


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


### 3.14 dance


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 22 | 0 | 6 | -7 | 1.3 | 12/0/10 | P f10 o8 | P f10 o8 | P | P | left | arcs | 0.2 | beat 1: head **out**, knees bent |
| 0.25 | 15 | 0 | 0 | 2 | 0.7 | 5/-4/0 | P f10 o8 | L14 f10 o14 | P | P | mid | shut | 0 | off beat: head in, up, one foot lifts |
| 0.50 | 8 | 0 | -6 | -7 | 1.3 | 0/0/-10 | P f10 o8 | P f10 o8 | P | P | right | arcs | 0.2 | beat 2: out the other side |
| 0.75 | 15 | 0 | 0 | 2 | 0.7 | 5/-4/0 | L14 f10 o14 | P f10 o8 | P | P | mid | shut | 0 | off beat |
| 1.00 | 22 | 0 | 6 | -7 | 1.3 | 12/0/10 | P f10 o8 | P f10 o8 | P | P | left | arcs | 0.2 | loop |


### 3.15 fly


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 65 | -10 | 0 | 0 | 1.3 | 58/-4/0 | E1 up 35 deg | E1 up 35 deg | E0.9 b36 | E0.9 b36 | straight | open | 0.2 | top of the stroke. Hold 3 drawings |
| 0.30 | 65 | -14 | 0 | 0 | 1.25 | 58/-6/0 | E1 level | E1 level | E0.9 b36 | E0.9 b32 | straight | open | 0.3 | press down: body lifts 4 px |
| 0.50 | 65 | -14 | 0 | 0 | 1.2 | 58/-6/0 | E1 down 40 deg, b10 | E1 down 40 deg, b10 | E0.9 b32 | E0.9 b36 | down | arcs | 0.4 | bottom |
| 0.90 | 65 | -8 | 0 | 0 | 1.3 | 58/-2/0 | E0.8 level, blade edge on | E0.8 level, blade edge on | E0.9 b36 | E0.9 b36 | up | open | 0.2 | slow recovery, body sinks 4 px |
| 1.33 | 65 | -10 | 0 | 0 | 1.3 | 58/-4/0 | E1 up 35 deg | E1 up 35 deg | E0.9 b36 | E0.9 b36 | straight | open | 0.2 | loop |


### 3.16 celebrate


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


### 3.18 Dragged


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 25 | -10 | 0 | 6 | 0.7 | 15/4/0 | E0.8 | E0.8 | E0.8 | E0.8 | stiff | wide | 0.2 | IN: hoisted, legs drop out straight, head ducks |
| 0.25 | 25 | -10 | 2 | 0 | 1.1 | 18/0/0 | E1 f26 | E1 b16 | E1 b16 | E1 f22 | loose | open | 0 | loop starts, calm face, looking ahead |
| 0.67 | 25 | -10 | -2 | 0 | 1.15 | 18/-2/0 | E1 b2 | E0.8 f4 up | E0.8 b2 up | E1 b2 | sways | open | 0 | the walk's own cycle, slower, longer swings |
| 1.08 | 25 | -10 | -2 | 0 | 1.1 | 18/0/0 | E1 b16 | E1 f26 | E1 f22 | E1 b16 | loose | open | 0 | half way, mirror |
| 1.92 | 25 | -10 | 2 | 0 | 1.1 | 18/0/0 | E1 f26 | E1 b16 | E1 b16 | E1 f22 | loose | open | 0 | loop |


### 3.19 Sliding, thrown: the curling stone



### 3.20 dizzy


| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 15 | -4 | 0 | -7 | 1.2 | 5/-16/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | half, apart | 0.1 | head at the top of its circle |
| 0.25 | 17 | 0 | 6 | -8 | 1.25 | 24/0/18 | P f14 o16 | P f14 o16 | P o14 | L5 o18 | right | half, apart | 0.2 | rolls round to one side, the shell a quarter turn behind |
| 0.50 | 15 | 4 | 0 | -8 | 1.3 | 8/18/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | shut | 0.1 | bottom |
| 0.75 | 13 | 0 | -6 | -8 | 1.25 | -14/0/-18 | P f14 o16 | L5 f14 o20 | P o14 | P o14 | left | half, apart | 0.2 | the other side, a foot gropes for the floor |
| 1.00 | 15 | -4 | 0 | -7 | 1.2 | 5/-16/0 | P f14 o16 | P f14 o16 | P o14 | P o14 | droops | half, apart | 0.1 | loop, 70% as big the second time |


### 3.21 Climbing


| f | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 90 | 3 | 0 | -4 | 1.0 | 65/-6/0 | P f8 | P b28 | P b18 | P f18 | hangs | open | 0 | hanging on, all claws in |
| 6 | 90 | -4 | 3 | -2 | 1.25 | 65/-24/0 | P f6 | L12 f20 | P b20 | P f16 | hangs | open | 0 | looks up, **reaches** |
| 9 | 90 | -4 | 3 | -2 | 1.25 | 65/-24/0 | P f6 | L6 f38 | P b20 | P f16 | hangs | open | 0 | pats the wall: no; a bit higher |
| 11 | 90 | 0 | 0 | -4 | 1.1 | 65/-10/0 | P f4 | P f40 | P b22 | P f14 | hangs | open | 0 | hooks on |
| 14 | 90 | 4.5 | -3 | -5.5 | 0.88 | 65/0/0 | P b26 | P f10 | P f20 | P b16 | swings | shut | 0 | **haul**: the whole move happens in these 3 drawings, 30 units; LH hops up during it (L8 at f 13) |
| 16 | 90 | 3 | 0 | -4 | 1.0 | 65/-6/0 | P b28 | P f8 | P f18 | P b18 | swings | open | 0 | half way: mirror of 0 |


### 3.22 Pairs



| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.25 | 75 | 0 | 0 | -1 | 0.85 | 78/0/0 | P | P | P | P | up | open | 0 | draws back a little |
| 0.85 | 75 | 3 | 0 | -3 | 1.45 | 85/4/0 | P | L6 f8 | P | P | up | open | 0 | neck comes out, slowing; one foot off the ground, forgotten |
| 1.35 | 75 | 3 | 0 | -3 | 1.4 | 85/2/0 | P | L6 f8 | P | P | up | half | 0 | three nods, 6 degrees, 4 drawings each |
| 1.60 | 75 | 0 | 0 | 0 | 1.1 | 78/-4/0 | P | P | P | P | wags | arcs | 0 | approves |
| 2.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |




| t | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes | Mouth | Beat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |
| 0.20 | 70 | -4 | 0 | 2 | 1.1 | 72/-8/0 | P | P | P | P | up | open | 0 | rears up a little first |
| 0.40 | 65 | 13 | 0 | -7 | 1.2 | 74/-12/0 | P f26 o10 | P f26 o10 | P | P | up | wide | 0.3 | **slaps** both front feet down, chin near the floor |
| 1.30 | 65 | 13 | 5 | -6 | 1.2 | 74/-12/6 | P f26 o10 | P f26 o10 | P | P | wags | arcs | 0.5 | rump wiggles, R +/-5, tail twice as fast, 8 drawing loop |
| 1.55 | 65 | 13 | 0 | -7 | 0.8 | 74/-4/0 | P f26 o10 | P f26 o10 | P | P | up | open | 0.2 | a feint: head in... |
| 1.63 | 65 | 11 | 0 | -7 | 1.4 | 74/-14/0 | P f26 o10 | P f26 o10 | P | P | up | arcs | 0.7 | ...and out: boo! In place of the hop |
| 2.20 | 90 | 0 | 0 | 0 | 1.0 | 34/-2/0 | P | P | P | P | loose | open | 0 | STAND |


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



### 3.23 Perching (for the dragon's head)


| Pose | yaw | P | R | H | N | Head | LF | RF | LH | RH | Tail | Eyes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PERCH | 25 | -3 | 0 | -21 | 0.8 | 15/-4/0 | E0.7 f22 o4, toes hooked down | E0.7 f22 o4, toes hooked down | E0.4 o8, gripping | E0.4 o8, gripping | tucked | open |


### 3.24 Extra: stuck on its back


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



### What the game must allow



### Versions

"""
