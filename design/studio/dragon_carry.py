"""Dragon movement, study 5: two pair acts that move the whole body, carry and guard.

The developer (2026-12-21): with every regular critter the dragon has a pair
of its own, witty ones: it gives the baby turtle a ride on its head, and it
guards the golden kitten. In the game the partner is a critter of its own,
drawn by the game in its own window; these clips show only the dragon, and
say where the partner should be on every frame (info, below), so the game can
move the partner with it.

Both start and end exactly on the rest pose's first frame (dragon_clips
sit_pose(0)): coiled round its cloud, so they join the rest with no cut. The
body is made the same way as the rest pose's (a coil round the cloud, the
neck walked out from the chest by its heading along its length, a slow wave
running up it), so every bend stays smooth.

- carry: the dragon slides forward round its cloud and lays its head down the
  front of it, the tip of its snout on the ground (its whiskers swept back
  along its jaw) and eyes turned up, inviting. The turtle walks up the snout
  onto the crown of its head, behind the antlers. Then it lifts the head
  slowly and proudly, the top of the head held level so the rider is safe, and
  gives it a ride: a slow swoop out to the left and back down through the
  middle to the right, round in a loop, the body sliding round its cloud with
  it and the head banking a little into each swoop, smiling and blinking up at
  its passenger. It lays the
  head down again, the turtle walks off down the snout, and the dragon slides
  back up round its cloud to rest.
- guard: it looks down at the spot in front, slides off its cloud and winds
  itself round the spot in a ring on the ground, tail first: the body round
  the back, the thin tail along the front, the tip running out to the right;
  the head comes last, round the right end, to lie on the ground with its chin
  on the tip of its tail, facing out, watchful. It slithers: a wave runs
  along its body as it pours off the cloud, and back as it climbs up again.
  The ring is drawn in depth: the part behind the kitten behind it, the part
  in front in front of it. Lying there it breathes slowly through the whole
  ring, blinks, twitches its whiskers, lifts its head and looks round over the
  kitten, curls the tip of its tail up and lets it down, and its eyes slowly
  close, content. Then it opens its eyes, lifts its head and unwinds back up
  onto its cloud, head first.

Where the partner goes: CARRY[name] = (pose_fn, frames, info). Every point in
info is in the keys' space: the space of pose['keys'] and pose['items'], study
units (the dragon is 420 long), x to the right and y down, the rest cloud's
middle at (0, 8.8). To the rendered study frame (W x H, here 520 x 320), with
the pose's camera (scale, cx, cy):

    px = W / 2 + scale * (x - cx),   py = H / 2 + scale * (y - cy)

dragon_export.py renders each clip with camera (SCALE, tx, ty) on a CANVAS x
CANVAS image, crops it to the clip's box and sets the box's bottom on the
ground line at `at`; in the game's frame units a point is then

    (CANVAS / 2 + SCALE * (x - tx) - box[0] + at[0],  CANVAS / 2 + SCALE * (y - ty) - box[1] + at[1])

carry keeps the rest pose's camera, (0.78, 0, -30), on every frame; guard has
(0.78, 110, -30) on every frame (it lies out to the right of the cloud), its
first and last frames the rest pose moved left in the picture. info['camera']
gives it.

info['floor'] is the y of the ground: the rest pose's lowest drawn point (the
tip of its hanging tail), which the export sets on the ground line. Nothing
in either clip is ever drawn lower, so the export's crop puts these clips on
the ground exactly where it puts the rest.

Both: floor (above), camera, and beats.
carry's info:
  rider[f]   where the turtle's feet are while it rides: the crown of the
             head, just behind the antlers (x, y).
  snout[f]   the tip of the snout (x, y): on the floor while the head is down,
             the bottom of the ramp the turtle walks up and down.
  wait       (x, y): where the turtle waits on the floor before it boards and
             walks back to after it alights: 34 frame units in front of the
             snout tip as it lies on the ground.
  beats      frame ranges: 'down' the head reaches the ground, 'board' the
             turtle walks from wait to the snout tip and up onto the head
             (wait, then snout[f], then rider[f]), 'ride' it rides (at
             rider[f]), 'alight' it walks back down the snout and to wait,
             'home' the dragon goes back to rest.
guard's info:
  centre     (x, y): where the kitten sits, its feet in the middle of the ring.
  ring_y     the ring's middle line's y (= centre's y).
  ring       (cx, cy, half width, half height) of the ring's middle line.
  beats      'wind' it winds round (the kitten should be sitting at centre by
             its end), 'guard' it lies round the kitten, 'unwind' back to rest.
  layer_z    the body's pieces with z >= layer_z are in front of the kitten,
             the rest behind it: the game must draw the kitten between the two
             (the export would draw the front pieces as a second layer).

The head's whiskers: mouth['whisk'] (degrees) sweeps them back about their
roots, here and only for these clips (dragon_motion.head draws them hanging,
60 below the snout, where the snout could never reach the ground past them).

Checks, as the other clips: no bone bends more than 30 degrees, the body is
never stretched, the first and last frames are the rest pose's first frame,
and nothing is drawn below the floor.

    python design/studio/dragon_carry.py [carry|guard] [debug]  ->  design/studio/out/dragon-motion/
      debug: the same clips with a stand-in partner (a cream blob), to check the info
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_args = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_clips as C
import dragon_motion as M
import dragon_r5
import dragon_r6
from common import HERE, OL
from dragon_r5 import OPTIONS, dragon, render, write

LEN, NECK = C.LEN, C.NECK
BODY = LEN - NECK
HIPF = C.HIPF
CS = C.CS
A_OV, B_OV = C.COIL                       # the rest coil's oval round the cloud
CAMERA = (0.78, 0, -30)                   # the rest pose's
smooth, window, keyed, ramp = C.smooth, C.window, C.keyed, C.ramp
RIDER = (0.0, -33.0)                      # the crown, just behind the antlers' roots, in the head's own drawing (dragon_r5.head)
SNOUT = (79.0, 7.0)                       # the tip of the snout, its lower front corner, in the head's own drawing

# The head's two long whiskers hang 60 below the snout in its own drawing, so with
# them hanging the snout can never touch the ground. mouth['whisk'] (degrees)
# sweeps them back about their roots, along under the jaw, as whiskers laid on
# the ground would be; a small quick one is a twitch. Without it the head is
# drawn as before.
_WHISKERS = (('M70 6 C90 12 92 32 76 40 C62 48 64 64 80 68 C90 70 92 60 84 58', 70, 6),
             ('M58 6 C46 26 28 30 14 36 C2 42 -2 56 10 62 C18 66 22 56 14 54', 58, 6))
_head = dragon_r5.head


def _whisk_head(p, pearl=False, sleep=False, mouth=None):
    o = _head(p, pearl, sleep, mouth)
    a = mouth.get('whisk', 0.0) if isinstance(mouth, dict) else 0.0
    if abs(a) > 0.05:
        for d, x, y in _WHISKERS:
            i = o.find(f'<path d="{d}"')
            assert i >= 0, 'a whisker is not where it was: dragon_motion.head changed'
            j = o.index('/>', i) + 2
            o = o[:i] + f'<g transform="rotate({a:.1f} {x} {y})">' + o[i:j] + '</g>' + o[j:]
    return o


dragon_r5.head = _whisk_head


def _quiet(fn, *args):
    q = len(M.QUEUE)
    out = fn(*args)
    del M.QUEUE[q:]
    return out


REST = _quiet(C.sit_pose, 0)[0]


def head_point(B, last, pose, local):
    """A point of the head's own drawing (local), in the keys' space, as dragon_r5.dragon places the head."""
    t0 = B.t[0]
    flip = -t0[0] < 0
    ha = max(-45, min(45, math.degrees(math.atan2(-t0[1], abs(t0[0]))) * pose.get('tilt', 0.2))) + pose.get('nod', 6)
    hx, hy = B.p[0]
    r = math.radians(-ha if flip else ha)
    sx = -1.15 if flip else 1.15
    lx, ly = local[0] * sx, local[1] * 1.15
    px, py = hx + lx * math.cos(r) - ly * math.sin(r), hy + lx * math.sin(r) + ly * math.cos(r)
    x0, y0, k = last
    return px / k + x0, py / k + y0


def head_base(B, tilt):
    """The head's turn that comes from the neck (before the pose's nod)."""
    t0 = B.t[0]
    return max(-45, min(45, math.degrees(math.atan2(-t0[1], abs(t0[0]))) * tilt))


def grip_legs(keys):
    """Legs holding the cloud, as the rest pose's."""
    B, last = C.build_body(keys)
    ik = []
    for leg, (u, side) in M.LEGS.items():
        hx, hy = C.hip_world(B, last, leg)
        d = math.hypot(hx, hy * A_OV / B_OV) or 1.0
        reach = 13 if leg.startswith('front') else 15
        a1, a2, _ = M.reach((hx, hy), (hx - hx / d * reach, hy - hy * A_OV / B_OV / d * reach), leg.startswith('front'))
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    return B, last, ik


# --- carry ---------------------------------------------------------------------------------
CARRY_N = 120                             # 10 s at 12 fps
TAN78 = math.degrees(math.atan2(B_OV * math.cos(math.radians(78)), A_OV * math.sin(math.radians(78))))
REST_LOOK = C.sit_look(0.0)
MID0, END0 = 58 + 0.5 * REST_LOOK, 16 + REST_LOOK          # the rest neck's angles (up from the right)
BREATHS = 3                               # the coil's slow breath over the act: whole breaths, so it ends as it began

# The beats, in frames.
DOWN = (6, 24)                            # sliding forward and laying the head down
BOARD = (26, 36)
LIFT = (36, 52)
SWAY = (52, 82)                           # the ride: a figure of eight
LOWER = (82, 94)
ALIGHT = (94, 104)
HOME = (104, CARRY_N - 1)
# The head down: where the chest sits on the coil, the neck's angles, the head's turn (snout down).
PHI_D, MID_D, END_D, HA_D = 12.0, -60.0, -57.0, 46.0
WHISK = 80.0                              # the whiskers swept back when the snout is on the ground


RIDE = (16.0, 10.0, 8.0, 5.0)             # the ride's swing (degrees): phi, the neck's lean, its curl (twice as fast), the head's bank


def _oval_tangent(phi):
    """The rest coil's heading towards the head at phi (degrees, screen)."""
    p = math.radians(phi)
    return math.degrees(math.atan2(B_OV * math.cos(p), A_OV * math.sin(p)))


def carry_track(f):
    """The act's settings at frame f: where the chest sits on the coil (phi), the neck's
    angles (up from the right at its middle and end), the head's own turn, the face."""
    phi = keyed(f, [(0, 78), (DOWN[0], 84), (DOWN[1], PHI_D), (LIFT[0], PHI_D), (LIFT[1], 70),
                    (SWAY[1], 70), (LOWER[1], PHI_D), (ALIGHT[1], PHI_D), (HOME[1], 78)])
    mid = keyed(f, [(0, MID0), (DOWN[0], MID0 + 8), (DOWN[1], MID_D), (LIFT[0], MID_D), (LIFT[0] + 6, MID_D + 8),
                    (LIFT[1], 62), (SWAY[1], 62), (LOWER[1], MID_D), (ALIGHT[1], MID_D), (HOME[1], MID0)])
    end = keyed(f, [(0, END0), (DOWN[0], END0 + 10), (DOWN[1], END_D), (LIFT[0], END_D), (LIFT[0] + 6, END_D + 10),
                    (LIFT[1], 68), (SWAY[1], 68), (LOWER[1], END_D), (ALIGHT[1], END_D), (HOME[1], END0)])
    s_mid = keyed(f, [(0, 40), (DOWN[1], 46), (LIFT[0], 46), (LIFT[1], 58), (SWAY[1], 58), (LOWER[1], 46), (ALIGHT[1], 46), (HOME[1], 40)])
    # the ride: one slow swoop out to the left and back down through the middle to the right, the
    # body sliding round its cloud with it (phi), the neck leaning (its middle leading its end) and
    # curling and straightening twice as fast, so the way back runs under the way out: a loop
    sway = window(f, SWAY[0] - 3, SWAY[1] + 3, 7)
    ph = 2 * math.pi * (f - SWAY[0]) / (SWAY[1] - SWAY[0])
    phi += RIDE[0] * math.sin(ph) * sway
    end += RIDE[1] * math.sin(ph - 0.35) * sway + RIDE[2] * math.sin(2 * ph) * sway
    mid += RIDE[1] * 0.5 * math.sin(ph - 0.2) * sway - RIDE[2] * math.sin(2 * ph) * sway
    # the head's angle on the page (+ snout down): the rest's at the ends, snout down on the ground, level riding
    rest_ha = head_base(C.build_body(REST['keys'])[0], 0.35) + REST['nod']
    ha = keyed(f, [(0, rest_ha), (DOWN[0], rest_ha - 6), (DOWN[1], HA_D), (LIFT[0], HA_D), (LIFT[0] + 8, 10),
                   (LIFT[1], -2), (SWAY[1], -2), (LOWER[1], HA_D), (ALIGHT[1], HA_D), (HOME[1], rest_ha)])
    ha += -RIDE[3] * math.sin(ph - 0.8) * sway                # it banks a little into each swoop, just behind it
    return phi, mid, end, ha, s_mid


def carry_neck(f, phi, mid, end, s_mid=40.0):
    """The neck's heading along its length (degrees, screen), from the chest at phi on the coil."""
    tau = BREATHS * f / (CARRY_N - 1)
    h0 = _oval_tangent(phi) + (4 - TAN78)                    # on from the body's line (the rest's -(-4) at phi 78)

    def h(s):
        wave = 7 * math.sin(4 * math.pi * tau - s / 24) * (s / NECK)
        return ramp(s, [(0, h0), (s_mid, -mid), (NECK, -end)]) + wave
    return h


def carry_pose(f):
    tau = BREATHS * f / (CARRY_N - 1)
    phi, mid, end, ha, s_mid = carry_track(f)
    C.PHI0, keep = phi, C.PHI0
    try:
        body = C.coil_path(tau, BODY)
    finally:
        C.PHI0 = keep
    neck = C.walk_out(body[0][:2], carry_neck(f, phi, mid, end, s_mid), NECK)[::-1][:-1]
    keys = [(x, y, 0.0) for x, y in neck] + body
    B, last, ik = grip_legs(keys)
    nod = ha - head_base(B, 0.35)
    # the face: the rest's at the ends; eyes up and a smile with the head down; beaming at its rider
    f0 = C.sit_face(0.0)
    g = window(f, DOWN[0] + 4, HOME[0] + 4, 6)
    look = keyed(f, [(0, f0['look']), (DOWN[1] - 4, -2.5), (LIFT[1], -2.5), (SWAY[1], -2.0), (LOWER[1], -2.5), (HOME[0] + 2, -1.0), (HOME[1], f0['look'])])
    jaw = keyed(f, [(0, f0['jaw']), (DOWN[1], 2), (LIFT[0], 2), (LIFT[1], 8), (SWAY[1], 8), (LOWER[1], 2), (ALIGHT[1], 2), (HOME[1], f0['jaw'])])
    blink = max(f0['blink'] * (1 - g), max(0.0, 1 - abs(f - 30) / 1.6), max(0.0, 1 - abs(f - 62) / 1.6),
                max(0.0, 1 - abs(f - 75) / 1.6), 0.7 * window(f, SWAY[0] + 2, SWAY[0] + 6, 1.5))   # a happy squint as the ride starts
    rest_ha = head_base(C.build_body(REST['keys'])[0], 0.35) + REST['nod']
    down = min(1.0, max(0.0, (ha - rest_ha) / (HA_D - rest_ha)))             # how far the snout is down
    face = dict(f0, jaw=jaw, look=look, blink=blink, tongue=f0['tongue'] * (1 - g), whisk=WHISK * smooth(down))
    br = math.sin(2 * math.pi * tau)
    M.QUEUE.append(dict(g=0.08 + 0.04 * br + 0.05 * window(f, DOWN[1] - 4, LIFT[1], 6), scale=1.0, spread=0.0, presses=[]))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik,
                items=[('cloud', 0.0, 4 * CS, CS, 1.0, -9)], mouth=face, camera=CAMERA)
    return pose, B, last


CARRY_INFO = {}
WAIT = 34 / 0.61                          # the turtle waits 34 frame units (dragon_export.SCALE) in front of the snout tip


def _carry_info():
    rider, snout = [], []
    for f in range(CARRY_N):
        pose, B, last = carry_pose(f)
        M.QUEUE.pop()
        rider.append(head_point(B, last, pose, RIDER))
        snout.append(head_point(B, last, pose, SNOUT))
    sx = max(snout[f][0] for f in range(BOARD[0], BOARD[1]))
    CARRY_INFO.update(rider=rider, snout=snout, wait=(sx + WAIT, None), camera=CAMERA,
                      beats=dict(down=DOWN, board=BOARD, ride=(BOARD[1], ALIGHT[0]), alight=ALIGHT, home=HOME))


def carry(f):
    return carry_pose(f)[0], 0.0


# --- guard ---------------------------------------------------------------------------------
# A ring round the kitten on the ground: the body round the back (behind the
# kitten), the left end and along the front (the thin tail, low, in front of
# the kitten's feet), the tail's tip running out to the right; the neck comes
# round the right end and the head lies on the ground there, chin on the tip
# of its own tail, facing out, on guard. (The head is as big as the kitten:
# lying inside the ring it would hide it, so it lies at the side.) The ends of
# the oval are as round as a 30 degree bend allows: b * b / a >= 24.
GUARD_N = 120                             # 10 s at 12 fps
RING_A, RING_B = 85.0, 46.0               # the ring's half width and half height on the page
RING_X = 150.0                            # its middle: in front of the cloud, its left end under the cloud's right edge
RING_DZ = 30.0                            # depth: + in front of the kitten
PH_CHEST = -62.0                          # where the chest sits on the ring (degrees; 90 the front, -90 the back)
PH_TAIL = -300.0                          # where the tail leaves the ring (front right) to run out under the chin
GUARD_CAM = (0.78, 110, -30)              # the rest's camera moved right, so the head out on the right is in the frame
WIND = (2, 50)
GUARD = (50, 90)
UNWIND = (90, GUARD_N - 1)
NECK_TURN = [(0, None), (46, 40), (NECK, -5)]   # the neck's heading along it: on from the ring, down the right end, out
BREATH = 0.045                            # how much the ring swells with each breath
SLITHER = (16.0, 120.0, 13.0)             # the wave as it pours off and back: heading swing (degrees), wavelength, frames a wave
# The hold's beats, in frames: a blink, a whisker twitch, a look round (it lifts its head
# and looks back over the kitten), the tail tip curling, then the eyes closing, content.
BLINK, TWITCH, LOOK, CURL, DOZE = 52, 55, (57, 70), (64, 78), (72, 86)


def ring_keys(tau, ring_y, lift=0.0, curl=0.0):
    """The ring; lift 0..1 raises the head to look round, curl 0..1 curls the tail's tip up."""
    br = math.sin(2 * math.pi * tau)
    a, b = RING_A * (1 + BREATH * br), RING_B * (1 + BREATH * br)

    def at(ph):
        p = math.radians(ph)
        return RING_X + a * math.cos(p), ring_y + b * math.sin(p), RING_DZ * math.sin(p)

    # the body: from the chest round the back, the left end and the front, then the tip out to the right
    out, ph, s, nxt = [at(PH_CHEST)], PH_CHEST, 0.0, 6.0
    x, y, z = out[0]
    h_tip, s_tip = None, None
    tip_len = None
    while s < BODY - 1e-9:
        if ph > PH_TAIL:
            ph -= 0.05
            nx, ny, nz = at(ph)
        else:
            if h_tip is None:
                q0, q1 = at(ph + 0.5), at(ph - 0.5)                  # the ring's own heading here (going round)
                h_tip = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]))
                s_tip, tip_len = s, BODY - s
            v = (s - s_tip) / tip_len
            sway = 12 * math.sin(2 * math.pi * 2 * tau - 1.0) * smooth(v)       # the tip keeps a gentle sway
            up = 34 + 50 * curl                                               # the tip turns up at the end
            hd = math.radians(h_tip + (4 - h_tip) * smooth(min(1.0, 1.6 * v)) - up * smooth((v - 0.45) / 0.55) + sway)
            nx, ny, nz = x + 0.5 * math.cos(hd), y + 0.5 * math.sin(hd), z
        d = math.hypot(nx - x, ny - y)
        if s + d > BODY:
            k = (BODY - s) / d
            nx, ny, d = x + (nx - x) * k, y + (ny - y) * k, BODY - s
        x, y, z, s = nx, ny, nz, s + d
        if s >= nxt - 1e-9 or s >= BODY - 1e-9:
            out.append((x, y, z))
            nxt += 6.0
    # the neck: on from the body (the other way round the ring), down the right end, the head out on the ground
    p0, p1 = at(PH_CHEST), at(PH_CHEST + 1)
    h0 = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    wave = 5 * math.sin(2 * math.pi * 2 * tau)
    turn = [(NECK_TURN[0][0], h0), (NECK_TURN[1][0], NECK_TURN[1][1] - 22 * lift), (NECK, NECK_TURN[2][1] - 40 * lift)]

    def h(sn):
        return ramp(sn, turn) + wave * (sn / NECK) * (1 - sn / NECK) * 4
    neck = C.walk_out(p0[:2], h, NECK)
    nz = [p0[2] + (34 - p0[2]) * smooth(j / (len(neck) - 1)) for j in range(len(neck))]
    neck = [(x, y, z) for (x, y), z in zip(neck, nz)]
    return neck[::-1][:-1] + out


def floor_legs(keys):
    """Legs folded under the body, the feet on the ground just under it, a little forward."""
    B, last = C.build_body(keys)
    ik = []
    for leg, (u, side) in M.LEGS.items():
        hx, hy = C.hip_world(B, last, leg)
        q, t, nb, w, z, i = B.at((NECK + u) / LEN)
        fx = hx - t[0] * 6 * (1 if leg.startswith('front') else -1)
        a1, a2, _ = M.reach((hx, hy), (fx, hy + 15), leg.startswith('front'))
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    return ik


GUARD_INFO = {}


def glide(u, r=0.22):
    """0 to 1 with no speed at either end and an even speed between: it speeds up over the
    first r, slows down over the last r (smoothstep speeds), so the change is spread over the
    whole beat rather than bunched in its middle as smooth()'s."""
    u = min(1.0, max(0.0, u))

    def area(x):                                         # the integral of smooth() from 0 to x
        return x ** 3 - x ** 4 / 2
    if u < r:
        a = r * area(u / r)
    elif u <= 1 - r:
        a = r / 2 + (u - r)
    else:
        a = (1 - r) - r * area((1 - u) / r)
    return a / (1 - r)


def slither(keys, amp, phase):
    """A wave along the body, as it pours over the ground: each piece's heading swings by
    amp * sin(2 pi s / wavelength + phase), the body's pieces walked out again from the
    middle of the body with their lengths kept, so nothing stretches."""
    lam = SLITHER[1]
    n = len(keys)
    seg = [math.dist(keys[i][:2], keys[i + 1][:2]) for i in range(n - 1)]
    hd = [math.atan2(keys[i + 1][1] - keys[i][1], keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]
    s, wave = 0.0, []
    for i in range(n - 1):
        m = s + seg[i] / 2
        taper = smooth(m / 50.0) * (0.55 + 0.45 * smooth((LEN - m) / 60.0))   # the head steady, the tail's tip softer
        wave.append(math.radians(amp) * math.sin(2 * math.pi * m / lam + phase) * taper)
        s += seg[i]
    ia = min(n - 1, int(n * (NECK + 150) / LEN))
    pts = [None] * n
    pts[ia] = keys[ia][:2]
    for i in range(ia, n - 1):
        x, y = pts[i]
        pts[i + 1] = (x + seg[i] * math.cos(hd[i] + wave[i]), y + seg[i] * math.sin(hd[i] + wave[i]))
    for i in range(ia - 1, -1, -1):
        x, y = pts[i + 1]
        pts[i] = (x - seg[i] * math.cos(hd[i] + wave[i]), y - seg[i] * math.sin(hd[i] + wave[i]))
    return [(x, y, k[2]) for (x, y), k in zip(pts, keys)]


def slither_phase(f):
    """The wave runs from the leading end back along the body: tail first winding in, head first out."""
    beat, travel = (WIND, 1) if f <= WIND[1] else (UNWIND, -1)
    return travel * 2 * math.pi * (f - beat[0]) / SLITHER[2]


_ALLOWED = {}


def _allowed(f, ring_y):
    """The most slither frame f takes with no bend over 29.5 degrees (to a quarter degree)."""
    key = (f, round(ring_y, 3))
    if key not in _ALLOWED:
        rest, rk, T, lead, tau, lift = guard_parts(f, ring_y)
        if T <= 0 or T >= 1:
            _ALLOWED[key] = SLITHER[0]
        else:
            keys = C.blend_keys(rest['keys'], rk, T, lead, anchor=NECK + 150)[0]
            lo, hi = 0.0, SLITHER[0]
            if max(M.bends(dict(keys=slither(keys, hi, slither_phase(f))))[0]) <= 29.5:
                lo = hi
            while hi - lo > 0.25:
                mid = (lo + hi) / 2
                if max(M.bends(dict(keys=slither(keys, mid, slither_phase(f))))[0]) <= 29.5:
                    lo = mid
                else:
                    hi = mid
            _ALLOWED[key] = lo
    return _ALLOWED[key]


def slither_amp(f, ring_y):
    """The wave's swing at frame f: strongest mid-way through the beat, and never more than the
    bends allow at any frame near it, so it swells and fades smoothly."""
    beat = WIND if f <= WIND[1] else UNWIND
    u = min(1.0, max(0.0, (f - beat[0]) / (beat[1] - beat[0])))
    want = SLITHER[0] * math.sin(math.pi * u) ** 1.5
    # the bends' limit, eased: no more than any frame allows, plus a degree a frame away from it
    cap = min([_allowed(g, ring_y) + 1.0 * abs(f - g) for g in range(beat[0] + 1, beat[1])] or [SLITHER[0]])
    return min(want, cap)


TAIL_UP = 80.0                            # how much of the tail's end tail_up() bends
TIP_MARGIN = 14.0                         # the tuft model is rough: keep its estimate this much higher than the rest's


def tail_up(keys, a):
    """The tail's end lifted by bending it a degrees (towards up) over its last TAIL_UP, its
    pieces walked out again with their lengths kept."""
    if a <= 0:
        return keys
    n = len(keys)
    seg = [math.dist(keys[i][:2], keys[i + 1][:2]) for i in range(n - 1)]
    hd = [math.atan2(keys[i + 1][1] - keys[i][1], keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]
    sign = -1 if math.cos(hd[-1]) >= 0 else 1          # pointing right, turning anticlockwise lifts it
    s, pts = 0.0, [keys[0][:2]]
    for i in range(n - 1):
        m = s + seg[i] / 2
        d = hd[i] + sign * math.radians(a) * smooth((m - (LEN - TAIL_UP)) / TAIL_UP)
        x, y = pts[-1]
        pts.append((x + seg[i] * math.cos(d), y + seg[i] * math.sin(d)))
        s += seg[i]
    return [(x, y, k[2]) for (x, y), k in zip(pts, keys)]


def _tip_low(keys):
    """Roughly how low the tail's tuft reaches (it hangs on from the tip, about 50 long)."""
    h = math.atan2(keys[-1][1] - keys[-3][1], keys[-1][0] - keys[-3][0])
    return keys[-1][1] + 50 * max(0.0, math.sin(h))


_NEED = {}


def _tail_need(f, ring_y):
    """How much tail_up() frame f needs to keep the tuft no lower than the rest pose's."""
    key = (f, round(ring_y, 3))
    if key not in _NEED:
        rest, rk, T, lead, tau, lift = guard_parts(f, ring_y)
        need = 0.0
        if 0 < T < 1:
            keys = C.blend_keys(rest['keys'], rk, T, lead, anchor=NECK + 150)[0]
            keys = slither(keys, slither_amp(f, ring_y), slither_phase(f))
            limit = _tip_low(REST["keys"]) - TIP_MARGIN * smooth(4 * min(T, 1 - T))   # none near the rest pose
            if _tip_low(keys) > limit:
                lo, hi = 0.0, 70.0
                while hi - lo > 0.25:
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if _tip_low(tail_up(keys, mid)) > limit else (lo, mid)
                need = hi
        _NEED[key] = need
    return _NEED[key]


def tail_lift(f, ring_y):
    """tail_up()'s bend at frame f: what this frame and those near it need, eased (it falls
    away by no more than 3 degrees a frame), so the tail lifts and lowers smoothly."""
    beat = WIND if f <= WIND[1] else UNWIND
    return max([_tail_need(g, ring_y) - 3.0 * abs(f - g) for g in range(beat[0] + 1, beat[1])] + [0.0])


def guard_parts(f, ring_y):
    """The rest and ring poses this frame blends between, and the blend."""
    tau = 2 * f / (GUARD_N - 1)                      # two slow breaths
    m0, e0, f0, n0 = C._rest0()
    rest = _quiet(C.act_pose, tau / 2, C.rest_neck(tau / 2, m0, e0), f0, n0, {})
    lift = window(f, LOOK[0], LOOK[1], 4)
    curl = window(f, CURL[0], CURL[1], 5)
    rk = ring_keys(tau, ring_y, lift, curl)
    if f <= WIND[1]:
        T = glide((f - WIND[0]) / (WIND[1] - WIND[0])) ** 0.8   # the tail, hidden behind the cloud, moves first: start sooner
        lead = 'tail'
    else:
        T = 1 - glide((f - UNWIND[0]) / (UNWIND[1] - UNWIND[0]))
        lead = 'head'
    return rest, rk, T, lead, tau, lift


def guard_pose(f, ring_y=None):
    ring_y = GUARD_INFO.get('ring_y', 80.0) if ring_y is None else ring_y
    rest, rk, T, lead, tau, lift = guard_parts(f, ring_y)
    f0 = C.sit_face(0.0)
    if T <= 0:
        keys, roll, wi = rest['keys'], None, [0.0] * 37
    elif T >= 1:
        keys, roll, wi = rk, None, [1.0] * 37
    else:
        keys, roll, wi = C.blend_keys(rest['keys'], rk, T, lead, anchor=NECK + 150)
        keys = slither(keys, slither_amp(f, ring_y), slither_phase(f))
        keys = tail_up(keys, tail_lift(f, ring_y))
    ik = C.mix_ik(rest['ik'], floor_legs(rk), wi)
    B, last = C.build_body(keys)
    g = smooth(T)
    # the head: the rest's turn; out on the ring it is level, chin a touch down, breathing
    rest_ha = head_base(C.build_body(rest['keys'])[0], 0.35) + rest['nod']
    ring_ha = 4 + 2 * math.sin(2 * math.pi * tau)
    look_down = window(f, 1, WIND[0] + 8, 4)                    # it looks down at the spot first
    ha = rest_ha + (ring_ha - rest_ha) * wi[0] + 16 * look_down * (1 - wi[0])
    ha -= 10 * window(f, UNWIND[0] - 6, UNWIND[0] + 14, 5)      # lifts its head before unwinding, and keeps it up
    ha -= 16 * lift                                              # the look round: chin up, looking back over the kitten
    ha += 3 * math.sin(2 * math.pi * (f - TWITCH) / 3) * window(f, TWITCH - 1, TWITCH + 4, 1)   # a little head flick
    nod = ha - head_base(B, 0.35)
    # eyes: a blink, the look round (eyes up and back), then slowly closing, content; open before it unwinds
    close = smooth((f - DOZE[0]) / (DOZE[1] - DOZE[0])) * (1 - smooth((f - (UNWIND[0] - 6)) / 6))
    blink = max(f0['blink'] * (1 - g), min(1.0, 0.75 * close + 0.35 * close * close),
                max(0.0, 1 - abs(f - BLINK) / 1.5) * (1 - close))
    look = keyed(f, [(0, f0['look']), (WIND[0] + 4, 1.5), (WIND[1], 0.0), (LOOK[0], 0.0), (LOOK[0] + 4, -2.5),
                     (LOOK[1] - 3, -2.5), (LOOK[1] + 2, 0.0), (UNWIND[0], 0.0), (UNWIND[1], f0['look'])])
    jaw = keyed(f, [(0, f0['jaw']), (WIND[1], 2.0), (UNWIND[0], 2.0), (UNWIND[1], f0['jaw'])])
    whisk = WHISK * wi[0] * (1 - 0.6 * lift)                    # lying on the ground, its whiskers lie back along it
    whisk += 14 * math.sin(math.pi * min(1.0, max(0.0, (f - TWITCH) / 4.0)))   # a whisker twitch
    whisk += 10 * math.sin(math.pi * min(1.0, max(0.0, (f - TWITCH - 4) / 4.0)))
    face = dict(f0, look=look, jaw=jaw, blink=blink, tongue=f0['tongue'] * (1 - g), whisk=whisk)
    br = math.sin(2 * math.pi * tau)
    M.QUEUE.append(dict(g=(0.08 + 0.04 * br) * (1 - g), scale=1.0, spread=0.0, presses=[]))
    cam = GUARD_CAM
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik,
                items=[('cloud', 0.0, 4 * CS, CS, 1.0, -9)], mouth=face, camera=cam)
    if roll:
        pose['roll'] = roll
    return pose, 0.0


def _guard_info(floor):
    """The ring's height: its lowest drawn point (the front of the ring, or the chin) on the floor."""
    ring_y = floor - RING_B - 10
    M.QUEUE.clear()
    lows = []
    for _ in range(2):                                   # measured from renders of the hold, then once more to check
        low = []
        for f in (BLINK - 2, 74, DOZE[1]):               # settled frames: the breath out, in (74) and between
            ps, _ = guard_pose(f, ring_y)
            low.append(_lowest(ps))
        lows.append(max(low))
        ring_y -= lows[-1] - floor + 1.5
    GUARD_INFO.update(ring_y=ring_y, centre=(RING_X, ring_y), ring=(RING_X, ring_y, RING_A, RING_B),
                      beats=dict(wind=WIND, guard=GUARD, unwind=UNWIND), layer_z=0.0,
                      camera=GUARD_CAM)


def guard(f):
    return guard_pose(f)


# --- the floor: the rest pose's lowest drawn point -----------------------------------------
def _lowest(pose):
    """A pose's lowest drawn point, in the keys' space, from a render of it (its cloud spec already queued)."""
    from PIL import Image
    out = os.path.join(HERE, 'out', 'dragon-motion')
    os.makedirs(out, exist_ok=True)
    pairs = [write(out, 'pair-floor', dragon(OPTIONS['A'], dict(pose, no_shadow=True)))]
    M.QUEUE.clear()
    render(pairs, 1.0)
    box = Image.open(pairs[0][1]).getbbox()
    for p in pairs[0]:
        os.remove(p)
    s, cx, cy = pose['camera']
    return cy + (box[3] - dragon_r5.H / 2) / s


def _floor():
    """The rest's lowest drawn point."""
    M.QUEUE.append(dict(g=0.08, scale=1.0, spread=0.0, presses=[]))
    return _lowest(REST)


CARRY = {'carry': (carry, CARRY_N, CARRY_INFO), 'guard': (guard, GUARD_N, GUARD_INFO)}


def setup():
    """Fill in the info (it needs the floor, measured from a render of the rest)."""
    if 'floor' in CARRY_INFO:
        return
    floor = _floor()
    _carry_info()
    CARRY_INFO['floor'] = floor
    CARRY_INFO['wait'] = (CARRY_INFO['wait'][0], floor)
    _guard_info(floor)
    GUARD_INFO['floor'] = floor


# --- the stand-in partner, for checking -------------------------------------------------------
BLOB_W = 60 / 0.61                        # a baby critter: 60 frame units wide (dragon_export.SCALE frame units per study unit)


def blob(feet_y=0.0):
    """A cream blob a baby critter's size, its feet at (0, feet_y). For checking only."""
    rx, ry = BLOB_W / 2, BLOB_W * 0.36
    return (f'<ellipse cx="0" cy="{feet_y - ry:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#FFF1D6" stroke="{OL}" stroke-width="4"/>'
            f'<circle cx="{rx * 0.45:.1f}" cy="{feet_y - ry * 1.25:.1f}" r="4" fill="{OL}"/>')


def lerp(a, b, v):
    return a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v


def debug_fx(name, f):
    if name == 'carry':                                  # as the game does it
        info = CARRY_INFO
        b = info['beats']
        rider, snout, wait = info['rider'][f], (info['snout'][f][0], info['floor']), info['wait']

        def via(u, a, m, c):                             # a to m over the first half, m to c over the second
            return lerp(a, m, smooth(2 * u)) if u < 0.5 else lerp(m, c, smooth(2 * u - 1))
        if f < b['board'][0]:
            p = wait
        elif f < b['board'][1]:
            p = via((f - b['board'][0]) / (b['board'][1] - b['board'][0]), wait, snout, rider)
        elif f < b['alight'][0]:
            p = rider
        elif f < b['alight'][1]:
            p = via((f - b['alight'][0]) / (b['alight'][1] - b['alight'][0]), rider, snout, wait)
        else:
            p = wait
        return [(p[0], p[1], 5.0, blob())]
    info = GUARD_INFO
    b = info['beats']
    cx, cy = info['centre']
    v = smooth(f / b['wind'][1]) if f < b['wind'][1] else (1 - smooth((f - b['unwind'][0]) / (GUARD_N - 1 - b['unwind'][0])))
    return [(cx + 90 * (1 - v), cy + (info['floor'] - cy) * (1 - v), info['layer_z'], blob())]


# --- build --------------------------------------------------------------------------------
def check(name):
    """Every frame: bends, stretch, the ends on the rest, nothing below the floor (from the drawn frames)."""
    fn, n, info = CARRY[name]
    M.QUEUE.clear()
    worst = 0.0
    poses = []
    for f in range(n):
        ps, _ = fn(f)
        b, k = M.bends(ps)
        worst = max(worst, max(b))
        if max(b) > M.MAX_BEND:
            raise SystemExit(f'{name} frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'{name} frame {f}: the body is stretched by {k:.3f}')
        poses.append(ps)
    M.QUEUE.clear()
    for f in (0, n - 1):
        ps = poses[f]
        d = max(math.dist(a[:2], b[:2]) for a, b in zip(ps['keys'], REST['keys']))
        dn = abs(ps['nod'] - REST['nod'])
        dm = max(abs(ps['mouth'][k] - REST['mouth'][k]) for k in REST['mouth'])
        di = max(abs(a[j] - b[j]) for a, b in zip(ps['ik'], REST['ik']) for j in (1, 2))
        if d > 0.5 or dn > 0.5 or dm > 0.05 or di > 0.5:
            raise SystemExit(f'{name} frame {f}: not the rest pose (keys {d:.2f}, nod {dn:.2f}, face {dm:.2f}, legs {di:.2f})')
    faces = [C.build_body(ps['keys'])[0].t[0][0] > 0 for ps in poses]
    if len(set(faces)) > 1:
        raise SystemExit(f'{name}: the head turns round (mirrors) at frames {[f for f in range(1, n) if faces[f] != faces[f - 1]]}')
    print(f'{name}: {n} frames, sharpest bend {worst:.0f} degrees, ends on the rest pose, the head never turns round')
    return worst


def build(out_dir, names, debug=False):
    from PIL import Image
    os.makedirs(out_dir, exist_ok=True)
    setup()
    floor_px = dragon_r5.H / 2 + CAMERA[0] * (CARRY_INFO['floor'] - CAMERA[2])
    for name in names:
        check(name)
        fn, n, info = CARRY[name]
        tag = f'pair-{name}-debug' if debug else f'pair-{name}'
        for old in os.listdir(out_dir):
            if old.startswith(tag + '-') and old[len(tag) + 1:len(tag) + 3].isdigit():
                os.remove(os.path.join(out_dir, old))
        M.QUEUE.clear()
        svgs = []
        for f in range(n):
            ps, _ = fn(f)
            if debug:
                ps = dict(ps, fx=debug_fx(name, f))
            svgs.append(dragon(OPTIONS['A'], dict(ps, no_shadow=True)))
        assert not M.QUEUE
        pairs = [write(out_dir, f'{tag}-{f:03d}', s) for f, s in enumerate(svgs)]
        render(pairs, 1.0)
        ims = [Image.open(b).convert('RGBA') for _, b in pairs]
        low = max(im.getbbox()[3] for im in ims)
        print(f'  lowest drawn {low} px, the floor {floor_px:.1f} px')
        if not debug and low > floor_px + 1.5:
            print(f'!! {name}: drawn {low - floor_px:.1f} px below the floor')
        bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
        frames = []
        for im in ims:
            fr = Image.alpha_composite(bg, im)
            if debug:                                      # the floor line, for checking
                from PIL import ImageDraw
                ImageDraw.Draw(fr).line([(0, floor_px), (fr.size[0], floor_px)], fill=(180, 140, 120, 255), width=1)
            frames.append(fr.convert('P', palette=Image.ADAPTIVE))
        frames[0].save(out_dir + f'/_{tag}.gif', save_all=True, append_images=frames[1:], duration=83, loop=0, disposal=2)
        sheet_frames = [round(j * (n - 1) / 15) for j in range(16)]
        w, h = ims[0].size
        sheet = Image.new('RGB', (w * 4, h * 4), (243, 230, 214))
        for j, f in enumerate(sheet_frames):
            sheet.paste(frames[f].convert('RGB'), ((j % 4) * w, (j // 4) * h))
        sheet.resize((w * 2, h * 2)).save(os.path.join(SHEETS, f'{tag}.png'))


SHEETS = r'C:\Users\harry\AppData\Local\Temp\claude\s\303274013202\scratchpad'


if __name__ == '__main__':
    names = [a for a in _args if a in CARRY] or list(CARRY)
    build(HERE + '/out/dragon-motion', names, debug='debug' in _args)
