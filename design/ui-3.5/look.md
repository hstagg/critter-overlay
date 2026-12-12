# UI 3.5: the look

Step 6 of the UI update, on layout C as built. **Picked on 12 December:
Dusk with lights,** and a fresh install starts in the dark theme. The light
theme that follows it (pictures 27 to 30) is in front of the developer.
Round 1 (light) is kept below for the record.

## Round 2: dark first (pictures 23 to 26)

The developer's answer to round 1 was not a pick. Round 1 was drawn in the
light theme, and this is an app people run dark: he asked to be shown the
dark theme and to have the design decisions made there, with purple as the
colour and the critters as the subject. So the order is turned round. The
dark theme is designed first, and the light theme follows from it.

| No. | File | Shows |
|---|---|---|
| 23 | `look/23-dark-home.png` | Home three ways: today's dark theme (a real picture), Dusk, Midnight |
| 24 | `look/24-dark-collection.png` | The Collection in Dusk, Dusk with lights, and Midnight |
| 25 | `look/25-dark-critter-page.png` | One critter's page in Dusk and Midnight |
| 26 | `look/26-dark-settings-lock.png` | Settings (Desk) in both, and the lock chip and buttons in both |
| 27 | `look/27-pick-home.png` | Home in the look picked, beside its light theme |
| 28 | `look/28-pick-collection.png` | The Collection, dark and light |
| 29 | `look/29-pick-critter-page.png` | One critter's page, dark and light |
| 30 | `look/30-pick-settings-lock.png` | Settings (App) with the Theme row, and the lock, dark and light |

`look_dark.py` draws them, on the pages as steps 3 to 5 built them. The
"today" window is a picture from the settings tour of `main` in the dark
theme, on the test VM. The critters are the press kit's pictures
(`site/press/media/art`); the kitten asleep is cut from the tour's picture.
The script checks every pair of colours it uses for contrast and stops if
words would be hard to read.

### What is wrong with today's dark theme

From the dark tour (31 pictures):

1. **There is hardly any purple.** The window is nearly black; the only
   purple is the progress bar and the switches.
2. **The critters stand on mud.** Each critter's own pastel is mixed more
   than halfway to the dark ground, which leaves a grey-brown tile.
3. **A critter not yet met nearly vanishes:** a near-black shadow on a
   near-black tile, with its name in dim grey. A new player's Collection
   looks empty.
4. The six faults of the light theme (below) hold here too: small words,
   an outline round everything, a small capital label over every group, the
   selected row the heaviest thing on the screen.

### The looks

Both keep the fonts, the chunky purple button, the rarity colours and the
layout. Both take round 1's calmer rules: words about a fifth bigger (wrong:
see "A correction" below), groups as soft panels with no outline, one quiet heading per group, the selected
row a soft fill, and Home without the two boxes that repeat the status card.
Both show the critters that are out as small faces in the status card, so a
critter is on every page. They differ in where the purple goes.

- **Dusk: the purple is in the surfaces.** The whole window is a deep
  purple that is plainly not black. Every critter stands on one lilac tile,
  the same lilac on every page; a critter not yet met is a lighter shadow on
  a dark plum tile, so it can be seen. The softer of the two, and the
  closest to the lilac app the trailer and store pictures show.
- **Midnight: the purple is the light.** The window is nearly black. A
  critter that has been met stands in a purple light; one not yet met is in
  the dark, and meeting it turns its light on. More contrast, more like a
  game, further from today's lilac.
- **Dusk with lights** (picture 24, middle): the two mixed, Dusk's window
  with Midnight's light behind each critter.

**Recommended: Dusk.** It is the one that answers "purple" at a glance. And
a flat lilac tile shows a critter of any colour: a homemade critter can be
drawn dark, and it would sink into the dark edges of Midnight's light. Dusk
keeps Midnight's best idea in its own way: the tile is dark until the
critter is met, then lilac.

### What each would take

Colours are one table (`Palette.DARK`). The tile is one function
(`Palette.species_tint`): one lilac for Dusk, a round gradient for the
lights, which would be measured on the test VM before it is kept. The sizes
and the outlines are `gui/theme.gd` and `gui/controls.gd`. Home loses two
boxes and the status card gains the faces. No new kind of control in either.

### The light theme (pictures 27 to 30)

Drawn once the dark look was picked, by the same rules with the lights up.
The window is lilac, the panels nearly white, and a critter that has been
met stands in the same purple light, softer. One not yet met is a pale
shadow on a pale tile: no light, as in the dark theme. Same fonts, same
purple button, same places and sizes. Rarity keeps its colours, with the
darker inks the light theme already has so the words read on white.

The player switches in Settings, App, Theme, which is already there: Match
Windows, Light, Dark. Its line of help changes to say the app starts dark.
The colours are the `light` table in `look_dark.py`.

### A fresh install starts dark

**Yes** (12 December). The theme setting starts at "dark" in place of
"system". It is a one-word change to `DEFAULTS` in `settings.gd` and
reaches fresh installs only: a player who already has the app has a choice
saved and keeps it. Light and Match Windows stay one click away.

### One thing to prove in the build

The case against the lights was a dark homemade critter sinking into the
dark edge of its light. The light is brightest where the critter stands, so
it should hold; the build shows a dark homemade critter in its light on the
test VM, in both themes, before the look is called done.

### A correction: the words were not small

Round 1 said the app's descriptions were about 10 px and its group labels
about 9 px, and both rounds promised words "about a fifth bigger". That
was measured off pictures that had been shrunk to fit a board, and it was
wrong. In the app a row's title is 15 px and its description 13 px, which
is what the mock-ups drew: the same sentence is 313 px wide in a real
picture and about 305 px in the mock-up at the same scale. So the build
leaves the size of the words alone. What does change is the group
heading: 13 px small capitals in lilac become about 17 px in plain words,
in the ink colour. The notes "Small words" and "Bigger words" on pictures
11 and 23 overstate it; the pictures themselves are right.

### Rounded corners and a shadow

Drawn on every new window here, as in round 1, and still a separate choice
(see below).

### The choice

| | |
|---|---|
| Look picked | **Dusk with lights** (12 December) |
| Built | Yes, 12 December: see "What step 6 changed" in `build-plan.md` |
| Changes asked for | None |
| Fresh installs start dark | **Yes.** The player can switch to Light (or Match Windows) in Settings |
| Light theme (pictures 27 to 30) | Shown, not yet answered |
| Lock (pictures 26 and 30) | Not yet answered |
| Rounded corners and shadow | Not yet answered; left until after the look |

## Round 1: light (pictures 11 to 13)

Not picked: superseded by round 2. Its read of the job still holds: a
redesign that keeps the brand. The app already has its own look (lilac
surfaces, one violet accent, Fredoka and Nunito, critters outlined in warm
brown), and players, the trailer and the store pictures know it. So both
rounds offer changes of **colour, size and outline only**, the things
`gui/theme.gd` and `gui/controls.gd` hold, and no new kinds of control.

### The pictures

| No. | File | Shows |
|---|---|---|
| 11 | `look/11-looks.png` | Home in layout C, three ways: L1 as today, L2 calmer, L3 warmer |
| 12 | `look/12-critter-page.png` | The Collection and one critter's page, in L2 |
| 13 | `look/13-settings-lock-window.png` | Settings (Desk; Codes and packs), the lock chip, and the window with and without rounded corners and a shadow |

`look.py` draws them. Unlike the layout pictures they are drawn afresh, not
over screenshots; only the critters and the app's icon are cut from the
tour's pictures. Some art is a stand-in: every "not yet met" card shows the
rabbit's shadow, and the Calico kitten shows the plain kitten.

### What is wrong with today's look

From the 27 tour pictures (pictures 1 and 2):

1. **The words are small.** Descriptions are about 10 px and the group
   labels about 9 px, in lilac-grey on lilac. (Wrong, measured off shrunken
   pictures: they are 13 px. See "A correction" in round 2.)
2. **Boxes inside boxes.** A lilac window holds a lilac page that holds
   white cards with outlines, some holding a panel of their own. Everything
   is outlined, so nothing stands out.
3. **A small capital label over every group** ("EVERYONE", "CHOOSE A
   CRITTER", "LIVING WORLD"...), ten or more on a long page.
4. **The selected row in the sidebar is the heaviest thing on the screen:**
   a white box with a dark outline.
5. **The same facts twice on Home** (focus time and critters out are on the
   status card beside it).
6. **The window is a square with no shadow,** so it looks pasted onto the
   desktop.

What is right and stays: the colours, the two fonts, the chunky purple
button, the critters on their own tinted tiles, the rarity colours and
shapes.

### The three looks (picture 11)

- **L1, as today.** Layout C in today's colours and sizes. No look work.
- **L2, calmer.** Words about a fifth bigger. Groups become soft panels
  with no outline; only things you pick up (a critter, a Shop item, the
  status card) stay white cards. One quiet heading per group instead of
  the small capitals. The selected row is a soft fill. Home drops the two
  boxes that repeat the status card and gives the room to the desk. Same
  colours, buttons and fonts.
- **L3, warmer.** L2's rules on the cream the critters are drawn on, with
  violet kept for buttons and links. It ties the window to the art, but it
  changes the app's colour, which the trailer, the store pictures and the
  website show today.

**Recommended: L2.** It fixes the six faults without changing what the app
looks like from across the room. L3 is the one to pick only if the lilac
itself is what he wants to leave behind; it would mean new store pictures.

Round 2 turned this round's plan (dark drawn second) the other way.

### The lock (picture 13, S3)

As proposed in `layouts.md` section 7, drawn in L2: one quiet purple chip
with a small padlock and "Full edition"; the card stays bright; its button
reads "See what it does".

### Rounded corners and a shadow (picture 13, S4)

Offered, not assumed. This one is not only paint. The Settings and Studio
windows draw their own frame, so Windows gives them square corners and no
shadow. There are two ways to change that:

- **Ask Windows to round the window** (Windows 11 does it, with its own
  shadow). A small call in the native layer, which is a discuss-first item,
  and it does nothing on Windows 10.
- **Make the window see-through at its edges and draw the corners and
  shadow ourselves.** Works everywhere, but it changes how the window is
  shown and painted, which is where the dead grey box and the black box
  faults came from.

Recommendation: decide it apart from the look, try the first way on the
test VM after the layout has landed, and leave it out of 3.5.0 if it is not
clean. Pictures 11 to 13 show L2 and L3 with rounded corners; without them
everything else is the same.
