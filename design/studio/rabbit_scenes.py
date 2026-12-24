"""The rabbit's halves of its scenes with others (the beats are shared with every critter; the times are theirs).

`<scene>-a` walked over, `<scene>-b` waited; both are drawn facing right. A clip's `reach` is how far its origin stands from
the line half way between the two, so the game puts two critters reach + reach apart.
"""
import kit as K
from kit_act import act, blink, both
from kit_out import Clip
from rabbit_clips import CLIPS as OWN, EARS, LOOKS, _back, but, model, nosing, turned  # noqa: F401  (kit_out reads LOOKS and model here)
from rabbit_poses import CROUCH, SIT, STAND

SPECIES, USES = 'rabbit', ('rabbit_model',)
POSES, CLIPS, REACH = dict(stand=STAND, sit=SIT, crouch=CROUCH, gone=_back), {}, {}


def scene(name, reach, pose, T, a=None, b=None, **k):
    CLIPS[name], REACH[name] = Clip(pose, T, a, b, note=f'reach {reach}', **k), reach


# --- the kitten stalks it; it hears, turns to stone, warns the world, and is gone before the kitten lands ---------------------------
OFF = 2.54                                                               # the kitten leaves the ground at 2.52
STONE = but(CROUCH, look=(3.0, 0.0))
_wait = act(OFF, [
    (0, SIT), (0.62, {}), (0.72, dict(ear_r=4.0, ear_tr=62.0, ear_wr=20.0)), (0.86, dict(look=(4.0, 0.0), hyaw=20.0, wide=1.10, head=(0, 114, 16), ear_l=4.0, ear_tl=0.0)), (1.04, {}),
    (1.22, but(CROUCH, yaw=56.0, look=(3.0, 0.0), hip=(0, 34, -19), chest=(0, 38, 17), head=(0, 88, 32), ear_l=-40.0, ear_r=-44.0)), (1.40, STONE), (1.64, {}),
    (1.72, dict(hip=(0, 48, -20), chest=(0, 28, 24), ear_l=-60.0, ear_r=-64.0)), (1.79, but(STONE, hip=(0, 28, -21), head=(0, 63, 41))), (1.92, STONE), (2.30, {}), (OFF, CROUCH)],
    dict(fr=[(1.06, 1.24, 7), (1.28, 1.38, 3)], fl=[(1.10, 1.30, 7)], br=[(1.12, 1.30, 5), (1.66, 1.78, 17)], bl=[(1.16, 1.36, 5), (1.66, 1.78, 17)]), lag=EARS, over=both(nosing((0.05, 0.66)), blink(0.36)))
_go = OWN['bolt']
_away = lambda t: _go.path(max(0.0, t - OFF)) if t > OFF else (0.0, 0.0)
scene('near_miss-b', 124.0, lambda t: _wait(t) if t <= OFF else _go.pose(t - OFF), OFF + 0.40, 'sit', None, fps=15, fast=[(1.6, 1.86), (OFF - 0.06, OFF + 0.4)], path=_away)
CLIPS['near_miss-b'].note += '; thump at 1.78; then `bound`, the other way'
