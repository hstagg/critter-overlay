# Marking your own animation

How the dragon's movement was judged and improved (22 to 24 December 2026), written down so other critters can be
done the same way. It is a loop: draw, measure, look, film in the game, have a stranger tear it apart, decide, fix,
film again.

**What it really was.** There was one critic, started fresh, told what a good animator looks for in its prompt.
There was no second agent acting as judge, and nothing was preloaded: the chat that drew the dragon judged the
critic's report itself. That worked, but it has an obvious weak spot (you go easy on your own work). A fresh judge
on the next film (24 December) found six more real faults: its prompt is at the end.

## The loop

1. **Write down what was asked, in the developer's words.** One line a note. Everything later is checked against it.
2. **Draw a rough strip of each move** (10 to 30 frames side by side, small, on a dark background) and look at it
   yourself. `python design/studio/dragon_look.py dragon_moves.tailchase 10.4 30 0 -110`. Seconds, not minutes.
   Most bad ideas die here.
3. **Measure what a number can settle**, before any opinion:
   - no joint bends more than 30 degrees;
   - every hand-over between two clips is the same picture (`dragon_joins.py`: spine, head turn, legs, face);
   - every clip fits in its window, and nothing leaves the screen that should not (`dragon_test.gd`);
   - nothing moves further in one frame than it should (`dragon_pairs_test.gd`).
4. **Export, run the tests, film it in the real game on the test VM** (`tools/film/vm_take.py`), one take a group of
   moves, with a mark logged at the start of each.
5. **Look at the take yourself, frame by frame** (`tools/film/take_look.py`): `marks` for how long everything waits,
   `sheet` for any moment, `pops` and `flips` for one-frame faults. Fix the glaring things, or list them as known.
6. **Send in the critic** (below). It takes about ten minutes.
7. **Judge every item**: a defect, a matter of taste, or against something the developer has approved. Fix the first
   kind always, the second if you agree, and leave the third with the reason written down.
8. **Turn each real defect into a test or a measurement**, and see it fail before the fix. Otherwise it comes back.
9. **Film again and look at the same moments.** Then show the developer.

## What the critic is given

- **The film, not the drawings.** Whole takes at 30 frames a second, at zoom 1.5: every critter's window on every
  frame, with its place on the screen. It makes its own contact sheets, as wide or as close as it likes.
- What the character is, its style, and how big it is on the screen.
- The developer's own notes, word for word where possible, and the hard rules.
- What is already known and being fixed, so it does not spend its list on that.
- Not the code, not how it was made, and not what you think of it.

It sent back: a ranked list, worst first, each with the take, the mark, the seconds, what is wrong, why it hurts, and
a fix in animator's terms with numbers; then what it judged finished; then what it was unsure of.

### The critic's prompt

Fill in the capitals. This is the one used, with the dragon's details taken out and `take_look.py` in place of the
scratch scripts it had.

> You are a senior 2D/3D character animator (think feature-animation supervisor who has also shipped cute desktop
> pets) giving a frank critique of A CRITTER that lives on a Windows desktop. READ ONLY: do not edit any project
> files, do not run Godot, do not run heavy jobs (the PC is in use; one python process at a time).
>
> CONTEXT. WHAT IT IS, ITS STYLE, HOW MANY PIXELS LONG IT IS ON THE SCREEN AND THE ZOOM IT WAS FILMED AT. The
> developer's own notes on the previous version, which this version answers: ONE LINE EACH. Hard rules: ONE LINE EACH.
>
> THE FILM. Takes are TAKE NAMES. `python tools/film/take_look.py TAKE marks` lists the parts; `sheet` makes a contact
> sheet of any moment (then Read the png). Look at key moments as consecutive frames (0.05 to 0.1 s apart), not only
> wide samples: that is where jank shows (pops, sliding feet, jumps at the hand-over from one clip to the next, limbs
> through bodies, linear dead motion, missing anticipation, overlap or settle).
>
> ALREADY KNOWN AND BEING FIXED (do not report): LIST.
>
> DELIVER: a ranked list, worst first, at most 15 items. For each: what is wrong, exactly where (take, mark, seconds
> after the mark), why it hurts (one line), and a concrete fix in animator's terms with numbers (degrees, seconds,
> distances relative to the body) so an engineer can act on it. Say which moves you judge finished. Be specific and
> honest; do not pad, do not praise beyond that one line, and flag anything you are unsure of. If something looks
> fine, don't invent a flaw.

## The rubric

A move is ready to show when all of these are true:

1. **It is what was asked for**, note by note.
2. **It makes sense at a glance.** Cover the title: could a stranger say what is happening? If a pair needs explaining
   it is the wrong idea, however well it moves.
3. **No defects.** No pop, cut, flash or missing frame; nothing cropped; no limb through a body; nothing in front of
   what it is behind; feet on what they stand on.
4. **It has weight.** It gathers before it goes, the ends drag after the middle, it goes past and settles. No part is
   still while another moves, and nothing moves at one even speed.
5. **The thought is visible.** The face shows at the moment that matters: a look, then the act, then the reaction.
6. **Cause, then effect.** Smoke comes out of the mouth before it is a mouse.
7. **It starts soon.** No standing about for more than about three seconds first.
8. **The rarer it is, the bigger it is.**

1, 2 and 3 are pass or fail. The rest are judgement: if the critic calls a move finished and you agree after looking
at the frames, stop.

## What did not work

- **Judging from the drawing strips alone.** They looked finished. The film showed the dragon's snout off the screen,
  a kitten hidden behind its head, and a ribbon of smoke cropped half way, none of which is in the strips.
- **Wide samples only.** One frame in thirty misses every one-frame fault. A mirror flash at the end of every turn had
  been there for days.
- **A stand-in viewer.** Pasting the game's window pictures as ordinary see-through images darkens every glow (their
  colours are already multiplied by their alpha). It hid a real fault, two glows left on the ground, and invented one.
- **Trusting one take.** The rarest pair gave up before it began when the dragon happened to be slow. One take in two
  showed it. Test the slowest, furthest start instead.
- **Flat drawing with 3D tricks.** Squeezing a flat head to turn it never convinced. Turning it as parts in space did.
- **Blending from one pose to another.** It cuts corners and folds. Sending the whole body along one path, which starts
  as one pose and ends as the next, cannot jump.
- **Ten frames a second for one-shot moves.** Much of what read as "janky" was only that. Use 20 or more.
- **Doing everything the critic says.** It asked for the walk's arch to be flattened; the developer had approved that
  walk twice. It was left.
- **Drawing every clip after every change.** A full export took up to an hour. Redraw only the clips that changed, and
  time a small piece first when something is slow.

## A fresh judge

After the critic's list is acted on, film again and start a new agent who has seen none of it. Tried on the dragon
(2026-12-24): of the fourteen things said to be fixed it ruled nine fixed and five partly, and it found six the critic, the
animator and the `pops` check had all missed. Every one was there when looked at. It is worth its cost. Two of the six
were one-frame mirror images, which `pops` cannot see (the outline hardly changes): `take_look.py TAKE flips` now looks for
those and for a critter cut off by its window.

Give it the film, the developer's notes in full, what is already approved, the rubric above, the critic's list, and this:

> You are the animation director. An animator made this and a critic has marked it; you owe neither of them anything.
> For each item on the critic's list look at the frames yourself and rule FIXED, PARTLY or NOT, with where you looked.
> Then name anything both of them missed, worst first, at most six: what, exactly where, DEFECT or TASTE, and a fix with
> numbers. Then for each move say SHOW or NOT YET, with the one thing that would change your mind. Last, in one line: is
> this what the developer asked for? Use wide samples to follow the story, then consecutive frames at every turn, take-off,
> landing, hand-over and contact. Read only. Say what you are unsure of.

Check each of its findings against the frames before changing anything, and turn each fault into a test: the dragon's
exporter now refuses a frame that is cut off flat, and `dragon_test.gd` holds how fast a head may turn.
