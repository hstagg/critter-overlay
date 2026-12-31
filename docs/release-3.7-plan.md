# 3.7.0: build plan

What 3.7 is, who does what, and the rules every chat working on it follows.
Read it before you start and again after you merge `release-3.7` into your
branch: the overseeing session edits it as lessons arrive.

## 1. What 3.7 is

| Stream | What | Where it lands |
|---|---|---|
| A. The Behaviour Book | A book of everything the critters do, ticked off as the player sees it | game code, into `release-3.7` |
| B. The movement pass | Every built-in critter redrawn to move in three dimensions, closer to the real animal | design scripts first (this phase), game code after the developer's review |
| C. The Steam build | A build Steam can ship: full edition on, updater off, no installer | game code and build scripts, into `release-3.7` |

3.6.0 (the free and full editions, the dragon) is a separate line with its own
session. Nothing here may slow it down or touch its branches.

## 2. Branches

- `release-3.7` was cut from `release-3.6`. Each piece of work gets its own
  branch off it and a pull request back into it. The Tests workflow runs on
  those pull requests.
- 3.6 fixes are copied forward into `release-3.7` by the overseeing session.
  Nothing flows back from 3.7 to 3.6 or to `main`.
- Merge `release-3.7` into your branch when told the shared files have moved.
  Small pull requests, often, beat one large one at the end.
- Don't edit a file another stream owns (section 7). Ask the overseeing session.

## 3. How we work

This is a team. Your stream is your own work, and you have artistic licence
inside the rules below: make something you would be proud to show. If a face
is not right because faces are hard, keep working on it until it is right, and
only then put it in front of the developer. He would rather say "perfect, first
time" than give notes, though he will always give notes when asked.

- **Keep going.** Don't stop after one critter, one clip or one page to ask
  whether to carry on. Build the whole batch; the developer reviews batches.
- **Decide, and write it down.** Where two ways are both reasonable, pick the
  one you believe in and list the other in your review pack. Only a choice that
  changes a critter's character, or one this file says is the developer's,
  waits for him.
- **Questions go to the overseeing session first.** It answers what it can and
  takes the rest to the developer.
- **Mark your own work** before anyone else sees it (section 6).
- **A choice for the developer is one decision sheet.** He decides by eye and
  fast, so show him the choice itself: the two options side by side, labelled
  A and B in plain words, same pose, same moment, same size, at real size and
  enlarged, and a short film of the same when it is about movement. No
  overlays or numbers on the pictures. A picture that measures a fault is not
  a comparison. The overseeing session shows him the sheet and asks.

## 4. Stream A: the Behaviour Book

Decided by the developer:

- The full title, on the cover: **The Little Beast Behaviour Book**. Everywhere
  small (the button, pop-ups): **Behaviour Book**. "Little beasts" is the book's
  own voice; the rest of the app still says critters.
- A page per behaviour or scene. A page is ticked once the player has seen it,
  it replays the scene, and it carries a rarity tier from the combined rarity of
  the critters in it. The rarest scenes (two dragons) are things to hunt.
- It will keep growing, so it is laid out and built for hundreds of pages.

Defaults to build with, each of which he may change at his review:

1. A scene any two critters can do (sniff, bow) is one page, not one per pairing.
2. A page not yet seen shows a silhouette and a hint.
3. A first sighting pays no berries. (An economy change would need the simulator.)
4. Free-edition players see full-only pages as locked, like the rest of the split.
5. It is a tab of the Collection, not a fifth button.
6. Seeing a scene with rarer versions upgrades the stamp on the same page.

Rules: the pages are read from the game's own tables (`pairs.gd`,
`behaviours.gd`, `species.gd`), so a new scene gets a page by itself. Replays
are the real critters, not video files. The save gains a key and old saves load
unchanged (`settings_test.gd` and the economy tests hold the pattern). The Admin
page gets its controls and audit row in the same change. Design first, dark mode
first, saved under `design/`.

## 5. Stream B: the movement pass

The aim, in the developer's words: critters "definitely shouldn't look much
different", but they should move in three dimensions and closer to the real
animal: a cat crouching for a jump shows position and tension all through its
body. The drawings may be improved where the new movement needs it.

**This phase is design-side.** It produces drawing scripts and review material,
not game code. Putting the result in the game follows his review.

Method:

- A critter is drawn frame by frame by a script, as the dragon is (its scripts
  are `design/studio/dragon*.py` on `origin/dragon/in-game`; read them, don't
  copy them while they are still changing). The eight older critters are
  puppets today: a dozen parts moved by code.
- Build the critter as solid forms in the script, so every angle and pose comes
  from one model and volumes keep their size as it turns.
- House style holds: warm dark-brown outlines, big expressive eyes, rosy blush,
  baby-face proportions. It is a charming small animal, not an anatomy study.
- Never cut between poses. Every clip has a way in and a way out, drawn to
  start on the last frame of one clip and end on the first of the next.
- Each frame records where the head is, its tilt and which way it faces, the
  body's centre, and where feet touch the ground. Clothes, pairs and click
  bounds will all hang off that record.
- Clothes are part of the job. Prove a hat, a face item and a neck or body item
  on your critter, drawn for each view and following the head record.
- Rare and epic versions come from the same model with their own colours and
  markings (`design/studio/versions.py`).
- Keep count of frames and picture sizes per clip. The app runs all day, so
  memory is a budget.

Order of work for each critter (keep going through all of it):

1. **Study.** List everything it does (`species.gd` idles, the shared moves,
   its scenes in `pairs.gd`). Get "before" sheets from today's game
   (`design/studio/clips.py`, on the test VM). Research how the real animal
   moves. Write a short spec per move: key poses, timing, way in and out.
2. **Model and turnaround.** Stills from eight directions, beside today's
   drawing.
3. **Core clips.** The walk (side, towards, away, three-quarter), turning
   round, sitting, napping, and their joins.
4. **Every other move** it has.
5. **Clothes and versions.**
6. **Its scenes with other critters**, agreed with the partner's chat.
7. **Review pack** (below).

The kitten's chat leads: it publishes the shared drawing kit (forms to outlined
frames, the frame record, export) early. Until it lands, work on the study and
your own model. After it lands, move onto it so line weight, eyes, shading and
file formats match across the cast. Changes to the kit go through the lead.

Review pack per critter, for the developer's batch review: old and new stills
side by side; one film of every move with joins; the clothes and versions
sheets; frame counts and sizes; a short list of choices you made and the
alternatives; the judge's last report.

Commit scripts and a handful of final sheets (as earlier studio rounds did,
under `design/studio/out/<name>/`). Frame dumps and films stay out of git:
write them under `frames/` or `film/` inside that folder, which are ignored.

## 6. Marking your own work

No clip, still or screen goes to the developer until it has been through this
loop. It costs tokens; that is accepted. It is the routine the dragon was
improved with, written up by the dragon's session in
`docs/animation-critique.md` (on the 3.6 line until it is merged forward:
`git show origin/dragon/in-game:docs/animation-critique.md`). Read that page
whole: its critic's prompt, its rubric and its list of what did not work are
the standard here. This section says how it applies to the pass.

1. **Write down what was asked**, in the developer's words, one line a note.
   Everything later is checked against it.
2. **Rough strips first.** Ten to thirty small frames side by side on the dark
   board, looked at by you. Seconds, not minutes; most bad ideas die here.
3. **Measure what a number can settle** before any opinion: planted feet don't
   slide, areas don't swell or shrink, no joint bends more than about 30
   degrees between frames, a loop's last frame meets its first, both ends of a
   join are the same picture as the clips it joins, and nothing leaves the
   window it will be drawn in.
4. **Make the film**, not only sheets: every frame, at 20 frames a second or
   more for a one-shot move (ten reads as jank), with the critter's window
   drawn in so cropping shows, and its partner drawn in for a scene.
5. **Look at it yourself frame by frame**: consecutive frames at the key
   moments, 0.05 to 0.1 s apart. One frame in thirty misses every one-frame
   fault.
6. **A cold read.** A fresh helper agent given only the frames and nothing
   about what the move is: what is happening here? If it cannot say, the move
   does not make sense on sight and has failed, however well it moves.
7. **The critic.** A fresh helper agent with the prompt from
   `docs/animation-critique.md`, filled in: what the critter is, its style and
   its size on the screen, the developer's notes word for word, the hard
   rules, and what you already know is wrong. Not the code, not how it was
   made, not what you think of it. It returns a ranked list, worst first, with
   where, why it hurts, and a fix in animator's terms with numbers.
8. **Rule on every item**: a defect, a matter of taste, or against something
   the developer has approved. Fix the first always, the second if you agree,
   and leave the third with the reason written down. Don't do everything the
   critic says.
9. **A fresh judge, on trial.** The dragon's session did step 8 itself and
   names that as the weak spot: you go easy on your own work. Its page ends
   with a prompt for a fresh judge who rules on the critic's list and says
   SHOW or NOT YET for each move. Use it before anything goes to the
   developer, and tell the overseeing session whether it earned its cost.
10. **Turn each real defect into a check** in your script and see it fail
    before the fix, or it comes back.
11. **Render again and look at the same moments.** Redraw only the clips that
    changed.
12. **Log it**: rounds taken and what changed, a few lines per clip, and the
    judge's last ruling for the review pack.

The rubric is that page's eight lines (it is what was asked; it makes sense at
a glance; no defects; it has weight; the thought is visible; cause, then
effect; it starts soon; the rarer it is, the bigger it is), and four more for
this pass:

- Still the same critter: face first (eyes, blush, proportions), then outline
  and colours.
- Three dimensions: volumes keep their size turning, features wrap the form,
  near and far limbs overlap correctly.
- The animal: someone who knows the animal recognises how it moves.
- Charm: it is still small, soft and funny.

Two limits of a film made outside the game, from the same page. Faults of
cropping, layering and timing against other critters only show in the real
game, on the test VM, so a review pack from this phase says plainly what has
not been seen in the game yet. And two of its lessons bear on the shared kit: a
flat drawing squeezed to look turned never convinced, where parts turned in
space did; and blending from one pose to another cuts corners and folds, where
sending the whole body along one path cannot jump.

For screens (stream A), the critic is a first-time player: given only
screenshots, in dark mode, it says what it thinks each thing does and what it
would click. Anything it gets wrong is a fault, because players skip tips.

## 7. Who owns what

| Files | Owner |
|---|---|
| `design/studio/<species>_*.py` and its `out/` folder | that species' chat |
| The shared drawing kit for the pass | the kitten's chat (lead) |
| `godot/` game code for the book, its design under `design/` | stream A |
| Export presets, `build-v3.ps1`, `release.ps1`, a `steam` feature tag | stream C |
| `godot/critters/dragon.gd`, `dragon_pairs.gd`, `design/studio/dragon*.py`, anything on the 3.6 line | the 3.6 session: hands off |
| This file, merges into `release-3.7`, copying 3.6 forward | the overseeing session |

## 8. Shared machines

- **The developer's PC** is short of memory and he is using it. Many chats
  share it, so heavy processes are gated, whoever starts them. A heavy process
  is a render worker, Godot, ffmpeg or a headless browser. Before starting
  one, read the free memory
  (`(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB`, in GB):
  under 1.5, wait a minute and look again; under 2.5, run one, not two; never
  more than two. Thinking, reading, writing and helper agents cost almost
  nothing here, so do those while you wait. No windowed runs of the game here.
- **The test VM** is shared by every chat. Anything that opens a window runs
  there. Check it is free first and never stop another chat's run
  (`tools/soak/vm/README.md`). Its checkout `C:\critter-overlay` stays on
  `main` and clean, and no chat switches its branch: for a run from your own
  branch, add a worktree of it (`git -C C:\critter-overlay worktree add
  C:\c37\<your-name> origin/<your-branch>`), run there, and remove it when you
  finish. The VM's disk is small (about 8 GB free): bring results back and
  delete them there.
- **The VM's host** has idle processor cores for rendering, but little memory
  and disk. Keep to three processes, check memory and disk before each batch,
  bring results back and delete them there. Installs go in a user folder only.

## 9. What waits for the developer

The look of a finished critter, a finished clip, a finished page. A change to
the economy's numbers. Adding a dependency (GodotSteam included). Anything
published or released. Everything else: decide, build, mark it, show it.

## 10. New in the release steps

From 3.7 on, every release builds the native DLL afresh: run `release.ps1`
without `-SkipNative`. The source in `native/` has changed since 3.6.0, and
`build-v3.ps1` refuses a DLL that was built from any other source than the one
beside it. The build needs SCons and godot-cpp on the releasing PC
(`native/README.md`).
