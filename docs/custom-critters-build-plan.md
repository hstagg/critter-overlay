# Critter Studio: build plan

Status: **done, released in 3.3.0 (2026-11-29).** Written 2026-11-19 against `main` at v3.1.1.

This is the plan for making your own critters in full. Players can make a
critter in three ways:

- build it from shapes inside the app (the **Shape Builder**);
- draw it in their own software (the **Part kit**);
- animate it frame by frame in their own software (**frame critters**).

All four body plans ship, along with clothes on homemade heads and sharing. The
plan is meant to be executed from top to bottom over many sessions. Every
homemade critter, however it was made, lives in one **My critters** home
(P26), and each milestone goes live as a normal update (section 9).

The earlier options paper is `docs/v3-custom-critters-plan.md` on branch
`v3-custom-critters-plan`. Below it is called "the options paper". Its
sticker tier shipped in 3.1 as Homemade critters (`customs.gd`,
`critters/still.gd`, `gui/importer.gd`), and this plan builds on that.

---

## 0. How to use this plan

- **Each session** picks the first step in the progress table (section 11)
  that is not done. It reads that step in section 7, does it, runs the step's
  *Done when* check, then updates the table and adds a line to the log.
  - Each step is sized to finish in one or two sessions and to end green:
    tests pass and the step's audit rows pass.
  - Run windowed checks on the VM.
- **One step, one PR** into `main`, with the plan doc updated in the same PR.
  Unfinished work stays hidden from players behind the `studio` feature gate
  (7.A2) until the milestone release that ships it. That way `main` can still
  ship a patch release at any time.
- **It goes live as normal updates.** Each milestone (R1–R4 in section 7) is a
  public GitHub release that every install, the tester's included, gets
  through the in-app updater. Nothing is sent as a file. A smaller update in
  between is fine whenever something is ready for the tester to try. Some
  jank is acceptable: fix it in the next patch.
- **Design steps (A0, C0, D0) are sessions with the developer**, not solo
  work: designs are made with Claude Design and the design skills, and go
  back and forth until the developer approves one. No mock-ups go to the
  tester; they try the real thing after the next update.
- **Decisions** are in section 10. A step that depends on an open decision
  says so, and must not start until the decision is made.
- **When reality disagrees with the plan**, for example when a measurement in
  a spike says otherwise, change the plan in the same PR and say why in the
  log. Don't work round it silently.

---

## 1. Direction and scope

Agreed with the developer on 2026-11-19, after a tester asked for a simple
shapes-only editor with layers such as body, head, legs and tail, and for a
way to use their own drawing software.

**In this plan:**

| Way in | Who it is for | What they make |
|---|---|---|
| **Shape Builder** | Everyone. No other software needed. | A critter built from shapes on named layers, in the cast's style |
| **Part kit** | People who draw (Inkscape, Affinity, Illustrator, Krita, Procreate, Photoshop and so on) | The same layers, drawn in their own app |
| **Frame critters** | People who animate (Aseprite, Krita, any app that exports frames or GIFs) | Their own animation, in any shape |
| Sticker (3.1, unchanged) | A photo or a doodle | One picture moved as one piece |

The plan also covers:

- **all four body plans**: side-on, faces-you, upright and blob (section 4);
- **every gait the cast has**, plus the gaits blobs need;
- **clothes on homemade heads**;
- **homemade critters in pair interactions**;
- **sharing**: builder codes and `.critter` v3 files, plus `.critter` v2
  import;
- **custom sounds**;
- **dropping a file onto a critter** to import it.

**Decided:** Coat Studio is dropped. The Shape Builder covers what it would
have done (your own colours, no software needed), and the Shape Builder can
also change the shape.

**Not in this plan:**

- The guided cut-out and AI part-splitting (options paper Tiers 3 and 5).
  The Part kit and the Shape Builder cover the same need without a model or
  the disclosure questions. Revisit after the release if players ask.
- A hosted gallery or the Steam Workshop (decision 6).
- Native `.psd`, `.kra` or `.procreate` files. Each of those apps can export
  something this plan accepts (section 6, P9).

**The rules that do not change:**

- Homemade critters stay **outside rarity and the economy**: no tier, no
  aura, no berries, no presents. They arrive in place of a rolled Common,
  weighted by their visit setting, exactly as stickers do now.
- `settings.json` and the economy save are not changed.
- No new dependencies: no new Godot version, no godot-cpp change and no
  bundled third-party assets. The native layer, the installer and the updater
  are not touched.

---

## 2. What exists today

These facts are from reading the code, and the plan builds on each of them.

**The rig (`critters/critter.gd`)**
- Parts are SVGs in a shared 300 x 280 frame, facing left, with the ground at
  y 262 for most species. They are rasterised at `PART_SCALE` 0.75, and the
  textures are cached in the static `_textures`, keyed by `art_key()`. That
  cache never releases anything.
- Parts are optional. `_has(part)` gates `tail`, `walk-body`, `loaf-body`,
  `stand-body`, `eyes-closed`, `mouth-open`, `nose`, `scratch-foot` and
  `groom-paws`.
- **The hard requirements** are `head`, `eyes`, `head_at["sit"]`, and a
  `hit_bounds` entry for every pose that is used.
- **Leg visibility:** legs show only in the `walk` pose. The sit pose draws
  `sit_parts`, which are sitting bodies with the feet drawn in.
- **A gap kits must fill:** a critter with no `loaf-body` shows **no body at
  all** while napping, because `sit_body` is hidden in `loaf`.
- **Blink fallback:** when there is no `eyes-closed`, a blink squashes `eyes`
  instead (`critter.gd:1055`).
- **Gaits:**
  - The trot is pure data: `walk_legs` pairs, `leg_len`, `stride_deg` and
    `leg_lift`.
  - The hop (`rabbit.gd`), waddle (`duckling.gd`) and the faces-you
    variations (turtle plod, squirrel dart, otter slide, unicorn bounce,
    hedgehog scurry, panda sway) are overrides in each species script.
- **`two_head.gd`** carries a front face for sitting and a side face
  (`head-side`, `eye-side`) for walking. It moves clothes between them with
  `wear_walk_shift`, `wear_nap_shift`, `wear_side_scale`, `wear_crown` and
  `wear_neck`.

**Behaviours**
- Each one is in a table in `behaviours.gd`. Each species lists what it can do
  as `idles` in its `species.gd` row.
- The shared poses live in `critter.gd` `_behaviour_params`. Missing optional
  nodes are null-checked, so a behaviour whose part is missing does nothing
  rather than crashing. That is safe, but it looks broken, which is why kits
  only get behaviours they have parts for (4.6).

**Pairs (`pairs.gd`)**
- Partners are matched by species id.
- `custom:` critters are excluded (`pairs.gd:127`).
- `play_bow` calls `stretch` without checking `can_do`.

**Clothes**
- `design/wear/build.py` draws 84 items for each species from ten hand-entered
  head metrics: `cx`, `cy`, `rx`, `ry`, `eye_y`, `eye_dx`, `eye_r`, `chin`,
  `gap` and `side`. The output is `art/wear/<item>/<species>.svg` in a
  300 x 400 frame (`WEAR_HEADROOM` 120).
- Of the 84 items, 24 are species-only. Hoods and the mane hide ears.
- Nothing fits clothes at runtime.
- `aura.gd` `CROWN_LIFT` is per species, with 95 as the default.

**Homemade critters (3.1)**
- Each lives in `user://custom/<id>/`, with `custom.json` and `image.png`, plus
  `frames/` for v2.0 animations.
- `load_all()` **skips any folder without `image.png`**. Section 5.1 uses
  this to keep 3.1.1 safe.
- The species row comes from `customs._row()`. Ids are `custom:<id>`.
- The importer card is on Settings › System (`settings_pages.gd:1510`). The
  Critters page has a "Your own · Soon" tile (`_your_own_tile`, :500).

**GUI**
- Settings is its own borderless OS window, 1100 x 760.
  - Pages are registered in `NAV` (`settings_window.gd:21`) and dispatched by
    a `match` (`settings_pages.gd:43`).
  - Widgets are in `gui/controls.gd` (`K`).
- **What the GUI lacks:**
  - a colour picker;
  - a themed text field;
  - drag and drop of files (no `files_dropped` anywhere).
- `gui/critter_view.gd` renders a live critter in a SubViewport at 24 fps.

**Admin**
- Audit rows are `[group, id, title, how, action]` in `admin_page.gd`
  `checks()`.
- Actions are matched in `admin.gd` `run()` (`kind:arg`).
- Direct buttons are in `_events_card`.
- `--admin-run=ACTION` runs one action.

**host.gd**
- Clicks hit-test `critter.hit_rect()`, which is built from `hit_bounds`.
- The click-through hole uses `region_rect()`, the union of the visible
  Sprite2Ds.
- Three numbers are fixed in pixels: the body centre and trail (36 px) and
  confetti (90 px). Dizzy stars use `head_height`.

---

## 3. Architecture

```
                         ┌────────────── user://custom/<id>/ ──────────────┐
 Shape Builder ──writes──▶ shapes.json ─┐                                   │
   (gui/studio/)          │             ├─▶ parts/<part>.svg ─┐             │
 Part kit import ─────────▶ (sanitised) ┘   parts/<part>.png  ├─▶ cache/    │
   (gui/kit_import.gd)    │                                   │  <part>.png ├─▶ critters/kit/<plan>.gd
                          │ kit.json (plan, pins, gait, size, sound, metrics)│     side · front · upright · blob
 Frame import ────────────▶ clips.json + frames/ ──▶ cache/atlas.png ───────┼─▶ critters/kit/frames.gd
                          │                                                  │
 Sticker (3.1) ───────────▶ image.png ───────────────────────────────────────┼─▶ critters/still.gd
                          └──────────────────────────────────────────────────┘
```

**Rigs.** There is one script per body plan. Each extends the cast base that
already has the right structure, so all the shared motion and behaviours are
inherited:

| Plan | Script | Extends | Modelled on |
|---|---|---|---|
| Side-on | `critters/kit/side.gd` | `critter.gd` | kitten, rabbit |
| Faces you | `critters/kit/front.gd` | `two_head.gd` | otter, squirrel, turtle, panda |
| Upright | `critters/kit/upright.gd` | `critter.gd` | duckling |
| Blob (new) | `critters/kit/blob.gd` | `critter.gd` | none: no legs |
| Frames | `critters/kit/frames.gd` | `critter.gd` | v2.0 frame stills, Shimeji |

**Shared helpers.** GDScript has no mixins, so the plan scripts call static
helpers:
- **`critters/kit/kit_data.gd`** reads `kit.json` and sets the rig's
  variables (`pivots`, `head_at`, `tail_at`, `walk_legs`, `leg_len`,
  `hit_bounds`, `critter_scale`, `speed_range`, `head_height`, and
  `wear_*` for the front plan). It also loads textures from the cache,
  applies the fallbacks (4.5) and builds the behaviour list (4.6).
- **`critters/kit/gaits.gd`** holds the gait maths as static functions (4.4).

**The species scripts are not changed.** The hop, waddle and other gaits are
re-implemented in `gaits.gd` rather than moved out of `rabbit.gd` and
`duckling.gd`, so this plan cannot break the cast. Moving the species onto
`gaits.gd` later is a separate cleanup, and not part of this plan.

**`customs.gd`** stays the one store. It gains `kind` (`sticker`, `kit` or
`frames`), the kit and clip loaders, the raster cache and the behaviour table.
`Species.row()` answers for every kind, as it already does for stickers.

**Two kinds of art, one cache.** A spawn never parses an SVG the player
supplied. Parts are rasterised once, at save, to `cache/`. The cache is
rebuilt when the app version changes (the version is stored in `kit.json`)
and when the critter is edited. Texture cache keys carry a revision
(`custom:<id>@<rev>`), so an edit never shows a stale texture.

**Releasing textures.** The static texture cache gains reference counts for
`custom:` keys only. When no critter of that kind is on screen or in a
preview for 60 s, its textures are freed. Built-in species keep today's
behaviour.

---

## 4. Body plans

The part names match the cast's own names, so the templates, fixtures and code
all speak the same language. Coordinates are SVG units in the 300 x 280
frame, facing left.

### 4.1 Side-on (`side`): like the kitten

Profile in every pose.

| Part | Need | Attaches to | Fallback if missing |
|---|---|---|---|
| `walk-body` | **required** | body | none |
| `head` | **required** | neck pin | none |
| `eyes` | **required** | head | none |
| `leg-front`, `leg-back` | **required** | hip pins | none |
| `leg-front-far`, `leg-back-far` | optional | hip pins, behind | Near leg tinted 18% darker, shifted 8 units back |
| `body` (sitting) | optional | body | `walk-body` with the legs at rest (the rig keeps legs visible in sit) |
| `loaf-body` (napping) | optional | body | `walk-body` lowered to the ground, squashed to 85% and legs hidden; tail rests curled |
| `eyes-closed` | optional | head | Builder: arcs drawn over each eye. Part kit: the existing squash blink |
| `ear-l`, `ear-r` | optional | ear pins on the head, behind it | `ear-r` = `ear-l` tinted darker, shifted 10 units back |
| `tail` | optional | tail pin | No tail behaviours |
| `mouth-open` | optional | head | No yawn or sneeze |
| `nose` | optional | head | No nose twitch |
| `head-front` | optional, new | head, in front | Horns, fringes and the like, drawn over the head |
| `wing` | optional, new | wing pin, near side | Flaps in fly, hops, shake off and celebrate |
| `back-extra` | optional, new | body, behind | Mane, quills, shell, backpack |
| `front-extra` | optional, new | body, in front | Bib, belly patch over the legs |
| `stand-body` | optional | body | No stand lookout |

**Pins:** `neck-walk`, `neck-sit`, `hip-front`, `hip-back`, `tail`, `ear-l`,
`ear-r`, `eyes` and `wing`.

**Gaits:** trot (default), hop.

### 4.2 Faces you (`front`): like the otter, squirrel and turtle

The critter sits facing you and walks side-on. It extends `two_head.gd`, so
the clothes handling between the two faces is inherited.

| Part | Need | Fallback |
|---|---|---|
| `body` (sitting, front) | **required** | none |
| `head` (front face) | **required** | none |
| `eyes` | **required** | none |
| `walk-body` | **required** | none |
| `leg-front`, `leg-back` | **required** | none |
| `head-side`, `eye-side` | optional | The front face stays on while walking, as the panda's does |
| `eye-side-closed`, `eyes-closed` | optional | Arcs or a squash, as in 4.1 |
| `loaf-body` | optional | `body` lowered and squashed, eyes closed |
| `loaf-eyes`, `loaf-eyes-closed` | optional | Eyes stay on the head |
| `ear-l`, `ear-r` | optional | Builder: `ear-r` mirrors `ear-l` about the head's centre |
| `foot-l`, `foot-r` | optional | Feet drawn in `body` |
| `paws` | optional | As above |
| `tail`, `mouth-open`, `nose`, `head-front`, `wing`, `back-extra`, `front-extra` | optional | As in 4.1 |
| far legs | optional | As in 4.1 |

**Pins:** `neck-sit`, `neck-walk` (two_head `side_pivot`), `hip-front`,
`hip-back`, `tail`, `ear-l`, `ear-r`, `eyes` and `eye-side`.

**Gaits:** trot (default), plod, scurry, dart (dart and freeze), slide (the
otter's), bounce (the unicorn's) and sway (the panda's).

### 4.3 Upright (`upright`): like the duckling

It stands on two legs facing you and waddles side-on.

| Part | Need | Fallback |
|---|---|---|
| `body` (front) | **required** | none |
| `head` | **required** | none |
| `eyes` | **required** | none |
| `leg-near` | **required** | none |
| `leg-far` | optional | Near leg tinted darker |
| `walk-body` | optional | `body` |
| `wing-l`, `wing-r` | optional | Builder: `wing-r` mirrors `wing-l` |
| `wing-side` | optional | `wing-l` |
| `loaf-body` | optional | `body` settled down as a ball (the duckling's nap) |
| `tuft` | optional | Sprung like the duckling's. Clothes hide it as they hide the duckling's |
| `tail`, `eyes-closed`, `mouth-open` (beak open), `head-front`, `back-extra`, `front-extra` | optional | As in 4.1 |

**Pins:** `neck`, `hip`, `feet` (the waddle rocks about this), `wing-l`,
`wing-r`, `tail`, `tuft` and `eyes`.

**Gaits:** waddle (default), hop.

### 4.4 Blob (`blob`): new, no legs

Slimes, ghosts, snakes, fish, jellies, rocks with eyes.

| Part | Need | Fallback |
|---|---|---|
| `body` | **required** | none |
| `eyes` | **required** | none |
| `head` | optional | none. A blob with no head carries its eyes on the body |
| `eyes-closed`, `mouth-open`, `ear-l`, `ear-r` (antennae, fins), `tail`, `head-front`, `back-extra` | optional | As in 4.1 |
| `loaf-body` | optional | `body` melted: 120% wide, 70% tall |

**Pins:** `eyes`, `top` (where antennae and hats sit), `tail` and `ear-l`,
`ear-r`.

**Gaits:**
- **bounce** (default): squash, spring and land, time-based like the rabbit's
  hop.
- **slide**: glides with a wobble.
- **float**: hovers 10–20 units up with a slow bob; landing a throw is soft.
- **slither**: a side-to-side wave, using `still.gd`'s mesh bend on the body.

**What a blob cannot do:** climbing is a slide up the wall with no reach and
pull, and any behaviour that needs legs is left out (4.6).

### 4.5 Gaits (`critters/kit/gaits.gd`)

Static functions that take the critter and return the params a gait sets:
`lift`, `torso_rot`, `torso_dy`, the leg angles and `_gait_speed`. Each kit
plan script calls the gait chosen in `kit.json` from its `_advance_gait`,
`_gait_speed`, `_settled` and `_base_params` overrides.

| Gait | Taken from | Distance or time | Settled when |
|---|---|---|---|
| trot | `critter.gd` default (data only) | distance | always |
| hop | `rabbit.gd` (HOP_CYCLE, ARC, HOP_HEIGHT, `_apply_legs` keys) | time | on the ground |
| waddle | `duckling.gd` (rock about FEET, tail counter-wag) | distance | always |
| plod | `turtle.gd` `_gait_speed` and sway | distance | always |
| scurry | `hedgehog.gd` `_gait_speed` | distance | always |
| dart | `squirrel.gd` `tick` dart and freeze | distance | always (squirrel has no `_settled`) |
| slide | `otter.gd` (frozen gait, legs tucked) | distance | always |
| bounce (legged) | `unicorn.gd` torso_dy | distance | always |
| sway | `panda.gd` | distance | always |
| bounce (blob), float, slither | new | time / time / distance | on the ground / always / always |

The constants are copied, with a comment naming the source line. Each gait has
a headless test that samples it through two cycles. The test checks that its
speed averages 1 and its lift is never negative, and, for the copied gaits,
that it matches the source species' values at the same phases. The test drives
both rigs, so the species is the reference.

### 4.6 Behaviours for homemade critters

There is one table in `customs.gd`: behaviour → the parts and plans it needs.
A kit's `idles` are the behaviours whose needs it meets. A test checks that no
kit gets a behaviour touching a part it lacks.

| Behaviour | Needs |
|---|---|
| sit_and_look, look_at_cursor, wake_up, listen, hello, dizzy | `head`, `eyes` (blob: `eyes`) |
| nap | always (fallback loaf, 4.1–4.4) |
| shake_off | always |
| stretch | a legged plan |
| yawn, sneeze | `mouth-open` |
| ear_flick | `ear-l` or `ear-r` (blob antennae count), or `tuft` |
| tail_swish, chase_tail | `tail` (chase_tail: side-on plan only) |
| nose_twitch | `nose` |
| stand_lookout | `stand-body` |
| groom | `groom-paws` (Part kit) or, for the upright plan, wings |
| scratch | `scratch-foot` |
| preen, peck_ground | upright plan with `mouth-open` (as the beak) |
| hunt | side-on plan, trot gait |
| dance, fly, celebrate (perks) | any plan. Fly uses `wing` if there is one |
| ball_up, head_tuck, chitter, belly_roll, panda_roll, prance, snuffle | **not offered**: each needs a drawing that only its species has |

Frame critters use their own clips instead (section 7.E1).

**Clip behaviours.** A frame critter's named clips (`act-dance`,
`act-wave` and so on) become behaviours with the id `clip:<name>`.
`behaviours.gd` gains a lookup that answers for ids it does not list. The
duration is the clip length times its loops, the cooldown is 30 s and the
weight is 1. The evaluator schedules them like any other behaviour.

### 4.7 Pins, grounding, size and hit bounds (all plans)

**Pins** are the joints: where a part attaches and turns. Each comes from one
of three places:
- **Shape Builder:** suggested from the geometry. The neck is the centre of
  the overlap between head and body. A hip is the top centre of its leg. The
  tail root is the tail point nearest the body. An ear root is the bottom
  centre of the ear. The player can drag any pin.
- **Part kit:** from the template's `pins` layer if the artist moved them,
  otherwise the template's defaults. They can be dragged in the importer.

**Validation** clamps each pin to a box around its default: within 60 units,
and hips must stay below the neck. It warns on anything the clamp moved.

**Grounding.** On save, each pose is moved down or up so that its lowest
opaque point sits on `ground_y` (262). For a legged walk pose that point is
the bottom of the legs at rest. `leg_len` is the hip-to-sole distance.
`stride_deg` and `leg_lift` take the plan's defaults, scaled by leg length.

**Size.** The cast is about 95 px tall at `critter_scale` 0.45 for a drawing
about 210 units tall. `critter_scale` = 0.45 × (210 / drawn height),
clamped to 0.3–0.7, then times the player's size choice (Small 0.8, Medium
1.0, Large 1.25, as stickers have). `speed_range` is the plan's default times
the speed choice.

**Hit bounds** per pose are the union of the parts' alpha bounding boxes in
the cache, plus 4 units. `head_height` is ground_y minus the eyes pin.

**Heads for clothes** are described in section 7, F1.

---

## 5. Data formats

### 5.1 The store

```
user://custom/<id>/
  custom.json      as 3.1 (name, size, speed, visits, enabled, sightings, from)
                   plus "kind": "sticker" | "kit" | "frames", "schema": 2, "rev": N
  image.png        stickers only (unchanged)
  frames/          stickers from v2.0 only (unchanged)
  kit.json         kits: see 5.2
  shapes.json      Shape Builder kits only: see 5.3
  parts/<part>.svg | parts/<part>.png    Part kit sources, sanitised; builder SVGs
  clips.json       frame critters: see 5.4
  clips/<clip>/<n>.png                   frame critters' frames, re-encoded
  cache/<part>.png | cache/atlas.png     rasterised once; rebuilt on edit or app version change
  thumb.png        128 px card picture for the Collection and the Homemade list
  sound.wav|.ogg   optional custom sound (7.B6)
  source.json      optional: the path of the file it was imported from, for Reload (7.C4)
```

- **Back compatibility.** A `custom.json` with no `kind` is a sticker, so 3.1
  stores load unchanged.
- **Forward safety.** Kits and frame critters **never write `image.png`**, so
  an older 3.1.x build skips them with a log line (`load_all` requires
  `image.png`). It does not show a broken critter. This is tested by running
  3.1.1's `load_all` code against a fixture store (7.A3).
- **Unknown keys** in any of these files are kept when re-saving, as
  `settings.gd` does.

### 5.2 `kit.json`

```json
{
  "schema": 1, "plan": "side", "gait": "trot", "app": "3.3.0",
  "faces": "left",
  "parts": ["walk-body", "head", "eyes", "leg-front", "leg-back", "tail", "ear-l"],
  "auto": {"leg-front-far": true, "leg-back-far": true, "body": true, "loaf-body": true,
           "eyes-closed": "arcs", "ear-r": "tint"},
  "pins": {"neck-walk": [112, 198], "hip-front": [118, 224], "hip-back": [196, 224],
           "tail": [226, 192], "eyes": [96, 150], "ear-l": [90, 140]},
  "derived": {"leg_len": 38, "ground_y": 262, "scale": 0.47,
              "hit": {"walk": [18, 36, 272, 226], "sit": [...], "loaf": [...]}},
  "head": {"cx": 104, "cy": 150, "rx": 60, "ry": 50, "eye_y": 152, "eye_dx": 24,
           "eye_r": 10, "chin": 196, "top": 100},
  "sound": "kitten",
  "made_with": "builder" | "svg" | "png" | "ora"
}
```

- `derived` is recomputed on every save. It is never trusted from an
  imported file.
- `head` holds the clothes metrics (7.F1).

### 5.3 `shapes.json` (Shape Builder)

```json
{
  "schema": 1, "plan": "side", "style": {"outline": "#5B3A29", "width": 6, "blush": true},
  "layers": {
    "head": [
      {"t": "ellipse", "x": 104, "y": 150, "w": 120, "h": 100, "rot": 0, "fill": "#F6C28F"},
      {"t": "ellipse", "x": 104, "y": 170, "w": 50, "h": 30, "fill": "#FFE9D6", "inside": true, "line": false}
    ],
    "eyes": [{"t": "eye", "preset": "big", "x": 92, "y": 150, "w": 22, "h": 26, "fill": "#3A2A22"}]
  },
  "auto": {"loaf-body": true},
  "pins": {"neck-walk": [112, 198]}
}
```

**Shape types:**

| Type | What it is | Fields |
|---|---|---|
| `ellipse` | Ellipse | x, y, w, h, rot |
| `rect` | Rounded rectangle | adds `r`, the corner radius |
| `tri` | Triangle | adds `r` (rounded corners) and `apex` (0–1, where the top point sits) |
| `drop` | Teardrop | x, y, w, h, rot |
| `heart` | Heart | x, y, w, h, rot |
| `star` | Star | adds `n`, the point count, 4–8 |
| `blob` | A closed smooth shape through 3–12 points (Catmull-Rom) | `pts` |
| `stroke` | An open curve through 2–8 points, with round caps | `pts`, `width` |
| `eye` | A preset eye: pupil, highlight and optional lash | `preset` |

**Flags on every shape:**
- `fill`: a `#RRGGBB` colour.
- `line`: outline on or off (default on).
- `inside`: clipped to the layer's other shapes. Use it for markings,
  bellies and spots.
- `flip`.

**Limits:**

| What | Limit |
|---|---|
| Shapes per layer | 60 |
| Shapes in all | 400 |
| Points per shape | 12 |
| Coordinates | −60 to 360 |
| Sizes | 2 to 400 |
| Name | up to 24 characters: letters, digits, spaces, `-'` and emoji |

### 5.4 `clips.json` (frame critters)

```json
{
  "schema": 1, "faces": "left", "ground": 262, "stride_px": 114,
  "clips": {
    "walk": {"frames": 8, "fps": 10, "loop": true},
    "sit":  {"frames": 4, "fps": 4, "loop": true},
    "act-wave": {"frames": 12, "fps": 12, "loop": false, "loops": 1}
  },
  "head": {"walk": [[96, 120, 1.0]], "sit": [[150, 110, 1.0]]}
}
```

- `head` is optional, with one entry per clip. An entry is `[x, y, scale]`:
  either one for the whole clip or one per frame. Clothes use it (7.F3).
- Clips are `walk` (required), `sit`, `nap`, `blink`, `held`, `thrown`,
  `land`, `climb` and `act-<name>` (up to 8). The fallbacks are in 7.E1.
- **Limits:**
  - 64 frames in all;
  - each frame within 300 x 280 units (stored at up to 2× for detail);
  - one atlas of at most 2048 x 2048.

### 5.5 Sharing

**Builder code**
- The format is `CRIT1-` + base64url(deflate(minified `shapes.json` +
  name)).
- A typical critter is 600–1,200 characters, which is fine for a chat
  message.
- On paste it is decoded, decompressed with a size cap, then validated
  against 5.3 and the limits. The app then writes its own SVGs from the
  numbers, so nothing in a code is ever parsed as SVG.

**`.critter` v3**
- A zip:
  - `manifest.json`: schema 3, kind, plan, `app_min`, a content hash;
  - `meta.json`: name, author (optional), licence (optional), `made_with`,
    and `ai_made` (set by the author, as in the options paper);
  - the kind's own files: `shapes.json`, or `kit.json` + `parts/`, or
    `clips.json` + `clips/`;
  - optional `sound`;
  - `thumb.png`.
- On install, everything goes through the same import path as a fresh import
  (sanitiser, re-encode, validation), never copied as it is.
- **Not included:** `cache/`, `source.json` and visit counts.

**`.critter` v2** (from v2.0) installs as a sticker, as 3.1's v2.0 folder
carry-over already does.

---

## 6. Problems and their solutions

These are the problems worked through before writing the steps. Each step
points back to the ones it handles.

**P1. A homemade head on a stock body.**
The options paper's fallback to the base species' art would mix styles.
- **Solution:** never fall back to cast art. Each plan has a small required
  core (4.1–4.4).
- Everything else either gets an automatic stand-in built from the critter's
  own art (tinted far legs, mirrored ears, a melted loaf) or drops the
  behaviours that need it.

**P2. Too many drawings.**
The kitten has 23 parts across three poses, and asking a player for that
kills the feature.
- **Solution:** one pose is required: walking for side-on and blob, plus
  sitting for faces-you and upright, where facing you is the point. Every
  other pose is automatic until the player draws it.
- **In the builder:** a pose starts as "Same as walking (automatic)". *Draw
  this pose* copies the walking shapes as a starting point, so a sitting pose
  is a few edits rather than a redraw.

**P3. Napping with no nap drawing shows no body.**
`critter.gd` hides `sit_body` in `loaf`, so a critter with no `loaf-body`
naps as a floating head.
- **Solution:** each kit plan overrides `_set_pose()` to show the fallback
  loaf: the walking body lowered and squashed, legs hidden. The fixture with
  only the required parts checks it on screen.

**P4. Ground, size and joints come out wrong for any drawing that isn't the
template's proportions** (a dachshund, a giraffe).
- **Solution:** grounding, size, `leg_len` and `hit_bounds` are computed on
  every save (4.7), never typed in. Pins are suggested, draggable and
  clamped.
- The importer shows the rig's joints over the art, with the critter walking
  beside it, so a bad pin is visible straight away.

**P5. Many shapes, many outlines.**
If every shape is drawn with its own outline, overlapping shapes show outlines
inside the silhouette. The cast has one outline round each part.
- **Solution:** draw each layer in two passes. First every outlined shape's
  stroke at twice the outline width, then every fill on top, in order. Only
  the outer edge of the merged silhouette shows.
- `inside` shapes (markings) are clipped to the union of the layer's other
  shapes with an SVG `clipPath`, and get no outline.
- Spike A1 confirms Godot's SVG rasteriser (ThorVG) draws this correctly.

**P6. The editor must feel responsive.**
Re-rasterising SVG on every mouse move might be too slow on integrated
graphics.
- **Solution:** the shape model produces polygons as well as SVG, since it
  needs them anyway for hit-testing. While the player drags, the canvas draws
  the polygons directly with Godot's drawing calls. When they let go, the
  layer is re-rasterised from SVG, so what they see settles on exactly what
  the critter will wear.
- Spike A1 measures both. If the SVG raster is under 8 ms for a 40-shape
  layer on Iris Xe, the polygon path is dropped and SVG is used throughout.

**P7. Matching layer names from many drawing apps.**
- **Inkscape:** `inkscape:label` on `<g inkscape:groupmode="layer">`.
- **Affinity:** layer name as `id`, with its own escaping.
- **Illustrator:** layer name as `id`, with `_x5F_` style escapes and `_1_`
  suffixes for duplicates.
- **Solution:** normalise every candidate name, then look it up in the plan's
  part list and an alias table (`body-walk` → `walk-body`, `eye` → `eyes`).
  - Normalising means: unescape `_xNN_`, lowercase, drop trailing `_N_`,
    replace spaces and underscores with `-`.
  - The importer lists what matched and what didn't, and lets the player pick
    a part for any layer that didn't match.
- Fixtures exported from each app go in the tests.

**P8. SVG features the rasteriser does not draw.**
Blur and drop-shadow filters, text, and some embedded images.
- **Solution:** the sanitiser drops them. The checklist names what was dropped
  in plain words: "Blur effects aren't supported, so they were left out",
  "Convert text to paths before exporting". Spike A1 lists exactly what
  ThorVG supports in this Godot version.

**P9. Raster apps export layers in different ways.**
- **Krita:**
  - its Export Layers plugin writes full-canvas PNGs;
  - it can also save `.ora` (OpenRaster), as GIMP and MyPaint can.
- **Procreate:** shares layers as full-canvas PNGs.
- **Photoshop:** Export Layers to Files trims each layer unless told not to.
- **Solution:** accept three forms:
  - a folder or zip of PNGs named after the parts, at the template's size or
    an exact multiple of it (2×, 3×, 4×);
  - `.ora`: a zip with `stack.xml` giving each layer's name and offset, read
    with `ZIPReader`;
  - trimmed PNGs plus their offsets in a `parts.txt`. This is mentioned only
    in the guide's Photoshop section.
- A PNG whose size is not a multiple of the template is refused, with the
  template's size in the message.

**P10. Hostile files.**
Files can be shared, so the import is an attack surface: zip bombs, path
traversal, SVG entity expansion, external references, giant images that
exhaust memory on decode, and absurd path counts.
- **ZIPs:**
  - at most 300 entries;
  - 40 MB uncompressed in all, 8 MB per entry;
  - names limited to `[A-Za-z0-9._/-]`, with no `..`, no leading `/` and no
    drive letters.
- **SVG:** parsed with `XMLParser` and written back out from a whitelist:
  - elements: `svg g path circle ellipse rect polygon polyline line defs
    clipPath mask linearGradient radialGradient stop`;
  - presentation attributes only;
  - no `<script>`, `<foreignObject>`, `<image>`, `<use>` that points outside
    the file, `<!ENTITY` or `<!DOCTYPE`;
  - at most 4,000 elements and a 2 MB file.
- **Images:** the PNG `IHDR` and GIF screen size are read from the header
  bytes **before** decoding. Anything over 4096 px a side is refused.
- **JSON:** a size cap of 256 KB and the schema validated.
- **Testing:** a fuzz pass in step G3 throws mutated fixtures at every
  importer.

**P11. Frame critters drift, skate and pop.**
Frames from different apps sit at different heights, walk cycles don't match
the walking speed, and loops don't close.
- **Solution:**
  - The importer finds the lowest opaque pixel across each clip and grounds
    the clip there, with a nudge control.
  - A `stride_px` slider is previewed live so the feet don't skate. This is
    what `still.gd`'s `ANIM_CYCLE_PX` does for v2.0 frames.
  - A checklist warns:
    - when the bottoms of walk frames vary by more than 6 px;
    - when the first and last frames differ a lot (the loop doesn't close);
    - when pixels touch the frame edge (clipped art).

**P12. Memory with many frames.**
At part scale a frame is about 190 KB, and 64 frames would be 12 MB per
critter.
- **Solution:** pack each critter's frames into one atlas with mipmaps,
  loaded when the critter first spawns and released 60 s after the last one
  leaves (section 3).
- The budget check (H3) is 150 MB of VRAM with every kind on screen.

**P13. GIF and APNG.**
Godot has no GIF decoder, and its PNG loader reads only the first frame of an
APNG.
- **Solution:** a small GIF decoder in GDScript (`gif.gd`, about 200 lines:
  LZW, disposal modes, transparency), decoding at most 64 frames.
- APNG is split by chunk into plain PNGs (`apng.gd`, about 120 lines). Both
  are tested against fixtures made by common tools.
- No new dependency.

**P14. Clothes on any head.**
Today clothes exist only as files drawn at build time for ten known heads.
- **Solution (decision 3):** port the item generators (`design/wear/*.py`,
  about 730 lines) to GDScript as `wear_draw.gd`. Clothes for a homemade head
  are then drawn from its own metrics, exactly as the build draws them for
  the cast.
- **Drift:** a parity test renders every item for every built-in species with
  both the Python output and `wear_draw.gd`, and fails on any difference.
- **Kept out:** species-only items (24) are excluded from homemade critters,
  and hoods hide `ear-l`/`ear-r`/`tuft`.
- **The alternative, an affine fit from a reference species,** is cheaper. It
  fails on very wide or very tall heads, where hats come out too small or
  float.

**P15. Two faces, one set of clothes.**
Faces-you critters carry clothes on the front face and move them for the
side face.
- **Solution:** `front.gd` inherits `two_head.gd`'s handling.
- `wear_crown`, `wear_neck`, `wear_walk_shift` and `wear_nap_shift` are
  computed from the two heads' metrics: the shift is the difference between
  the side and front crowns. `wear_side_scale` is the ratio of their widths,
  clamped to 0.7–1.0.
- With no side head, the shift is just the neck move between poses.

**P16. Homemade critters in pairs.**
Today they are excluded.
- **Solution:** a homemade critter may join a pair whose behaviours it can
  do. `pairs.gd` gains a check for each pair's needs:
  - sniff needs `nose_twitch` or `listen`;
  - stare_contest needs `look_at_cursor`;
  - play_bow needs `stretch`;
  - sit_together needs nap;
  - bump needs nothing.
- Species-specific pairs (kitten_tussle, hedgehog_defence and the others)
  stay species-only.
- **The existing bug fixed on the way:** `play_bow` calling `stretch` without
  `can_do`. A cast critter that can't stretch would show nothing. That fix is
  its own commit in B6.

**P17. Numbers in `host.gd` assume cast sizes.**
- **Solution:** the 36 px body centre, the 90 px confetti height and aura's
  `CROWN_LIFT` come from the critter: half its walk hit-box height, its hit
  top, and its head top above ground.
- For built-in species the existing constants are used unchanged, through an
  override that only kit plans implement.

**P18. The builder's window.**
The Settings window is 1100 x 760 with a 232 px sidebar. That is too tight
for a canvas, a layers panel, tools, a colour panel and a live preview.
- **Solution (decision 2):** a separate **Critter Studio** window with the
  same chrome as Settings, resizable, with a minimum of 1200 x 800 scaled by
  `UI.fit`. It is opened from the My critters page.
- It keeps the session open while the player watches their critter on the
  desktop.

**P19. Missing widgets.**
There is no colour picker, no themed text field and no file drop.
- **Solution:**
  - `gui/colour_picker.gd`:
    - swatches taken from the cast's own palette;
    - 12 recent colours;
    - a saturation and value square, a hue strip and a hex field.
  - `K.text_field()` in `controls.gd`.
  - File drop is handled through `Window.files_dropped` on critter windows and
    the Settings and Studio windows. A dropped file goes to the importer for
    its type.

**P20. Long work and a releasable `main`.**
- **Solution (decision 1):** every step merges into `main`. Anything not yet
  ready for players sits behind a `studio` gate with one switch per way in:
  `main.studio_on(&"kit")`, `&"shapes"`, `&"frames"` and `&"share"`.
- In the admin build, and with the `--studio` flag, every switch is on. In
  the player build a switch turns on in the milestone release that ships it
  (R1–R4), and its gate check is then deleted.
- Patch releases from `main` keep working at any time.

**P21. Upgrades and downgrades.**
- **3.1 to 3.2 and on:** stickers keep working (no `kind` means sticker).
- **Reinstalling an older version:** kits are skipped and not shown broken,
  because there is no `image.png` (5.1). They come back after updating again.
- **Every milestone is checked through the updater itself** (R1–R4): the
  previous public release is installed on the VM, offers the update, installs
  it, and the homemade critters are all still there.

**P26. A messy, confusing UI.**
There are five ways to get a critter (shapes, your own drawing app, an
animation, a picture, a friend's code or file), and each could grow its own
screens. Players need to see at once what each way is for, and that they all
end in the same thing: a critter.
- **Solution:** one home, **My critters**, built in A2 from the A0 design:
  - **Every homemade critter in one place**, whatever made it, each with a
    small badge for how it was made. Whether the ways also get their own
    lists or filters is the first question for the A0 design session; the
    starting point is one list with filter chips (All, Shapes, Drawn,
    Animated, Picture).
  - **One "Make a critter" entry** that explains the ways in plain words and
    by what the player has ("No drawing app? Build from shapes", "Draw in
    your own app", "Bring an animation", "Use a picture", "Got a code or a
    file?").
  - **Every critter opens the same detail view**: on or off, name, size,
    sound, Edit (opens whatever made it), Share, Delete.
  - The same words everywhere: the page, the Collection badges, the
    importers, the Studio and `making-critters.md`.
- **Design sessions** (A0 for the hub, C0 for importing, D0 for the Studio
  window) are made with Claude Design and the design skills, with the
  developer, before the code. Each approved design is saved under
  `design/studio/` with a note of what was decided.
- **Usability checks** at D7 and after each milestone release, from the
  tester's use of the real update.

**P22. Templates going stale.**
Once a template is published, artists draw against it.
- **Solution:** each template has a version (`walker-1`). The part list and
  pin defaults of a published version never change.
- A change means a new template version. The importer reads every version
  it knows.

**P23. Test data in the player build.**
Fixtures (the kitten-as-kit, hostile files, app exports) must not ship.
- **Solution:** fixtures live in `godot/test_data/`, which the player and
  admin presets exclude.
- `run-tests.ps1` and CI gain a check that the exported pack has no
  `test_data/` paths. CI already checks this for the Admin scripts (K6), so
  the new check sits next to that one.

**P24. Players drawing other people's characters.**
On their own desktop this is their business.
- **Solution:** for sharing, the install dialog says "Only install critters
  from people you trust", as v2.0 did. `meta.json` carries an optional
  author and licence.
- There is no hosted gallery, so there is nothing to moderate (decision 6).

**P25. A mismatch between the editor preview and the desktop critter.**
- **Solution:** the Studio's live preview is a real kit critter, rendered with
  `critter_view.gd` from a temporary in-memory kit (`custom:_preview`, as the
  sticker importer does). What the player sees walking is exactly what will
  walk.

---

## 7. Steps

Each step lists:
- the files;
- what to build;
- the Admin buttons and audit rows (CLAUDE.md requires them for anything the
  player can see or trigger);
- the tests;
- **Done when**, the check that closes it.

Phase order: **A** groundwork → **B** kit rigs → **C** Part kit → **D** Shape
Builder → **E** frame critters → **F** clothes → **G** sharing → **H**
release. Milestone releases go live through the updater after C (R1, 3.3.0),
D (R2, 3.4.0) and E (R3, 3.5.0); H4 is the last (R4, 3.6.0).

### Phase A: groundwork

**A0. Design session: My critters and Make a critter.** (P26) *With the
developer.*
- **What:** design the player's way in, with Claude Design and the design
  skills, going back and forth until it is approved:
  - the My critters page: one list of every homemade critter, and whether
    the ways in also get their own lists, tabs or filters;
  - the Make a critter chooser: how the five ways are explained and picked;
  - the shared detail view for one critter;
  - where it lives (a Settings page after Critters, its own window, or
    both), and how the Critters page's "Your own" tile and the Collection
    lead to it;
  - empty states (no critters yet) and the words used for each way.
- The design is for the Godot app, so it is drawn in the app's own look
  (`design/` GUI mock-ups, `gui/theme.gd`), not as a web page.
- **Done when:** the developer approves the design. It is saved in
  `design/studio/my-critters/`, and the decisions are in the log. A2 and
  the later steps that add screens follow it.

**A1. Rasteriser spike.** (P5, P6, P8)
- **Files:** `tools/studio_spike.gd`, a headless script that is not shipped.
- **What:**
  1. Time `Image.load_svg_from_string` at `PART_SCALE` for layers of 10, 40
     and 60 shapes, with and without `clipPath`.
  2. Render the two-pass outline (P5) and check the inner outlines are
     hidden.
  3. Probe ThorVG support for: `clipPath`, `mask`, linear and radial
     gradients, `stroke-linejoin` round, `stroke-linecap` round, `opacity`,
     `fill-rule` evenodd, `<filter>`, `<text>`, and `<image>` with a data
     URI.
- Run it on this PC (headless) and on the VM, which has no GPU, as the
  worst case.
- **Done when:** the results table is pasted into this doc under A1, and P6's
  choice (polygons while dragging, or SVG throughout) is recorded.
- **Results (2026-11-24, Godot 4.7, `tools/studio_spike.gd`).** Median of
  15 rasterisations of one two-pass layer, in ms. "PC" is this PC (Iris Xe;
  ThorVG rasterises on the CPU, so the GPU does not matter). "VM" is the test
  VM (i5-10210U, virtualised), the worst case.

  | Shapes | clipPath | PC x0.75 | PC x1.2 | VM x0.75 | VM x1.2 |
  |---|---|---|---|---|---|
  | 10 | no | 0.33 | 0.44 | 1.06 | 1.87 |
  | 10 | yes | 0.44 | 0.66 | 1.20 | 1.79 |
  | 40 | no | 1.10 | 1.78 | 3.42 | 4.37 |
  | 40 | yes | 1.61 | 2.12 | 4.15 | 5.63 |
  | 60 | no | 1.66 | 2.13 | 4.57 | 5.50 |
  | 60 | yes | 2.21 | 3.36 | 8.44 | 8.30 |

  - **P6 decided: SVG throughout.** A 40-shape layer is under 2 ms on this PC
    and under 6 ms on the VM. The canvas re-rasterises only the layer being
    edited, at most once a frame. The shape model still makes polygons, for
    hit-testing only.
  - **P5 confirmed:** with one stroke per shape, an outline shows inside the
    silhouette; with the two-pass layer it doesn't, the outer edge keeps a
    4-unit outline, and `clipPath` markings stay inside the union.
  - **P8, what ThorVG draws:** `clipPath`, `mask`, linear and radial
    gradients, round joins and caps, `opacity`, `fill-rule` evenodd,
    `feGaussianBlur`, `<image>` with a PNG data URI (`href` and
    `xlink:href`), `<use>`, transforms, `style` attributes and `<style>`
    classes. **Not drawn:** `<text>` (no fonts), so the importer still says
    "Convert text to paths". Blur is drawn, so the sanitiser (C2) may keep
    `feGaussianBlur` and drop only other filter primitives.

**A2. Studio gate, My critters page and widgets.** (P19, P20)
- **Files:** `main.gd`, `gui/settings_window.gd`, `gui/settings_pages.gd`,
  `gui/controls.gd`, new `gui/colour_picker.gd`, `export_presets.cfg`,
  `build-v3.ps1`, `admin.gd`, `gui/admin_page.gd`.
- **What:**
  - **The gate:** `main.studio_on(way)` (P20) is true for every way in the
    admin build or with `--studio`, and false in the player build until that
    way's milestone release.
  - **The My critters page**, laid out as approved in A0. It ships to players
    in this step, since stickers already exist:
    - The System page's *Custom critters* list and sticker import move here,
      into the one list and the Make a critter chooser.
    - The Critters page's "Your own · Soon" tile opens this page.
    - In the chooser, ways that are still gated show nothing to players. In
      the admin build they open placeholders at this stage.
  - **`K.text_field()`.** Moved from `importer.gd`'s hand-styled LineEdit
    (:111–128), which is then switched to use it.
  - **`colour_picker.gd`**, as described in P19. It returns a `#RRGGBB`.
- **Admin:**
  - Buttons: *Open My critters* (`open:my_critters`) and *Colour picker
    test*, which opens it in a dialog.
  - Audit rows: "My critters lists every homemade critter and imports a
    picture" and "Colour picker returns the colour picked".
- **Tests:** `settings_test.gd` still passes, since no settings keys change.
- **Done when:** on the VM, the sticker import and the list work from the new
  page in the player build, which shows no gated ways, and the admin build
  shows the placeholders. The Settings tour screenshots are in the log. This
  step can go out as a small update on its own.

**A3. Store schema 2.** (P21, P23, section 5.1)
- **Files:** `customs.gd`, `customs_test.gd`, new `godot/test_data/` and its
  exclusion in `export_presets.cfg`, `run-tests.ps1`, the CI workflow.
- **What:**
  - `kind`, `schema`, `rev` and `thumb.png`.
  - `load_all()` loads kits and frame critters when the gate is on, and
    skips them, with a log line, when it is off. Stickers load as now.
  - The texture release by reference count for `custom:` keys (section 3),
    and cache keys with `@rev`.
  - **Keep unknown keys** on re-save.
- **Tests:**
  - A 3.1 store loads unchanged.
  - A kit folder is skipped by the 3.1.1 `load_all` logic. The 3.1.1 version
    of the function is copied into the test as a frozen reference.
  - Unknown keys survive a save.
  - Textures are freed 60 s after release (simulated clock).
  - The exported pack contains no `test_data/` (CI).
- **Done when:** all of the above pass locally and in CI.

**A4. Gaits.** (section 4.5)
- **Files:** new `critters/kit/gaits.gd`, `gaits_test.gd`.
- **What:** every gait in the 4.5 table as static functions, with the
  constants copied and their source line cited.
- **Tests:** the 4.5 checks, including parity with rabbit hop, duckling
  waddle, turtle plod, squirrel dart, otter slide, unicorn bounce, hedgehog
  scurry and panda sway at sampled phases.
- **Done when:** `gaits_test.gd` passes.

### Phase B: kit rigs

**B1. Side-on plan and the kit data layer.** (P1–P4, sections 4.1, 4.6,
4.7)
- **Files:**
  - new `critters/kit/kit_data.gd` and `critters/kit/side.gd`;
  - `customs.gd`: kit loading, raster cache, the behaviour table, `_row` for
    kits;
  - `species.gd`, if the row needs a new field;
  - `main.gd`: `--species=custom:<id>` already works; add
    `--kit-dir=PATH` to load a single kit folder for tests;
  - fixture `test_data/kits/kitten_side/`.
- **What:**
  - **`kit_data.gd`:**
    - read `kit.json`;
    - set the rig's variables;
    - load cache textures, and rasterise any that are missing;
    - compute `derived` (grounding, scale, leg length, hit bounds) when
      saving a kit;
    - build the fallbacks in 4.1;
    - build `idles` from the 4.6 table.
  - **`side.gd`:**
    - `_define` from data;
    - `_set_pose` override for P3 (fallback sit with legs, fallback loaf);
    - the gait hooks to `gaits.gd`;
    - the new optional parts (`head-front`, `wing`, `back-extra`,
      `front-extra`) in `_build_rig` / `_build_head_extras`;
    - `region_rect` that covers them.
  - **Fixture: the kitten as a kit.** The kitten's own `walk-body`, legs,
    head, eyes, ears and tail SVGs, with pins taken from `kitten.gd`'s
    constants. A second fixture has only the required parts.
- **Admin:**
  - Buttons: *Spawn the kitten kit* and *Spawn the bare kit*.
  - Audit rows: "Kitten kit walks, sits, naps and blinks like the kitten" and
    "Bare kit naps with a body and blinks".
- **Tests (`kit_test.gd`):**
  - The kit loads.
  - The derived numbers for the kitten fixture are within 2 units of
    `kitten.gd`'s.
  - A missing required part is refused with its name.
  - The behaviour table never gives the bare kit tail or ear behaviours.
  - The fallback loaf has a visible body.
- **Done when:** on the VM, the kitten kit and the real kitten walk side by
  side and look the same apart from the kitten's own species moves.
  Screenshots and a 20 s capture are in the log.

**B2. Faces-you plan.** (P15, section 4.2)
- **Files:** `critters/kit/front.gd`, fixture `test_data/kits/otter_front/`
  plus a no-side-head fixture.
- **What:**
  - Extends `two_head.gd`, with `_define` from data.
  - The panda-style fallback when there is no `head-side`.
  - The gaits plod, scurry, dart, slide, bounce and sway.
- **Admin:**
  - Buttons: *Spawn the otter kit* and *Spawn the one-face kit*.
  - Audit row: "Otter kit sits facing you and walks side-on".
- **Tests:** loads, derived numbers against `otter.gd`, and the one-face kit
  keeps its front face while walking.
- **Done when:** on the VM, the otter kit and the otter look the same.

**B3. Upright plan.** (section 4.3)
- **Files:** `critters/kit/upright.gd`, fixture
  `test_data/kits/duckling_upright/`.
- **What:**
  - The waddle and hop.
  - Wings: flap in groom (as the duckling's fluff-up), shake_off and
    celebrate.
  - The sprung `tuft`.
  - The ball loaf fallback.
- **Admin:** a spawn button and an audit row, as in B1.
- **Tests:** loads, and derived numbers against `duckling.gd`.
- **Done when:** on the VM, it is side by side with the duckling.

**B4. Blob plan.** (section 4.4)
- **Files:** `critters/kit/blob.gd`, fixtures `test_data/kits/slime/`
  (bounce), `ghost/` (float) and `snake/` (slither), drawn by hand for the
  tests.
- **What:**
  - The four blob gaits.
  - Eyes on the body when there is no head.
  - The melt loaf.
  - Climbing as a slide up the wall: override `_climb_params`.
  - Throws land with a squash. A float blob lands softly and rises back to
    its hover height.
- **Admin:**
  - Buttons: *Spawn slime*, *Spawn ghost*, *Spawn snake*.
  - Audit row: "Blobs bounce, float and slither; nap melted; climb".
- **Tests:** loads, idles contain no legged behaviours, and the float height
  stays within 10–20 units.
- **Done when:** all three walk, nap, get thrown, climb and get popped on the
  VM.

**B5. Custom sounds.**
- **Files:** `customs.gd`, `host.gd` (where the sound is played), and the
  sound card on the My critters page.
- **What:**
  - Choose a cast sound (as stickers do) or import a WAV or OGG.
  - Imports are limited to 2 s and 500 KB. The file is decoded and re-saved
    (WAV via `AudioStreamWAV`, OGG via `AudioStreamOggVorbis.load_from_buffer`),
    and played at the same volume as the cast.
- **Admin:** button *Play a homemade sound*; audit row "Imported sound plays
  on pop".
- **Tests:** too long, too big and wrong type are refused, and a good file
  round-trips.
- **Done when:** the audit row passes on the VM.

**B6. Pairs and host numbers for homemade critters.** (P16, P17)
- **Files:** `pairs.gd`, `host.gd`, `aura.gd`, the kit plan scripts.
- **What:**
  - **Pairs:** the generic pairs gain need-checks, and kits may join them.
  - **The fix, as its own commit:** gate `play_bow`'s stretch with `can_do`.
  - **Host numbers:** the body centre, confetti height and crown lift come
    from the critter (P17).
- **Admin:**
  - Button: *Pair the kitten kit with the kitten*.
  - Audit row: "Homemade critters join generic pairs only".
- **Tests:** `pairs_test` cases: a kit never gets kitten_tussle, a blob never
  gets play_bow, and a cast critter without stretch skips play_bow's stretch.
- **Done when:** the tests pass, and a kit-and-cast sniff and sit_together
  play on the VM.

### Phase C: Part kit (players' own drawing software)

**C0. Design session: importing.** (P26) *With the developer.*
- **What:** design one import flow that the Part kit (C4), the sticker
  importer and the frame importer (E3) all share, following the A0 design:
  - choosing or dropping a file, and what each kind of file becomes;
  - the preview, the list of found and missing parts with what each costs,
    and the warnings;
  - naming and keeping, and Reload;
  - where the templates and `making-critters.md` are offered.
- **Done when:** the developer approves it. It is saved in
  `design/studio/import/`, with the decisions in the log.

**C1. Templates.** (P22)
- **Files:** new `design/templates/build.py`, its output in
  `godot/templates/`, which ships.
- **What:** for each plan, `side-1.svg`, `front-1.svg`, `upright-1.svg` and
  `blob-1.svg`. Each has:
  - one Inkscape layer per part, with the part name as both `inkscape:label`
    and `id`;
  - a locked `guide` layer: a faint cast critter (the kitten, otter or
    duckling; for the blob, the slime fixture), the frame, the ground line
    and notes such as "draw facing left", "overlap at the joints" and
    "keep lines bold";
  - a `pins` layer with one small named circle per pin.
- Optional parts are marked in the layer name, for example
  `tail (optional)`. The suffix is stripped when matching.
- Each template also has a `*-guide.png` for raster apps: the same picture
  flattened, at 2× size (600 x 560).
- **Done when:**
  - every template opens in Inkscape with its layers named;
  - re-importing an untouched template gives a kit that is the guide critter
    itself (the round trip, C4's test);
  - the PNGs are exactly 2× the frame.

**C2. SVG sanitiser and layer splitter.** (P7, P8, P10)
- **Files:** new `svg_clean.gd`, `svg_clean_test.gd`, and fixtures in
  `test_data/svg/`: an Inkscape export, an Affinity export, an Illustrator
  export, plus hostile files.
- **What:**
  - **`clean(text)`:** the whitelist from P10, which returns the clean text
    and a list of what was dropped.
  - **`split(text)`:** finds the layer groups, normalises their names and
    matches them with aliases (P7). For each part it returns an SVG with the
    document's `viewBox` and `<defs>` and only that layer. Layer transforms
    are kept.
  - Pins are read from the `pins` layer.
  - A non-matching document (no layers) is reported as "no layers found",
    with a pointer to the template.
- **Tests:**
  - each app fixture splits into the right parts;
  - each hostile file is cleaned or refused (entity bomb, external `href`,
    `<script>`, `<foreignObject>`, 50,000 paths, 10 MB);
  - the clean output re-parses.
- **Done when:** `svg_clean_test.gd` passes.

**C3. Raster imports.** (P9, P10)
- **Files:** new `raster_kit.gd` (PNG folder or zip, and `.ora`), tests, and
  fixtures: a Krita `.ora`, a PNG folder at 2×, a Photoshop trimmed set with
  `parts.txt`, and bad sizes.
- **What:**
  - Read the header before decoding (P10).
  - Check the size against the template (an exact multiple).
  - Downscale to 1× for the cache, keeping the 2× source in `parts/` for
    zoom.
  - Match names as in P7.
  - `.ora`: parse `stack.xml` for names and offsets, and composite each layer
    into a full-canvas image.
- **Tests:** each fixture imports, bad sizes are refused with the template
  size in the message, and an oversized header is refused without decoding.
- **Done when:** the tests pass.

**C4. The kit importer.** (P4, P25)
- **Files:** new `gui/kit_import.gd` (opened from Homemade › Import
  drawings), `customs.gd` (`add_kit`), and `critter_view.gd` if the preview
  needs a pose control.
- **What:**
  1. Choose a plan, with pictures of each.
  2. Pick a file: SVG, a PNG folder, a zip or `.ora`.
  3. A checklist: each part found or missing, and what a missing part costs
     ("no tail: no tail swish"); anything the sanitiser dropped; layers that
     didn't match, with a drop-down to assign them.
  4. **Joints:** the art with the pins drawn on it, draggable. The critter
     walks beside it live, with buttons to make it sit, nap, blink and look.
  5. Name, size, speed, gait (that plan's gaits) and sound.
  6. Keep.
- **Get the drawing templates** saves the four SVGs and guide PNGs to a
  folder the player picks.
- **Reload from file:**
  - `source.json` remembers where the kit came from.
  - In the Homemade list, the kit's *Reload* re-imports it, keeping its
    pins, name and settings.
  - While the importer is open, the source file is checked every 2 s, and
    the preview updates when it changes. That way an artist can keep their
    app and the preview side by side.
- **Admin:**
  - Buttons: *Import the test template* (the round trip) and *Import the
    Krita fixture*.
  - Audit rows: "Template round trip gives the guide critter", "Missing
    parts are listed with their cost" and "Reload picks up a changed file".
- **Tests:** the round trip in `kit_test.gd`: template, then import, then
  derived numbers equal to the fixture's.
- **Done when:** on the VM, a kit drawn in Inkscape and one exported from
  Krita (the fixtures) import, walk and reload. The tester's own drawing goes
  through it after R1.

**C5. Drop a file to import.** (P19)
- **Files:** `host.gd` and `gui/settings_window.gd`: connect
  `files_dropped`; route by extension to the sticker importer, the kit
  importer, the frame importer (from E) or the `.critter` installer (from G).
  Behind the gate.
- **Admin:** button *Simulate a drop of the test template*; audit row
  "Dropping a file opens the right importer".
- **Done when:** a drop onto a critter on the VM opens the kit importer.

**R1. Release 3.3.0: "Draw your own critters".** Turns on the `kit` way:
- the four plans;
- the Part kit with its templates, and drop-to-import;
- custom sounds;
- pairs.

Follow the milestone release steps in section 9.

### Phase D: Shape Builder

**D0. Design session: the Studio window.** (P18, P26) *With the developer.*
- **What:** design the Shape Builder's window, following the A0 design:
  - the canvas, frame and ground line;
  - layers grouped by pose, and how missing parts are shown;
  - the shape tools, the colour panel and the live preview;
  - picking a starter, placing pins, saving, and going back to My critters;
  - what a first-time player sees.
- **Done when:** the developer approves it. It is saved in
  `design/studio/builder/`, with the decisions in the log. D2–D6 follow it.

**D1. Shape model and SVG writer.** (P5, P6, section 5.3)
- **Files:** new `studio/shapes.gd` and `studio/shape_svg.gd`, and
  `shapes_test.gd`.
- **What:**
  - **Model:** each shape type in 5.3, with:
    - its outline as a polygon (for hit-testing and the drag preview);
    - its SVG element;
    - validation against the limits.
  - **Writer:** `shapes.json` → one SVG per part:
    - the two-pass outline;
    - `inside` clips;
    - eye presets;
    - blush;
    - the automatic parts:
      - closed-eye arcs at each `eye` shape;
      - tinted far legs and ears;
      - the mirrored ear;
      - the loaf and sit stand-ins, written as real SVG so the rig sees ordinary
        parts.
  - **Pin suggestion** from the geometry (4.7).
- **Tests:**
  - every shape type round-trips (JSON to model to JSON);
  - out-of-range values are clamped or refused;
  - the outline trick's raster has no inner outline pixels (a sampled check
    on a two-ellipse layer);
  - suggested pins on a starter are within 6 units of the hand-placed ones.
- **Done when:** `shapes_test.gd` passes.

**D2. Studio window shell.** (P18, decision 2)
- **Files:** new `gui/studio/studio_window.gd`, `gui/studio/canvas.gd` and
  `gui/studio/layers_panel.gd`.
- **What:**
  - The window: same chrome as Settings, resizable, with a minimum size.
  - The canvas: the 300 x 280 frame with 120 units of headroom shown (for
    hats), the ground line, a faint guide critter (can be switched off),
    zoom from 50% to 400%, pan, and a pixel grid at high zoom.
  - The layers panel, grouped by pose (Shared, Walking, Sitting, Napping).
    Each part has show/hide and lock, "automatic" parts are marked, and
    *Draw this pose* copies from walking (P2).
  - The other layers are shown faintly so the player draws a part in place.
- **Admin:** button *Open the Studio*; audit row "Studio opens at minimum
  size on a 1366 x 768 screen".
- **Done when:** the window opens, pans and zooms on the VM at 100% and
  150% scale.

**D3. Shape tools.**
- **Files:** `gui/studio/tools.gd`, `gui/studio/history.gd`.
- **What:**
  - **Adding:** one button per shape type. A click on the canvas places the
    shape at a default size.
  - **Selecting:** click; Shift-click adds to the selection; drag-select.
  - **Handles:** move; scale (Shift keeps the ratio); rotate (Shift snaps to
    15°); point handles on `blob` and `stroke`; a corner-radius handle on
    `rect` and `tri`.
  - **Shape commands:** bring forward, send back, mirror, duplicate
    (Ctrl+D), delete (Del), and nudge with the arrow keys (Shift for 10).
  - **Live symmetry** on front-facing layers: shapes on one side are mirrored
    to the other as you draw.
  - **Undo and redo** (Ctrl+Z, Ctrl+Y). Each action is a snapshot of the
    layer, capped at 200.
  - **Copy and paste** between layers and poses.
  - **Snapping** to the ground line and the frame centre.
- **Tests:** `history_test.gd` (undo and redo across 50 actions restores
  exactly) and hit-testing on rotated shapes.
- **Done when:** an Admin script (*Build the test critter by script*) drives
  the tools to make a small critter. The output matches a stored
  `shapes.json`.

**D4. Colour and style.**
- **Files:** `gui/studio/style_panel.gd`, plus `colour_picker.gd` from A2.
- **What:**
  - Fill colour.
  - Outline on or off per shape.
  - *Marking* (sets `inside`).
  - Eye presets: big, sleepy, sparkly, simple dot.
  - Blush on or off.
  - A palette row of the colours used in this critter, for re-use.
  - The outline colour and width are fixed to the cast's style. The player
    can't change them, which is what keeps homemade critters looking like
    they belong.
- **Done when:** recolouring the test critter updates the canvas and the
  preview.

**D5. Starters.**
- **Files:** `godot/studio/starters/*.json`, written by hand in the builder
  and saved.
- **What:** two starters per plan:

  | Plan | Starters |
  |---|---|
  | Side-on | round cat, floppy dog |
  | Faces you | bear, round mouse |
  | Upright | chick, penguin |
  | Blob | slime, ghost |

  Plus *Blank*. Each starter has every automatic pose left automatic, so a
  new player only sees what they need to change.
- **Admin:** button *Spawn every starter*; audit row "Every starter saves as
  a kit that walks".
- **Done when:** all eight walk on the VM.

**D6. Preview, pins and save.** (P4, P25)
- **Files:** `gui/studio/preview.gd`, `customs.gd` (`add_kit` from shapes).
- **What:**
  - **Live preview:** a real kit critter walks beside the canvas, with
    buttons to sit, nap, blink, look and *Try clothes* (after F).
  - **Pins mode:** shows the suggested pins on the canvas, draggable.
  - **Save:** validate, write `shapes.json` and the SVGs, rasterise, make the
    thumbnail, and add the critter to the Homemade list.
  - **Edit later:** *Edit* in the Homemade list opens the Studio with its
    `shapes.json`.
  - Closing with unsaved changes asks first.
- **Admin:** button *Save the test critter*; audit rows "Builder critter
  arrives, walks, naps and blinks" and "Edit then save updates the critter on
  screen" (the `@rev` cache key).
- **Done when:** on the VM, a critter built from the round-cat starter with
  changes arrives on the desktop. It is then edited, and the critter on
  screen updates.

**D7. Usability pass.**
- Use the D3 to D6 flows the way a new player would.
- Fix what is confusing: tooltips on every tool, an empty-state hint on each
  layer ("Add a shape to draw the tail"), and keyboard shortcuts listed in a
  `?` panel.
- Any feedback from the tester's use of 3.3.0 that touches the shared
  screens is worked in here too.
- **Done when:** the developer has walked through the flows and signed them
  off, and every issue found is fixed or logged.

**R2. Release 3.4.0: "Build a critter from shapes".** Turns on the
`shapes` way. Follow the milestone release steps in section 9.

### Phase E: frame critters

**E1. Clip player.** (P11, P12, sections 4.6 and 5.4)
- **Files:** new `critters/kit/frames.gd`, `customs.gd` (frame kind, atlas),
  `behaviours.gd` (lookup for `clip:` ids), fixture
  `test_data/frames/pixel_cat/`.
- **What:**
  - Extends `critter.gd`. It keeps movement, modes, host, edges, throws,
    climbing (the host rotates it) and dizzy (the host spins it).
  - It replaces the part rig with one Sprite2D on the atlas.
  - **Mode picks the clip:**

    | Mode | Clip | Falls back to |
    |---|---|---|
    | walk | `walk` | none (required) |
    | sit | `sit` | `walk` frame 0 |
    | nap | `nap` | `sit` |
    | held | `held` | `sit` |
    | airborne | `thrown` | `held` |
    | landing | `land` | a squash |
    | wall | `climb` | `walk` |
    | blink | `blink`, in place of sit for one play every few seconds | none |

  - `act-*` clips run as `clip:` behaviours.
  - Walk speed follows `stride_px`.
  - Art faces left; `faces: right` flips it.
  - `region_rect` and the hit bounds come from the union of the clip's frame
    alpha boxes.
- **Admin:** button *Spawn the pixel cat*; audit row "Frame critter walks,
  sits, naps, plays its act clips, climbs and is thrown".
- **Tests:** `frames_test.gd`: fallbacks, clip behaviours appear in idles,
  the atlas is within 2048, and frames are released 60 s after the last
  instance.
- **Done when:** on the VM, the pixel cat does everything in the audit row.

**E2. Frame formats.** (P13)
- **Files:** new `frames_import.gd`, `gif.gd`, `apng.gd`, tests, and fixtures
  for each format (made with Aseprite, Krita, ezgif and ffmpeg-style tools).
- **What:**
  - a folder per clip of numbered PNGs;
  - a sprite sheet with a grid (rows, columns, count);
  - Aseprite JSON + PNG, where frame tags become clips;
  - GIF, one file per clip;
  - APNG;
  - a zip of any of these.
  - Every frame is re-encoded on import.
- **Tests:**
  - each fixture decodes to the right frame count and size;
  - GIF disposal modes 1, 2 and 3 and transparency are correct (pixel
    checks);
  - the 64-frame cap holds;
  - an oversized header is refused.
- **Done when:** the tests pass.

**E3. Frame importer.** (P11)
- **Files:** new `gui/frames_import.gd`.
- **What:**
  - Assign files to clips; a single sheet or Aseprite file fills in its
    clips.
  - Per clip: fps, loop, and loops for act clips.
  - Facing.
  - Automatic grounding with a nudge.
  - A stride slider with a live preview.
  - The P11 checklist.
  - Name, size and sound.
  - Keep, and Reload (as in C4).
- **Admin:** button *Import the pixel cat sheet*; audit row "Frame import
  warns about a loop that doesn't close".
- **Done when:** on the VM, the fixtures for every format import and walk.

**R3. Release 3.5.0: "Animated critters".** Turns on the `frames` way.
Follow the milestone release steps in section 9.

### Phase F: clothes on homemade critters

**F1. Head metrics.** (P15, P17)
- **Files:** `kit_data.gd`, `studio/shape_svg.gd`, `gui/kit_import.gd`.
- **What:**
  - **Builder kits:** the metrics are exact from the shapes:
    - the head ellipse is the fit of the head layer's outline;
    - the eyes come from the `eye` shapes;
    - the chin is the bottom of the head layer;
    - `top` is the crown.
  - **Part kits:** the head is fitted from the `head` part's alpha (bounding
    ellipse) and the eyes from `eyes`' alpha blobs. The importer then shows
    the ellipse with a hat on it ("Where's its head?") so the player can
    adjust it.
  - **Front plans:** also the side head's metrics and the computed `wear_*`
    values (P15).
  - Stored in `kit.json` `head`.
- **Tests:** the metrics of the kitten-kit fixture are within 4 units of
  `build.py`'s `SPECIES["kitten"]`.

**F2. Clothes drawn at runtime.** (P14, decision 3)
- **Files:** new `wear_draw.gd` (a port of `design/wear/common.py`,
  `build.py` and `items_*.py`), `wear.gd` (`svg_for_kit(id, metrics, dye)`),
  `critter.gd` (`wear()` takes the SVG text from a hook the kit plans
  override), and `wear_draw_test.gd`.
- **What:**
  - Port every item's draw function and its helpers.
  - Kits draw from their own metrics. The result is cached per kit, item and
    dye, and released with the kit.
  - Species-only items are never offered to homemade critters: the Shop's
    preview and dressing up both filter on `Wear.only()`.
  - `hides` for kits: hoods hide `ear-l`, `ear-r`, `tuft` and `head-front`.
- **Parity test:** for each built-in species and each item, the GDScript SVG
  rasterised equals the shipped `art/wear/<item>/<species>.svg` rasterised,
  within 1% of pixels at alpha difference > 8. It fails on any item that
  drifts.
- **Admin:**
  - Buttons: *Dress the kitten kit in everything* (cycles items) and *Make
    the clothes contact sheet*, which writes a PNG of every item on three
    awkward test heads (wide, tall, tiny) to the scratch folder.
  - Audit row: "Clothes fit homemade heads (contact sheet reviewed)".
- **Done when:**
  - the parity test passes;
  - the contact sheet has been reviewed;
  - any item that looks wrong on an awkward head goes on a `FITS_BADLY`
    list in `wear.gd` and is hidden for kits, rather than being fixed one
    by one.

**F3. Clothes on frame critters.**
- **Files:** `gui/frames_import.gd`, `frames.gd`.
- **What:**
  - Optional *Where's its head?*. Per clip, mark the head on the first
    frame, and on any later frames where it moves. The frames in between
    are interpolated.
  - Clothes are drawn from a reference metrics set scaled to the marked size
    and moved per frame.
  - With no marks, clothes are off for that critter, and the Shop says so.
- **Admin:** button *Dress the pixel cat*; audit row "Frame critter with head
  marks wears a hat that follows its head".
- **Done when:** the audit row passes on the VM.

### Phase G: sharing

**G1. Builder codes.** (section 5.5)
- **Files:** new `share.gd` and `share_test.gd`, and the My critters page:
  *Copy code* on builder critters, plus *Paste a code*.
- **What:** encode and decode as in 5.5. A pasted code opens a preview with
  the name and the critter walking, and offers *Keep* or *Edit in Studio*.
- **Tests:**
  - round trip;
  - a code over the size cap or with bad numbers is refused;
  - a decompression bomb (a tiny code that inflates past the cap) is refused
    without allocating.
- **Admin:** button *Copy and paste the test critter*; audit row "A code
  round-trips to the same critter".

**G2. `.critter` v3 files.** (P10, P24, section 5.5)
- **Files:** `share.gd`, the install dialog in `gui/`, the C5 drop routing.
- **What:**
  - **Export** from the Homemade list: *Save as file*.
    - Builder critters carry `shapes.json`.
    - Part kits carry their parts.
    - Frame critters carry their clips.
    - Stickers can be exported only if decision 5 says so.
  - **Install:** pick a file or drop it. A dialog shows the name, the author,
    the licence, the critter walking, and "Only install critters from people
    you trust". Nothing is written until *Install*.
  - **v2.0 `.critter` files** install as stickers.
- **Admin:**
  - Buttons: *Export and re-install each test critter* and *Install the v2.0
    test file*.
  - Audit row: "Every kind round-trips through a file".
- **Tests:**
  - a round trip for each kind;
  - an `app_min` above this version is refused with a message;
  - a manifest whose hash doesn't match is refused.

**G3. Hostile-file pass.** (P10)
- **Files:** `tools/fuzz_import.gd`, a headless script that is not shipped.
- **What:** mutate every fixture (truncate, flip bytes, inflate sizes, rename
  entries) and feed the results to every importer, 2,000 cases each.
- **Done when:** nothing crashes, hangs over 5 s or allocates over 1 GB. Any
  finding is fixed and its case added to the unit tests.

Clothes (F) and sharing (G) ship together with H in R4. A smaller update
can carry clothes earlier if the tester wants to try them.

### Phase H: Collection, docs and release

**H1. Collection.**
- **Files:** `gui/collection.gd`.
- **What:**
  - The Homemade row shows every kind with a small badge (Built, Drawn,
    Animated, Picture).
  - Live previews are capped at 12. The rest show `thumb.png` until hovered.
- **Admin:** existing `open:collection` with 20 homemade critters; audit row
  "Homemade row caps live cards at 12".

**H2. Docs.**
- **`docs/making-critters.md`** (public, linked from the importer and the
  Studio's `?`):
  - the three ways in;
  - the four plans with pictures;
  - each drawing app's export steps (Inkscape, Affinity, Illustrator, Krita,
    Procreate, Photoshop, Aseprite);
  - the artist rules;
  - what each missing part costs;
  - the frame clips and their fallbacks;
  - sharing, and installing safely.
- **`README.md`** for 3.6, `release-notes-v3.6.md`, and
  `docs/TROUBLESHOOTING.md` entries for import errors.

**H3. Performance and soak.**
- **On the VM:**
  - 12 critters, 6 of them homemade: 1 sticker, 1 of each kit plan and 1
    frame critter. Frame time stays within 1 ms of 12 built-ins.
  - VRAM stays under 150 MB with 10 different homemade critters spawned.
  - An 8 h soak with 4 homemade critters out shows no memory growth (the
    texture release works).
- The results go in `docs/v3-soak-report.md`.

**H4. R4: release 3.6.0, "Critter Studio".** Turns on the `share` way and
ships clothes, sharing, the Collection badges and the docs.
- **The gate:** with every way now on for players, `main.studio_on()` and
  its checks are deleted.
- Follow the milestone release steps in section 9, plus the downgrade check
  from P21.
- **Release:** `.\release.ps1 -Version 3.6.0 -Title "Critter Studio"
  -NotesFile release-notes-v3.6.md`.

---

## 8. Testing, overall

- **Headless** (`run-tests.ps1` and CI pick up each new `*_test.gd`):
  - `customs_test`, `gaits_test`, `kit_test`, `svg_clean_test`, `raster_kit`
    tests, `shapes_test`, `history_test`, `frames_test`, the format tests,
    `wear_draw_test` (parity), `share_test`, `pairs_test` additions and
    `economy_test` additions.
  - The economy additions: 10,000 rolled arrivals with every kind of
    homemade critter switched on never give one a tier, and berries and the
    Collection's species rows are identical with them on or off.
  - `settings_test` is unchanged and must stay green.
- **Fixtures:** the cast-as-kit fixtures (kitten, otter, duckling) are the
  reference for everything. If a kit rig ever disagrees with its species,
  the kit is wrong.
- **On the VM, never on this PC:** every windowed run, every tour and every
  soak. Headless tests are fine locally.
- **Feedback after each release:** the tester updates like any player, through
  the in-app updater. Their notes (the in-app comments window, with
  screenshots) go in the log and become patch fixes, or changes to later
  steps.
- **The manual checklist in CLAUDE.md** at every release, plus every Admin
  audit row.

---

## 9. Release, branching and versions

- Each step is a branch and a PR into `main`. Unfinished ways stay behind
  the `studio` gate (P20, decision 1).
- **Milestone releases** are normal public releases, offered to every
  install by the updater (decision 7):

  | Release | After | Version | Turns on |
  |---|---|---|---|
  | R1 | C5 | 3.3.0 | `kit`: four plans, Part kit, sounds, pairs |
  | R2 | D7 | 3.4.0 | `shapes`: the Shape Builder |
  | R3 | E3 | 3.5.0 | `frames`: animated critters |
  | R4 | H3 | 3.6.0 | `share`, clothes, Collection, docs; the gate is removed |

- **The milestone release steps** (R1–R4):
  1. Turn the way's switch on in the player build and delete its gate
     checks.
  2. On the VM: the manual checklist in CLAUDE.md and every audit row, old
     and new.
  3. **The update path:** install the previous public release on the VM
     with a few homemade critters, let its updater offer the new version,
     install it from there, and check the critters are all still there.
  4. `README.md` and `release-notes-vX.Y.md` (a minor release needs notes).
  5. `.\release.ps1 -Version X.Y.0 -Title "..." -NotesFile
     release-notes-vX.Y.md`.
  6. Tell the developer it is live, so the tester can be told to update.
- **Smaller updates in between** are patch releases from `main` (3.3.1 and
  so on), whenever something is ready to try or a fix is due. A way that
  isn't finished stays gated in them.
- **The CLAUDE.md "discuss first" list:**
  - Storage: **yes**, decision 4.
  - Dependencies: **none added**.
  - Native layer, installer, updater: **not touched**. The update path is
    tested at every milestone, but the updater itself does not change.

---

## 10. Decisions

| # | Decision | Options | Recommended | Status |
|---|---|---|---|---|
| 1 | How the long build lands | (a) Step PRs into `main`, unfinished ways behind a `studio` gate. (b) One long `critter-studio` branch merged at the end. | **(a)**: `main` stays releasable and merges stay small | **decided 2026-11-23** |
| 2 | Where the Shape Builder lives | (a) Its own Critter Studio window. (b) A page inside Settings. | **(a)**: Settings is too small for canvas + panels + preview (P18) | **decided 2026-11-23** |
| 3 | Clothes on homemade heads | (a) Port the item generators to GDScript with a parity test (P14). (b) Affine fit from the nearest species. | **(a)**: fits any head; parity test stops drift. Later, `build.py` could call the GDScript and the Python copy could go (not in this plan) | **decided 2026-11-23** |
| 4 | Storage (CLAUDE.md: discuss first) | Extend `user://custom/<id>/` as in 5.1; kits never write `image.png`; settings and economy save untouched | **As written** | **decided 2026-11-23** |
| 5 | Can stickers be exported in `.critter` files? | (a) Yes, with a line in the dialog: "Made from a picture: only share pictures you're happy for others to have". (b) No (they're your own pet). | **(a)**: v2.0 allowed it | **decided 2026-11-23** |
| 6 | Hosted gallery | (a) None in this plan; files and codes travel however players like. (b) A pinned GitHub Discussion. | **(a)**: nothing to moderate | **decided 2026-11-23** |
| 7 | How it reaches the tester | Milestone releases 3.3.0–3.6.0 through the updater, smaller patch updates in between; nothing sent as a file (section 9) | n/a | **decided 2026-11-23** (replaces file-sent betas) |
| 8 | The tester's drawing app | Ask them | n/a. It sets which fixture is made first in C2 or C3 (both ship) | open |
| 9 | Coat Studio | Dropped in favour of the Shape Builder | n/a | **decided 2026-11-19** |
| 10 | Scope | Everything in section 1; the cut-out and AI splitting out | n/a | **decided 2026-11-19** |
| 11 | Design sessions for the app UI | A0, C0 and D0 use Claude Design and the design skills with the developer; no tester mock-ups | n/a | **decided 2026-11-23** |
| 12 | D0 and C0's designs | Reviewed by the developer 2026-11-29; approved with the changes in the log's *Design review* entry | n/a | **decided 2026-11-29** |
| 13 | Starters | (a) Eight. (b) As many as it takes to show every body plan and gait, a bunny that hops among them | **(b)** | **decided 2026-11-29** |
| 14 | Changing the body plan later | (a) An action. (b) Fixed; save it and start a new critter | **(b)** | **decided 2026-11-29** |
| 15 | Extras (optional parts) | (a) All listed. (b) Behind a click | **(b)**: less busy | **decided 2026-11-29** |
| 16 | "Made with AI help" on Install | (a) Shown. (b) Not shown | **(b)** | **decided 2026-11-29** |
| 17 | Photoshop files | Not read; the page says to export PNG layers | As drafted | **decided 2026-11-29** |
| 18 | One release or four | (a) R1-R4 as 3.3.0 to 3.6.0. (b) Everything as one 3.3.0 "Critter Studio" | **(b)**: all the code was done, and one round of release checks for the tester | **decided 2026-11-29** |

---

## 11. Progress

| Step | What | Status |
|---|---|---|
| A0 | Design: My critters and Make a critter | done 2026-11-24 (`design/studio/my-critters/`) |
| A1 | Rasteriser spike | done 2026-11-24 |
| A2 | Studio gate, My critters page, widgets | done 2026-11-29 (the VM tour passed, player and admin builds) |
| A3 | Store schema 2 | done 2026-11-24 |
| A4 | Gaits | done 2026-11-24 |
| B1 | Side-on plan + kit data layer | done 2026-11-24 |
| B2 | Faces-you plan | done 2026-11-24 |
| B3 | Upright plan | done 2026-11-24 |
| B4 | Blob plan | done 2026-11-24 |
| B5 | Custom sounds | done 2026-11-24 (the card waits for A2) |
| B6 | Pairs and host numbers | done 2026-11-24 |
| C0 | Design: importing | drafted 2026-11-27 (`design/studio/import/`), waiting for the developer's review; C4, E3 and G2 are being built to it meanwhile |
| C1 | Templates | done 2026-11-24 |
| C2 | SVG sanitiser and splitter | done 2026-11-24 |
| C3 | Raster imports | done 2026-11-24 |
| C4 | Kit importer | screens done 2026-11-27 (`gui/kit_screen.gd`): naming an unrecognised layer, dragging the joints, Where's its head? (behind the share way, R4); on the VM 2026-11-29 all four bodies import; Keep and "as Drawn", and dragging by hand, are still to do |
| C5 | Drop a file to import | done 2026-11-27 (behind the kit way); on the VM 2026-11-29 the admin drop works and critters still click through with drops on; a real drag by hand is still to do |
| R1 | **Release 3.3.0** | released 2026-11-29, one release for R1-R4 (decision 18); the update from 3.2.0 checked on the VM |
| D0 | Design: the Studio window | drafted 2026-11-27 (`design/studio/builder/`), waiting for the developer's review |
| D1 | Shape model and SVG writer | done 2026-11-24 |
| D2 | Studio window shell | code done 2026-11-27 (`gui/studio/`); on the VM 2026-11-29 it opens, pans, zooms, fits and resizes by the grip at 100%; Maximise freezes the window (VM bug 1, to check on a real GPU); 150% and 1366 x 768 need a display the VM hasn't got |
| D3 | Shape tools | code done 2026-11-27 (`gui/studio/tools.gd`, `history.gd`); the scripted build passes on the VM 2026-11-29; trying the tools by hand is still to do |
| D4 | Colour and style | code done 2026-11-27 (`gui/studio/style_panel.gd`; the tri corner radius fixed in `shapes.gd`); recolouring by hand on the VM is still to do |
| D5 | Starters | code done 2026-11-27 (`studio/starters/*.json`, the Start page `gui/studio/start_page.gd`); all eight walk on the VM 2026-11-29: done |
| D6 | Preview, pins and save | code done 2026-11-27 (`gui/studio/preview.gd`, `pins_panel.gd`, `save_panel.gd`); its done-when (a changed round cat arrives, is edited and updates on screen, on the VM) is still to do |
| D7 | Usability pass | code done 2026-11-27 (`gui/studio/help.gd`); walk-through on the VM to do |
| R2 | **Release 3.4.0** | folded into 3.3.0 (decision 18) |
| E1 | Clip player | done 2026-11-24 |
| E2 | Frame formats | done 2026-11-24 |
| E3 | Frame importer | screens done 2026-11-27 (`gui/frames_screen.gd`), cutting sprite sheets too (one per move); on the VM 2026-11-29 the import passes; a badly cut sheet should warn (VM bug 6) |
| R3 | **Release 3.5.0** | folded into 3.3.0 (decision 18) |
| F1 | Head metrics | done 2026-11-24; the kit page's Where's its head? (move and size the ellipse, a hat to try on, into kit.json `head`) done 2026-11-27; checking it by eye on the VM is still to do |
| F2 | Clothes drawn at runtime | done 2026-11-24; contact sheet reviewed 2026-11-25: on heads smaller than the kitten's, clothes are drawn for a kitten-sized head and scaled down whole (`wear.gd _drawn_to_size()`), checked in `wear_draw_test.gd` |
| F3 | Clothes on frame critters | engine done 2026-11-27; the *Where's its head?* marking screen on the frames page done 2026-11-27; its done-when (the audit row on the VM) is still to do |
| G1 | Builder codes | done 2026-11-27: Copy code on a builder critter's page, a pasted code opens the install view |
| G2 | `.critter` v3 files | screens done 2026-11-27 (Save as a file, Open a .critter file, the install view); dropping a file waits for C5 |
| G3 | Hostile-file pass | done 2026-11-24 |
| H1 | Collection | done 2026-11-27 (badges since A2; live cards capped at 12); on the VM 2026-11-29 the top row overflows with 25 homemade critters and a card jumps in size as it wakes (VM bugs 4 and 5) |
| H2 | Docs | done 2026-11-29: `docs/making-critters.md`, the README, `release-notes-v3.3.md` and the in-app More info drop-downs |
| H3 | Performance and soak | done 2026-11-30: the 8 h VM soak passes every row but errors, which were a trail bug fixed in #101 (`docs/v3-soak-report.md` section 4); frame time and VRAM need real hardware |
| H4 | **R4: release 3.6.0** | folded into 3.3.0 (decision 18) |

### Log

- 2026-11-19: plan written. Decisions 9 and 10 made.
- 2026-11-23: decisions 1–7 made as recommended. Decision 8 waits on the tester.
- 2026-11-23: no mock-ups for the tester and no file-sent betas: milestones go
  live as normal updates (decision 7 changed, section 9). Design sessions A0,
  C0 and D0 added, and P26 (one My critters home for every kind). Decision 11.
- 2026-11-24: A1 done: SVG throughout (P6), two-pass outlines confirmed (P5),
  ThorVG feature list recorded (P8). A0 needs the developer, so the steps that
  don't touch the UI (A3, A4, B1 on) run first; A2 waits for A0.
- 2026-11-24: A3 done. The gate's switches (`Customs.ways`, `way_on()`,
  `--studio`, all on in the admin build) were built here rather than in A2,
  since `load_all` needs them; A2 keeps the page and widgets. The gate lives
  in `customs.gd`, not `main.gd`, so static code can ask it. `economy_test`
  and `save_test` fail on this PC on `main` as well (JSON parse of the save);
  not touched here.
- 2026-11-24: A4 done. `gaits.gd` takes a state dictionary per critter
  (`Gaits.state()`: the gait, its counters, and the `mid` and `feet` pins a
  hop pitches and a waddle rocks about). `gaits_test.gd` drives each species
  beside a kitten running the gait and compares pose, speed, phase, lift,
  squash, legs and the dart and slide draws. The dart row of 4.5 was wrong
  (squirrel walks by distance and is always settled) and is fixed. The new
  gaits are `blob_bounce`, `float` and `slither`.
- 2026-11-24: B1 done. Changes from the plan, all in the code's docstrings:
  - **Fixtures are generated, not stored.** `critters/kit/fixtures.gd`
    builds the kitten kit and the bare kit from `res://art/kitten/`, which
    ships, so the Admin buttons work in the admin build too. The file is
    left out of the player preset. The kitten's sitting and nap parts are
    joined into one SVG each.
  - **More optional pins** than 4.1 lists, because the cast draws parts in
    one place and moves them in others: `head` (the head's pivot in its own
    drawing), `neck-loaf`, `neck-stand`, `tail-walk`, `tail-sit`, the
    `-far` hips, and each leg's own pivot. All default to the plain pins.
  - **Size:** `critter_scale` = 0.45 x 226 / (walking height), where 226 is
    the kitten's walking height, so the kitten kit is exactly the kitten's
    size. (4.7 said 210 units.)
  - **Hit boxes** are everything drawn plus 4, so they hold the kitten's
    hand-trimmed boxes and run up to 22 units larger.
  - **Grounding** is measured (`ground_dy`), not applied: the importer (C4)
    and the builder (D6) move the art when they save it.
  - Checked on the VM: the kitten kit beside the kitten, and the bare kit
    with its darker far legs and melted nap. Screenshots only; the 20 s
    capture is still to do.
- 2026-11-24: B2 done. The otter fixture is the otter's art moved by
  (26, -8) onto the kit frame's ground point. Until F1 measures the two
  heads, the clothes shift between faces is the neck's move (P15's
  no-side-head rule), not the crown difference. A kit has one tail, so the
  otter kit walks with its sitting tail. Its hit boxes sit inside the
  otter's hand-set ones (60-85% of their area). `two_head.gd` assumed the
  side face and the closed eyes were always drawn; `front.gd` overrides
  `_build_head_extras`, `_on_pose` and `_apply_extras` so they are optional.
  Seen on the VM: the otter kit beside the otter, and the one-face kit
  plodding with its front face.
- 2026-11-24: B3 done. Pins are `neck-sit` (4.3's `neck`), `neck-walk`,
  `hip`, `hip-far` and the wing and tuft pins, with the duckling's numbers
  as defaults. The duckling's beak is drawn on its head in the fixture, and
  `beak-in` is its `mouth-open`. Groom counts a wing as "groom paws" for
  this plan (the fluff-up). Seen on the VM beside the duckling.
- 2026-11-24: B4 done. Gait names in kit.json: `blob_bounce`, `glide` (4.4's
  "slide", renamed so it isn't the otter's), `float`, `slither`. Float is a
  hover in every pose (`p.float`), not a walking lift, so a ghost doesn't
  drop to the ground to sit. Slither is a wave of the whole body (torso turn
  and dip), not still.gd's mesh bend: simpler, and it reads well at size.
  The fixtures are drawn in `fixtures.gd` rather than `test_data/`. Seen on
  the VM: slime, ghost and snake getting about. Throwing, climbing and
  popping them are on the Admin page but weren't run on the VM.
- 2026-11-24: B5 done apart from the sound card, which goes on the My
  critters page in A2 (after the A0 design session). A WAV is decoded and
  written again; an OGG is kept as it is once it decodes, since Godot can't
  write OGG. `custom.json` says `"sound": "own"` and the file is
  `sound.wav` or `sound.ogg`. Admin: *Imported sound plays on pop*. Not yet
  run on the VM (it has no audio device, so it can only check for errors).
- 2026-11-24: B6 done. The play_bow fix is its own commit. `critter.gd`
  gains `body_centre_px()` and `head_top_px()` (36 and 90 for the cast);
  kit rigs return measured ones, and `host.gd` and `aura.gd` ask the
  critter. The aura's crown lift is unchanged: homemade critters never
  wear an aura. Pair checks live in `kit_test.gd`, since there is no
  `pairs_test.gd`.
- 2026-11-24: C1 done. The templates are built by `tools/build_templates.gd`
  (headless Godot) rather than `design/templates/build.py`, so they come from
  the same fixture data the tests use (`critters/kit/fixtures.gd`). The
  side-on template shows the kitten walking: its head, tail and legs are
  drawn where they sit when walking, with the pins moved to match, so the
  rig is unchanged. Layers of other poses are hidden. The guide PNGs ship as
  raw files (`templates/*.png` in both presets' include filter). Opening
  them in Inkscape, and the round trip, wait for C2 and C4.
- 2026-11-24: C2 done. The whitelist also keeps `<use>` pointing inside
  the file, `<style>` (Illustrator's default export, with `@import` and
  outside links stripped) and `filter`/`feGaussianBlur` (A1: ThorVG draws
  blur). An empty layer is a part not drawn. Unknown layers come back under
  their own name for the importer to ask about. The app fixtures are made in
  the test with each app's naming (Inkscape labels, Affinity `serif:id`,
  Illustrator `_x5F_`/`_1_` ids); real exports from the tester's app should
  be added as files once decision 8 is answered.
- 2026-11-24: C3 done. A zip's directory is read from its own bytes, before
  anything is unpacked, so entry counts, unpacked sizes and names are checked
  first. Spaces are allowed in names inside zips, beyond P10's character set,
  since drawing apps use them. `parts.txt` lines are "file name x y". PNG
  parts are kept at the size they came (the cache scales them, `kit_data.gd`).
  The fixtures are made in the test; real exports from Krita and Photoshop
  should be added as files once decision 8 is answered.
- 2026-11-24: C4's engine done: `kit_import.gd` (stage a file, write a kit
  folder, ground it). The screens wait for the C0 design session. Untouched
  templates import as their example critters, as SVG and as 2x PNGs (the
  round trip C1 asked for, `kit_import_test.gd`). Grounding counts only
  pixels at least half opaque and leaves art within 6 units of the line
  alone, since the cast's own feet sit a little into it. The part cache is
  now keyed by file content (MD5), and PNG parts shrink through mipmaps,
  because Lanczos left faint pixels that widened the hit boxes.
- 2026-11-24: D1 done. The writer makes the closed-eye arcs and the blush;
  far legs, the other ear, sitting and napping are left to `kit_data.gd`'s
  fallbacks (made from the rasterised parts), not written as SVG. If the
  Studio's preview shows those stand-ins looking soft at large sizes, write
  them as SVG then. Suggested pins: the neck is the centre of the area where
  the head and body shapes really overlap (not their boxes); the tail root
  is the point on the tail's centre line nearest the body.
- 2026-11-24: E1 done. Atlas cells are at part scale (225 x 210), so 64
  frames fit in 2048 x 2048 (9 x 9). `stride_px` is in drawing units. A
  frame critter's moves are a nap and its `act-*` clips; the cast's shared
  moves aren't offered, since its frames can't show them. The `land` clip
  isn't played yet (a squash stands in). Clothes on frame critters wait for
  F3. On the VM the pixel cat showed and sat with its own frames; walking
  across the screen was checked headless (`frames_test.gd`), not on the VM.
  VM note: a checkout there can be blocked by `.uid` files an earlier import
  made; delete them before switching branches.
- 2026-11-24: E2 done: `gif.gd`, `apng.gd` and `frames_import.gd` (stage
  and write, no screens). Fixtures are made in the test by small GIF and
  APNG writers there, not by outside tools; files from real apps (Aseprite,
  Krita, ezgif) should be added once decision 8 is answered. The whole set of
  clips is scaled by one factor to about the cast's height (pixel art by
  whole steps, nearest-neighbour) and each clip is grounded on its lowest
  pixel. Clip names are matched loosely ("idle" is sit, "sleeping" is nap);
  anything else is the player's own move.
- 2026-11-24: G1 and G2's engine done in `share.gd` (no screens yet: Copy
  code, Paste a code, Save as file and the install dialog go on the My
  critters page and the import flow once they are designed). A code carries
  the shapes and the name, about 1 KB for a simple critter. Installing a file
  writes to a staging folder through the import paths, checks `app_min` and
  the content hash, and only `install()` adds it to the store. A builder
  critter's file carries `shapes.json`, and the app writes its parts again.
  A file's author, licence and `ai_made` are kept in `custom.json`. Also
  fixed two `frames_test.gd` checks that failed now and then (an ambient
  blink, and the frame where a walk ends).
- 2026-11-24: G3 done: `tools/fuzz_import.gd`, 2,000 mutated cases for each
  of 8 importers (16,000 in all): none slow, no script errors, 31 MB peak.
  It found and fixed:
  - a GIF whose interlaced frame claims 65535 x 65535 looped for minutes:
    the de-interlacer stops when the decoded data runs out, and frames are
    bounded by the screen;
  - GIF screens are now 1280 px a side at most (frames are at most 4x the
    300 x 280 frame), with a total pixel budget and a 4 s limit;
  - an APNG with a cut-short header read past its end;
  - junk text made the engine log a line for every bad byte, which took
    seconds: `svg_clean.gd text_of()` checks UTF-8 quietly first, and every
    importer reading a shared file as text uses it.

**Where it stands (2026-11-24, end of the first overnight run).** Done:
A1, A3, A4, B1-B6, C1-C3, D1, E1, E2, G3, and the engines of C4, G1 and G2.
Each step is its own PR (#39 to #57), all merged into `main` since. Every
step left needs the developer, or a design that needs them:
- **A0** (design session: My critters), then **A2** (the page, the colour
  picker, the sound card from B5, the Copy and Paste code buttons from G1).
- **C0** (design: importing), then C4's screens, **C5** (drop to import), E3,
  and the install dialog from G2.
- **D0** (design: the Studio window), then **D2-D7**.
- **F1-F3** (clothes) can go ahead without a design session. F2 is the
  biggest step left: porting `design/wear/*.py` to GDScript with a parity
  test.
- **Decision 8** (the tester's app) still decides which real-app files the
  tests get.
- 2026-11-24: F1 done. One method for every kit, builder or drawn: the head
  ellipse has the spread of the head drawing's solid pixels (thin whiskers
  barely move it), the crown and chin are its top and bottom, and the eyes
  are the two biggest blobs in the eyes drawing. For the kitten kit every
  number is within 4 units of `build.py`'s. A faces-you critter's clothes
  shift between faces is the crown's move: the otter kit's is within 10 of
  the otter's hand-set one. `kit_import.gd` stores the metrics in
  `kit.json`. The "Where's its head?" adjustment comes with C0's screens.
  `gap` (unused by any item) and a fitted `side` stand in for build.py's
  hand-set ones.
- 2026-11-24: F2 done. `wear_draw.gd` is a line-for-line port of
  `design/wear/*.py` (all 84 items and the helpers), drafted by a throwaway
  converter from the Python's syntax tree and then read through. **Parity:
  624 item files (60 items x 10 species, plus 24 species-only ones) checked,
  624 match when rasterised, 0 drift, and all 624 come out as the very same
  text.** Differences from the plan, and why:
  - Numbers are written by the port's own formatter (exact half-to-even, as
    Python's), since Godot's `"%.1f"` and `String.num` round half away and
    off the rounded value; with Godot's, 1 file in 624 differed in a last
    digit. The test's 1% is of the pixels either image draws, which is
    stricter than of the whole 300 x 400 frame.
  - The rig hook is `_wear_head()` (the kit's metrics, `{}` for the cast)
    plus `_wears(id)`; `critter.gd wear()` turns the metrics into SVG through
    `Wear.svg_for_kit()`, so the four kit rigs each add three lines.
    `two_head.gd` asks `_wears()` too, so a faces-you kit's clothes move
    between faces. Kit textures are keyed
    `wear:<item>:<species>:<art_key>:<dye>`, which `forget()` already drops.
  - `Wear.fits()` answers for homemade critters (kit critters only; never a
    species-only or `FITS_BADLY` item), so the Shop, dressing and presents
    all filter through it. Arriving homemade critters can now bring a
    present, as the cast do. Frame critters still wear nothing (F3).
  - The hoods for kits are the items in `hides.json` that aren't one
    species' own: the frog, dino and bear hoods and the flower bonnet. They
    hide `ear-l`, `ear-r`, `tuft` and `head-front` (`critter.gd
    _hidden_by()`, also used by `front.gd`).
  - The contact sheet goes to `user://wear_contact_sheet.png`, with a `.txt`
    naming the items (an Image can't hold text). Each item is on the
    kitten's metrics first, as a reference, then the wide, tall and tiny
    heads. One was written there tonight for the morning review;
    `FITS_BADLY` is empty until then.
- 2026-11-24: A0 done, with the developer; saved in `design/studio/my-critters/`.
  Decided:
  - **One grid** (option A) with filter chips by kind, not sections per way
    (option B, kept as `Grouped.html` for reference): players will have a
    handful of critters, and one grid keeps a friend's critter next to the
    ones like it.
  - **A Settings page after Critters**, with a count in the sidebar, not a
    window of its own. Making stays in the Studio window (decision 2).
  - **One Make a critter chooser**, sorted by what the player has. Build from
    shapes is the big first card ("No drawing app? Start here"); codes and
    `.critter` files sit under "Got one from someone?". Each way says how the
    critter will move (walks, sits and naps; plays your frames; slides along).
    With no critters yet the page itself is the chooser.
  - **One detail view** for every kind, in the Critters page's layout, plus
    Edit, Share, Make a copy and Delete.
  - **The words for each kind**: badges and chips Shapes, Drawn, Animated,
    Picture (P26's "Built" becomes "Shapes"); Edit buttons Edit shapes, Bring
    in a new version, Change frames, Change picture. "From a friend" is a note
    on the card, not a kind.
  - **The ways in**: the Critters page's "Your own" tile shows the newest
    critter and the count and opens the page; the Collection's Homemade shelf
    uses the same badges and links across; the System page keeps a pointer
    row for one release, then it goes.
- 2026-11-25: the code system (the Supporter Pack and creator codes,
  `docs/codes-plan.md`) ships first as 3.2.0, so the Studio milestones each
  move up one: R1 3.3.0, R2 3.4.0, R3 3.5.0, R4 3.6.0. Nothing in the code
  was keyed to 3.2.0 (`app_min` comes from the running app's `VERSION`), and
  every Studio way stays off in the player build until its milestone.
- 2026-11-26: A2's code done (the VM tour in both builds, its Done-when
  check, is still to do). Changes from the plan:
  - **The gate** is A3's `Customs.ways` / `way_on()` / `all_ways_on()`, used
    as it is; there is no `main.studio_on()`. `export_presets.cfg` and
    `build-v3.ps1` needed nothing: the player build never calls
    `all_ways_on()`.
  - **The page** is its own file, `gui/my_critters.gd` (settings_pages.gd
    keeps one as `pages.my`); it holds the importer, which now only draws
    the editor card. The badge words are `Customs.badge()`, shared with the
    Collection's shelf. The sidebar has nine pages (ten with Admin), so the
    buttons are 41 px (37 with Admin).
  - **Decided with the developer:** Spawn one now on a homemade critter is
    free (`main.spawn_homemade()`), since they sit outside rarity and the
    economy; Make a copy is in (`Customs.make_copy()`, "<name> copy", met
    afresh); the picker's 12 recent colours last for the session only, and
    where they are kept for good is settled in D4.
  - The design's "drop a file anywhere" hint waits for C5, which makes it
    true. Speed for homemade critters is five stops (0.5x to 2x, snail to
    rapid), not the cast's six.
  - `my_critters_test.gd`: the chooser with ways off and on, a picture
    imported through the page, the grid and its chips, each kind's Edit
    words, Share hidden while its way is off, Make a copy, and the picker.
- 2026-11-27: F3's engine done. Head marks live in clips.json per clip,
  `"head": {"<frame>": [cx, cy, r]}` in the 300 x 280 frame; `frame_data.gd
  head_at()` joins marked frames with straight lines and holds the first and
  last. `frames.gd` draws each item once for a reference head (kit_data.gd's
  default metrics, radius about 65) and moves and scales one pivot to the
  marked head each frame; a clip with no marks hides the clothes (the plan's
  "with no marks" taken per clip, since a wave or a blink can move the head
  anywhere). `Wear.fits()` lets a frame critter wear kit items only once its
  head is marked; the Shop says why when nothing fits a homemade critter, and
  My critters shows Clothes for it. The marking screen goes in E3's importer.
- 2026-11-27: the developer asked for the build to go ahead without waiting
  on them, coming back only for hands or eyes. So C0 and D0 were drafted
  (in the A0 style, by design agents working from the plan) and committed
  for review, and the screens are being built to them; anything the review
  changes is reworked then. Defaults taken for C0's open questions until
  then: a .psd says to export PNG layers; the templates save all four
  bodies; Install for files and Add for codes; "Made with AI help" shown
  when set; step length a plain slider; no file watching for pictures.
- 2026-11-27: G1 and G2's screens done. Share on a critter's page (Copy
  code for builder critters, Save as a file for every kind, decision 5's
  note on pictures). Make a critter's code box and Open a .critter file
  lead to an install view, a card on My critters rather than the design's
  dialog (it survives rebuilds, and C5's drops will land there):
  `Customs.show_staged()` shows the staged critter walking, nothing is in
  the store until Install or Add, a taken name becomes "<name> 2". A code's
  critter stays from "shapes" with `"friend": true`, so its badge is Shapes
  and its card says From a friend.
- 2026-11-27: C4's screens, first pass (`gui/kit_screen.gd`, to C0's
  Choose and Kit pages). Draw in your own app: the body picker, Get the
  templates (all four, opened in Explorer), Pick a file or a folder; then
  the kit page with the critter walking from a staging folder, What it can
  do (`check_lines()`: found, needed, what each missing optional part costs
  from `Customs.NEEDS`, taken out, not recognised), body, gait, size, sound,
  the name and Keep (off, with the reason, while a needed part is missing).
  The file is checked every 2 s and brought in again when it changes;
  `source.json` remembers it, so a Drawn critter's Bring in a new version
  reopens it and Save replaces its drawing in place (rev bumped). Left for a
  second pass: dragging the joints (pins come from the file or the template),
  giving an unrecognised layer a part name, and Where's its head?.
- 2026-11-27: C5 done. Critter windows (through `win_pool.gd`'s `drop`) and
  the Settings window send dropped files to `main.drop_files()`, which does
  nothing until the kit way is on and then opens My critters with
  `my_critters.gd drop()`: pictures to the picture importer, SVG, zip, .ora
  and a folder of layers to the kit page, GIF, APNG, Aseprite and a folder of
  numbered frames to the frame importer (E3; a placeholder for now),
  .critter to the install view, and anything else gets a line saying what
  can be brought in. A template's own body wins over the one picked, unless
  it is changed on the kit page. Needs the VM: that critters still click
  through where they are see-through once their windows accept drops.
- 2026-11-27: E3's screens (`gui/frames_screen.gd`, to C0's Frames page):
  Bring an animation picks a file or folder; the frames are written to a
  staging folder once and the settings only rewrite its clips.json, so the
  critter walking beside them follows each change at once. Its moves lists
  each clip with a frames-a-second stepper and Loops / Plays once (Once,
  Twice, 3 times for its own moves), then what each missing move borrows;
  Faces, a ground nudge, Step length, size, sound; P11's warnings under
  Worth a look; Keep off without a walk. Watched and reloaded like the kit
  page; Change frames reopens a kept critter's file. Left: cutting a single
  sprite sheet on a grid (`stage_sheet()` is ready), and Where's its head?
  with clothes for homemade critters (R4).
- 2026-11-27: D2 and D3's code done, built to D0's Builder page (still a
  draft). `main.open_studio(shapes_doc, editing_id)` opens
  `gui/studio/studio_window.gd`: the Settings chrome, drawn at the display
  scale or smaller (`fit_for()`), resizable down to 1200 x 800 scaled to fit
  a 1366 x 768 screen (a corner grip, since a borderless window has no
  frame), maximise, vsync off. Layers grouped Every pose, Walking, Sitting,
  Napping and Extras (`layers_panel.gd rows()`), the tool rail, the canvas,
  and the right column with two labelled panels kept for D4 and D6. Pins
  and Save are there but off until D6; no `?` panel yet (D7). The editing is
  plain functions on the doc (`tools.gd`), so `studio_test.gd` drives every
  tool without a window; `history.gd` keeps a copy of each touched layer
  per action, 200 at most. Defaults taken for D0's open questions until the
  review: the kitten is the guide for every plan (in the pose being drawn),
  and the extras fold into one "N more" row that opens the list. Live
  symmetry needs no stored ids: a shape's twin is the shape that is its
  exact mirror about x 150, kept so as it is edited; with several shapes
  selected, edits aren't mirrored. Blob and Line place a default shape on a
  click (the plan's wording) rather than the design's click-to-add-points.
  Found on the way: `shapes.gd` draws a triangle's corners sharp whatever
  its `r`, so the tri radius handle changes nothing visible yet (a D1
  follow-up). Admin: Open the Studio (`studio:front` for a faces-you one),
  Build the test critter by script (`fixtures.gd studio_steps()`, matched
  against `test_data/studio/test_critter.json` in `studio_test.gd`). Left
  for the VM: D2's done-when (it opens, pans and zooms at 100% and 150%),
  that it fits at 1366 x 768, that the corner grip, title drag and maximise
  behave on a borderless window, and the tools by hand.
- 2026-11-27: D4, D5 and D6's code done, built to D0's Builder, Start,
  Pins, Save and Empty pages (still a draft). **D4:**
  `gui/studio/style_panel.gd` fills the right column's top: A2's picker
  embedded for the picked shapes, with *In this critter* (its colours, most
  used first) added after *From the critters*; Outline and Marking; for the
  whole critter Blush and the eyes as the engine has them (big, round, dot,
  lash: D0's open question 2 is answered by the engine for now). A picker
  drag is one undo step; `history.gd` now also keeps the doc's `@style` and
  `@pins`. A new eye takes the critter's preset. The outline colour and
  width can't be changed. `shapes.gd` now rounds a triangle's corners by
  its `r` (D2's follow-up). **D5:** eight starters in
  `studio/starters/*.json` (a shapes.json with its `name` and `gait`
  beside it), from D0's `art.js` drawings: the bear and round mouse got a
  side-on walking body and legs (a faces-you critter needs them), the ghost
  12 points (the limit), the dog's floppy ear moved to Horns or fringe so
  it hangs over the head, and every automatic pose left automatic. No
  pins in them: they are suggested. *Blank* is the four body cards on the
  Start page (`gui/studio/start_page.gd`), shown when the Studio opens
  with nothing to build; the cards' pictures come from the real rig.
  Leaving the Studio now forgets the doc, so the next visit starts there.
  **D6:** `gui/studio/preview.gd` writes the doc to a staging folder
  (`write_builder_kit()`) half a second after the last change and shows it
  through `show_staged()` and `critter_view.gd`, held in Walk, Sit or Nap,
  turning at the well's sides, with Blink, Look around and Swish tail (only
  what it has). Pins mode (`gui/studio/pins_panel.gd`, P): the plan's
  joints as dots, each suggested and following the shapes until dragged,
  then kept in the doc's `pins`; a dragged pin stays within 60 units of its
  suggestion, in the frame, hips below the neck; dragging the neck moves
  the head's own pivot with it. `suggest_pins()` now knows the plan: a
  faces-you critter's sitting neck is under its head on its sitting body,
  its walking neck near the front of its walking body. Save
  (`gui/studio/save_panel.gd`) is a dialog over the window: name (24),
  how it walks (the plan's gaits, each with a line), size, pop sound, Send
  it to my desk now. `keep()` writes the kit, makes the card picture from
  the rig's sitting pose, and adds it to the store or saves over the
  critter being edited (parts, shapes.json, kit.json and picture
  replaced, name, size and sound changed, the rest of custom.json kept,
  `bump_rev`). A critter is built once, so `main.refresh_homemade()` makes
  each one on the desk fade where it is and come straight back with the
  new art (clothes it wore aren't put back). My critters' *Edit shapes*
  opens the Studio on its shapes.json. My critters, the close button and
  Esc ask first with changes (Save and go back, Don't save, Stay here).
  Admin: Spawn every starter, Save the test critter, Edit and save the
  test critter, and three audit rows; `starters_test.gd` checks the
  starters, save and edit round trips, pins, style in the SVG and the
  window's colour, eye and pin actions. Left out: Try clothes (after F),
  the pins drawn on the preview and the leg's swing in Pins mode, the
  Save dialog's picture beside the kitten, tips and the `?` panel (D7).
  The preview shares the one staged slot with the importers, so the
  importers' previews and the Studio's can't both be live at once. Left
  for the VM: all eight starters walk (D5's done-when), the preview
  walking, sitting, napping and blinking in its well, the picker and
  toggles by hand, dragging pins, and D6's done-when (a changed round cat
  arrives, is edited, and updates on screen). Left for D7: everything a
  new player finds confusing in these flows.
- 2026-11-27: C4, second pass: a layer the kit page didn't recognise gets a
  drop-down (Leave it out, or each part the file lacks), passed to
  `kit_import.gd stage()` as `assign`. Dragging the joints waits for D2's
  canvas, so the kit page and the Studio share one.
- 2026-11-27: the importers finished: C4's joints, F1's and F3's Where's
  its head?, E3's sprite sheets, built to C0's Kit and Frames pages (still a
  draft). **Staged slots:** `Customs.show_staged(folder, slot)` and
  `clear_staged(slot)` give each preview its own id (`custom:_staged` for
  the install view, `custom:_staged_kit`, `_staged_frames`,
  `_staged_studio`), and `ids()` leaves out every one (`is_staged()`), so
  the Studio's preview and an importer's can be live together. **Joints
  (C4):** the art in its main pose (kit_data.gd `_placed()`, so exactly
  where the rig draws it) with pins_panel.gd's joints as dots, beside the
  critter walking with Walk, Sit, Nap, Blink and Look around; faces-you and
  upright critters switch Walking and Sitting, since some joints only show
  in one. The canvas and pins panel are bound to the Studio window, so the
  kit page has a small drawing of its own and borrows only pins_panel.gd's
  names. A dragged pin keeps D6's limits (60 units from the file's or the
  template's pin, in the frame, hips below the neck; the neck takes the
  head's pivot), is stored in the file's frame in the staged kit
  (`kit_import.gd move_pin()`, laid over the file again by `with_moved()` on
  Reload) and in kit.json `moved`, so Bring in a new version keeps it.
  Found on the way: `write()` grounded the staged pins in place, so a second
  write (Keep after the preview) moved them twice for a drawing off the
  line; it now grounds a copy. **Where's its head? (F1):** the measured
  ellipse on the head drawing with the beanie, bow or glasses on it, moved
  by dragging inside and sized by a handle on its right and bottom; kept as
  a nudge from the measure (`adjusted_head()`: within 60 units, 0.5 to 2
  times; the eyes stay as measured), so a redrawn head keeps it, and Fit
  again drops it. Keep writes it to kit.json `head`, and `kit_data.gd
  build()` now reads kit.json `head` over its own measure, so the rig
  dresses what the player set (before, the stored head wasn't read). **Head
  marks (F3):** a panel on the frames page per move (picked from a list),
  a frame stepper, the frame with the circle (solid where marked, dashed
  where it follows along), drag to move, a handle to size; letting go,
  or Mark this frame, marks it; Unmark and Clear marks. Marks go into
  clips.json as F3 defined and are kept on Reload and Change frames; each
  move says head marked or shows no clothes. Both head screens show only
  with the share way on (R4 ships clothes for homemade critters).
  **Sprite sheets (E3):** Cut a sprite sheet on the Choose step picks a PNG;
  columns and rows are guessed (a strip of square frames) and set with
  steppers, Frames counts how many cells are used, and each sheet is one
  move named from a list (the eight moves, then six of its own: wave,
  dance, spin, stretch, wiggle, hop; no typed names yet). Add another sheet,
  Remove; `frames_import.gd stage_sheets()` fits and grounds them together.
  A grid that doesn't divide says so and keeps the sheets on the page.
  Sheets are watched and remembered in source.json. Admin: Drag the test
  template's joints, Adjust the test template's head, Mark the pixel cat's
  head, Cut the test sprite sheet, and an audit row for each. Tests:
  `my_critters_test.gd` (two slots, a dragged pin through Reload and Keep,
  the head stored and dressed, marks per frame and joined, a sheet cut into
  7 of 8 cells, two sheets, Change frames), `kit_import_test.gd` (the
  limits, the head into kit.json and the rig, pins left in the file's
  frame) and `frames_import_test.gd` (two sheets, one move twice refused).
  Left for the VM: dragging the dots and the ellipse by hand, the hat
  sitting on the ellipse, the frame stepper and circle, the Kit and Frames
  pages' layout at 100% and 150%, and C4's and E3's done-whens.
- 2026-11-27: D7's code done; the developer's walk-through on the VM is
  still to do. New `gui/studio/help.gd`, used by `studio_window.gd`:
  **tooltips** on every button, the tools and commands with their key (the
  preview's and the pins panel's buttons get theirs from `BUTTON_TIPS` as
  they are added, so those files are unchanged), and on every layer row;
  the **? panel** (the ? button, ? or F1; ? or Esc closes it) drawn from
  `SHORTCUTS`, the one list of keys, in Builder.html's three groups, with
  the keys D3 bound that the design left out (Ctrl+A, Ctrl+Shift+Z,
  Backspace, Esc); the **three first-time tips** from Empty.html (by the
  rail, over the canvas once a shape is down, by the preview), Skip tips or
  Got it, shown once: `settings.gd` DEFAULTS gains `studio.tips_seen`
  (false), set when they are finished, skipped or the Studio is left; a
  **hint card** on every empty part ("Add a shape to draw the tail") with
  one to three shapes that suit it, each put where the starter of the same
  body plan has that part, and Skip; and **Save with parts missing**: Save
  looks off, its tooltip names the parts, and a click (or Ctrl+S) opens
  Empty.html's card listing them, each opening its part. From reading the
  flows as a new player (a starter, recolour, a tail, pins, save, edit,
  save), fixed: the leave prompt's *Save and go back* was off with no
  reason (it now names the parts), renaming in the top bar didn't count as
  a change, Esc left the Studio while a tip was up (it now skips the tips),
  a shape tool did nothing in Pins mode (it goes back to Shapes with it),
  Ctrl+Shift with any letter did what Ctrl did (only Ctrl+Shift+Z is
  bound now), the empty-part line said "empty: pick a shape and click to
  add one" (now "no shapes yet", with the card), and a faces-you
  critter's eyes card says the twin comes free. Admin: Show the Studio
  tips again, and the audit row "Studio: every tool has a tooltip, ? lists
  the shortcuts, the tips show once". `studio_test.gd` checks every button
  has a tooltip (Shapes and Pins mode), every key `key()` answers to is in
  the ? panel, the tips against `studio.tips_seen`, the hint cards and the
  missing-parts card. Questions for the walk-through: the Save dialog says
  everything can be changed later in My critters (is the gait?); Esc with
  nothing picked still leaves the Studio (asking first with changes);
  the save toast's "Click it to say hello" when a click pops it; whether
  the tips should wait for the Start page's choice (they show on the
  Builder only); and the hint card's shapes and wording per part.
- 2026-11-27: H1 done: the Homemade row draws its first 12 cards live and
  the rest as thumb.png, each waking once when hovered (`collection.gd
  LIVE_CAP`); the badges came with A2. Admin: twenty test pictures and the
  Collection (`homemade20`).

**Where it stands (2026-11-27, evening).** Every step's code is written, on
stacked PRs #67, #68, #70 to #78, and together on `studio-all` (all 24
headless tests pass there). Waiting on the developer: a look at C0 and D0's
designs; the D7 walk-through; signing in the VM, after which every "on the
VM" check runs (the A2 tour, C4/C5/E3 done-whens, every new audit row, the
Studio at 100% and 150%, and that critters still click through with drops
on); then H3's soak, and each release (R1 to R4) by the developer's say.
The code system (3.2.0) merges first; these branches are rebased on it then.

**The VM checks (2026-11-29).** All 26 headless tests pass; no script
errors on the VM. Passed: the A2 tour (player and admin), click-through
with drops on, E3's import, D2 at 100% (zoom, pan, fit, grip, title drag),
D5's eight starters walking, D6's save, D3 by script, G1 and G2's views.
Partly: C4 (all four bodies; Keep and "as Drawn" not tried), C5 (the
admin drop only), F1 and F3 (by eye), D6's edit (a test critter, not the
round cat). Not run: D2 at 150% and on 1366 x 768 (the VM has 1280 x 800
at most 125%). Bugs found, each fixed in its own PR:
1. Maximise freezes the Studio: the content keeps its old size and
   nothing draws again. The Start page cut off at the minimum size (filed
   as bug 2) is the same freeze: shrunk by Admin in one jump, the window
   kept drawing its old, wider content (measured headless, the page needs
   1146 of the 1200 minimum). The grip, a step at a time, is fine. To be
   checked on a real GPU before a fix, since it may be the VM's ANGLE.
3. Built twice in one frame (Admin's Show the Studio tips again, with the
   Studio closed), the canvas kept the first canvas's unfitted 100% view.
   Fixed: the view carries over only once the old canvas was fitted
   (`studio_window.gd`; checked in `studio_test.gd`).
4. The Collection's top row overflows with 25 or more homemade critters.
   Fixed: it was the summary card's "Nothing rare yet..." line, which
   never wrapped and set the card wider than the page whatever the count;
   it wraps now (`collection.gd _progress()`).
5. A homemade card jumps in size when it wakes. Fixed: a capped card is
   drawn once at the live card's size and place (critter_view.gd's still,
   which swaps itself for a picture) rather than thumb.png stretched to
   fill the well; checked in `my_critters_test.gd`.
6. One badly cut sprite sheet shrinks the whole frame critter, unwarned.
   Fixed: a move drawn 1.8 times the walk's size or more gets a warning
   under Worth a look, pointing at how its sheet is cut
   (`frames_import.gd _finish()`; checked in `frames_import_test.gd`).
7. Small layout issues: the Studio's bottom hint under the ground line,
   the Sitting row squashed beside Draw this pose, the kit page's joint
   labels overlapping on the faces-you template, default names from file
   or folder names ("Clips"), the Your own count badge touching its tile.
   Fixed together: Fit keeps the frame above the zoom bar and the hint
   (`canvas.gd BOTTOM_BAR`), and the hint is trimmed at the canvas's edge;
   Draw this pose sits under the pose's name; the kit page's joint labels
   move to a free corner of their dot; a file or folder name that is only
   a generic word ("walk", "Clips", "sheet", a template's "side-1") is not
   used, the folder's is tried, else the name field asks
   (`Customs.name_from_path()`, checked in `my_critters_test.gd`); the
   count is a badge on the tile's picture.

**Design review (2026-11-29).** The developer looked at C0 and D0 (all ten
pages) and approved them, the Builder especially, with these changes, each
its own PR:
- **Starters (decision 13):** more of them, enough to show every body plan
  and gait, with a bunny that hops among them, so a player can see how to
  make anything.
- **Body plan fixed (decision 14)** and **extras behind a click (decision
  15)**: both as drafted; the extras already fold into one "6 more" row
  that opens on a click, which is what was approved.
- **Save and the preview:** the walk stays the main thing, but a few clicks
  away the player can see its other moves, its behaviours and how it gets
  on with other critters.
- **Tips:** important, and slightly more of them: a fuller outline of the
  Studio for someone new, with *Skip all*.
- **Importing needs more explaining, behind "More info" drop-downs** so the
  pages stay calm: what to export and which format is best (SVG), that
  Inkscape is free, how the templates work (what *Get the drawing
  templates* saves, where, and what to do next) and why the layer names
  matter. Templates: only the picked body's.
- **The kit page:** each missing part gets a *How to add this* drop-down.
- **Frames:** what each file type is and how to make one, behind More info.
- **Use a picture:** a picture that only slides along looks poor; give it a
  squash and a waddle, with sliders for how much, and say how to split a
  picture into parts in a drawing app to make it a kit.
- **Install:** no "Made with AI help" (decision 16). Photoshop files stay
  unread (decision 17).
- The questions the developer left to Claude, decided: the engine's eye
  presets ship (big, round, dot, lash); Pins stays an optional mode; no
  *Try on my desk* (the preview's extra moves cover it); one guide critter
  per body plan; the save toast drops "Click it to say hello" (a click
  pops it); Frames' step length loses its pixel number; no file watching
  for pictures; codes and files both say *Add*.
- The developer wants to see homemade critters walking on their own desk
  before the release.
- 2026-11-29: importing explained behind drop-downs (`controls.gd
  more_info()`, which stays open across a page's rebuilds). Draw in your
  own app: How do templates work? (what Get the template saves, where, what
  next, Inkscape is free), Which file should I bring? (SVG is best) and Why
  do the layer names matter?; Get the template saves the picked body only.
  The kit page: How to add this under each missing part (`kit_screen.gd
  how_to_add()`). Bring an animation: What are these files? and How do I
  make a walk? Use a picture: Want its legs to move? (splitting it into a
  kit). `docs/making-critters.md` follows. Checked in
  `my_critters_test.gd`; the layout is to be seen on the VM.
- 2026-11-29: the tips are a tour of eight (`help.gd TIPS`): Welcome, Its
  parts, Pick a part then a shape, Move resize turn, Colour it, Watch it
  as you go, Joints are done for you, Save puts it on your desk; each sits
  by what it's about and has Skip all. `studio_test.gd` walks the tour.
  Their placing is to be checked by eye on the VM.
- 2026-11-29: Use a picture gets **Waddle** and **Squash** sliders (0 to
  2, 1 as it always moved), kept as `waddle` and `squash` in the
  critter's custom.json: `still.gd` scales its lean and leg swing by the
  one and squashes it as each foot lands by the other. Admin: three test
  pictures at none, normal and lots (`picture_motion`, with its audit
  row); `customs_test.gd` checks none is still and lots moves more.
- 2026-11-29: more to see of a new critter. The Studio preview's **More
  moves** drop-down plays any behaviour it has beyond the three buttons
  (`preview.gd extra_moves()`), and Save's **Bring a friend to say hello**
  (under Send it to my desk now, off by default) brings a cast critter the
  player has met, given its tier so it never rolls (no Collection, no
  presents), and the two do a pair both can; the friend leaves after 40 s
  (`main.gd spawn_homemade_with_friend()`). Admin: `homemade_friend` and
  its audit row; `studio_test.gd` checks More moves.
- 2026-11-29: seventeen starters (decision 13), one for every gait of every
  body: bunny (side, hop); piglet (trot), fox (dart), seal (slide),
  hamster (bounce) and sheep (sway), all faces you; frog (upright, hop);
  jellyfish (glide) and snake (slither), blobs; with the eight before.
  `starters_test.gd` now checks every plan's every gait has one.
- 2026-11-29: VM round 2, on main after PRs #83 to #94: no script errors.
  Seen right: the Collection's summary wraps and the chips fit; Draw this
  pose under its name and the ground line clear of the bottom bar; the kit
  page's joint labels apart; the first tip with Skip all; More moves under
  the preview; Bring a friend (a homemade critter and a kitten met); the
  seventeen starters on the Start page. Still the resize freeze (bug 1)
  when Admin shrinks the Studio to its minimum in one go; waiting on a
  check on a real GPU.
- 2026-11-29: decision 18, one 3.3.0 release. `main.gd` turns every way
  on in every build; the switches stay so tests can check a gated build.
- 2026-11-29: 3.3.0's release checks on the VM. **The update path
  passes**: 3.2.0 installed with seven homemade critters (four pictures, a
  kit, a shapes critter and a frame critter, which 3.2.0 skips but keeps),
  pointed at a local feed (`-- --update-url`), downloaded 3.3.0, and on a
  click of *Version 3.3.0 is ready* installed it and came back as 3.3.0
  with *Updated to 3.3.0*; My critters lists all seven, with the kit, shapes
  and animated critters now loading, and the Collection and berries kept.
  A second launch exits and brings the running copy forward. Popping,
  dragging, throwing and the pause key were checked in the earlier VM
  rounds; nothing since touches them.
- 2026-11-29: **3.3.0 released** ("Critter Studio", release.ps1). The
  release's own installer installs and runs on the VM.
- 2026-11-30: H3's 8 h soak, on main with tickling (#99): every row passes
  but errors, 29 triangulation errors from Legendary heart trails, fixed in
  #101. Written up in `docs/v3-soak-report.md` section 4.
- 2026-12-24: **the Shop never offered homemade critters** (F2, F3). It
  picked who to dress from the game's own species only, so *Open the Shop*
  on a homemade critter's page showed the kitten, *Wear it* dressed the
  kitten, and the words for a critter nothing fits could not be reached.
  Nothing else dresses them (they bring no presents, whatever F2's entry
  above says), so only the Admin page ever had. Now each has its name
  after the game's own, and its tiles are kept like theirs until its art
  or size changes. Pictures are left out: nothing can ever fit them, and
  twenty of them were four rows of names. With the rest dressed: a deleted
  one's outfit goes with it (a lucky charm worked on), the bond note uses
  its name, and a pack's clothes come and go on it at once.
  `ui_kept_test.gd` presses the button, `critter_view_test.gd` has the
  kept pictures and `own_dressed_test.gd` the rest.
