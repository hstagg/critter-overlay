# UI 3.5: the faults and three layouts

Step 2 of the UI update. `map.md` lists what the game has. This ranks what is
wrong with where things live today, and offers three ways to put it right.
The developer picks one; the choice and the reasons go at the end.

None of this is the final look. The pictures are today's screenshots with the
changed parts drawn over them, so they show **where things live**, not how
they will be drawn. The look is step 3, on the layout that is picked.

## The pictures

Numbered so they can be pointed at by voice ("picture 8, C2").

| No. | File | Shows |
|---|---|---|
| 1 | `today/1-pages.png` | Today: the window's nine pages |
| 2 | `today/2-pages-lower.png` | Today: further down each page |
| 3 | `today/3-around-the-window.png` | Today: tray panel, notes, report windows, welcome, Critter Studio |
| 4 | `layouts/4-one-kitten-four-pages.png` | Today: the same ten critters listed on four pages |
| 5 | `layouts/5-sidebars.png` | The sidebar today and in each candidate |
| 6 | `layouts/6-layout-a.png` | Layout A: Tidy |
| 7 | `layouts/7-layout-b.png` | Layout B: Two shelves |
| 8 | `layouts/8-layout-c.png` | Layout C: One page per critter |
| 9 | `layouts/9-clicks.png` | Clicks for the common tasks, today and in each candidate |
| 10 | `layouts/10-locks.png` | How a lock looks, for 3.6.0 |

`today.py` and `layouts.py` make them from the settings tour's pictures.

---

## 1. Today's faults, ranked

Ranked by how often the fault is met and by how many players. Each was
checked against the code, not only the pictures.

1. **The best place goes to the rarest things.** The sidebar runs Home,
   Critters, My critters, Focus, World, Sound, Collection, Shop, System. The
   two pages opened daily, Collection and Shop, are seventh and eighth. Above
   them sit Focus, World and Sound, which are set once. (Pictures 1 and 5.)
2. **One kind of critter lives on four pages, and the obvious place to click
   does nothing.** The kitten's settings are on Critters, its progress on
   Collection, its clothes in the Shop and its sound on Sound: four lists of
   the same ten critters. The Collection's cards, the list a player would
   click first, cannot be clicked. A kind's Rare and Epic versions are each a
   named critter, but the Collection shows them as three small marks: their
   names and pictures appear only in notes. Homemade critters already do it
   the better way, one list and then one page each. (Picture 4.)
3. **Berries have no steady place.** The count is a bare "55" beside the
   Shop's row, with no word. The next gift shows only in the tray panel, and
   there the berry count shows only when no gift is counting down. The
   tray's chip beside Spawn is the price, but reads like a balance.
4. **What 3.6.0 brings has nowhere to go.** Every lock will carry a "Get the
   full edition" button, and nothing says where it leads. The code box, the
   first thing an itch buyer needs, is the fifth section of System. And the
   sidebar is full: a tenth page means smaller rows for every page.
5. **Changing into something you own means hunting.** The Shop lists 88
   tiles, dearest first, with no way to see only what you own.
6. **System is one long drawer of eleven sections.** Updates is the ninth,
   and nothing in the sidebar shows that an update is waiting. One row only
   points at another page.
7. **The same thing twice.** Focus time, critters out and the next arrival
   are on the sidebar's card and again on Home. Spawn now and Pause are in
   the sidebar and again on Home. The per-kind sound switch is on Critters
   and again on Sound.
8. **Names that do not say what is inside.** The tray calls the whole window
   "Settings", though most of it is the game. "Focus" holds how many critters
   come and how often. "World" holds rarity, notes and which screen.
   "Critters" and "My critters" are two unlike pages with near-identical
   names.
9. **Rarity is explained nowhere and set in three places** (Home shows luck
   and Rare Hour; World sets rarity, notes and Rare Hour; Critters mentions
   it under Trail).

What is **not** a fault: depth. Almost everything is one to three clicks
away already (picture 9). The trouble is order, splitting and room, not
distance.

---

## 2. In every candidate

Six fixes cost little, move nothing a player has learned, and are in all
three candidates:

- **The sidebar's card gains berries and the next gift** (fault 3). The bare
  number beside Shop goes.
- **The Shop gets a "Mine" filter** (fault 5).
- **The Collection's cards open the critter** (fault 2): its settings in A
  and B, its own page in C.
- **Sound loses its second copy of the per-critter grid** (fault 7). The
  switch and the play button stay on the critter.
- **The tray panel shows berries beside the gift countdown**, and its Spawn
  chip says "costs" (fault 3).
- **Edition and codes get one place** (fault 4), named the same in all
  three: the edition line, the "Get the full edition" button, the code box
  and the packs. Where it sits differs.

---

## 3. The candidates

### A. Tidy (picture 6)

Today's layout with only the clear faults fixed. This is the candidate to
measure the other two against.

- **Same nine pages, same names, same contents.**
- **The sidebar is re-ordered:** Home, Collection, Shop, Critters, My
  critters, then a small "Settings" heading, then Focus, World, Sound,
  System. Why: daily pages first (fault 1).
- **System is put in order:** Edition and codes first, Updates second, then
  startup and shortcuts, and the rest. The row that only points at My
  critters goes. Why: faults 4 and 6.

For it: the least change for someone who knows the app; the smallest build.
Against: the sidebar is still full, so the next page has nowhere to go, and
"after this, things are only added" cannot hold. System is still one long
page. A kind of critter is still on three pages.

### B. Two shelves (picture 7)

The sidebar keeps the game. The settings go behind one row.

- **The sidebar is Home, Collection, Shop, Critters, My critters,** and at
  the foot, above Spawn and Pause, one **Settings** row. Why: faults 1 and
  4. There is room for three or four more pages.
- **Settings is one page with tabs: Desk, World, Sound, App, Edition and
  codes.** Each of the first four is today's page with its contents
  unchanged: Desk is today's Focus, App is today's System. Why: faults 6 and
  8. Desk is first because its sliders (how many, how often) are the
  settings changed most.
- **Edition and codes is a tab, not a row in the sidebar,** so nothing sells
  at the player all day. Every lock's button and the Shop's "Have a code?"
  lead there.

For it: five of the nine pages stay pages in the list, with their names and
contents; the list at last says what the game is; room to grow; 3.6.0 gets its place. Against: Focus, World, Sound and
System are one click deeper (mute goes from 2 clicks to 3). A kind of
critter is still on three pages. Two names change (Focus to Desk, System to
App).

### C. One page per critter (picture 8)

B, plus the one merge the map argues for.

- **Critters joins the Collection.** The Collection is the list of
  critters; clicking one opens its page: its versions, each with a picture
  and a name once met; its bond; what it is wearing, with a button into the
  Shop; and today's settings card from the Critters page, unchanged. Why:
  fault 2, and half of fault 9, since a version you can see and name needs
  less explaining.
- **The sidebar is Home, Collection, My critters, Shop, and Settings.**
- **Size and Opacity,** which sat above the picker on Critters and apply to
  every critter, move to the top of Settings, Desk.
- **Everything else as B.**

For it: one list of critters instead of four; the only candidate where a
player can see the versions they are collecting; a full-only kind in 3.6.0
opens the same page and explains itself there, which is the editions plan's
lock rule with no extra screen; a new kind adds one card and nothing else.
Against: the biggest change for someone who knows today's app (a whole page
goes); the biggest build; it rewrites the Collection in the same weeks the
3.6.0 work puts locks on it.

---

## 4. Side by side

**Which faults each one fixes**

| Fault | A | B | C |
|---|---|---|---|
| 1. Best place to the rarest things | Fixed | Fixed | Fixed |
| 2. One kind on four pages | Three pages; cards open Critters | Three pages; cards open Critters | Fixed |
| 3. Berries have no place | Fixed | Fixed | Fixed |
| 4. Nowhere for 3.6.0's things | A section at the top of System; no room for a new page | Fixed | Fixed |
| 5. Hunting for what you own | Fixed | Fixed | Fixed |
| 6. System is a drawer | Re-ordered, still one page | Split in two tabs | Split in two tabs |
| 7. The same thing twice | Sound's grid goes | Sound's grid goes | Sound's grid and the second list of critters go |
| 8. Names | No | Settings is settings; Desk and App say what they hold | As B, and one "Critters" name fewer |
| 9. Rarity unexplained | No | No | Versions are shown and named |

Faults 7 (Home repeating the sidebar's card) and 9 (the words about rarity)
are mostly for step 3: they are about what a page says, not where it lives.

**Clicks** are in picture 9. They hardly change in any of the three, because
nothing was deep to begin with. B and C cost one more click for mute, a code
and an update. C alone lets a player see a kind's versions.

**Room for what is coming** (from `map.md`, section 4)

| Coming | A | B and C |
|---|---|---|
| "Get the full edition", the code box, packs owned | Top of System | Settings, Edition and codes |
| Seasonal packs | The same section, getting long | The same tab |
| A new kind of critter | A card, a picker face, a Shop chip | B the same; C one card |
| A new page (a gallery, a Workshop, anything not yet thought of) | No room | Room for three or four |
| Which notes appear; a language picker | World; System | World tab; App tab |

**Size of the build** (my estimate, in working days after the look is
agreed, tests and the test VM's checks included): A about 2, B about 4, C
about 7.

---

## 5. The schedule

The editions plan said 3.5.0 was "a new look for the screens the game has,
not a rearrangement of them." The map says otherwise: the faults above are
about where things live, and a new look would not fix one of them. Even A
moves some things. That line is corrected in `docs/editions-plan.md`.

Does 3.5.0 still fit before Christmas (released by about 23 Dec, twelve days
from 11 Dec)? The days go to four things: the pick, the look (a design
session and its approval), the build, and the release checks.

- **A fits,** with several days to spare.
- **B fits,** with a day or two to spare, if the layout is picked by 13 Dec
  and the look is agreed by about 16 Dec.
- **C fits only with nothing to spare,** and only if two things hold: the
  layout starts being built as soon as it is picked, while the look is still
  being agreed; and the look is a refinement of today's (colours, corners,
  shadows, spacing), not new kinds of control. One bad day on the test VM
  puts it after Christmas.

Two things soften that. Each piece lands on `main` as it is built, so the
3.6.0 work (from 13 Dec, due 4 Jan) can build its locks on the new layout
whether or not 3.5.0 has been released; what it needs early is the lock look
(picture 10) and the name of the place its button leads to, and both are the
same in all three candidates. And a 3.5.0 that slips a few days still comes
out before 3.6.0. Making it smaller or moving it is the developer's call.

---

## 6. Recommendation

**C**, if "this is done once" is the rule that matters most. It is the only
one that fixes the second fault, it gives 3.6.0's locked kinds a page to
explain themselves on, and merging Critters into the Collection later would
be exactly the second move the rule forbids. Most of the game's players have
not arrived yet (they come with the Steam demo in January), so moving
things costs less now than it ever will again. That last point is my
reasoning, not a measured fact.

**B**, if the date matters most. It is C without the merge. But choose it
knowing the Critters page then stays for good.

**Not A:** it leaves no room to add a page, which is the one thing asked of
this rework.

---

## 7. The lock look (picture 10)

Needed now by the 3.6.0 work, whichever layout is picked. It follows the
editions plan's rule: the app looks the same in both editions; a locked
thing is visible, marked, and explains itself when opened.

- **One chip everywhere:** a small padlock and the words "Full edition", in
  the quiet purple the app already uses for tags. Never red, never a greyed
  picture, never a pop-up, timer or reminder.
- **The lock sits on the thing itself,** where the player would use it: on
  the card in Make a critter, on the Edit button of a shared critter, on the
  card of a full-only kind in the Collection (a silhouette, the chip and its
  name, so it is never mistaken for "not yet met"), where the price would be
  on a Shop tile, on the Creator section.
- **A locked card stays as bright as the free one beside it.** Its button
  reads "See what it does".
- **Opened, a lock is a page of its own** that shows the thing working, in
  the full edition's own words, with one button: "Get the full edition". The
  button always leads to the same place, **Edition and codes**, where Steam,
  itch and the code box are. "Have a code?" leads there too.
- **About says which edition this is:** Free edition, Full edition or
  Founder.

The exact drawing (size, corner, colour values) is settled with the rest of
the look in step 3. The 3.6.0 work can build on everything above.

Still open in the editions plan (3.4), and not decided here: whether
Supporter Pack items show locked in the Shop or stay hidden until owned.

---

## 8. The choice

Made by the developer on 11 Dec 2026.

| | |
|---|---|
| Layout picked | **C, one page per critter** |
| Why | He accepted the recommendation in section 6: it is the one layout that puts a critter in one place, and merging later would be a second move |
| His conditions | Do it well. It is a large change, and changing the UI must not break the game itself, the Critter Studio above all, which has only just been made to work |
| Changes asked for | None to the layout |
| The Studio's own design | Raised by him as a separate thing: it is a first design and could be compared with drawing apps. Kept out of this change (`build-plan.md`, section 6) |
| Lock look | Not yet answered |
| What it means for the date | C leaves nothing to spare before Christmas (section 5). The build plan chooses care over the date unless he says otherwise |

The build plan is `build-plan.md`.
