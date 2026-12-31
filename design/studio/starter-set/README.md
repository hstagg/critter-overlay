# Studio starter set: the first design session

21 December 2026. Pictures and options only. Nothing here is decided or built.

Four things to choose: the washed-out starter, recolouring, moving a part as
one thing, and the blush. Each has a picture of today and two or three
options. All the pictures are on one sheet, `00-all-pictures.png`. The
pictures are not kept in the repository (this folder's pictures never are,
apart from the review's screenshots): `draw.py` draws them, as the last
line of this page says.

Pictures 1, 4 and 7 are the review's own screenshots, in the light theme.
Picture 10 and every option are drawn in the dark theme. They are drawings,
not screenshots. The yellow dashed line marks what an option changes.

## What a tester told us

- **19 November**, before the Studio: making a critter from a picture was
  hard. She asked for a simple tool made of shapes, or an editor with the
  body, head, legs and tail as separate layers.
- **4 December**, in the Studio: building from shapes is fun. She has only
  used the starters.
- **17 December**: she can't move the blush on its own or put it on one
  cheek. She hasn't tried the blank starts because they look like more work.
  Making a critter from a picture is still hard for her.

So the review's open question, "starters or blank?", has its first answer:
she uses starters only. That is one person, so it is a hint, not proof. The
options below are judged by what a player who never leaves a starter meets.

Your own first idea in November was a studio where players recolour a
ready-made critter and stretch its parts. That is exactly review faults 2 and 4
below, so these two were wanted from the start.

---

## The starter opens washed out (review fault 1)

**Today (picture 1).** Pick the round cat and only the Body shows at full
strength. The head, ears, legs and tail are faint, and the body shows
through the head. The finished cat from the Start page turns into a ghost.

**Option 1A: fade less (picture 2).** The other parts drop to 80% instead of
a third. Tiny to build. The cat still looks a little grey, and which part is
picked is hard to see.

**Option 1B: always whole (picture 3).** Everything at full strength. The
picked part gets a soft purple edge and a name tag. *Other layers* becomes
*Fade other parts*, off at first. Small to medium to build. On a blank start,
drawing over other parts is a little harder; the switch covers that.

**I'd pick 1B.** A starter player is adjusting a finished animal and should
see it whole. 1A is a half step that still looks broken.

## Recolouring is one shape at a time (review fault 2)

**Today (picture 4).** One swatch changes one shape. The cat's fur is on
seven shapes, so a grey cat takes about fourteen clicks.

**Option 2A: offer to change the rest (picture 5).** Recolour one shape and a
button appears: *Change all 7 to grey*. Small to build. But you only find it
after recolouring one shape first.

**Option 2B: the critter's own colours (picture 6).** The top of the colour
panel shows the critter's colours, each with how many shapes use it. Click
one, pick a new colour, and every shape in that colour changes. It shows with
nothing picked, which is how a starter opens. A grey cat is three clicks.
Medium to build. Two parts that share a colour by chance change together.

**I'd pick 2B.** It is how avatar makers work, and it is on screen the moment
a starter opens, with no tip needed. 2A could be added later on top.

## A part can't be resized or turned as a whole (review fault 4)

**Today (picture 7).** The cat's head is five shapes. Picked together they
get a box but no handles. And the eyes, ears and nose are separate parts, so
"make the head bigger" means four parts, one at a time.

**Option 4A: handles on several shapes (picture 8).** Click *Head* in Layers
and all five head shapes are picked, with handles. Small to medium to build.
But the eyes, ears and nose stay behind: in picture 8 the ears have sunk into
the bigger head.

**Option 4B: whole pieces (picture 9).** A switch above the canvas: *Whole
pieces* or *One shape*. A starter opens on Whole pieces. One click on the
head picks the whole head as the player sees it, ears, eyes and nose too, and
it all grows together. Double-click goes in to one shape. This is the
tester's "body, head, legs, tail" idea. The biggest of the three to build:
the joints have to follow, and the switch has to make plain which way of
picking is on.

**I'd pick 4B.** "Make the head bigger" should be one drag, and only 4B does
it. 4A is a good first step towards it and is needed inside 4B anyway, so 4A
could ship first.

## The blush

**Today (picture 10).** Blush is one switch for the whole critter. When it is
on, the game draws a pink mark under each eye by itself. A click on a cheek
picks the head under it. The cheeks can't be moved, resized or taken off one
side. A saved critter only remembers "blush on" or "blush off".

**Option A: a Blush shape on the tool rail (picture 11).** A new shape, under
Eye, placed the same way. A starter's cheeks are already Blush shapes, so a
click picks one. It keeps today's soft see-through look, with a slider.

- Critters already saved: open and look the same.
- The saved file: **changes**. Blush is a new kind of shape. A critter shared
  with someone on an older version would lose its cheeks there.

**Option B: the cheeks are ordinary shapes (picture 12).** A starter's cheeks
are two pink ovals on the head, set to *Marking* so they stay inside it. They
work like any shape. The switch becomes an *Add cheeks* button. No new tool.

- Critters already saved: open and look the same, or as near as makes no
  odds. The soft see-through pink becomes a solid pink of the same shade.
- The saved file: no new kind of thing in it. It holds two ovals where it
  held "blush on", so older versions read it fine.

**Option C: keep it automatic, with choices (picture 13).** *The whole
critter* gets Off, Left, Right or Both, a size and a height.

- Critters already saved: open and look the same.
- The saved file: changes a little (side, size, height).
- It does not let a cheek be dragged. Clicking a cheek still picks the head.

**I'd pick B.** It answers the tester exactly: click the cheek, move it,
delete one. There is nothing new to learn and nothing new in the saved file.
A gives the softer look but costs a new kind of shape. C is the smallest
change but doesn't let her move it.

One thing to know for A and B: a cheek is small, so its handles crowd it
(pictures 11 and 12). The review's fault 5, bigger handles, helps here.

---

## Questions for you

1. Washed-out starter: 1A or 1B?
2. Recolouring: 2A, 2B, or both?
3. A part as one thing: 4A, 4B, or 4A first and 4B after?
4. Blush: A, B or C?
5. Blush A or B changes how homemade critters are saved. Is that OK?
6. Should these four ship together, or one at a time?
7. Making a critter from a picture is the part she still finds hard. It is
   outside this session. Do you want it looked at next?

---

The pictures are drawn by [`draw.py`](draw.py) (`python
design/studio/starter-set/draw.py`), with Microsoft Edge as the earlier
mock-ups were.
