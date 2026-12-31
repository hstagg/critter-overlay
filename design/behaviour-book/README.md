# The Little Beast Behaviour Book

The Collection's second tab. Everything the critters do has a page; a page fills
in once the player has watched it happen on their own desk. "Behaviour Book" is
its short name on tabs and pop-ups.

Mood: a keeper's notebook. One dry line of observation per page, the critters
playing the scene on a small lit stage, and an ink stamp with the tier and the
day. It wears the app's own dark purple; the only new thing is the stamp.

`mock.py` draws every screen at the app's real size from `gui/palette.gd`'s
colours, `book.gd`'s words and stills of the real critters (`stills.gd`).
Pictures are in `mock/`. `shots.gd` photographs and films the built book in the real
Settings window (on the test VM).

## Three directions

| | What it is | For | Against |
|---|---|---|---|
| **A, the open book** (picked from the drawings) | A cover beside the contents. Anything clicked opens two facing pages: a list on the left, one page on the right. | The only one where a new player found "everything a rabbit does" unprompted. The front stays one screen at any number of pages. Reads as a book. | One picture at a time. |
| B, the stamp album | Chapters as tabs over a wall of picture cards; a card opens a full page. | The prettiest first sight, and the largest picture. | About six cards a screen: 100 rows at 300 pages. Many scenes to draw at once, so the most memory. |
| C, the spotting sheet | Every page as a line to tick, in three columns, with a card at the side. | Everything in one look, like a bird-spotting list. | Already full at 55 pages; a wall of names with no pictures to chase. |

What A took from the others: B's ladder of stamps, C's idea of one list for the
whole book.

## Three layouts, played

The drawings above chose A. Later all three were built, each as well as A, and
played: the real window, worked by clicks and typing from outside (`play.gd`,
`play.py`), its picture sent back after each. The players are fresh AI readers,
each told who it is (a child of 7, somebody of 68, a completionist, a programmer,
a bird-watcher, somebody colour-blind...) and nothing about the page. They are not
people. Read the numbers as which way things lean, not as a poll.

Everybody did the same in each layout: say what the page is for; find the page a
missed pop-up was about; the rarest thing seen; two things one critter has not
done; who is out and what they could do now; a page by its name. Half had
today's 43 pages, half 400, and the order they met them in was mixed.

**First round, twelve players: A open book, B picture cards, C tick list.** Every
answer was right in all three, so what counts is how far they had to go and what
they wanted.

| | presses for five tasks | ease | liking | wanted most | wanted least |
|---|---|---|---|---|---|
| A, open book | 11.6 | 8.1 | 8.3 | 5 | 0 |
| B, picture cards | 8.8 | 8.8 | 8.2 | 5 | 2 |
| C, tick list | 11.7 | 7.6 | 6.3 | 2 | 10 |

A judge who saw only the results called it for B, weakly, and said what a joined
one must keep: the list beside the open page (10 of the 12 asked for it), the
look of a real book (10), a critter or a stamp in one press (9), shadows for what
is not seen (8), several pages you could see now (7), how far through each
chapter, critter and stamp (7), and names under the faces (6).

**The album is that join** (`gui/book_album.gd`): A's cover, contents and open
pages; B's cards, on the first page, over both pages, and small beside an open
one; C's search that is always there and looks through everything.

**Second round, eight new players: the album against A and B.**

| | presses for five tasks | ease | liking | wanted most | wanted least |
|---|---|---|---|---|---|
| **Album** (picked) | 9.1 | 8.5 | 8.6 | 5 | 0 |
| B, picture cards | 9.2 | 8.6 | 7.8 | 2 | 3 |
| A, open book | 10.6 | 8.6 | 7.2 | 1 | 5 |

One against one the album was put before A by 7 of 8, and before B by 6 of 8. A
second judge, again seeing only results: clearly over A, moderately over B, ship
it. Doubts worth keeping: 6 of 8 can be chance; B's fans like having no first
page to get past; its fold ran behind the words, which hurt B a little.

**Changed after it.** The fold lies between the cards, not behind them. Typing
puts the cards found in the open page's place (several had taken the old page
for the answer). A critter never met says so, not "22 seen". The critters' row has
its name back, and All, Seen and Not seen stand beside an open page. Cards could
stay blank: mostly the test bench's doing (one player's frozen window kept the
next one's pictures waiting), but a picture taken while no window was being drawn
would have been kept empty, and no longer is.

**Who did it.** A critter's count was of pages it can be in that anybody had
filled in: the save had who earned a page's stamp, not everybody who did it. The
developer's answer (26 December): the Book remembers. A page keeps every kind that
has done it (`by`, economy.gd `record_page`; a save from before has those of its
stamp). A critter's count is what it did itself; in its own list a page only others
have done is its shadow, "Not by a kitten yet", and Watch again brings those who
did it; an open page shows everyone who has done it and the shadows of those still
to come. No berries for it. Free is not shown who it can never meet.

**The album it is** (31 December). The developer picked it knowing that only AI
readers had tested the layouts. The cards, the ticks and Admin's Layout switch are
taken out (they are in the history, up to 966a7f6d); the open book stays as what
the album is built on, not as a layout.

## Finding your way at 300 pages

- The front has a fixed size: chapters, critters and stamps, never pages.
- Every way in opens the same list, under chapter headings: a chapter, a
  critter, a stamp, what is new, what is not seen yet, or typed words.
- All / Seen / Not yet narrows any list; the list scrolls by itself, and the
  page beside it stays put.
- Pages come from the game's own tables (`book.gd`), so a new move or scene has
  its page, chapter, tier and place in every list without any layout work.

## The tier rule

Each critter in a scene scores for its own rarity: Common 0, Rare 1, Epic 2,
Legendary 3. Add them up.

| Total | Stamp | For example |
|---|---|---|
| 0 | Common | two everyday critters |
| 1 | Rare | one Rare critter |
| 2 | Epic | an Epic critter, or two Rare ones |
| 3 to 5 | Legendary | a Legendary visitor, or an Epic with a Rare |
| 6 | Mythic | two Legendary visitors at once |

A page keeps its best stamp, and says in a sentence what would better it. A page
not seen yet shows the least stamp it could get. Mythic exists only in the book:
no critter is Mythic, and no odds change.

## Rounds with first-time players

Each critic is a fresh reader given only the dark pictures.

**Round 1, all three directions.** All three critics tripped on the same things:
the counts in the tabs clashed with the sidebar's; no way to search or to list
everything not seen; unnamed critter shadows; "best cast" is jargon; a long name
was cut off; the stamp covered the picture or the text; "Seen 1 times"; the
cover took a third of the front and did nothing.

**Changed for round 2 (A only).** No counts in the tabs. "Find a page" on the
front and on every list. A "Not seen" way in. Names under the critters. "Best
cast" became "Stamped for". The list is wider and long names end in dots. The
stamp stands beside the title. "Open the book" under the cover, and the cover
itself opens it.

**Round 2, a fresh critic on A.** Found the rabbit's pages and the unseen ones at
once, and said the layout survives 312 pages. Stuck on: pills that mixed three
ideas; a row of stamps that looked like buttons and showed Common filled in after
one Rare sighting; "0 of 7" hiding that six are in the full edition; faint
shadows; empty space low on short pages; "Your doing" and "Meetings" as vague
names; two numbers that looked the same ("9 of 23"). Wanted a short goal: what
can I see right now?

**Changed for round 3.** The stamps stand apart under their own word. The row of
stamps on a page became one sentence about the next one. Legends says how many of
its pages are in the full edition. Unseen pages have a taller picture. "Your
doing" is now "Because of you", "Meetings" is "Chance meetings". Pages are counted
as "Page 9 of 23". The front no longer has a search field (every list has one).
The daily prompt became "You could see this now", picked from who is out on the
desk at that moment.

## Rounds on the built pages

**Round 3, the built pages on the test PC, before anybody else saw them.** Fixed:
the page's line had lost its weight; the cover's two beasts jumped to its corner
the second time it opened; empty stamps and the first page's Previous could not
be read in light mode; critters wandered off the edge of the picture after a
scene; an otter's tail was cut off.

**Round 4, a fresh critic on the built pages.** Read the book right away ("a
sticker book of things my critters do"), liked "You could see this now" best,
and would come back for it. Stuck on: a first day that is all zeros with the one
goal at the bottom; what the stamps mean, and which critter would earn a better
one; whether you must be watching; filters on a list of five; two totals that
look alike; coy hints; the full edition named last on a locked page.

**Changed after it.** What to look out for comes straight after the cover, and
the empty stamps wait until there is one. The front says when pages fill in and
what makes a better stamp. A page names a critter that would earn the next stamp.
Lists of eight or fewer have no filters. A critter's list says "Can be in 29
pages, 14 seen", and typed words say how many pages they found. Hints name the
critters and open the Shop when they need it. A locked page says "full edition"
first. The list's scroll bar and dashed marks are in the page's own colours.

**Heard and left.** A price on the locked page: the page its button opens has it, and it can
change.

**Round 5, a fresh judge, scoring out of ten.** Glance 7, way round 8 now and 5
at 300 pages, beauty 6, fits the app 9, reads well 7, writing 8, finish 6, makes
you want to hunt 6. "Fix first": the cover had no critters on it, only two
smudges; the unseen pages, all a new player has, were flat dark shapes; the list
needs more by about 100 pages.

**Changed after it.** The kitten and the rabbit are on the cover, in colour. An
unseen page is the same stage with its lamp turned down: the shadows are lighter,
and their eyes are open in the dark and blink. The strip on the front shows a
kitten where any critter will do. A list starts on a whole line, and each chapter
in it says how far through it is. Whoever runs off stops at the picture's side.

**For when the book passes about 100 pages:** a small face on each line, chapters
that fold, and names that match typed words above critters that do.

**Round 6, another fresh judge, on the changed pages.** Glance 8, way round 8,
beauty 8.5, fits the app 9, reads well 8, writing 9, finish 8, makes you want to
hunt 8.5. Three small things, all changed: the line under "No pages seen yet"
now says how a page is earned; a chapter's count over a critter's list is of
that critter's pages, and a search shows none; the critters not met yet on the
front are the lighter purple.

**Round 7, three fresh readers on the built pages: a first-time player, a judge
and an editor for the words.** The judge: glance 8, way round 7 now and 5 at 300
pages, beauty 7, fits the app 9, reads well 8, writing 7, finish 7, makes you want
to hunt 8; "ship it". The hints of unseen pages were the weak half of the writing:
many said "A duckling, now and then", and three pages had the same one. Opened,
the book was an ordinary list beside a page. The picture was taller on an unseen
page, so the name under it jumped as pages turned.

**Changed after it.** Every hint names who, gives one true thing to watch for and
stops before the joke. Eleven notes are new, one of them because "put down" is
also what a vet does. The open pages have the cover's leaves at their edge, a
fold and the ribbon. The picture is one height. "Find a page" is back on the
front, small. What would better a stamp is one sentence with a critter's name in
it. A list of unseen pages counts what is to see. Whoever gets away stops short
of the picture's side. A pop-up about several pages leads with the best of them,
and its stamp is a mark without words. The shadow hedgehog is still open-eyed: it
has not curled up yet.

**Round 8, a judge and a reader who had seen none of it.** Glance 8, way round 7,
beauty 7.5, fits the app 9, reads well 8, writing 8, finish 7.5, makes you want to
hunt 8; "ship it". Changed after it: a chapter's last page turns to the next
chapter's first, with its name on the button; each critter met has its count on
the front; every page is the same height, so the window never grows a scroll bar;
of two shadows one is darker, so two that touch are still two, and shut eyes are
one colour; about twenty notes and hints that spoiled their joke, needed a second
read or could sound unkind ("Belly up" is "Sunny side up"). Left for later, past
about a hundred pages: chapter headings that fold or stay in sight in long lists.

**After the rounds, a code review and a hostile tester.** The look is as it was.
A full book says so; an empty list says why it is empty; the front offers nothing
that a setting has switched off; a note waits for a player who is away, and few
come to those who ask for few. The dragon's pages were played in a trial merge.

**The dragon in it.** Its fourteen pages came by themselves (`built/dragon-page.png`).
Seen playing, three things were wrong and are put right: its scenes are of very
different sizes, so each has a stage its own size (`gui/book_stage.gd` ROOM, held by
a test that measures them); a campfire, a pearl and the ring of two showed in full
colour on unseen pages; and six notes told of a scene that had since changed.

**Round 9, two fresh first-time players on the merged book, one of them free, and
at 400 pages.** Both understood the contents page, the captions, how a page fills
in and how to find a critter's pages, and neither got lost at 400. Changed after
it: "You could see this now: You missed a bit" read as a telling-off, so the row
says "A page you could see now"; a page that a setting keeps from happening says so
under its hint, with a button that goes there; a page only a Legendary visitor can
fill says it can't be called and turns up on its own; the best stamp a page can
have is shown filled, not dotted; hundreds of search results keep their chapters.

**Measured with its window open on the test VM (no graphics card, a debug run),**
57 pages and 400: opening the whole book 0.7 s and 0.3 s, turning a page about 0.2 s
in both, typing 0.12 s and 0.15 s, picture memory with the whole list open 128 MB
and 137 MB. The first opening of the front, with no critter drawn yet, took 4 s.
Two visits to it added 30 MB each: the visitors were drawn in a random colour, so
in new art each time. They now keep to one.

**Round 10, four first-time players of a built 3.7,** real mouse, none told about the
Book. All four said what it is without help. Changed after it: a squirrel clicked on
the front opened on the white hedgehog that had earned the stamp, so in one critter's
list the pages are played by that critter; a page not seen yet says it comes by
itself; a note shows who did it, by picture and name, and what a click does; the
stamp counts say they are of pages. Left to the developer: that the Book is only in
the small switch beside "Collection".

**A fresh judge after round 10:** understood 8, finding your way 7, beauty 7, fits 9,
easy to read 7, writing 8, finish 7, makes you hunt 7; would not ship it as it was, "but
it is close". Changed: a setting in the way is said first, and no treat advised until it
is gone; a chapter counts its locked pages; the list's headings are larger than its rows;
"Other matches"; "Best stamps" on one line; the dragon's shadows stand at chosen moments.
Not changed: the empty stamps on the front stay, as they show what there is to hunt for,
and "The busy nose" is a still of a scene that moves.
