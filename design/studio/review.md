# Critter Studio: a design review against drawing tools

11 December 2026. A review only: no game code was changed for it. It asks
one question at the end: which fixes, if any, to build and when.

**Since then (12 December 2026):** the question was answered. The quick set
(faults 3, 6 and the small things in 10) is built and marked *Fixed* below;
the starter set is next, after design sessions. See
[What was decided](#what-was-decided-12-december-2026).

**How it was done.** The Studio was mapped from its code
(`godot/gui/studio/`) and the mock-ups in `builder/`, then driven by hand on
the test VM with a real pointer and keyboard, and every picture below is the
VM's screen, not a saved drawing of the window. The VM's screen is 1280 x 800,
so the Studio is drawn at 89%, as on a small laptop: the tightest case a
player will meet. The Studio's code is the same in 3.4.0 and on `main` today.
Each fault says whether it was **seen on the VM** or **read from the code**.

The pictures are numbered so they can be pointed at by voice. All of them on
one sheet: [`review/00-all-pictures.png`](review/00-all-pictures.png).

---

## The short version

The Studio's shape is right. Tools down the left, parts on the left, colour
on the right, undo and Save along the top: that is where drawing tools put
them, and a first-timer is led better here than in any of the tools it was
compared with (starters first, red "Needed" rows, a hint card that puts the
right shape in the right place in one click). From the My critters page to a
critter walking on the desk is **four clicks**.

Where it trips a first-timer is the moment after they pick a starter and try
to make it theirs. Five things, in order:

1. **The starter looks washed out when it opens** (picture 8): only the part
   being drawn is at full strength, the rest is faint. No drawing tool shows
   a picture this way.
2. **Recolouring is one shape at a time** (picture 11): turning the round
   cat grey is about fourteen clicks. A sticker or avatar maker does it in one.
3. **The keyboard stops answering after some clicks**: pick a colour from a
   swatch, press Ctrl+Z, and nothing happens until the canvas is clicked
   again. This is a bug rather than a design choice, and a small fix.
4. **A part can't be moved, resized or turned as a whole** (picture 12): the
   cat's head is five shapes, and each must be resized on its own.
5. **The handles are small and nothing reacts under the pointer** (picture 10).

Everything else is small or should wait for real players.

---

## What the Studio does well (keep as it is)

| | What | Picture |
|---|---|---|
| A | **Starters first.** Seventeen critters to start from, with the blank body plans to the side. Canva and avatar makers start the same way; Paint and the vector tools start on an empty page, which is the hardest start there is. | 1 |
| B | **It says what is missing and what it costs.** Red dashed rows marked *Needed*, a count at the top, "Without one: no tail swish" on optional parts, and Save lists the parts still to draw, each one a button that takes you there. | 3, 4 |
| C | **The hint card.** On an empty part it offers two or three shapes that suit it and puts the chosen one where that part usually goes. Adding a part is two clicks. | 3, 5 |
| D | **The live preview** is the real critter, walking, updated half a second after every change. No drawing tool has this, and it is the Studio's best idea. | 8, 9 |
| E | **Where things sit** matches the vector tools: tool rail and layers on the left, colour on the right, zoom at the bottom, undo and Save at the top. Nothing to relearn. | 9 |
| F | **The handles are the PowerPoint kind**: eight squares to resize and a round one on a stalk to turn. That is the pattern this audience is most likely to have met. Shift keeps the shape or turns in steps of 15 degrees, as in most of them. | 10 |
| G | **Colour is swatches first** (the cast's colours, the colours in this critter, the ones used lately), with the full square and hue strip below. Beginner tools do the same. | 9 |
| H | **Undo** answers to Ctrl+Z, Ctrl+Y and Ctrl+Shift+Z, so both camps' redo key works. A drag is one step, and it goes back 200 steps. | |
| I | **Zoom and pan** follow the vector tools exactly: Ctrl and the wheel zoom, the wheel alone scrolls, Space or the middle button drags the view, and there is a Fit button. | |
| J | **Leaving asks first**, says in plain words what would be lost, and says why Save is not possible yet when it is not. | 6 |
| K | **Pins are optional.** Joints are placed for you; the mode is one switch at the top and can be ignored. In Pins mode the critter is shown whole and labelled clearly. | 13 |
| L | **Save is short**: a name, how it walks, size, sound, *Keep*. The critter walks on while the Studio stays open. | 15, 16 |
| M | **Every button has a tooltip** with its key, and the shortcut sheet is one key away. | 14 |

---

## How many clicks the common jobs take

Counted from the code and checked on the VM where marked.

| Job | Clicks | Note |
|---|---|---|
| My critters page to a starter open in the Builder | 2 | *Start building*, then a starter card. Checked. |
| My critters page to a saved critter walking on the desk, nothing changed | 4 | ... then *Save*, *Keep*. Checked: it was saved as "My critter". |
| Add a part | 2 | The part's row, then a shape on the hint card. Checked. (Or 3: row, a tool, a click on the canvas.) |
| Recolour one shape | 2 | The shape, then a swatch. Checked. |
| Recolour the round cat's fur | about 14 | Seven shapes on seven parts, each picked and coloured. See fault 2. |
| Move a shape | 1 drag | |
| Resize or turn a shape | 1 click, 1 drag | Pick it, then pull a handle. |
| Move a whole part (the head, five shapes) | 3 | Click a shape, Ctrl+A or drag a box round them, drag. Ctrl+A is only on the shortcut sheet. |
| Resize or turn a whole part | not possible | Each shape on its own. See fault 4. |
| Undo | 1 | The button at the top, or Ctrl+Z when the canvas has the keyboard (fault 3). |
| Set the pins | 1 click, 1 drag each, 1 click back | Optional; most critters never need it. |
| Save | 2, and a name | *Save*, type, *Keep*. |
| Pick a different starter | 3 to 5 | Out through My critters and back in. See fault 7. |

---

## Faults, ranked by how much they would trip a first-time player

### 1. The starter looks washed out when it opens

**Seen on the VM (picture 8).** Pick the round cat and the Builder opens with
the Body picked: the body is solid, and the head, ears, legs and tail are
drawn at about a third strength, with the body showing through the head. The
card on the Start page showed a finished cat; the first thing the Builder
shows is a ghost of it. Click the head (picture 9) and the head goes solid and
the body fades. The only place the critter is ever whole is the small preview,
and Pins mode (picture 13).

**What drawing tools do.** All of them show the whole picture at full
strength all the time. Fading everything but the thing being edited exists
only in the professional vector tools, as a mode you step into on purpose.

**Why the Studio does it.** So a part is drawn in place, and so it is plain
which part a new shape will join. That reason is good while a shape is being
added to an empty part. It is weak for a starter, where the player is
adjusting a finished animal.

- **Small fix:** fade the other parts much less (say to 80%), or only while a
  shape is being placed or dragged; at rest, show the critter whole with the
  picked part marked by its outline alone.
- **Bigger fix:** show everything at full strength always, and show which part
  is picked in the Layers list and by a soft outline round that part on the
  canvas. The *Other layers* switch could become *Fade other parts*, off to
  begin with.

### 2. Recolouring is one shape at a time

**Seen on the VM (picture 11).** One swatch click turned the cat's head oval
green and nothing else: the ears, body, legs and tail stayed orange. The round
cat's fur colour is on seven shapes across seven parts, so "make it grey" is
about fourteen clicks, with a detour into each part. This is likely the first
thing anyone does to a starter.

**What drawing tools do.** Sticker and avatar makers change a body colour
with one swatch. Canva offers "change all" when you recolour something whose
colour is used elsewhere. Paint has the fill bucket. The vector tools make
you select everything first, which is no better than the Studio.

- **Small fix:** after a colour change, when other shapes shared the old
  colour, offer one button under the swatches: *Change all 7 shapes this
  colour*. One undo step.
- **Bigger fix:** make the *In this critter* row the way to recolour: click
  one of its swatches with nothing picked and choose a new colour, and every
  shape in that colour changes. This turns the row into the critter's palette.

### 3. The keyboard stops answering after some clicks

**Seen on the VM, three ways.**

- Picked the head, clicked a swatch, pressed Ctrl+Z: nothing. Clicked the
  canvas, pressed Ctrl+Z: the colour went back.
- Clicked *Pins* at the top, pressed P (the key for Shapes or Pins): nothing.
- Started a blank critter, pressed ?: no shortcut sheet.

**Why (read from the code).** Shortcuts are only heard while the canvas has
the keyboard. A swatch, the Outline, Marking and Blush switches,
Walk / Sit / Nap and Shapes / Pins all take the keyboard when clicked, and a
blank start or a change of mode leaves it with nothing. Only the three cases
above were tried on the VM; the other switches should fail the same way. Undo straight after a colour change is
exactly when a beginner reaches for Ctrl+Z.

**What drawing tools do.** Shortcuts work wherever the last click was, unless
you are typing in a box.

- **Small fix:** the Studio window hears the keys itself, whatever was clicked
  last, and stands aside only while a text box is being typed in. A bug-sized
  change, with a test that presses Ctrl+Z after a swatch.

**Fixed, 12 December 2026** ([hstagg/critter-overlay#184](https://github.com/hstagg/critter-overlay/pull/184)), as the small fix says. Esc, Enter or a
click anywhere else ends the typing, so a click on a tool after naming the
critter no longer leaves the keys in the name box. Space and drag works from
anywhere too.

### 4. A part can't be moved, resized or turned as a whole

**Seen on the VM (picture 12).** A click picks one shape. The cat's head is
five shapes (the head, three stripes and the muzzle). With all five picked
there is a dashed box and no handles: they can be moved, mirrored, copied,
deleted and coloured together, but not resized or turned. "Make the head
bigger" means resizing five shapes one by one and putting them back in place.
Picking all five takes Ctrl+A, which is only on the shortcut sheet, or
dragging a box round them.

**What drawing tools do.** Canva, PowerPoint, Figma, Inkscape and Affinity
all put the same handles on several picked things as on one. Avatar makers go
further and treat a part as one thing with a size slider.

**Why the Studio does it.** There is no reason; the handles were built for
one shape and several were left for later.

- **Small fix:** handles on a multi-selection (corners resize keeping the
  shape, the round one turns), and clicking a part's row in Layers picks every
  shape in it, so "click Head, drag a corner" works.
- **Bigger fix:** a *Whole part / One shape* switch above the canvas, starting
  on Whole part for a starter and One shape for a blank start.

### 5. The handles are small and nothing reacts under the pointer

**Seen on the VM (picture 10), sizes read from the code.** The resize
handles are 6-pixel squares, drawn at 89% here, so about 5 pixels, and a
click counts within 7. The pointer does not change over a handle, and a shape
does not light up when the pointer is over it, so the only way to learn what
a handle does is to drag it.

**What drawing tools do.** Every one of them changes the pointer over a
handle (a two-headed arrow to resize, a curved one to turn). Canva and Figma
also outline whatever the pointer is over. Canva's handles are larger and
round, because its users are not designers.

- **Small fix:** handles of 10 pixels with a wider reach, the resize and turn
  pointers over them, and a thin outline on the shape under the pointer.

### 6. Esc twice closes the Studio

**Read from the code** (and listed on the shortcut sheet, picture 14). Esc
lets go of the shape; Esc again with nothing picked leaves the Studio. With
unsaved work it asks first, so nothing is lost, but with an untouched starter
the window simply vanishes. People tap Esc more than once by habit.

**What drawing tools do.** Esc lets go and cancels. It never closes the
drawing.

- **Small fix:** Esc only lets go. Leaving is the close button and *My critters*.

**Fixed, 12 December 2026** ([hstagg/critter-overlay#184](https://github.com/hstagg/critter-overlay/pull/184)). Esc lets go of the shape, closes a box and
skips the tips. It never leaves.

### 7. There is no way back to the starters

**Read from the code.** Having picked the wrong starter, the way to another
is out through *My critters* (and *Don't save* if anything was touched),
*Make a critter*, *Start building*, and the new card: three to five clicks
through another window.

- **Small fix:** while nothing has been changed, *My critters* at the top
  left is joined by *Starters*, which goes back to the Start page. Or the
  Start page is where *My critters* leads from an untouched starter.

### 8. On a small laptop, words are cut off and one section is hidden

**Seen on the VM (pictures 3, 8, 9).**

- The notes on empty parts are cut: "Without one: no ear fli...", "no nose
  t...". The full text is in the tooltip, but the cut-off words are the point
  of the row.
- "Closed eyes · auto...", "Far front leg · auto..." lose the word
  *automatic*.
- The *Guide* switch drops to a second row and sits over the top of the canvas.
- The hint along the bottom is cut: "...Ctrl and the wheel zoom. Pres..."
- With a shape picked, the colour panel fills the right column and *The whole
  critter* (Blush and the four eyes) is pushed out of sight below it
  (picture 9). A player who has picked a shape may never find the eye styles.

- **Small fixes:** two-line notes in the Layers rows (or shorter words: "No
  ear flicks without it"); a small icon for automatic rows with the word in
  the tooltip; the canvas switches as icons with tooltips at this width; the
  eye styles above the colour square, or their own tab.

### 9. The first-time tour is long, and its first tip sits on the hint card

**Seen on the VM (picture 2).** On a blank start the welcome tip and the
"Add a shape to draw the body" card overlap in the middle of the canvas,
and there are eight tips. Tours in the compared tools are three to five
steps; long ones get skipped, and Skip all here skips the useful ones too.

- **Small fix:** hold the hint card back until the tour is finished or
  skipped; cut the tour to the four tips that say something the screen does
  not (parts, pick a part then a shape, the preview, Save).
- **Or wait:** whether anyone reads it is a question for real players.

### 10. Small things

All low. None would stop anyone. **Fixed, 12 December 2026** ([hstagg/critter-overlay#184](https://github.com/hstagg/critter-overlay/pull/184)) where
marked; the others were left on purpose.

- **The zoom box says 100% after switching between Shapes and Pins** although
  the view has not changed (it said 150% before; pictures 9 and 13). Seen.
  *Fixed.*
- **The top bar jumps sideways** when "Not saved yet" appears: Shapes / Pins
  moves about 34 pixels. (A scripted click on Pins missed because of it.) Seen.
  *Fixed:* the note is written in the gap beside the name and takes no room
  of its own; "Changed since you saved" takes two lines there. (Found while
  fixing: with the window at its narrowest that longer note pushed the top
  bar 52 units past the window's edge. It no longer can.)
- **The name box at the top stays empty after a save** that named the critter
  "My critter", and a starter's own name ("Round cat") is not offered. Seen
  (picture 16). *Fixed:* the box shows the name it was kept under. A starter's
  name is still not offered: whether a critter should start out called "Round
  cat" is a choice for the starter set.
- **"Your Critter hasn't been saved yet"**: a stray capital C. Seen (picture 6).
  *Fixed*, and a name the player typed is no longer re-capitalised either.
- **The colour's code box is empty** ("#RRGGBB") until a colour is typed,
  instead of showing the picked shape's colour. Seen (picture 9). *Fixed.*
- **Enter does not press *Keep*** in the Save box. Read. *Fixed:* the box
  opens with the name ready to type, and Enter keeps it.
- **Ctrl+S always opens the Save box**, even for a critter already saved and
  named; drawing tools save at once the second time. Read. *Fixed:* Ctrl+S
  on a critter saved before saves at once; the *Save* button still opens the
  box.
- **Ctrl and plus or minus do not zoom** (Ctrl and the wheel, the buttons and
  0 for Fit do). Read. *Fixed:* Ctrl and plus or minus zoom, Ctrl+0 fits.
- **The "Saved" note covers the preview's buttons** for a few seconds
  (picture 16). Seen. *Left:* where a note sits belongs to the notes, which
  every screen shares, not to the Studio.
- **No right-click menu and no eyedropper.** Both are common, neither is
  missed much: the commands are already buttons above the canvas, and the *In
  this critter* row does the eyedropper's job. *Left:* not faults.
- **Bring forward and Send back are Page Up and Page Down** (Inkscape's
  keys). Canva, Figma and Affinity use Ctrl+] and Ctrl+[; they could be added
  as second keys. *Fixed:* both pairs work, and both are on the ? panel.

---

## Where the Studio differs from drawing tools for a good reason

Leave these alone.

- **No pencil, brush, eraser or fill bucket.** Someone coming from Paint will
  look for them. But a critter must be made of parts that can bend, and
  shapes are what keep a homemade critter looking like the cast. The Blob
  (five points to pull) and the Line cover freehand needs. The Start page and
  the first tip say "built from shapes" plainly.
- **Layers are named parts in a fixed order, grouped by pose.** Free layers
  would be more familiar and would break the rig. The plain names ("Front
  leg", "Far ear") are better than anything a layer list offers.
- **The outline's colour and width are fixed.** The same reason: it belongs.
- **A click drops a shape at a set size**, where Paint and the vector tools
  have you drag the shape out. Canva drops too. For someone who has never
  drawn, "click, there it is, now pull it into shape" is the easier start.
- **The tool goes back to Move after each shape.** Figma does the same. The
  next thing a beginner wants is to adjust what they just put down.
- **Pulling a corner changes the shape freely; Shift keeps it.** PowerPoint
  and the vector tools agree; Canva is the other way round. Free is right
  here: squashing an oval into a body is the main move.
- **Pins is a mode, not a tool.** It keeps joints out of the way of everyone
  who never needs them.
- **Snap is only to the ground and the middle**, and Symmetry mirrors a
  shape as it is drawn. Both are simpler than the alignment tools elsewhere,
  and enough.
- **One-letter tool keys** (V, E, R, T, D, H, S, B, L, I). V for Move is
  near-universal, and E and R match Inkscape. The rest are the Studio's own,
  which is fine: this audience clicks the rail.

---

## What should wait until real players have used it

- **Whether the tour is read**, and which tip people stop at (fault 9).
- **Starters or blank:** if nearly everyone starts from a starter, faults 1,
  2 and 4 matter even more and the blank-start polish matters less.
- **Seventeen starters** need scrolling on a small screen (picture 1). Too
  many, or a pleasure to browse? Watch which get picked.
- **Whether Pins is ever opened**, and whether anyone who opens it understands
  the dashed box.
- **Whether "Marking" is understood.** It is the one word in the colour panel
  that needs explaining, and the tooltip may be enough.
- **Whether people ask for a pencil.** If many do, the answer is a freehand
  line that becomes a Line or Blob shape, not a paint layer.
- **"Draw this pose"** and the whole idea that sitting and napping are made
  for you: nothing in other tools prepares anyone for it, so only watching
  will tell.
- **Pen and touch.** Everything was reviewed for a mouse.

---

## Job by job against the drawing tools

Conventions, not copies. "Simple" is Paint, Kid Pix-style paint programs,
sticker and avatar makers and Canva. "Vector" is Figma, Inkscape and Affinity
Designer; Procreate is the tablet one.

| Job | Simple tools | Vector tools and Procreate | The Studio | Verdict |
|---|---|---|---|---|
| Where tools sit | Paint: a strip along the top. Kids' paint: big buttons down the sides. Canva: a panel on the left. | A rail on the left (Figma's has moved to the bottom). | A rail on the left. | Matches. |
| Layers | Paint: a strip at the side, optional. Canva: behind *Position*. Avatar makers: tabs, one per part. | A list at the side, yours to name and order. | A list on the left of named parts, by pose. | Differs for a good reason. |
| Colour | A fixed row of swatches first, the full picker one step away. | A full picker, with the document's colours as swatches. | Three swatch rows, then the full picker, always open. | Matches the simple tools. |
| Add a shape | Paint: pick it, drag it out. Canva: click and it lands in the middle. Avatar makers: pick from a grid. | Pick it, drag it out. | Pick it, click, it lands at a set size; or one click on the hint card. | Canva's way, plus the card. Fine. |
| Pick and move | Click and drag. Paint: once you click away, the shape is paint and can't be picked again. | Click and drag; a box picks several. | Click and drag; a box or Shift picks several, within one part. | Matches. |
| Resize | Corners and sides. Canva's corners keep the shape. | Corners and sides; Shift keeps the shape; several things at once. | The same, for one shape only. | Fault 4, fault 5. |
| Turn | A handle on a stalk (Canva, PowerPoint, Paint's newest). | A stalk (Affinity, Procreate), the corners (Figma), or a second click (Inkscape). | A round handle on a stalk. | Matches the simple tools. |
| Order | Buttons or a right-click menu. | Ctrl+] and Ctrl+[ (Inkscape: Page Up and Down). | Two buttons above the canvas; Page Up and Down. | Fine. |
| Undo | Buttons at the top; Ctrl+Z. | Ctrl+Z; redo is Ctrl+Y in some, Ctrl+Shift+Z in others. Procreate: a two-finger tap. | Buttons at the top; all three keys. | Matches, but fault 3. |
| Zoom and pan | A slider at the bottom; Ctrl and the wheel. | Ctrl and the wheel; Space and drag; a fit key. | The same, with buttons at the bottom left. | Matches. |
| A first drawing | Canva and avatar makers: start from something finished. Paint: an empty page. | An empty page. | Starters, needed rows, hint cards, a tour. | Better than all of them. |
| Seeing the whole picture | Always. | Always, unless you step into a group. | Only the picked part at full strength. | Fault 1. |
| Changing a colour everywhere | Avatar makers: one swatch. Canva: *change all*. Paint: the bucket. | Select all the pieces first. | One shape at a time. | Fault 2. |

**How sure this table is.** It is drawn from how these tools work. The
following were checked on the day against the makers' own help pages: Canva's
corner and turn handles, its Ctrl+D and its Layers under *Position*; Figma's
turning from outside the corners, Shift for 15-degree steps and Shift to keep
the shape; Procreate's two- and three-finger undo and redo, its turn handle
above the box and its Uniform and Freeform resize; Tux Paint's shapes and its
undo and redo buttons; Inkscape's E and R keys and 15-degree step. Paint's
layers and its new turn handle were checked against press reports of its
updates, not Microsoft's pages. The rest is from knowing the tools and from
other people's shortcut lists, and was not confirmed on the makers' pages:
Paint turning a shape into paint once you click away, Canva's *change all*
and the size of its handles, the Ctrl+] keys, Figma going back to Move and
where its toolbar now sits, Kid Pix, and what sticker and avatar makers do
(described as the common pattern, not any one product). No fault above rests
on any single one of them.

---

## What was decided (12 December 2026)

The developer took the quick set and the starter set, in that order.

- **The quick set is built** ([hstagg/critter-overlay#184](https://github.com/hstagg/critter-overlay/pull/184)): faults 3 and 6 and the small things in 10,
  each with a headless test, and tried on the test VM with real key presses.
- **The starter set comes next, one design session at a time** with the
  developer (faults 1, 2, 4, 5 and 7), before any of it is built.
- **A rule for those sessions, in his words:** "We probably need to operate
  under the assumption that lots of people won't do the tour. People like me
  just skip past the tour, so it needs to be intuitive." So each design is
  judged as if every tip had been skipped: the screen itself has to show what
  to do, and "explain it in a tip" does not count as a fix.
- Fault 9 (the tour) and the list for real players still wait. Fault 8 is
  looked at again once faults 1 and 4 have settled what a Layers row shows.

## What to decide

This is the question as it was put, before the decision above. Three sizes,
in the order I would take them:

- **The quick set: faults 3, 6 and the small things in 10.** Each is small
  and none changes how the Studio looks. Fault 3 is the one a player would
  call a bug.
- **The starter set: faults 1, 2, 4 and 5, and 7.** These change how the
  canvas behaves, so each wants a design step first (a mock-up for 1 and 2,
  a try on the VM for 4 and 5). Together they are what makes "pick a starter
  and make it mine" feel like a drawing tool.
- **Wait for players: fault 9 and the list above.** Fault 8 sits between: its
  small fixes are safe now, but the Layers rows may change anyway if faults 1
  and 4 are taken.

None of it touches the files the 3.5.0 UI update changes, so it can go before,
alongside or after that work. The question for the developer: **which of
these, if any, and in which release?**

---

## The map: what the Studio has today

For reference. From the code as it is on `main`.

**The way in.** Settings, *My critters*, the first card: *Build from shapes*,
"No drawing app? Start here", *Start building* (picture 7).

**The Start page** (picture 1). *Start from a friend*: seventeen starters,
each a picture, a name and how it moves, the round cat marked as the easiest.
*Or start blank*: four body plans (Side-on, Faces you, Upright, Blob), each
saying how it moves and which parts you draw.

**The Builder** (pictures 8 and 9), left to right:

- **Top bar:** *My critters* (back), the name, a "Not saved yet" note,
  *Shapes / Pins*, undo, redo, help, *Save*, and minimise, maximise, close.
- **Layers:** parts grouped as Every pose, Walking, Sitting, Napping and
  Extras. A drawn part shows its shape count, an eye (hide) and a lock. A
  needed part with nothing drawn is a red dashed row; an optional one is grey
  and says what the critter can't do without it; one made for you says
  *automatic*; a pose made for you has *Draw this pose*.
- **Tool rail:** Move, then Oval, Rounded box, Triangle, Drop, Heart, Star,
  Blob, Line, Eye, then Pan.
- **Above the canvas:** the picked part and shape, then Bring forward, Send
  back, Mirror, Duplicate, Delete, and the switches Symmetry (on parts that
  face you), Snap, Other layers and Guide.
- **The canvas:** the frame with "Room for hats" above it, the ground line,
  the middle line, a faint kitten to draw over on a blank start, a grid from
  200%. Zoom 50% to 400%; minus, plus and Fit at the bottom left.
- **Colour:** *From the critters* (sixteen swatches), *In this critter*,
  *Used lately*, the colour square, the hue strip and a code box; *Outline*
  and *Marking* switches for the picked shapes; for the whole critter, *Blush*
  and four eye styles (Big, Round, Dot, Lash).
- **How it moves:** the live preview with Walk, Sit, Nap; Blink, Look around,
  Swish tail; and *More moves*.

**On the canvas.** A click picks a shape (and its part, if it was on
another). Shift-click adds or drops one. A drag on empty canvas picks by box.
A drag moves. One picked shape has eight resize handles, a turn handle, a
corner-roundness dot on boxes and triangles, and a dot on each point of a
blob or line. Arrows nudge by 1, with Shift by 10.

**Pins mode** (picture 13). The joints as labelled dots; the list on the left
says *Suggested* or *Moved*; a dragged pin stays inside a dashed box; *Put
every pin back* undoes it.

**Dialogs.** The shortcut sheet (picture 14); Save with parts missing
(picture 4); Save (picture 15); the unsaved-work prompt with *Stay here*,
*Don't save* and *Save and go back* (picture 6), also shown before the app
quits or updates.

**First-time help.** An eight-tip tour with *Skip all* on each (picture 2); a
hint card on every empty part (picture 3); a tooltip on every button.

**Every key** (picture 14).

| Group | Keys |
|---|---|
| Tools | V Move; E Oval; R Rounded box; T Triangle; D Drop; H Heart; S Star; B Blob; L Line; I Eye |
| Changing shapes | Ctrl+Z undo; Ctrl+Y or Ctrl+Shift+Z redo; Ctrl+D duplicate; Del or Backspace delete; Ctrl+C, Ctrl+V copy and paste (onto any part); Ctrl+A every shape in the part; M mirror; Page Up, Page Down forward and back; arrows nudge (Shift: by 10); Shift while resizing keeps the shape; Shift while turning steps by 15 degrees |
| Looking around | Space and drag, or the middle button, to move the view; the wheel scrolls (Shift: sideways); Ctrl and the wheel zoom; 0 fits; P Shapes or Pins; Ctrl+S Save; ? or F1 the sheet; Esc lets go, and again leaves |

---

## The pictures

| No. | File | What it shows |
|---|---|---|
| all | `review/00-all-pictures.png` | Every picture on one sheet, numbered |
| 1 | `review/01-start-page.png` | The Start page |
| 2 | `review/02-blank-first-tip.png` | A blank start: the first tip over the hint card |
| 3 | `review/03-blank-hint-card.png` | A blank start, tips skipped: needed rows, the hint card, the faint kitten |
| 4 | `review/04-save-parts-missing.png` | Save pressed with parts missing |
| 5 | `review/05-first-shape.png` | The first shape, put down by the hint card |
| 6 | `review/06-unsaved-prompt.png` | Closing with unsaved work that can't be saved yet |
| 7 | `review/07-way-in.png` | The way in, on My critters |
| 8 | `review/08-starter-opens.png` | The round cat as it opens: the body solid, the rest faint |
| 9 | `review/09-shape-picked.png` | One shape picked: handles, the colour panel |
| 10 | `review/10-handles-close-up.png` | The handles, three times life size |
| 11 | `review/11-one-shape-recoloured.png` | One swatch click: a green head on an orange cat |
| 12 | `review/12-whole-part-picked.png` | All five head shapes picked: a box and no handles |
| 13 | `review/13-pins.png` | Pins mode |
| 14 | `review/14-shortcuts.png` | The shortcut sheet |
| 15 | `review/15-save-dialog.png` | Save |
| 16 | `review/16-saved-on-desk.png` | Saved: the cat on the desk and the note |
