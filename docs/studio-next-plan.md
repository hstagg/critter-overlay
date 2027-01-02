# The Critter Studio, next: a plan (31 December 2026)

**Plan only.** Nothing in the game has changed and nothing here is agreed until the developer has chosen a direction (section 5). The mock-up that goes with this plan is a page kept outside the repository.

The question: the app's own animals have been redrawn as solid bodies that turn through the round and ease from one pose to another (`docs/movement-in-game-plan.md`). What would it take for a critter made in the Studio to be as good?

## 1. How this was looked at

- Every way of making one was opened in the 3.7 build on the test machine and photographed: 29 screens, the free edition and the blank start included.
- Ten critters were recorded in the same build at one size, sitting, walking, turning and lying down: three redrawn ones and seven homemade ones made each way.
- AI critics who knew nothing of the project looked at the pictures: one at the results, two (in separate runs) at the making. An AI judge then saw only their findings.
- **No real person has been asked.** Two AI readers agreeing is weak evidence. What is measured below is marked so.

## 2. What was found, worst first

### Making one

| # | Finding | Where | Kind |
|---|---|---|---|
| 1 | A colour changes one shape. Nothing visible recolours the whole coat | `gui/studio/style_panel.gd` | Fault |
| 2 | A starter opens faded, with only the chosen part in colour | `gui/studio/canvas.gd`, `layers_panel.gd` | Fault; PR 309 mends the opening |
| 3 | It opens as a drawing program: about 15 layer rows, 10 tools, two rows of buttons | `gui/studio/studio_window.gd` | Mostly fault; ask a person |
| 4 | No visible way to add coat patches or bend a tail | the same | Fault |
| 5 | A kept picture lands in a list. Nothing leads to the desktop, and the nearest button costs 30 berries | `gui/my_critters.gd` | Fault |
| 6 | Nothing says how a template reaches a tablet and comes back | `gui/kit_screen.gd` | Fault; ask whether anyone wants it |
| 7 | "With the background taken out" does not say the app does it | `gui/my_critters.gd` | Fault |
| 8 | No plain grey among the ready colours | `gui/studio/style_panel.gd` | Fault |
| 9 | Keep is at the foot of long pages of options | `gui/kit_screen.gd`, `gui/frames_screen.gd` | Fault |
| 10 | A blank start greets you with red labels | `gui/studio/layers_panel.gd` | Fault |
| 11 | Eye choices are dark on dark; words such as Pins, Snap, sprite sheet | several | Small |

What delights, and stays: the starter animals, the live moving preview, "Send it to my desk now", trying on a hat, honest wording ("Only walk is needed").

### The result

The app's redrawn animals count as 5. An AI critic's scores: drawn in parts 4 at rest, a shape chick 3, a picture 1.5 to 2.5, a shape cat 2, pixel frames 2. All of them fall to about 1 to 1.5 in a turn.

1. **Poses are swapped, not travelled between.** Measured as the biggest change of outline from one picture to the next in a turn: the redrawn kitten 0.33, the duckling 0.28; homemade ones 0.6 to 0.9. They flip in one picture. `critter.gd` sets `facing` at once when it has stopped, and the rigs show one body or another.
2. **A blink smears.** Open eyes are squashed to 8% of their height (`critter.gd`, `eyes.scale`), and come out as a hairline across the face. A plain fault.
3. The head stays full-face on a side-on body. For a flat drawing this is partly taste.
4. There is little weight: no dip before setting off, no settle.
5. A single picture comes in at about two thirds of the others' size, and naps standing with its eyes open (`critters/still.gd` only squashes it to 86%).
6. The ready-made shapes are plainer than the new animals: heavy outline, small eyes, small ears. Taste.

So what separates a good drawing from the app's own animals is movement, not drawing.

## 3. Three directions

### A. Players recolour the app's own animals

Pick a redrawn animal, colour each part, switch markings on and off. It moves as well as the app's own because it is one.

- **How.** The drawn critters are already pictures of numbers with a table of colours (`critters/drawn.gdshader`), and `drawn.gd` `dyed()` already changes a garment's colour in that table. Each animal is exported once more from its saved drawings with every part its own colour, and the table is filled in from the player's choice. Markings thought of beforehand are parts that can be switched off.
- **Tried.** The kitten was drawn once with six parts kept apart (218 pictures) and is recoloured live in the mock-up. It holds up in every pose tried: sitting, walking, turning, lying down.
- **One-sided markings.** A critter that walks the other way is its picture mirrored, so an eye patch jumped to the other eye at the end of a turn. Markings on one side are drawn for both ways round (the kit's `Look(handed=True)` does the same for the versions that need it). The mock-up does this.
- **Costs.** One export per animal, no redrawing. **Not measured:** how much the download grows. A table holds 256 colours, and blended edges between parts use them up.
- **Cannot.** Change a shape. It is recolouring, not making one up, and should be named so.

### B. Whatever you bring comes alive

Pictures, drawings and shape animals keep their look. They squeeze narrow through a turn and swap at the narrowest point, ease into a sit or a lie-down, and pictures hop in place of rocking on stiff legs.

- **How.** `critters/still.gd` and the rigs in `critters/kit/`. No new art and no download. Critters already made improve as well.
- **Tried.** Sketched outside the game from the game's own recordings. An AI critic found the hop lively, and the squeeze through a turn better than a jump but odd on a drawn face: it is a compromise, not a cure. Measured, the swap in the middle of the squeeze still changes the outline by about 0.65 in one picture, as much as today's flip: the squeeze leads the eye into it and out of it. The sketches for C never change by more than 0.18.
- **Cannot.** Truly turn a head. The promise is "alive", not "equal".

### C. Build on a real body

Ears, muzzle, tail and proportions changed within safe limits on the kitten's solid body, and the pictures drawn on the player's PC once and kept.

- **Tried.** Three other animals from the approved kitten's moves: 7 clips each (sitting, getting up, setting off, walking, stopping, turning, sitting down), 139 pictures, nothing mended by hand. The heads turn and the walk is steady. The faults found show the risk: a long tail pokes up behind the head in a turn, a tail bent sharply looks broken, and a puppy first came out with a cat's whiskers. It says nothing yet about extreme settings, the other moves, birds or clothes.
- **Costs, measured.** On one core of a laptop: about 0.7 seconds a picture at full size (five poses, and most of that is still Python). The everyday moves are 687 pictures, so about 8 minutes by multiplication; a first set to stand, walk, turn and sit is 199, about 2 and a half. The kitten's whole pack is 9.3 MB; one colouring without scenes is a guess at 3 to 5 MB.
- **Needs.** The kit's `solve` and `colour` rewritten in C++. That is a change to the native layer, which CLAUDE.md says to discuss first. On the processor, not a shader: a player's PC without a proper graphics card must draw the same thing.
- **Risk.** The app's animals look right because every move was looked at and sent back several times. Nobody sees a player's mix before they do. So: few sliders with safe ends, found by running every corner of them through the kit's own checks, one body first (the cat), hats before other clothes.
- **Sharing** sends the recipe, not the pictures.

### Not pursued

- **Working out a solid body from one picture.** Nothing in the kit can do it, and a wrong guess at somebody's own pet is worse than a flat one.
- **Redrawing the 17 starters by hand first.** It improves standing still, and movement is the larger gap. The options in PR 217 stay useful for later.
- **Generating pictures with an AI service.** A new dependency, a cost for each critter, and a player's photos would leave their PC.

## 4. The order I would choose

**Mend the faults, then A, then B, with C as a timed trial on the side.** A is the only one that meets "equally good" by construction, and it answers the worst complaint about making. It would be wrong if real players mostly arrive with a picture in hand (then B first), or if the export makes the download much larger.

Each step is its own change, and stands on its own.

| Step | Files, and why | How it is checked |
|---|---|---|
| 0. Five people make a critter without help | None | What they do, not what they say. It settles findings 3 and 6 and the A or B question |
| 1. The blink | `critters/critter.gd` or `critters/kit/*.gd`: closed eyes drawn as a small lid when a kit has none. First find why the squash smears sideways | A test that a blink never widens the eyes; recordings of each kind |
| 2. The right size | `critters/still.gd`: size by what is visible, not by the picture's box. **Critters already made would grow**, so only new ones, or a note | A test: a picture and the kitten within 10% in height at Normal |
| 3. A picture's finish | `gui/importer.gd`, `gui/my_critters.gd`: "Put it on my desk", using `main.spawn_homemade`, which is free. Name on the same page. The five settings behind "More" | `my_critters_test.gd`; the settings tour |
| 4. Whole-coat colour, full colour, plain greys | `gui/studio/style_panel.gd`, `canvas.gd`, `layers_panel.gd`: PR 309's change is made again here, and that PR closed | `studio_test.gd`: one choice changes every coat shape, and Undo is one step |
| 5. A: measure one animal | `design/studio/kit_export.py`: the kitten with parts kept apart. Stop here if the pack grows by more than a third | Pack size; the default colours match today's pack |
| 6. A: in the game | `critters/drawn.gd` (a table from a recipe), `customs.gd` (a new kind, `ours`: species, colours, markings), a new `gui/make_yours.gd`. An older version must pass over the new kind | `drawn_test.gd`, `customs_test.gd` with saves from the last release; frame time on the test machine; the Admin page's button and audit row |
| 7. A: the other animals, one at a time | Exports only | As 5 for each |
| 8. B: turn, lie down, set off, hop | `critters/still.gd`, `critters/kit/side.gd`, `front.gd`, `upright.gd`, `blob.gd` | The outline measure in section 2, for sitting, lying down and setting off: no change above 0.35. A flat picture's turn cannot meet that, so it is judged by eye, by the developer, before it is built for every kind. A drawing in parts may do better by sliding the head across on its own: try that first |
| C, on the side | One pose of `solve` rewritten as a stand-alone program, outside the game | Same picture as the kit's, and the time. Under 0.1 seconds a picture, or it stops |

`critters/critter.gd`, `drawn.gd`, `customs.gd`' save format and the kit's files are shared with the movement work, so steps 1, 5, 6 and 8 wait until 3.7 is out, or are agreed with whoever holds them.

**Risks across all of it.** Critters already made must look the same or better, and none may be lost. A free player's three must still open. The new `ours` kind changes what is saved about homemade critters, so that format is agreed before step 6. What is free is held in `customs.gd` and `docs/editions-plan.md`, and both change together.

## 5. To decide

1. **Which direction first?** A (my pick), or B. C is not offered first, because its time is not known.
2. **What must a homemade critter do to feel like one of the app's own?** My pick: ease between poses (a flat picture's turn stays a trick), show weight, have a living face, and be the right size. The stricter answer adds a head that truly turns, which rules out pictures and flat drawings.
3. **What stays free?** My pick: pictures and three critters as now, plus one coat colour on one animal. The other: all of A free within the three, and the full edition sells more critters, drawings, animations and shapes.
4. **Are the new screens the right way to go?** The mock-up shows five beside today's: choosing, colouring, a picture, a drawing, and the ending. The drawing window stays, one tap away, for people who want to change shapes.
