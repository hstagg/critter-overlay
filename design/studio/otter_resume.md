# Otter and squirrel: where it stands (24 December 2026)

Both are on the shared kit (`kit.md`). Nothing here touches the game yet, and nothing has been seen in the game.

| File | What it is |
|---|---|
| `otter_model.py`, `squirrel_model.py` | the two critters as solids, with every version's colours |
| `otter_clips.py`, `squirrel_clips.py` | poses and clips; `ottsq_idles.py`, `ottsq_floor.py`, `ottsq_scenes.py` hold the moves both make, `ottsq_treats.py` the three that come with something bought (`dance`, `fly`, `celebrate`) |
| `ottsq_tools.py` | breath, paws carried with the body, walks and bounds, which clips run at 30 |
| `ottsq_sides.py` | the eight-side sheet beside today's drawing, and the versions sheet |
| `ottsq_film.py` | films of one (two together: the kit's `kit_stage.py`) |
| `ottsq_wear.py` | hat, glasses and scarf laid on by the record |
| `ottsq_wardrobe.py`, `ottsq_wardrobe2.py` | eighteen clothes as solids, fitted by `FIT`; `ottsq_wear.md` says what each clip can wear |
| `ottsq_films.py`, `ottsq_splash.py`, `ottsq_pack.py` | the captioned films, the splash with the duckling, and the review page |
| `ottsq_check.py` | stricter checks: speed at the joins, planted feet that swivel, paws in the body, an ear in the tail, a tail or a bottom under the floor |
| `ottsq_heads.py` | how big the head is drawn as it turns, and the pictures where it is out of step |
| `otter_moves.md`, `squirrel_moves.md` | the study and every move's timing (written facing left, at 15 a second: the clips use the kit's clock) |

How to work: change a clip, `python kit_out.py otter_clips NAME --dry` (seconds), then `--far --quick` for a draft and
`--far` for a finished one, then a film, then a critic on the film.

Known and accepted: the size check reports 10 to 20% jumps in `turn`, because a long body or a big tail really does look
smaller end-on.

Open: clothes on every item in the shop, the game side. The squirrel's acorn is a solid in its model (`nut` in the pose).
