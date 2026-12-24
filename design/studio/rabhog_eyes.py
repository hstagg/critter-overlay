"""What both critters' clips are finished with. Eyes are open, a little narrowed, or shut: half shut they look unwell. Whatever a clip asks for in between is passed in one frame."""


def _lid(v):
    return min(v, 0.24) if v < 0.55 else min(1.0, 0.92 + (v - 0.55) * 0.8)


def falling(y, T, pose):
    """The start of a landing: it comes down the last `y` at the speed it was falling, with no slowing for a key."""
    def f(t):
        p = pose(t)
        return {**p, 'y': y * (1 - t / T)} if t < T else p
    return f


def settle(clips):
    for c in clips.values():
        def pose(t, was=c.pose):
            p = was(t)
            return {**p, **{k: _lid(p[k]) for k in ('lid_l', 'lid_r') if k in p}}
        c.pose = pose
