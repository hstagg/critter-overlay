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
loop. It costs tokens; that is accepted.

1. **Render for the eye.** A numbered contact sheet of every frame at two or
   three times real size, one at real size (a critter is about 88 px tall on
   screen), and for movement a film or onion-skin strip.
2. **Measure.** Where a script can check it, check it: planted feet don't
   slide, areas don't swell or shrink between frames, no joint bends more than
   about 30 degrees between frames, a loop's last frame meets its first, a
   join's ends match the clips it joins.
3. **Critic.** A fresh helper agent that has seen none of your reasoning. Give
   it only the pictures, today's drawing for comparison, and nothing about
   what the clip is meant to be. Ask first what it sees happening: if it cannot
   tell, the clip does not make sense on sight and has failed. Then ask for
   faults by frame number, worst first.
4. **Fix and repeat** until the critic finds nothing above minor.
5. **Judge.** A different fresh agent. Give it the rubric below, the animal
   notes from your study, the developer's standing notes (the project memory's
   feedback notes), and the final pictures. It marks each line pass or fail
   with a reason and must name the three weakest things even when all pass. It
   never sees the critic's history.
6. **Log it.** Rounds taken and what changed, a few lines per clip.

The rubric:

- Reads at a glance at real size, with no caption.
- Still the same critter: face first (eyes, blush, proportions), then outline
  and colours.
- Weight and balance: the body sits over its support; nothing floats or slides.
- Anticipation before a move and follow-through after it; ears and tails lag.
- Arcs, eased timing, holds where the animal would hold. Not floaty, not robotic.
- Three dimensions: volumes keep their size turning, features wrap the form,
  near and far limbs overlap correctly.
- The animal: someone who knows the animal recognises how it moves.
- Charm: it is still small, soft and funny.
- No pops: loops and joins are seamless.

For screens (stream A), the critic is a first-time player: given only
screenshots, in dark mode, it says what it thinks each thing does and what it
would click. Anything it gets wrong is a fault, because players skip tips.

The dragon's session runs a loop like this; its own write-up will be merged
into this section when it arrives.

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
