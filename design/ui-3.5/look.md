# UI 3.5: the look, round 1

Step 3 of the UI update, on layout C. **Not approved yet:** these are the
first options for the developer to react to. The approved look and its
written spec will replace this file.

The design skill's read of the job: a redesign that keeps the brand. The
app already has its own look (lilac surfaces, one violet accent, Fredoka and
Nunito, critters outlined in warm brown), and players, the trailer and the
store pictures know it. So round 1 offers changes of **colour, size and
outline only**, the things `gui/theme.gd` and `gui/controls.gd` hold, and no
new kinds of control. That also keeps layout C's date possible.

## The pictures

| No. | File | Shows |
|---|---|---|
| 11 | `look/11-looks.png` | Home in layout C, three ways: L1 as today, L2 calmer, L3 warmer |
| 12 | `look/12-critter-page.png` | The Collection and one critter's page, in L2 |
| 13 | `look/13-settings-lock-window.png` | Settings (Desk; Codes and packs), the lock chip, and the window with and without rounded corners and a shadow |

`look.py` draws them. Unlike the layout pictures they are drawn afresh, not
over screenshots; only the critters and the app's icon are cut from the
tour's pictures. Some art is a stand-in: every "not yet met" card shows the
rabbit's shadow, and the Calico kitten shows the plain kitten.

## What is wrong with today's look

From the 27 tour pictures (pictures 1 and 2):

1. **The words are small.** Descriptions are about 10 px and the group
   labels about 9 px, in lilac-grey on lilac.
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

## The three looks (picture 11)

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

The dark theme takes the same rules. It is drawn in round 2, for the look
that is picked.

## The lock (picture 13, S3)

As proposed in `layouts.md` section 7, drawn in L2: one quiet purple chip
with a small padlock and "Full edition"; the card stays bright; its button
reads "See what it does".

## Rounded corners and a shadow (picture 13, S4)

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

## The choice

Not yet made.

| | |
|---|---|
| Look picked | |
| Changes asked for | |
| Lock | |
| Rounded corners and shadow | |
