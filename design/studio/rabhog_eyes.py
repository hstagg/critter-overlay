"""Eyes are open, a little narrowed, or shut: half shut they look unwell. Whatever a clip asks for in between is passed in one frame."""


def _lid(v):
    return 0.45 * v if v < 0.55 else min(1.0, 0.92 + (v - 0.55) * 0.8)


def settle(clips):
    for c in clips.values():
        def pose(t, was=c.pose):
            p = was(t)
            return {**p, **{k: _lid(p[k]) for k in ('lid_l', 'lid_r') if k in p}}
        c.pose = pose
