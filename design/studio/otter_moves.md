# The otter: how it moves

A study of the real animal and a spec for every move, for drawing the otter frame by frame from its solid model.
Facts carry a source number, `[1]`, listed at the end. Anything marked *judged* is a drawing decision with no source
behind it.

## 0. Conventions and measured sizes

**Frame.** Critter space: x forward (nose), y up, z to its left. Lengths are in head widths, **HW = 120 rig units**.
Ground is y = 0.

**Turning.** All yaws are the way a thing points on the screen, for the art as drawn (facing left): **0 = at the player,
90 = screen left, -90 = screen right**. "Heading" is the body, "yaw" the head. Side-on, the near side is its **left**.
Pitch: + looks up. Roll: + leans the crown to the screen's left. The game mirrors the whole picture for the other way.

**Pose notation.** `Hp` hips, `Md` mid-back, `Ch` chest: the centres of the body tube, (x, y) or (x, y, z).
`He` head centre. Paws are sole centres; a planted paw has y = 0.05. LF, RF, LH, RH = left/right fore/hind.

| Thing | Rig units | HW | px at normal size |
|---|---|---|---|
| Rig unit | 1 | 0.0083 | 0.495 (`PART_SCALE` 0.75 x `critter_scale` 0.66) |
| Head width | 120 | 1.00 | 59.4 |
| Sitting, ground to crown | about 194 | 1.6 | 96 |
| Side-on, nose to tail tip, today | 254 | 2.1 | 126 (measured on the "before" frames) |
| Side-on, nose to rump | 186 today, about 215 in the new model | 1.55 / 1.8 | 92 / 106 |
| Walking, ground to crown | about 135 | 1.1 | 67 |

So the "170 px long, 88 px tall" in the brief is wrong at normal size: it is **about 126 long and 96 tall**. 170 long is
the size setting at about 160 (or display scaling of 135%). Every px figure below is at normal size (zoom 1). Speeds
scale with zoom too, so stride counts per second do not change.

**One tail length.** Fix the tail at **1.05 HW** from where it leaves the rump to its tip, in every pose. The draft model
has it at 1.28 sitting and 0.74 walking: it would grow and shrink through every join. (Today's drawings cheat the same way.)
At 1.05 the new side-on otter is 2.6 HW, 154 px, nose to tip. That is 28 px longer than today, all of it tail. If it looks too long beside today's,
cut the tail to 0.9 in **every** pose, not side-on only.

**Which side the sitting tail is on.** In today's left-facing art the sitting tail goes to the **screen's right**
(`tail.svg`), which is +z at heading 0. That is also where a tail trailing behind a left-walking otter ends up
when it turns to the player, so it needs no crossing over. The draft model has it on -z.

**Speed of the pictures.** The game draws critters at **30 a second** (`main.gd` `_pace_frames`), 10 when you are away.
15 a second is exactly two ticks a picture. 12, 20 and 24 do not divide 30 (20 goes 1, 2, 1, 2 ticks: a visible
judder in a fast move). So this spec uses **15** as standard, **5 or 3.3** for breathing, and **30** for one clip only,
the shake. If the cast's kit insists on the brief's set, use 12 for the slow loops and 20 for the shake.

**Travel.** Walk, lope and climb pictures are chosen by **distance travelled, not by the clock**, and the picture's body
position should step with the picture. Otherwise feet skate by up to one picture's travel (2.5 px in the walk) and snap back.

**Blinks and "eyes shut"** are drawn over the head from the frame record, not baked into loops, so a loop of 16 pictures
does not have to be as long as a blink pattern.

## 1. What makes it an otter

| # | Seen in the animal | In our cartoon |
|---|---|---|
| 1 | On land it looks hump-backed, because the hind legs are longer than the front ones [2][3][4][5]. In side view walking, the highest point is over the hips and the head is carried below the back [1]. | Rump and mid-back always higher than the shoulders on all fours: `Hp` 0.35, `Md` 0.39, `Ch` 0.34. Our head is too big to go below the back line, so lower it **relative to sitting** and push it forward: `He` (0.54, 0.73), never stacked over the shoulders like a cat. |
| 2 | It walks in the order left hind, left fore, right hind, right fore. Each paw is down about 65% of the stride, and support goes 3, 2, 3, 3, 2, 3 paws [1]. | Use exactly that footfall (section 5). Not a trot: today's rig swings diagonal legs together. |
| 3 | Its quick gait is a lope: hind pair together, then fore pair together [6][7][8]. River otters were found to have **no moment with every foot in the air** [9]. | The lope rolls along the ground like a wave. Two paws or more are always down. No leaping deer. |
| 4 | It mixes a few bounds with a belly slide [10][11], throwing itself down with all four legs tucked back [12]. | The slide is its signature: gather, launch, *flop*, glide with a pleased face. The legs trail; they are never folded under like a cat. |
| 5 | The body is a tube with loose skin: it can turn within its own length [3] and reach any part of its coat [13]. | Bend through the whole spine, never at one hinge. Turns are a U, not a spin on a peg. The head leads, the chest follows at 100 ms, the hips at 200 ms, the tail last. |
| 6 | The tail is a third of the animal [14], thick at the root. It props the otter standing (tripod) [3][5][15]. Walking, it trails, in one species with the last third curved up off the ground [4]. | The root is as wide as the thigh and moves with the hips. The tip lags 180 ms and draws curves, never a flick from the root. In a tall stand the tail visibly presses on the floor. |
| 7 | It stands up on its hind legs to survey [2]. Small-clawed otters use the tripod stand more than any other and can hop on their hind legs [3]. | The tall stand is a set-piece: a pop up, a dead still hold, quick head turns, little paws dangling. |
| 8 | Its hands are clever: small-clawed otters carry things held to the chest or cheek, walk on three paws, roll and pat pebbles [3][16][17]. | Paws are never idle props. Sitting, they rest together on the chest and fidget. Any prop goes to the hands first, then the nose. |
| 9 | The ears are small, round and barely clear the fur [2]; they close under water [18]. | Ears never swivel like a cat's. They only flatten 0.03 HW into the head (effort, water, sleep) or pop back. "Ear flick" is a quick head twitch that the ears follow. |
| 10 | The whiskers are long and are its main feelers [14][18]. | When it is curious, whiskers and muzzle go forward 10 to 15 degrees **before** the head does. |
| 11 | It dries by shaking (small-clawed, 3.5 kg: about 10 shakes a second [19]), then by rolling and rubbing on the ground [13]. In a dog the skin swings about 90 degrees each way, the spine only about 30 [19]. | The shake is a twist that starts at the head and runs to the tail. The cheeks and belly swing further than the bones and a beat later. |
| 12 | Resting afloat, a sea otter lies on its back with the limbs up on its body [20][21]. | The belly roll ends in this pose: four paws up, toes showing, the tail as a slow oar. |

## 2. Hub poses and the list of moves

### Hub poses

Three resting hubs, where a behaviour can start or end, and seven way-stations, passed through only by the clips named.

| Hub | Pose (HW) |
|---|---|
| **SIT_FRONT** | Heading 0. `Hp`(-.05,.37) `Md`(-.01,.58) `Ch`(.02,.78) `He`(.05,1.18), yaw 0. Radii .41 .42 .38 .32. Hind paws flat (.33,.05,±.225). Forepaws together on the chest (.39,.56,±.11). Tail root (-.22,.17,.18), (-.30,.10,.50), (-.30,.08,.80), (-.28,.12,1.04), tip (-.26,.26,1.16). |
| **STAND_SIDE** | Heading 90. **Picture 0 of the walk**, all four paws down: left hind has just landed, left fore is about to lift. `Hp`(-.52,.34) `Md`(-.06,.39) `Ch`(.42,.33) `He`(.54,.73), yaw 40. Radii .275 .32 .29 .275. Paws LF(.18) RF(.52) LH(-.11) RH(-.45), z ±.15. Tail (-.72,.31), (-.97,.20), (-1.22,.15), (-1.46,.22), tip (-1.58,.45). |
| **NAP** | Heading 65, body a comma open to the player. `Hp`(-.42,.27,.05) `Md`(-.06,.31,-.06) `Ch`(.30,.26,.10) `He`(.60,.43,.14), yaw 25, pitch -8, roll 8. Chin on the forepaws (.66,.05,.04) (.60,.05,.26). Hind paws tucked (-.20,.05,±.24). Tail round the near side on the floor: (-.72,.22,.05), (-.84,.12,.26), (-.66,.09,.46), (-.40,.08,.56), tip (-.15,.10,.57). Eyes shut. |
| GATHER | Lope phase 0: the arch at its highest, all paws under it. `Hp`(-.38,.42) `Md`(.00,.60) `Ch`(.40,.36) `He`(.60,.72). Fore soles at .19 (LF, lifting) and .13 (RF, just off), z ±.13; hind at .02 (RH, down) and .07 (LH, landing), z ±.20. |
| SLIDE | Flat on the belly, long. `Hp`(-.58,.26) `Md`(-.05,.27) `Ch`(.46,.25) `He`(.70,.48), yaw 40. Forelegs back along the ribs, hind legs trailing, soles up. |
| TALL | Upright on straight hind legs. `Hp`(-.05,.50) `Md`(.00,.78) `Ch`(.04,1.05) `He`(.08,1.46). Crown at 1.93 HW (115 px), 20% over sitting. Radii 0.88 of sitting. Tail tip pressed on the floor at (-.30,.05,.80). |
| BACK | On its back, head to the screen's left. `Hp`(-.50,.27) `Md`(-.05,.25) `Ch`(.38,.29) `He`(.74,.52), yaw 25, roll 18, belly up. Forepaws on the chest (.30,.56,±.09), hind paws up (-.62,.55,±.13), tail curling up to (-1.20,.70). |
| DANGLE | Held up, facing the player, long. `Hp`(-.02,.42) `Md`(0,.70) `Ch`(.02,.97) `He`(.05,1.33). Hind toes hang to y -.08, tail straight down and across to y -.30. Radii 0.86 of sitting. |
| BALL | Curled round its own middle at y .80, which is where the host turns a thrown critter (50 px over the feet, .84 HW). Nose to tail root, tail up over the belly, overall radius .62. |
| WALL | Climb phase 0, in the wall's own frame (section 3.11). |

**No cuts** means these rules for the game side:

- Direction only ever changes through `turn`, in STAND_SIDE. SIT_FRONT is not symmetric (the tail), so mirroring it is a
  visible jump. Today `pairs.gd` `_act` sets `facing` outright on both critters while they sit.
- The walk may only stop at gait phase 0, which *is* STAND_SIDE. That is what `_settled()` is for; section 5.1 says how it slows.
- A tickle starts at once, even in mid-walk. Give it at most half a stride to reach phase 0 (quicken the last steps), then `sit_down` at
  double speed. Otherwise it needs the same squash as `grab`.
- A grab by the pointer can come at any picture. `grab` cannot join seamlessly to all of them: it starts from the nearest
  hub and hides the step under a two-picture squash. This is the one permitted cut.

### Every move

"Pictures" counts distinct drawings, leaving out the end hub (it belongs to the next clip). Held pictures cost nothing, so
length can be more than pictures / fps. D = by distance. P1 = core, P2 = needed to replace today's otter, P3 = polish.

| Move | Length s | fps | Pictures | Kind | Start | End | P |
|---|---|---|---|---|---|---|---|
| **Getting about** | | | | | | | |
| walk | .61-.92 a stride | D | 16 | loop | STAND_SIDE | STAND_SIDE | 1 |
| lope_in | .27 | 15 | 4 | once | STAND_SIDE | GATHER | 1 |
| lope | .60 a stride | D | 12 | loop | GATHER | GATHER | 2 |
| lope_out | .27 | 15 | 4 | once | GATHER | STAND_SIDE | 2 |
| slide_in | .33 | 15 | 5 | once | GATHER | SLIDE | 1 |
| slide | .53 | 15 | 8 | loop | SLIDE | SLIDE | 1 |
| slide_out | .53 | 15 | 8 | once | SLIDE | STAND_SIDE | 1 |
| turn (round) | .80 | 15 | 12 | once | STAND_SIDE | STAND_SIDE mirrored | 1 |
| entering | | | 0 | walk, or a slide | | | 1 |
| **Resting** | | | | | | | |
| sit_down | .73 | 15 | 11 | once | STAND_SIDE | SIT_FRONT | 1 |
| get_up | .67 | 15 | 10 | once | SIT_FRONT | STAND_SIDE | 1 |
| sit (idle) | 3.2 | 5 | 16 | loop | SIT_FRONT | SIT_FRONT | 1 |
| settle (sit to nap) | 1.6 | 15 | 18 | once | SIT_FRONT | NAP | 1 |
| nap | 4.8 | 3.3 | 16 | loop | NAP | NAP | 1 |
| wake | 1.1 | 15 | 14 | once | NAP | SIT_FRONT | 1 |
| wake_side (then stretch) | .60 | 15 | 9 | once | NAP | STAND_SIDE | 2 |
| **Handled** | | | | | | | |
| grab (from each resting hub, 3 x 4) | .27 | 15 | 12 | once | any | DANGLE | 1 |
| dangle | .80 | 15 | 12 | loop | DANGLE | DANGLE | 1 |
| curl_up (let go with speed) | .20 | 15 | 3 | once | DANGLE | BALL | 1 |
| tumble | .53 | 15 | 8 | loop | BALL | BALL | 1 |
| land (end of a throw, or put down) | .67 | 15 | 10 | once | BALL or DANGLE | SIT_FRONT | 1 |
| hop (all heights) | .79-1.04 | 15 | 12 | once | SIT_FRONT | SIT_FRONT | 1 |
| climb_on | .53 | 15 | 8 | once | STAND_SIDE | WALL | 2 |
| climb | .61-.92 a stride | D | 12 | loop | WALL | WALL | 2 |
| climb_off | .53 | 15 | 8 | once | WALL | STAND_SIDE | 2 |
| **Idles** | | | | | | | |
| stand tall | 3.0 | 15 | 28 | once | SIT_FRONT | SIT_FRONT | 1 |
| stretch | 1.9 | 15 | 22 | once | STAND_SIDE | STAND_SIDE | 2 |
| yawn | 1.7 | 15 | 18 | once | SIT_FRONT | SIT_FRONT | 2 |
| sit_and_look | 2.8 | 15 | 14 | once | SIT_FRONT | SIT_FRONT | 2 |
| look_at_cursor | 1.5-2.5 | steered | 14 | steered | SIT_FRONT | SIT_FRONT | 2 |
| groom | 3.5 | 15 | 32 | once | SIT_FRONT | SIT_FRONT | 2 |
| ear_flick | .40 | 15 | 6 | once | SIT_FRONT | SIT_FRONT | 3 |
| tail_swish | 1.0 | 15 | 13 | once | SIT_FRONT | SIT_FRONT | 3 |
| sneeze | 1.1 | 15 | 14 | once | SIT_FRONT | SIT_FRONT | 2 |
| shake_off | 1.2 | 15 / 30 | 26 | once | SIT_FRONT | SIT_FRONT | 2 |
| listen | 1.4 | 15 | 10 | once | SIT_FRONT | SIT_FRONT | 3 |
| wake_up | .80 | 15 | 10 | once | SIT_FRONT | SIT_FRONT | 3 |
| belly_roll in | .67 | 15 | 10 | once | SIT_FRONT | BACK | 1 |
| belly_roll float | 2.13 | 7.5 | 16 | loop | BACK | BACK | 1 |
| belly_roll out | .67 | 15 | 10 | once | BACK | SIT_FRONT | 1 |
| **Perks and events** | | | | | | | |
| hello | 1.4 | 15 | 12 | once, uses hop | SIT_FRONT | SIT_FRONT | 2 |
| tickle: in, loop, out | .27 + .80n + .27 | 15 | 4+12+4 | | SIT_FRONT | SIT_FRONT | 2 |
| dizzy: loop, out | .80n + .53 | 15 | 12+8 | | SIT_FRONT | SIT_FRONT | 2 |
| dance: in, loop, out | .27 + 1.07n + .27 | 15 | 4+16+4 | | SIT_FRONT | SIT_FRONT | 3 |
| fly: in, loop, out | .53 + 1.07n + .53 | 15 | 8+16+8 | | SIT_FRONT | SIT_FRONT | 3 |
| celebrate | 1.6 | 15 | 10 | once, uses hop | SIT_FRONT | SIT_FRONT | 3 |
| **With another critter** | | | | | | | |
| sniff, the one that sniffs | 1.4 | 15 | 14 | once | STAND_SIDE | STAND_SIDE | 2 |
| sniff, the one sniffed | 1.4 | 15 | 9 | once | SIT_FRONT | SIT_FRONT | 2 |
| stare_contest: in, hold, lose, win | 2-4 | 15 | 5+4+7+5 | | SIT_FRONT | SIT_FRONT | 2 |
| play_bow | 1.8 | 15 | 18 | once | STAND_SIDE | STAND_SIDE | 2 |
| mutual_groom: giver / receiver | 3.4 | 15 | 16 / 9 | once | SIT_FRONT | SIT_FRONT | 3 |
| sit_together: lean in, breathe | 4-7 | 15 / 3.3 | 8+8 | | NAP | NAP | 3 |
| bump | .87 | 15 | 12 | once | STAND_SIDE | STAND_SIDE | 2 |
| splash_play | 2.6 | 15 | 4+12+6 | | SIT_FRONT | SIT_FRONT | 2 |

**Total: 746 pictures.** P1 259, P2 341, P3 146.

Memory: a picture cropped to its ink is about 150 x 110 px at normal size, 65 KB uncompressed, so the lot is about 50 MB at normal size and 110 MB at 150% display
scaling, for each version out at once. That is a lot for one critter. Cheapest savings, in order: draw the head as its own layer over sitting bodies (sit_and_look,
look_at_cursor, listen, ear_flick, wake_up, yawn, groom's body: about 60 pictures become heads a third of the size); walk at 12 pictures; drop `fly`'s and `dance`'s own
ins and outs for the hop's crouch and landing (20); load P3 clips only when a perk or partner needs them.

## 3. The moves

Times are seconds from the start of the clip. "Ease" is slow in and slow out unless said. Lags are behind the hips on all
fours, behind the chest when sitting.

**Standing lags.** Chest 0, head -100 ms (it leads: eyes, then head, then chest), hips +100, tail root +100, tail middle
+190, tail tip +280, cheeks and belly +70, whiskers +50, ears +40 (and only .03 HW of travel).

### 3.1 walk, lope, slide
All in section 5.

### 3.2 sit_down and get_up, turn
All in section 4.

### 3.3 sit (idle), 3.2 s, loop
*It sits looking at you, breathing, one paw patting the other.*

| t | Body | Head | Paws and tail |
|---|---|---|---|
| 0 | SIT_FRONT, breath out | yaw 0 | paws together |
| .5-1.4 | breath in: belly radius +4%, `Ch` y +.02 | y +.02, 100 ms after the chest | tail tip rises .10 (starts at .8) |
| 1.4-1.7 | hold | roll +2 | left paw lifts .03 and pats the right one, twice |
| 1.7-3.2 | breath out, slower than in | y back, roll 0 | tip settles at 2.6 |

- Whiskers move forward 4 degrees on the breath in.
- Wrong if: the whole picture scales up and down (the feet must not grow), or the tail swings like a pendulum.

### 3.4 settle, 1.6 s (.4 s of it held)
*It sags, pours itself on to the floor and tucks up.*

| t | Body | Head | Paws | Tail, face |
|---|---|---|---|---|
| 0 | SIT_FRONT | | | |
| .20 | sag: `Ch` y .72, spine rounds 10 degrees | pitch -8, a slow nod | paws leave the chest | eyes half shut |
| .47 | heading 0 to 35, `Ch`(.25,.55) | yaw 20, y .92 | LF lands (.50,.05,.20), RF .07 later | |
| .73 | `Ch`(.32,.34), hips still .36 | y .62 | forearms slide out, elbows down | root starts to swing round |
| .93 | hips drop: `Hp` y .25, squash 4% | y .47, pitch 0 | hind paws tuck in | tail sweeps along the floor to the near side |
| 1.13 | heading 65, comma closes | chin lands on the paws, y .41 | still | tip arrives, .28 after the hips |
| 1.20-1.47 | hold, one breath out | roll 0 to 8 | | eyes shut at 1.3, ears flatten |
| 1.60 | NAP | | | |

- Front end down first, then the back, then the head, then the tail. Each lands on its own beat.
- Wrong if everything goes down together: it looks like a lift.
- The game's `doze_in` (2 to 5 s with eyes open before dozing) should go: with this clip the eyes close at its end.

### 3.5 nap, 4.8 s, loop
*Asleep, with a dream in its nose.* No good source was found for how river otters lie asleep on land; the comma is the
general small-carnivore curl (*judged*).

- 0-1.8 breath in: `Md` y +.035, radius +4%, a swell that runs from hips to chest over 300 ms. 1.8-2.2 hold. 2.2-4.8 out.
- The head rides the paws: y +.012, 200 ms late.
- Two pictures at 3.0 and 3.3: nose twitch, whiskers +6 degrees, the near forepaw's toes curl .02. Only these break the calm.
- Tail tip lifts .02 at the top of the breath.
- Wrong if the outline of the back does not change: at 96 px tall, .035 HW is 2 px. Do not go under it.

### 3.6 wake, 1.1 s, and wake_side, .6 s
*One eye, then up.*

| t | Body | Head | Paws, tail, face |
|---|---|---|---|
| 0 | NAP | | |
| .13 | still | lifts .06, pitch +6 | near eye half open; ears pop out |
| .33 | still | yaw 25 to 0, y .55, blink | far eye opens; whiskers forward |
| .53 | `Ch` pushes up to (.22,.50), heading 40 | y .85 | forepaws press; hips still down |
| .80 | sits back: `Hp`(-.08,.36) `Ch`(.0,.74), heading 5 | y 1.12 | RF then LF leave the floor |
| .93 | past the pose: `Ch` y .81 | y 1.21, roll -3 | paws meet on the chest; tail unrolls to the side |
| 1.1 | SIT_FRONT | | tail tip last, at 1.1 |

- The chest rises before the hips move.
- `wake_side` goes the other way: hips up first (.0-.27 to `Hp` y .36 with the chin still down), then the chest (.27-.47),
  then heading 65 to 90. It leads straight into the stretch, whose first pose is front low. Use it for the 70% of wakings
  that end in a stretch, and skip the sitting up between.

### 3.7 grab and dangle
*Scooped up: a long, soft, slightly indignant otter.*

- **grab** .27 s: .00-.07 squash (body 8% shorter, eyes wide); .13 forepaws come off or hug the chest; .20 stretch past
  DANGLE by 6% with the hips 100 ms late; .27 DANGLE. Four pictures each from SIT_FRONT, STAND_SIDE and NAP. From STAND_SIDE the
  heading goes 90 to 20 in the four pictures, 23 degrees each: the most allowed.
- **dangle** .80 s loop. Hips and hind legs swing side to side: `Hp` z ±.07, hind paws ±.12 (90 ms late), tail tip ±.22
  (200 ms late). Hind feet paddle in turn, ±18 degrees. Forepaws held out in front, (.44,.90,±.17), opening and closing.
  Head stays level and looks at the pointer; small smile. Eyes open.
- The game should add the real swing: rotate the whole picture about the pointer by up to ±15 degrees, following the pointer's
  sideways speed, 150 ms late, with a soft spring. Frames cannot do that and must not try.
- Keep the body centre at y .75, as in SIT_FRONT, so the pointer is still on the same bit of fur after the change.
- Wrong if it hangs stiffly like a toy, or looks frightened. The shoulders are fixed and everything below them is late.

### 3.8 thrown: curl_up, tumble, land
*A ball of otter goes rolling across the desk, unrolls, and pretends it meant to.*

What the host really does: there is **no falling**. A gentle throw slides across the screen in a straight line and slows
down; a hard one leaves the screen. The host spins the whole picture about a point 50 px over the feet (3 to 16 radians a
second), and rights it once it is under 260 px/s. So the clip must not rotate by itself.

- **curl_up** .20 s: knees up (.07), chin down (.13), tail over the belly (.20).
- **tumble** .53 s loop: BALL. Paws hold the hind toes; hind toes wriggle ±10 degrees. The tail tip streams out .25 HW and
  flutters ±20 degrees, 70 ms behind. Eyes wide for 5 pictures, squeezed shut for 3; open smile. The outline must be near
  round (radius within 8%), or the spin shows a lumpy wobble.
- **land** .67 s, started when the host begins to right it (under 260 px/s), not when it has stopped.

| t | Body | Head, face | Paws, tail |
|---|---|---|---|
| 0 | BALL, y .80 | eyes shut | |
| .13 | opens: `Hp`(-.05,.34), centre drops to .55 | y .95 | hind paws reach the floor, toes spread |
| .27 | **hits**: squash 14%, `Ch` y .62, body 10% wider | y .92, cheeks spread | forepaws slap the floor (.42,.05,±.24); tail still up |
| .40 | rebounds: `Ch` y .83 | y 1.23, eyes open | paws lift; tail slaps down |
| .53 | `Ch` y .77 | y 1.16, one blink | paws find the chest |
| .67 | SIT_FRONT | small smile | tail tip at rest |

- If it is let go gently (under 30 px/s, where the game just puts it down), play `land` from picture 2 with 5% squash.
- Then `dizzy` if it spun more than one turn, as today.

### 3.9 hop, .79 to 1.04 s
*A happy boing.* Used by pairs, `hello` and `celebrate`. A click does **not** hop: a click pops it (`host.gd` `_release`).

Flight is fixed by the launch: poke 420 px/s = .47 s and 49 px up; hello 300 = .33 s and 25 px; celebrate up to 520 = .58 s and 75
px. Pick the air pictures by **vertical speed**, so one set serves all three.

| Pictures | When | Body | Head, paws, tail |
|---|---|---|---|
| 2 | crouch, .13 s **before** the launch | `Ch` y .66, squash 12%, hips back .05 | pitch -6; paws fly back; tail tip presses down |
| 1 | leaving, vy over 60% | stretch 12%, hind toes last to leave | pitch +8; paws up at the cheeks |
| 1 | rising | stretch 8% | tail hangs straight below |
| 2 | top, vy within ±25% | 0%, hind feet tuck to y -.02 from the body | pitch 0; paws wide; tail floats level |
| 1 | falling | stretch 5%, toes reach down | tail up above the hips |
| 2 | landing | squash 14%, `Ch` y .64 | head carries on down 50 ms longer; paws drop |
| 3 | settling, .20 s | +5%, -2%, 0 | tail slaps, then rests |

The game launches at once today, so the crouch has nowhere to go: it needs `_launch` to wait .13 s. Without the crouch the hop
looks like a jerked string.

### 3.10 stand tall: "what was that?", 3.0 s
*It hears something, shoots up like a periscope, looks one way, the other, then at you, and drops.* The registry gives
`stand_lookout` 1.8 to 3.0 s; use the top of that and hold.

| t | Body | Head | Paws | Tail, face |
|---|---|---|---|---|
| 0 | SIT_FRONT | | | |
| .10 | still | snaps yaw 0 to 25, y 1.20 | | eyes wide, whiskers forward |
| .20 | crouch: `Ch` y .72, `Hp`(-.08,.34) | y 1.12, pitch +4 | paws press the chest | tail tip swings in and plants |
| .33 | rising fast: `Hp` y .44 `Ch` y .96 | y 1.36 | paws left behind, slide down the belly | root takes weight, tail arches .06 |
| .47 | past it: `Ch` y 1.08, radii .85 | y 1.50 | | |
| .60 | TALL | y 1.46, yaw 40 | hang limp on the chest (.36,.84,±.10), wrists bent 70 | ears out |
| .60-1.15 | **dead still**; only the nose | | | two nose twitches |
| 1.15-1.30 | hips stay; chest turns to -12 | yaw 40 to -45, dipping .03 on the way | swing 60 ms late | tail tip presses, .02 slide |
| 1.30-1.90 | dead still | pitch +5; up a further .04 at 1.6 (on its toes) | one paw lifts to the chin | |
| 1.90-2.05 | chest 0 | yaw to 0, at the player | | one blink |
| 2.05-2.45 | hold | roll 6, "oh, it's you" | | smile |
| 2.45-2.70 | drops: `Ch` y .70, squash 8% | y 1.10, 50 ms later | paws bounce up .06 | tail loosens, slides out |
| 3.0 | SIT_FRONT | | | |

- Head turns take .13 to .15 s and stop dead. The holds make the move: 1.6 s of the 3 are still.
- Balance: hind soles stay planted throughout, and the head stays within .15 HW of over the feet. The tail tip is the third leg.
- Wrong if it rises slowly (a plant growing), sways while looking, or its body gets longer without getting thinner.
- 28 pictures: 9 up, 3 nose, 2 turning, 4 with the toe rise and paw, 2 turning, 2 blink and tilt, 6 down.

### 3.11 climbing the side of the screen
Only critters that walk round the screen's edge climb. The host turns the whole picture so that the wall is the floor; today it does
that in one frame at each corner.

**climb** loop, 12 pictures, stride .68 HW (40 px), in the wall's frame. *It hugs the wall and hauls, hand over hand.*

- The game already surges: forward speed goes as .35 + 1.3 sin²(2π · phase), so it is slow at phase 0 and .5 and quickest at .25 and .75.
  Paws reach in the slow parts: **LF and RH** in the air .92 to .14, **RF and LH** .42 to .64. So two paws hold in the reaches and all four in the hauls.
- Body close to the wall: `Hp` y .30, `Ch` y .32, belly nearly touching. Reaching: `Ch` x +.07, spine long. Hauling: hips come up to the
  chest, `Md` y .33 to .43. So it is an inchworm, .10 of arch.
- Fore paws reach to x +.72, .10 off the wall, and pat down. Hind paws push from -.15 to -.68; fore paws from +.72 to +.19.
- The head is upright **on the screen**, not on the wall. In the wall's frame its crown points forward (+x) and its face looks to the
  near side and 25 degrees towards the wall. The neck bend is spread over the chest and head, 45 each.
- Tail hangs down the wall, heavy, .30 off it at the tip, swinging ±10 degrees, 200 ms late.
- Going down: the same pictures backwards; the host already sends it down tail first.

**climb_on** .53 s: .00 nose touches the wall, whiskers bend. .13 LF up on the wall, .20 RF. .33 chest up along it, body bent 90 degrees in a
smooth curve (radius at least .45). .40 RH, .47 LH hop on. The picture must be drawn in the floor's frame up to .33 and the
host's turn must happen there, with the change of frame built into the pictures. **climb_off** is the same on to the top ledge:
paws over the edge, chin over, belly over, a last hind leg pulled up.

- Needs a small host change. Without it, leave P2 out and accept today's corner.

### 3.12 stretch, 1.9 s (game: 1.6 to 2.0)
*Front down, bottom up, then one long wave out through the toes.*

| t | Body | Head | Paws | Tail, face |
|---|---|---|---|---|
| 0 | STAND_SIDE | | | |
| .13 | leans back .06 | pitch +4 | | |
| .40 | `Ch` y .22, `Hp` y .43 | y .50, pitch -8, yaw 40 | LF then RF walk out to x .72, .80 | root up 25 degrees |
| .60-1.10 | hold, deepen by .02, tremble ±.006 | chin .03 off the floor, then up to pitch +15 | toes spread | tail curls up; eyes shut; yawn opens at .7, shut by 1.15 |
| 1.35 | rolls forward: `Ch`(.52,.36) `Hp` y .28, back hollow | y .82, pitch +10 | forepaws upright | tail drops and lags |
| 1.45-1.65 | right hind leg stretched out behind, sole up, shaken twice | yaw 40 | RH at (-.95,.12), LH holds | |
| 1.9 | STAND_SIDE | blink | RH lands | tip settles |

- Weight goes back, then forward. Wrong if the belly passes through the floor or both ends move together.

### 3.13 yawn, 1.7 s (game: .9 to 1.2; longer because a mouth opening and closing within a second reads as a squeak)

- .00-.33 breath in: `Ch` y +.03, head back to pitch +10, eyes narrowing. .33-.60 mouth opens to .22 HW, pitch +18, eyes shut, ears flat,
  whiskers forward. .60-.95 hold with the tongue tip curling up; head trembles ±1 degree.
- .95-1.15 shuts quickly; pitch goes down to -8. 1.15-1.45 smacks its lips twice. Eyes open at 1.4. 1.7 SIT_FRONT.
- One paw comes up near the mouth at .5 and drops at 1.1, too late to cover it.
- The jaw opens **down**: the muzzle keeps its place and the chin lengthens. Wrong if the mouth is a disc growing on the face.

### 3.14 sit_and_look, 2.8 s (game: 2.0 to 4.0)

- .00-.10 eyes go right. .10-.27 head to yaw -40, dipping .03 half way, chest -8 at .20. Hold to 1.05.
- 1.05-1.30 to yaw +45, chest +8; at 1.6 pitch +8 (something higher up). Hold to 2.2.
- 2.2-2.4 back to the player, one blink on the way, 5 degrees past and back by 2.8.
- Tail tip lifts just before each turn. Blinks go on the turns, never in the holds.

### 3.15 look_at_cursor, steered
14 new head pictures over the sitting body: yaw -50, -25, 0, 25, 50 by pitch -18, +4, +25, less the hub itself. Chest follows by a fifth of
the yaw. Step at most one neighbour every 67 ms (25 degrees), so it swings through the pictures between. Eyes get there .10 s first. Paws lift .03 when the
pointer is high. It may track the pointer for as long as the game likes.

### 3.16 groom, 3.5 s (game: 3.2 to 3.6)
*It scrubs its face, round one cheek, round the other, and fluffs its bib.* The order nose, cheeks, then body is well recorded in mice
[22]; no source was found for otters (*judged* to carry over).

| t | What | Pictures |
|---|---|---|
| 0-.33 | paws rise to the muzzle, licked once; head comes down to meet them: y 1.13, pitch -10 | 5 |
| .33-1.20 | both paws rub the muzzle in small circles, .05 across, 3.75 a second, in step, not mirrored; cheeks squash .03; eyes shut | 4 x 3 rounds, and 1 |
| 1.20-1.93 | head tilts to roll 18; its left paw wipes from behind the ear down the cheek to the nose, twice | 7 |
| 1.93-2.67 | the same with roll -18 and its right paw | 7 |
| 2.67-3.10 | chin up, pitch +12; both paws rub the chest up and down .10 in turn, eyes open | 4, repeated |
| 3.30-4.10 | head shake ±12, twice, eyes still shut, five or six pictures to a swing (faster, it was a jitter); then the eyes open | 11 |

- The head pushes into the paw. Paw and cheek move together, the head going the other way by a third as much.
- Paws travel **on** the surface of the face: they squash fur, they never float in front of it.

### 3.17 ear_flick, .40 s
A fly on the ear. .00-.07 eyes to one side; .07-.13 head snaps 9 degrees of roll; .13-.20 back past centre by 4; .20-.27 back 2; .40 still. The ear on that side
flattens and pops twice, 40 ms late. The nose wrinkles once. Otter ears are too small to carry it alone.

### 3.18 tail_swish, 1.0 s (game: .6 to .8; a heavy tail needs the time)
- .00-.13 the root loads: hips roll 3 degrees to the other side. .13-.40 the tail sweeps along the floor forward to z .95, x +.15; tip 200 ms late, so an S.
- .40-.67 back to its place and .08 past. .73 the tip **pats** the floor twice, .10 high, at .73 and .87. 1.0 rest.
- The head looks down at it at .5 (yaw 15, pitch -8), pleased.

### 3.19 sneeze, 1.1 s (game: .6 to .8; it needs the held breath before)
- .00-.20 nose twitches at 10 a second, whiskers forward. .20-.47 head goes back: pitch +16, `Ch` y +.04, eyes nearly shut, mouth open .06. **Hold .13 with everything
  stopped.**
- .60-.67 fires in one picture: pitch -20, y 1.02, `Ch` y .68, squash 9%, cheeks out, paws and tail tip jump .10, puff leaves the nose. Move the game's puff
  (now at 55% of the clip) to .62 s.
- .67-.87 rebound: pitch +4, y 1.20. .87-1.1 a surprised blink, one paw wipes the nose, rest.

### 3.20 shake_off, 1.2 s (game: .7 to 1.0)
*A twist runs down it from nose to tail and leaves it fluffy.* Real rate is about 10 a second [19]. At 30 pictures a second that is three
pictures a shake and reads as noise, so draw it at **5 a second, six pictures a shake**.

- .00-.20 (3 pictures at 15) leans forward, paws brace on the floor at (.40,.05,±.18), hind feet wide (z ±.27), eyes shut, ears flat, whiskers back.
- .20-1.00 (**21 pictures**: three cycles at 30, the last at 15) twist about the spine:

| Part | Swing each way | Behind the head by |
|---|---|---|
| head (roll) | 26 | 0 |
| chest | 18 | 35 ms |
| belly fur | 28, bulging .04 on the leading side | 70 ms |
| hips | 9 | 90 ms |
| tail root / tip (sideways) | .06 / .28 HW | 120 / 200 ms |

- The head starts alone for half a cycle, then the body joins; the head stops first (.80), hips at .90, tail at 1.0. Swing by cycle: .6, 1, 1, .6.
- Droplets or fluff leave at the end of each swing, when the fur changes direction [19].
- 1.00-1.20 (2 pictures) sits back 3% fatter (fluffed), one blink.
- The four paws do not move. Wrong if the whole picture tilts: it must be a twist, with head and hips at different angles in every picture.

### 3.21 listen, 1.4 s
.00-.10 freeze. .10-.27 head up .05, yaw 30, roll 10, whiskers forward. Hold to .80 with one nose twitch. .80-.93 roll to -10 the other way. Hold to 1.2. Back.
Ears pop out .03 only. The stillness says "listening".

### 3.22 wake_up, .80 s
.00 half-shut eyes. .13-.27 a slow blink. .33-.60 head shake: yaw ±10, 2 swings, cheeks 60 ms late. .60-.80 eyes wide, `Ch` y +.03 and down.

### 3.23 belly_roll, 3.5 s (game: 2.0 to 3.5; needs its longest)
*It flops over and floats on its back as if the desk were water.*

**In**, .67 s:

| t | Body | Head | Paws, tail |
|---|---|---|---|
| .10 | leans to the screen's right 6 degrees (the wind-up) | grins | paws hug the chest |
| .27 | tips to the screen's left: spine 45 degrees off upright, hips the pivot, still facing the player | leads by 15 degrees | right hind paw stays down, left lifts; tail swings the other way |
| .37 | shoulder lands; body level, belly to the player; squash 8% | cheek lands 50 ms later, bounces .04 | |
| .53 | rolls about its length, belly from facing the player to facing up (70 degrees) | rolls back to roll 18 | all four paws come up |
| .60 | rocks 6 degrees past | | hind toes apart |
| .67 | BACK | eyes shut, smile | tail curls up |

**Float**, 2.13 s loop, played a second time only if the game gives it longer: body rolls ±5 degrees about its length; head end and hip end rise and fall .03, the hips a quarter-cycle late.
Head stays level. Tail sculls: tip ±.16, half a cycle behind the roll. Hind toes wiggle once, forepaws pat the tummy twice. Rate as today, one slow rock in
about 2 to 3 s.

**Out**, .67 s: .10 both hind legs swing up and back; .27 kicks them down and rolls belly to the player; .40 pushes off its elbow, spine 45 degrees; .53 up and
.04 past; .67 SIT_FRONT. The kick is what lifts it. Not the "in" played backwards.

- Contact points: at every picture some part of the back or shoulder is at y = 0. Check it. Today's version hovers.
- BACK is 2.4 HW wide, 145 px of the 240 px window (today's is 119). Keep it centred.

### 3.24 hello, 1.4 s (game: 1.2 to 1.5)
Sees you: .00-.13 eyes widen, whiskers forward, chest up. Then the low **hop** (300 px/s) with both forepaws up. After landing, its left paw waves at cheek height
(.30,1.05,.52), three waves of ±20 degrees at the wrist in .5 s, happy shut eyes, roll 8. Then rest. 12 pictures beside the hop's. Head points at the pointer
within ±25.

### 3.25 tickle, .27 + .80 n + .27 s (game: 1.6 to 2.2, longer while rubbed)
*Helpless giggles.* In: folds up over its tummy, `Ch` y .70, elbows in. Loop, two squirms: hips z ±.06, chest z ∓.07 80 ms later, head roll ±12 the other way; the body is a snake,
not a metronome. Five giggle bounces (`Ch` y ±.02) over the two squirms, so they never line up. Forepaws bat at the pointer's side; one hind foot
lifts and kicks on the beat. Mouth open .08-.14; eyes shut. Tail slaps. Out: a big breath, a sigh, a sideways look at you.
All tail points stay above y -.40 (the floor test's 27 px).

### 3.26 dizzy, .80 n + .53 s (game: 2.4 to 3.2: n = 2 or 3)
Loop: the head goes round in a level circle, .10 HW across, one turn each .80 s, face to the player. The chest follows the same circle .05 across 130 ms late, the hips not at all. Paws out low for
balance, taking turns to go down. Eyes: one bigger than the other, lids drooping. Out: the sway dies to a third, it plants both paws, shakes its head twice
(±10), blinks, sits up. The game's stars go round at about the same rate: match their direction.

### 3.27 dance, 1.07 s loop (game: 3 to 5 s)
Four beats a loop, .267 apart, matching today's rhythm. *A shoulder shimmy with paddling paws.* Beats 1 and 3: knees bend, `Ch` y -.05, hips z ±.08; up on the "and". Shoulders go the other way to hips.
Forepaws roll round each other in front of the chest for two beats, then both point left, then right. Head bobs forward, 60 ms late. Tail tip taps beats 2 and 4. Eyes shut and happy for beats 1 and
2. Down is the accent: arrive early, leave late.

### 3.28 fly, .53 + 1.07 n + .53 s (game: 3.5 to 5; the game lifts it 46 px)
*It swims through the air.* In: crouch, push off, tip forward till the body is 35 degrees off level, heading 40. Loop: otter's fast stroke, an up-and-down wave from chest to tail [3]: `Ch` ±.04, `Hp`
±.07 (130 ms late), tail tip ±.25 (330 ms late), forelegs tucked on the chest, hind feet kick together on the down-stroke. Head level, delighted. Out: hind feet swing down, forepaws spread,
lands as in `hop`. Loop height stays the game's; draw no rise of your own.

### 3.29 celebrate, 1.6 s (game: 1.4 to 1.8)
Fists clenched on the chest (.00-.13), the highest `hop` with paws straight up at the top, then two small bounces on the spot (.05 high) with arms up and the mouth open, paws clapping
twice, rest. 10 pictures beside the hop's.

### 3.30 With another critter
Pairs stand at set distances (`pairs.gd`, middle to middle). The otter side-on reaches .54 + .50 = 1.04 HW (62 px) ahead of its middle, so at the sniff's 46 px gap it would stand **inside** the other one.
Ask for 88 px side-on to sitting, or draw it with its middle further back. This must be settled with each partner's artist.

**sniff**, 1.4 s. *Sniffer*: from STAND_SIDE, yaw 65. .00-.33 stretches out: `Ch`(.52,.32), `He`(.72,.70), one forepaw lifted. Two quick sniffs at .45 and .60, head .02 each, whiskers forward. .80 moves up .12 and sniffs twice.
1.05 pulls back .10 with a blink, 1.4 STAND_SIDE. Feet do not move; the neck and spine do. *Sniffed*: leans away 5 degrees at .30, chin tucked, yaw 40 to the
other; looks down its nose at .5; relaxes at 1.0 and smiles.

**stare_contest**, 2 to 4 s. In .33: `Ch` forward .10, yaw to 60, pitch -6, brows low, paws on hips. Hold (4 pictures at 3 a second): tremble ±.006, whiskers forward, leaning in by .01 a second. *Lose*: an eye twitches, cheeks puff,
a big blink, shakes its head. *Win*: chest up, nose up 12, eyes shut, smug. The game has the partner lose; its `ear_flick` is replaced by *lose*.

**play_bow**, 1.8 s. .00-.20 chest smacks down: `Ch` y .20, `Hp` y .45, forepaws at .72 and .78, chin low, looking up at the other. .20-.67 hold with the bottom
wagging: hips z ±.05, 4 a second, the tail tip going the other way ±.20. .67-.80 a small bounce of the forepaws to the side, down again. Hold and wag to 1.35. 1.35-1.55 into GATHER and one bound on the spot.
1.8 STAND_SIDE. It is `stretch` with the eyes open and all the energy left in: fast in, not slow.
No source describes a play bow in otters, whose play is chasing and wrestling [14][23]; it is kept because every player knows it.

**mutual_groom**, 3.4 s. *Giver*: turns yaw 70, leans over (`Ch` z -.12), forepaws on the other's shoulder, nibbles its neck: four small bites a second for .8 s, moves up, again, sits back and licks its lips.
*Receiver*: tilts its head away (roll 14), eyes shut, leans in, hind foot thumps twice. Real otters do it in turns [23]: change roles half way if the partner has both halves.

**sit_together**, 4 to 7 s. Both `settle`; then the otter slides .12 nearer and puts its chin on the other's back, `He` y .55. Breathing together, 8 pictures. If the partner cannot be
leaned on, use `nap` as it is.

**bump**, .87 s. .00 noses meet: `Ch` and `He` stop dead while the hips carry on, so the body bunches: length -14%, `Md` y .52, eyes screwed shut. .10 recoils, a small hop back of .20 HW,
forepaws off, landing on its bottom at .27. .27-.60 sits half up, shakes its head, rubs its nose. .60-.87 STAND_SIDE. Then `turn`. The game also gives a 49 px hop here (`poke`): drop it for the
otter, or the bunching never shows.

**splash_play**, 2.6 s, with a duckling. In: spots the "water", paws up. Loop .80: both hands slap the floor at (.44,.05,±.16), alternately, five slaps to two loops, body bobbing .03 on each, throwing drops towards the
other; ducks its head on every fourth and scrubs its cheeks. Out: a face full of water: freeze, eyes shut, drip, one `shake_off` of the head only. Drops are particles. The duckling's
half: flaps and dabbles, half a beat off.

## 4. Turning in three dimensions

The three clips are drawn from one model turning about the upright, with the feet stepping. Positions here are on the floor as seen by
the player: **X to the screen's right, Z towards the player**, HW, origin between the feet, which never moves (no root jump). Pictures at 15 a second.

STAND_SIDE paws: LF(-.18,+.15) RF(-.52,-.15) LH(+.11,+.15) RH(+.45,-.15).
SIT_FRONT hind paws: LH(+.225,+.33) RH(-.225,+.33).

The left hind paw is already almost where it sits, so **the left hind is the pivot** and the right hind has the long way round.

### 4.1 sit_down: walking left, to sitting up facing you, .73 s
*It slows, looks at you, and swings up into a sit.*

| t | Heading | Body | Head | Feet |
|---|---|---|---|---|
| 0 | 90 | STAND_SIDE | yaw 40 | all down |
| .07 | 86 | `Ch` y .31, hips forward .03: brakes | yaw 25, eyes at you | **RH lifts** |
| .20 | 70 | `Hp`(-.38,.31) hips drop, back rounds: `Md` y .44 | yaw 8 | **RH lands (-.02,-.12)**, under the belly, along the far side |
| .27 | 58 | `Ch` y .40, forepaws push | yaw 0: locked on you from here | **LF lifts** and folds up |
| .33 | 46 | `Hp`(-.26,.32) `Ch`(.24,.53) | y .92 | **LH lifts**; RF still pushing |
| .40 | 33 | `Ch`(.16,.62) | y 1.02 | **LH lands (.225,.33)**; **RF lifts** |
| .43-.55 | 26 to 8 | `Ch`(.08,.75) | y 1.14 | **RH lifts, lands (-.225,.33)**; weight on LH and tail |
| .60 | 2 | past it: `Ch` y .82, stretch 4% | y 1.23 | paws meet on the chest |
| .73 | 0 | SIT_FRONT, settles | y 1.18 | |

- The head leads the body by about 150 ms and its path is one smooth arc up and to the right. It never dips after .20.
- The tail tip stays where it was on the floor until .40, while the root turns with the hips. Then it slides to its place by .73. It ends on the side it trailed on.
- Limbs overlap: at heading 45 the right foreleg is partly behind the left one and the far ear half behind the head.

### 4.2 get_up: sitting to walking left, .67 s
*A glance at where it's going, then it pours down on to its paws.* Not 4.1 backwards.

| t | Heading | Body | Head | Feet |
|---|---|---|---|---|
| 0 | 0 | SIT_FRONT | | |
| .10 | 0 | rocks back .04, `Ch` y .75 | yaw 35, eyes first | |
| .20 | 22 | tips forward: `Ch`(.18,.66) | yaw 50, y 1.05 | paws leave the chest; **RH lifts** |
| .30 | 45 | `Ch`(.32,.46) | yaw 52, y .85 | **LF lands (-.18,+.15)**; **RH lands (.02,-.12)** |
| .37 | 60 | chest absorbs: `Ch` y .28 | y .69 | **RF lands (-.52,-.15)**; **LH lifts** |
| .43 | 72 | hips rise: `Hp`(-.42,.39) | yaw 46, y .70 | **LH lands (.11,.15)** |
| .47-.57 | 78 to 88 | `Hp`(-.52,.38) | y .75 | **RH lifts, lands (.45,-.15)** |
| .67 | 90 | STAND_SIDE | yaw 40 | |

The walk can start at once, its first lift being the left fore: the clip ends with the weight already going forward (`Hp` x +.02 a picture).

### 4.3 turn: walking left to walking right, .80 s
*It folds round on itself, face first.* It turns **towards the player**, so the face is never lost. A real otter can turn within its own length [3].

| t | Chest heading | Hip heading | Head yaw | Footfalls |
|---|---|---|---|---|
| 0 | 90 | 90 | 40 | all down |
| .07 | 88 | 90 | 15 | **LF lifts** |
| .13 | 80 | 86 | -5 | **RH lifts** |
| .20 | 62 | 76 | -18 | **LF lands (.08,.42)**, **RF lifts** |
| .27 | 40 | 60 | -28 | **RH lands (-.06,-.36)** |
| .33 | 20 | 42 | -36 | **RF lands (-.11,.41)**, **LH lifts** (at .30) |
| .43 | -6 | 14 | -44 | **LH lands (.09,-.35)**, **LF up** (from .40) |
| .53 | -34 | -16 | -50 | **LF lands (.52,-.15)**, **RH lifts** (at .50) |
| .63 | -62 | -44 | -50 | **RH lands (-.11,.15)**, **LH lifts**, RF up (from .55) |
| .70 | -76 | -64 | -46 | **RF lands (.18,.15)** |
| .77 | -86 | -84 | -42 | **LH lands (-.45,-.15)** |
| .80 | -90 | -90 | -40 | STAND_SIDE, mirrored |

- Two steps a paw, never more than two in the air. Checked by arithmetic: no planted paw is ever more than .43 HW from its natural spot under the turning body.
- Up to 26 degrees between chest and hips. Spread it over the spine and shift `Md` to the outside of the bend (X +.10 at .33): a U seen from above.
- At heading 0 the player sees it head on: the body is short, 1.0 HW wide, the head in front hiding the chest, the rump a hump above and behind. Lower the head to y .66 there so the back shows over it. If this
  picture is not clearly an otter on all fours coming at you, the turn fails.
- The body dips .04 in the middle and rises out of it.
- Tail: root with the hips. The tip swings wide the far side (away from the player), .22 s late, and passes .15 beyond before it settles .15 s into the next walk. Draw that overshoot as a decaying offset on the first
  walk pictures only if the kit can layer the tail; otherwise finish it inside .80.
- The mirrored end works because STAND_SIDE's near and far paws swap names: near hind at X -.11 is now the **right** hind.

## 5. The gaits

### 5.1 The walk

The measured animal: a male of about 8 kg walking on dry ground went .45 m/s with a stride of .41 m, about .85 to .9 s a stride, each paw down .5 to .6 s of it (read off the paper's gait chart) [1]. (The paper's text gives 4.5 strides
a second and .3 s of contact. That does not fit its own speed, stride length or chart: 4.5 a second must be single footfalls. Use the chart.) Its stride was roughly half its nose-to-rump length (my estimate from its weight; the paper gives no body length).

**Ours.** Paws down 65%. Stride **.68 HW = 82 units = 40 px**. That is .38 of nose to rump, shorter than life because the legs are stubs: each planted paw already goes
from .22 ahead of its spot to .22 behind, the leg 30 degrees off upright with the shoulder and hip sliding .05 to help. Longer needs longer legs.

| Speed px/s | Strides a second | Seconds a stride | Pictures a second |
|---|---|---|---|
| 44 | 1.09 | .92 | 17 |
| 55 | 1.36 | .73 | 22 |
| 66 | 1.63 | .61 | 26 |

- px along the floor = stride in units x .495 x zoom. Set `cycle_px` to **40.4 x zoom**. Today it works out at 20.9, twice as many little steps.
- 16 pictures, 2.5 px of travel each. (12 would do at 3.4 px each if memory is short.) At 66 px/s the game shows nearly every one.
- Rule for no skating: planted paws move **back** by 5.1 units a picture in critter space, exactly, every picture.

**Footfall** (`#` down, `.` in the air; read from left to right, one stride):

```
phase   0   .06  .12  .19  .25  .31  .38  .44  .50  .56  .62  .69  .75  .81  .88  .94
LH      #    #    #    #    #    #    #    #    #    #    #    .    .    .    .    .     lands 0,   lifts .65
LF      #*   .    .    .    .    .    #    #    #    #    #    #    #    #    #    #     lands .35, lifts 0
RH      #    #    #    .    .    .    .    .    #    #    #    #    #    #    #    #     lands .50, lifts .15
RF      #    #    #    #    #    #    #    #    #*   .    .    .    .    .    #    #     lands .85, lifts .50
down    4    3    3    2    2    2    3    3    4    3    3    2    2    2    3    3
```
`*` = its last touch. Phase 0 is STAND_SIDE: it has all four paws down by nature, so starting to walk needs no clip.

**Paw places**, x in HW (up = height of the sole over its rest). The second half of the stride is the first with left and right changed over.

| Picture | LH | LF | RH | RF | Hips y | Chest y |
|---|---|---|---|---|---|---|
| 0 | -.11 | +.18 | -.45 | +.52 | .339 | .331 |
| 1 | -.15 | +.22 up .04 | -.49 | +.48 | .332 | .342 |
| 2 | -.19 | +.31 up .06 | -.53 | +.43 | .335 | .352 |
| 3 | -.24 | +.42 up .07 | -.54 up .02 | +.39 | .347 | .355 |
| 4 | -.28 | +.53 up .05 | -.46 up .05 | +.35 | .361 | .349 |
| 5 | -.32 | +.61 up .02 | -.35 up .06 | +.31 | .368 | .338 |
| 6 | -.36 | +.60 | -.24 up .05 | +.26 | .365 | .328 |
| 7 | -.41 | +.56 | -.15 up .03 | +.22 | .353 | .325 |

With p = phase and angles in turns (so cos(2p) means twice a stride):

- hips y = .35 + .018 cos(2(p - .325)); chest y = .34 + .015 cos(2(p - .175)). Each end is highest over its own planted leg, so they rise in turn, .35 of a stride apart: that
  is the roll through the back. `Md` y = .39 + .012 cos(2(p - .40)).
- Side to side: hips z = +.03 cos(p - .325), over the planted hind paw. Chest z = +.025 cos(p - .675).
- Yaw: hips 6 degrees x cos(p), right hip back as the left paw lands. Chest 5 x cos(p - .35). Roll: hips drop 4 degrees on the side in the air.
- Head: y = .73 + .012 cos(2(p - .175)), taken .09 s late: less than the chest's bob. It is pushed **forward** .012 as each fore paw lands. Yaw stays 40 within 2 degrees: the body snakes, the face does not.
- Look: yaw 40 is the rest. Every few strides it may go to 60 (where it is going) for a stride, or 25 (at you). Do this by drawing the head as its own layer if the kit allows, not with more loops.
- Tail: a wave from root to tip. Yaw at the root 6 degrees, in step with the hips; tip 14 degrees, .25 of a stride late. Tip height .41 ± .03, twice a stride. The last third curls up.
- Paws: toes leave last (sole tilts 35 down at lift-off), and land flat with a 10-degree toe-up. The webbed paw spreads 8% wider while it takes weight.
- **Stopping.** Do not let speed die by itself; feet would creep. Aim for the next phase 0 that is at least .20 of a stride ahead (8 to 48 px, 28 on average) and slow evenly into it. No separate stopping clip: from phase .5 every paw has to move to reach STAND_SIDE, and the cheapest way to do that is the other half of the stride.
- Wrong if: the legs swing like pendulums from fixed hips; both ends bob together (a rocking horse); the head nods like a pigeon.

### 5.2 The lope: the rolling bound

For hurrying: before a slide, when it is called over, running off, leaving the screen. Stride **1.2 HW = 144 units = 71 px, .60 s, so 119 px/s**: 2.2 times its walking pace. Real tracks show 45 to 75 cm between groups of prints [6], one body length or so.
12 pictures, 5.9 px each. The game has no such speed yet: it needs one.

```
phase   0   .08  .17  .25  .33  .42  .50  .58  .67  .75  .83  .92
RH      #    #    #    #    #    #    *    .    .    .    .    .     lands .96, lifts .50
LH      .    #    #    #    #    #    #    .    .    .    .    .     lands .04, lifts .56
RF      .    .    .    .    .    .    #    #    #    #    #    #     lands .48, lifts .98
LF      *    .    .    .    .    .    .    #    #    #    #    #     lands .56, lifts .06
down    2    2    2    2    2    2    2    2    2    2    2    2     never none
spine  ARCHED ------ uncurling ------ LONG ------ hips catching up ------
```

Hind paws down: x from +.07 to -.57. Fore paws down: x from +.72 to +.12. Each goes back .10 (12 units) a picture. Lift in the air: fore .12, hind .16, passing outside the forepaws (z ±.20).

| Phase | Body | Head | Tail |
|---|---|---|---|
| 0 GATHER | `Hp`(-.38,.42) `Md`(0,.60) `Ch`(.40,.36). Ends .78 apart, back .20 above the line between them | (.60,.72) pitch 0 | root low, tip still up from before, .60 |
| .17 | `Hp`(-.42,.32) takes weight, `Md` y .52, `Ch` y .42 rising | (.60,.76) pitch +5 | tip falling |
| .33 | hind legs drive: `Ch`(.50,.46), nose-up 9 degrees | (.68,.80) pitch +4 | straight out behind |
| .50 LONG | `Hp`(-.56,.37) `Md` y .37 `Ch`(.52,.38). Ends 1.08 apart, back .01 below the line | (.72,.74) pitch 0 | level, long |
| .67 | `Ch` y .28, forelegs take it; hips lift to .42 | (.66,.66) pitch -5 | root rises with the hips |
| .83 | `Hp` y .47, pulled forward; back rounding, `Md` y .52, nose-down 10 degrees | (.62,.68) pitch -4 | tip at its lowest, .10, then whips up |

- Spine bending is greatest from the last third of the hind paws' swing to their landing [24]; in small mammals about half of the stance length comes from the back, not the legs [24]. So the drawing is right if it still reads as a lope with the
  legs erased.
- Body thickness: 8% fatter when gathered, 6% thinner when long. Volume kept.
- Head pitch cancels about half of the body's. Tail tip runs .12 s behind the hips.
- **lope_in**, .27 s: from STAND_SIDE, chest dips, the hind paws hop up together to just behind the fore (right, then left). **lope_out**: forepaws brace ahead, the arch
  flattens over two steps, .05 of nose-down on the stop.
- Wrong if there is a moment with nothing on the floor, if the four paws leave together (a bouncing ball), or if the back stays straight.

### 5.3 The belly slide

Now: every 5 to 10 s of walking, 1.0 to 1.8 s, starting at 2.5 times walking pace and easing to 1.4 (`otter.gd`, `ACCEL`): about 125 px. Real ones go from bounds straight into the slide and out again [10][11][12].

Order: STAND_SIDE, `lope_in`, none to two lopes, `slide_in`, `slide` x 1 to 3, `slide_out`, STAND_SIDE. Speed: lope 119 px/s, 140 at take-off, then easing away to 40 at the end of the glide. Not the flat 1.4: a slide should be seen slowing down.

**slide_in**, .33 s:

| t | Body | Head | Paws |
|---|---|---|---|
| 0 | GATHER | grin starts | |
| .07 | hind legs drive: `Ch`(.52,.48), nose-up 14, long | y .82, pitch +8 | forepaws leave, reaching ahead |
| .13 | nearly level, hind toes still touching | | forepaws start back |
| .20 | **flop**: chest lands first, `Ch` y .23, squash 10% | y .52, chin .05 off the floor | forelegs sweep back along the ribs |
| .27 | belly, then hips: `Hp` y .24, a ripple from chest to rump | cheeks bounce, y .46 | hind legs flick up behind |
| .33 | SLIDE | y .48 | |

**slide**, .53 s loop: SLIDE pose, eyes shut in happy arcs, whiskers and ears swept back 15. A shiver of belly runs back from chest to hips (±.012, once a loop). Head rolls ±3. The tail steers: straight behind, .10 off the floor, tip ±.14 side
to side, root ±3 degrees. Hind paws paddle at the air once a loop, .05, in turn. No walking of any leg. A few flecks of dust or snow behind the chin.

**slide_out**, .53 s: .00-.13 eyes open, head up .10. .13 forepaws come forward and plant, RF then LF 70 ms later: the body rides up on them and the hips slide on .08, so it bunches: `Md` y .50. .27-.33 hind paws hop under. .40 `Hp` up to .38. .53 STAND_SIDE, with a small shake of the head if there is
nothing else to do.

- The floor line is the thing to check: in SLIDE the underside is flat on y = 0 from chin to thigh. Not a gap, not sunk.
- Wrong if it only sinks with its legs folded (today's), or if it stops dead.

## 6. Extra ideas (optional)

1. **Pebble.** While floating on its back it has a pebble: pats it from paw to paw, rolls it over its chest and under its chin, tosses it once and catches it on its nose. Real otters do just this, on their backs, more when hungry [16][17]. 16 pictures in BACK, one loop in three. The most otter-like thing on this
   list: do it first.
2. **Follow-me slide.** Two otters: the second waits for the first to slide, then copies, .5 s later, and bumps gently into its tail. No new pictures.
3. **Arrives by sliding.** It comes in from the edge of the screen on its belly, slows to a stop, looks up surprised to be there. No new pictures.
4. **Carries a treat.** Hugging it to its chest with one arm, it walks off on three paws, as small-clawed otters do [3]. 16 pictures (a walk with the left foreleg up), any small prop.
5. **Tail pillow.** One nap in four, it wakes a little, pulls its tail in with both paws, puts its chin on it and sleeps again. 12 pictures in NAP.

## 6a. Its two moves of its own, as built (`otter_river.py`)

Lengths, feet and pieces are in the code; this is what must stay true if either is touched.

**dive**, 7.55 s, then `sit-down` and a wet `shake_off`. A pool opens in front of it, it crouches, leaps and goes in head first; it comes up a little nearer, shakes, laughs, sinks to its eyes and under; it leaps
out the way it came, facing the other way, and the pool soaks away.
- It crosses the water at one place, nose to tail: the body follows the hole it made. A body that slides along the surface looks cut out.
- The splash starts as the head goes in, in separate drops either side of it, never before its face. Rings are painted on the water, with no pen line, and grow from nothing.
- The water cuts it until the tip of its tail is out. A ring laps at it while it stands there, or it looks like a bust on a plate.
- Its forepaws come down where they will stand. Only a wet otter throws drops in `shake_off`.

**nest**, 10.9 s, then `settle` and `nap` in the nest, which goes when it wakes. Twenty sticks come up out of the ground beside it, as the pool does; it looks, fetches them in its mouth, lays them down, scrapes them round itself on
both sides, sits up in it and sinks into it.
- The same twenty from the heap to its mouth to the bowl. None is swapped, added or recoloured on the way.
- They stay in front of its nose from the floor to its mouth and back, and hang under the nose while it walks.
- A stick moves only when a paw sweeps it, and the paws are drawn over the sticks. Dark sticks on brown fur vanish: a good half are straw.
- The front rim is low where its chin lies, so the sleeping face shows.
- The heap never comes up to its eyes, not where it takes it up and not where it lays it down.

## 7. Checks before anyone looks

- Planted paws: 0 px of drift in the world, walk, lope, climb and all three turns.
- Tail 1.05 HW long in every picture, ±3%. Body volume within 5%, squash pictures included.
- Neighbouring pictures: no joint over 30 degrees; heading at most 30; head yaw at most 30 (45 in the two snaps of `stand tall` and the sneeze).
- Each clip's first picture and next clip's hub match pixel for pixel.
- Lowest point: 0 for body and paws, down to -.40 HW for the tail only.
- Highest: TALL with the tallest hat inside 170 px over the feet. TALL leaves 55 px, a hop from sitting 25 px at the poke's height.

## 8. Sources

Facts are paraphrased. What could **not** be found: how river otters lie asleep on land, their face-washing order, anything measured on otter yawns or sneezes, a play bow. Those specs are *judged*.

1. Noel and others, 2024, otter paws and gait chart (North American river otter): https://par.nsf.gov/servlets/purl/10633598
2. European otter: hump-backed gait, stands to survey, ears, tail: https://www.wildlifeonline.me.uk/animals/species/european-otter
3. Asian small-clawed otter: bounding run, tripod stand, turning, carrying, swimming: https://www.otterjoy.com/otterinfo/aonyx/cinereus/cinereus_locomotion.html
4. Giant otter: hunched walk, low head, tail end curved up: https://otterjoy.com/otterinfo/pteronura/brasiliensis/brasiliensis_locomotion.html ; Neotropical otter, front legs shorter: https://otterjoy.com/otterinfo/lontra/longicaudis/longicaudis_locomotion.html
5. Smooth-coated otter: humped gait, tripod on the tail: https://www.otterjoy.com/otterinfo/lutrogale/perspicillata/perspicillata_locomotion.html
6. River otter field guide: spacing of tracks when loping, slides (read as a search summary): https://mdc.mo.gov/discover-nature/field-guide/north-american-river-otter
7. Mammal gaits, the otter's lope (search summary; page did not open): https://campus.murraystate.edu/faculty/tderting/mammalogy2001/Tracks/Mammalgaits.html
8. Mustelid 2x2 and 3x4 lopes (search summary): https://thewoodsmansjournalonline.blogspot.com/2024/02/so-who-could-it-be-otterly-unbelievable.html
9. Williams and others, 2002, running river otters, no aerial phase (abstract, through a search summary): Comparative Biochemistry and Physiology A 133, 203-212
10. Bounds and slides of 10 to 20 feet: https://www.nwf.org/Magazines/National-Wildlife/1993/Playing-For-Keeps
11. Running into slides, hind legs and tail pushing: https://a-z-animals.com/articles/why-river-otters-run-and-slide-across-ice-and-mud-all-year-long/
12. Awkward lope; slides with all four legs tucked back: https://portal.ct.gov/deep/wildlife/fact-sheets/river-otter
13. Grooming, loose skin, rolling to dry: https://seaworld.org/animals/all-about/otters/behavior/
14. North American river otter: tail a third of its length, whiskers, play: https://en.wikipedia.org/wiki/North_American_river_otter
15. Tail helps balance when upright (search summary): https://www.pbs.org/wnet/nature/blog/otter-fact-sheet
16. Allison and others, 2020, rock juggling (search summary): https://pmc.ncbi.nlm.nih.gov/articles/PMC7277247
17. How they juggle, on their backs, paw to paw, round chest and neck (search summary): https://www.sciencenews.org/article/why-otters-juggle-rocks-is-still-mystery ; https://news-archive.exeter.ac.uk/2020/may/title_794190_en.html
18. Giant otter: ears close under water, whiskers (search summary): https://otterjoy.com/otterinfo/pteronura/brasiliensis/brasiliensis_anatomy.html
19. Dickerson, Mills and Hu, 2012, wet mammals shaking; table 1 has the small-clawed otter at 10.2 a second: https://hoogle.gatech.edu/Publications/Hu12-dog.pdf
20. Sea otter: floats on its back, folds its limbs on its body: https://en.wikipedia.org/wiki/Sea_otter
21. Sea otter resting and grooming (search summary): https://theinnerotter.ucsc.edu/biology/general-biology
22. Grooming order in mice (search summary): https://pmc.ncbi.nlm.nih.gov/articles/PMC7152349
23. River otter wrestling and symmetrical mutual grooming (search summary): https://digitalcommons.humboldt.edu/etd/2610 ; https://www.popsci.com/environment/why-playing-is-no-laughing-matter-for-otters/
24. Schilling and Hackert, 2006, spine movement in small mammals (abstract, through a search summary): https://cob.silverchair.com/jeb/article-split/209/19/3925/16373/Sagittal-spine-movements-of-small-therian-mammals
