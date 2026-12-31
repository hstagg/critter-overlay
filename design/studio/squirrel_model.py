"""The squirrel as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out. (kit.md has the rules.)

Its measurements are today's drawing's (studio round 2, option 2): a wide head 147 across stuffed cheeks, on a small body
and slim arms, with tufted ears. The tail is a deep-furred tube as long as the rest of it, and as thick as the body.

A pose's places are in its own frame (X screen right when it faces us, Y up, Z forward), turned by `yaw`. The head's turn
is as the viewer sees it. The names of a pose's numbers are the kitten's, so kit_act's act() and mirror() work on it.

    python design/studio/squirrel_model.py OUT.png      sit and stand, turned eight ways
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import kit as K
from kit import v3, unit, rot
from otter_model import along, leg, turnaround

SKULL = v3(76, 52, 50)
HEAD_SHARE = 0.6                                                               # of the head fix (K.skull)
CROWN, CHEEK, CHIN = (62, 52, 49), (33, -14, 37, 26, 36), (0, -20, 0, 44, 32, 32)      # half sizes; place and half sizes. As today's: narrow at the crown, widest low
                                                                          # in the cheeks, and slim under them (a head that is full to its foot looked chubby face-on)
SNOUT = ((0, -21.5, 46), (21.5, 16.5, 27))                                # the muzzle, drawn out to the nose: a flat one looked like a cat's
FLUFF = (11.5, 17.0, 13.0, 62.0)                                          # the tail's tufts, and the puffs they sit on: how deep, how far apart
EYES = (28, 3, 14.6, 16.4)
NOSE = [(-6.4, -14.6), (0, -12.4), (6.4, -14.6), (3.8, -20.2), (0, -21.8), (-3.8, -20.2)]
MOUTH = [[(-8.4, -28.6), (-6.8, -31.4), (-4.2, -32.6), (-1.6, -31.6), (0, -29)], [(0, -29), (1.6, -31.6), (4.2, -32.6), (6.8, -31.4), (8.4, -28.6)]]
CREAM, EAR_IN = '#FFF0DD', '#F4B3AA'
SEG, N = 24.5, 10
TAIL_R = (15, 23, 29.5, 34, 37, 37.5, 35.5, 32, 27.5, 23, 18)

K.size(0.43)                                                              # critter_scale in its script in the game
STAND = dict(
    yaw=90.0, x=0.0, y=0.0, z=0.0,                                        # facing right
    hip=(0, 44, -24), hip_p=0.0, hip_w=0.0, chest=(0, 48, 26), chest_p=4.0, chest_w=0.0, belly=2.0, fat=1.0, lean=0.0,
    head=(0, 104, 58), hyaw=34.0, hpitch=4.0, hroll=0.0,
    fl=(12, 0, 30), fr=(-12, 0, 42), bl=(20, 0, -14.58), br=(-20, 0, -5.86),
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=4.0, br_w=4.0,
    tail=(33, 70, 118, 190), tail_w=(0, 0, 0, 0), puff=1.0,               # its rise at root, a third, two thirds, tip; and turn
    ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0,                         # tipped forward (-: back), and turned outwards
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, grin=1.0, light=1, tongue=0.0, happy=0.0, tight=0.0, brow=0.0, breath=0.0, off=0.0,
)
SIT = dict(
    STAND, yaw=0.0, fat=1.03, hip=(0, 34, -6), hip_p=56.0, chest=(0, 61, 1), chest_p=76.0, belly=0.0, head=(0, 128, 8), hyaw=0.0, hpitch=5.0,
    fl=(10, 47, 33), fr=(-10, 47, 33), bl=(22, 0, 17), br=(-22, 0, 17), bl_w=38.0, br_w=38.0,
    tail=(8, 51, 86, 160), tail_w=(75, 84, 90, 92), puff=1.1,                # out to one side, as today's: all of the plume shows
)


class Face(K.Face):
    """The kit's face, lying on the snout where that stands out of the skull."""
    head = None                                                           # the head's own centre: `c` moves back as it turns side on

    def spot(self, u, v, swing=0.0, out=0.0):
        q, across, n = super().spot(u, v, swing, out)
        x, y, z = self.R.T @ (q - self.head)
        (a, b, c), (ra, rb, rc) = SNOUT
        rho = ((x - a) / ra) ** 2 + ((y - b) / rb) ** 2
        return q + self.R[:, 2] * (max(z, c + rc * math.sqrt(max(0.0, 1 - rho)) + out) - z if rho < 1 else 0.0), across, n


def part_way(pts, share):
    """The first `share` of a line, by its length."""
    P = np.array(pts, float)
    at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    return [tuple(np.array([np.interp(u, at, P[:, k]) for k in (0, 1)])) for u in np.linspace(0, share * at[-1], len(P))]


def model(p):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean, fat, br = rot(0, 0, p['lean']), p['fat'], 1 + 0.035 * p['breath']
    # --- the body: haunches, belly and chest in one soft surface, small under a big head
    d = chest - hip
    n = np.linalg.norm(d)
    let = float(np.clip((n - 28) / 22, 0, 1))                              # 0 sitting, 1 stretched along
    Lh, Lc = lean @ rot(p['hip_w'], p['hip_p']), lean @ rot(p['chest_w'], p['chest_p'])
    s.group('torso', k=20)
    s.egg('torso', W(hip), v3(34 - 3 * let, 32 - 2 * let, 33) * fat, B @ Lh, rest=((0, 0, -28), (32, 31, 33)), part='hip')
    u, up = unit(d), unit(Lh[:, 1] + Lc[:, 1])
    Rm = np.stack([unit(np.cross(up, u)), unit(np.cross(u, np.cross(up, u))), u], 1)
    mid = (hip + chest) / 2 + lean @ v3(0, p['belly'], 0)
    s.egg('torso', W(mid), v3((33 - 3 * let) * br, (31 - 2 * let) * br, 25 + n * 0.22) * fat, B @ Rm, rest=((0, 0, 0), (31, 30, 34)), part='belly')
    s.egg('torso', W(chest), v3(27 * br, 26 * br, 25) * fat, B @ Lc, rest=((0, 0, 28), (27, 26, 25)), part='chest')
    # --- slim arms, big haunches on long flat feet
    feet = {}
    for f, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if f[1] == 'l' else -1
        foot, Rp = v3(p[f]), rot(sd * p[f + '_w'], p[f + '_p'])
        hand = front and foot[1] > 18
        if not hand:                                                       # up on its toes, not through the floor
            w, z = ((9, 6.4, 12), 4) if front else ((11, 7.4, 21), 6)
            foot[1] = max(foot[1], float(np.linalg.norm(Rp[1] * w) - (Rp @ v3(0, w[1], z))[1]) - (3 * p['y'] + p['off']))
        if front:
            top = chest + Lc @ v3(sd * 15, -7, 3)
            up = float(np.clip((foot[1] - p['head'][1] + 56) / 20, 0, 1)) * float(np.clip(2 - abs(p['lean']) / 20, 0, 1)) if hand and foot[2] > 40 else 0.0  # a paw at the face: its arm comes up in front of the chin
            j, ank = leg(top, foot if hand else foot + Rp @ v3(0, 8, -2), 21, 20, (sd * 0.6, -0.5, -0.6) if hand else (sd * 0.2, 0, -1), 1 + 0.2 * up)
            if up:
                j = j * (1 - up) + v3(ank[0] * 0.8 + sd * 7, ank[1] - 25, max(ank[2] + 1, p['head'][2] + 57)) * up
            s.group(f, k=7, into='torso', kin=7 if hand else 11, root=W(top), reach=16 if hand else 24)
            s.limb(f, W(top), W(j), 9.5, 8.4, part='arm', rest=((0, 0, 0), 21))
            s.limb(f, W(j), W(ank), 8.4, 7.2, part='arm', rest=((0, 21, 0), 20))
            w, c = ((8.4, 7.6, 8.6), W(foot)) if hand else ((9, 6.4, 12), W(foot + Rp @ v3(0, 6.4, 4)))
            part = 'hand'
        else:
            top = hip + Lh @ v3(sd * 19, -4, 2)
            j, ank = leg(top, foot + Rp @ v3(0, 9, -6), 21, 19, (sd * 0.45, 0.2, 1))
            s.group(f, k=9, into='torso', kin=12, root=W(top + Lh @ v3(0, 6, 0)), reach=28)
            m = top * 0.55 + j * 0.45 + Lh @ v3(sd * 3, 0, -2)
            s.egg(f, W(m), v3(15, 23, 21) * fat, B @ K.aim(unit(j - top), Lh[:, 2]), part='leg', rest=((sd * 22, -6, -28), (15, 23, 21)))
            s.limb(f, W(j), W(ank), 11, 8.5, part='leg', rest=((0, 21, 0), 19))
            w, c, part = (11, 7.4, 21), W(foot + Rp @ v3(0, 7.4, 6)), 'foot'
        s.egg(f, c, w, B @ Rp, part=part, rest=((0, 0, 0), w))
        feet[f] = (W(foot), W(foot)[1] < 0.4 and abs(p[f + '_p']) < 12)
        if hand:
            continue
        for t in (-3.4, 3.4):                                              # the toes
            a = [c + B @ Rp @ v3(t, y, math.sqrt(max(0, 1 - (t / w[0]) ** 2 - (y / w[1]) ** 2)) * w[2]) for y in (-4.2, -1.8, 0.8)]
            if (K.camera() @ (B @ Rp @ v3(t * 0.06, 0.1, 1)))[2] > 0.30:
                s.marks.append((a, 1.9, None, 0.8))
    # --- the tail: one deep coat over a chain of limbs, rooted at the middle of the rump
    q = hip + Lh @ v3(0, 2 + 6 * let, -25 - 3 * let)
    s.group('tail', k=5, into='torso', kin=20, root=W(q), reach=44, inner=20.0)
    bones, pf = [W(q)], p['puff']
    for i, (e, a) in enumerate(zip(along(p['tail'], N), along(p['tail_w'], N))):
        e, a = math.radians(e), math.radians(a + p['hip_w'])
        q2 = q + v3(-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * SEG
        q2[1] = max(q2[1], TAIL_R[i + 1] * pf * 0.8 - (3 * p['y'] + p['off']))
        s.limb('tail', W(q), W(q2), TAIL_R[i] * pf, TAIL_R[i + 1] * pf, part='tail', rest=((0, i * SEG, 0), SEG), fluff=(FLUFF[0] * pf, FLUFF[1], FLUFF[2] * pf * min(1.0, (N - 0.5 - i) / 3), FLUFF[3]))      # no puffs at the tip: there they pinched it
        q = q2
        bones.append(W(q))
    # --- the head: a wide low dome on stuffed cheeks and a chin, with a short blunt muzzle
    H, R = W(p['head']), rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=24, inner=26.0)                                      # the snout before the far cheek gets no line of its own: it looked like a second mouth
    Hs, sk = K.skull(H, R, SKULL, HEAD_SHARE)                                # the head fix: deeper behind as it turns side on, the cheeks with it
    back = sk - SKULL
    s.egg('head', H + R @ (v3(0, 4, -4) - back), v3(CROWN) + back, R, part='skull', rest=((0, 4, -4), CROWN))
    for sd in (-1, 1):
        c, r = v3(sd * CHEEK[0], CHEEK[1], 5), v3(CHEEK[2:])
        s.egg('head', H + R @ (c - back), r + back, R, part='skull', rest=(c, r))
    s.egg('head', H + R @ (v3(CHIN[:3]) - back), v3(CHIN[3:]) + back, R, part='skull', rest=(CHIN[:3], CHIN[3:]))
    s.egg('head', H + R @ v3(SNOUT[0]), SNOUT[1], R, part='skull', rest=SNOUT)
    for sd, k in ((1, 'l'), (-1, 'r')):
        g = 'ear' + k
        s.group(g, k=4)
        E = R @ rot(0, 0, sd * 8) @ rot(sd * (12 + p['ear_w' + k]), -p['ear_' + k])
        a, near = H + R @ v3(sd * 38, 37, -5), E @ v3(0, 0, 1)
        s.limb(g, a, a + E @ v3(0, 16, 0), 16, 11.5, flat=0.6, near=near, part='ear', rest=((0, 0, 0), 16))
        s.limb(g, a + E @ v3(0, 16, 0), a + E @ v3(0, 31, 0), 11.5, 6, flat=0.6, near=near, part='ear', rest=((0, 16, 0), 15))
        for b in (-1, 1):                                                  # two wisps on its tip
            s.limb(g, a + E @ v3(0, 32, 0), a + E @ v3(b * 5.5, 51 - 3 * (b == sd), -2), 5.6, 1.6, part='tuft')
    nose_way = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={'tail': bones},
                    anchors=dict(paw=W((v3(p['fl']) + v3(p['fr'])) / 2 + v3(0, 0, 9)), mouth=H + R @ v3(0, -30, 58), scruff=W(chest + nose_way * 22 - v3(0, 0, 14)), tail=bones[-1]),
                    neck=(W(chest * 0.5 + v3(p['head']) * 0.5 - v3(0, 12, 0)), B @ K.aim(nose_way), 28), chest=(W(chest) + B @ Lc @ v3(0, -20, 14), B @ Lc, 22),
                    grip=(W((v3(p['fl']) + v3(p['fr'])) / 2 + v3(0, 0, 8)), B, 13))
    near = lambda q: (K.camera() @ (q - H))[2]                             # a paw before the face or the chest is saved again, to lay over what is worn. Wide enough that breathing does not tip it
    s.over = [n for n in ('fl', 'fr', 'bl', 'br') if p[n][1] > 24 and near(W(p[n])) > -8 and np.hypot(*(K.camera() @ (W(p[n]) - H))[:2]) < 125]
    if any(near(b) > 24 and np.hypot(*(K.camera() @ (b - H))[:2]) < 82 for b in bones[3:]):
        s.over.append('tail')
    s.face = Face(Hs, R, sk, EYES, nose=NOSE, mouth=MOUTH, blush=(47, -18, 12.5, 6.6), lid=(p['lid_r'], p['lid_l']),
                    shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'], mouth_open=p['mouth'], grin=p['grin'], light=p['light'], tongue=p['tongue'],
                    brow=p['brow'], mouth_at=(0.0, -29.0))
    s.face.head = H
    yaw = s.face.yaw                                                       # as it turns, the mouth slides a little to the near side and its far half goes round the snout: left where it was, it was squeezed into a row of teeth
    slide = -5.0 * min(1.0, max(-1.0, yaw / 30))
    far, left = MOUTH[1] if yaw > 0 else MOUTH[0][::-1], min(1.0, max(0.0, (56 - abs(yaw)) / 30))
    s.face.mouth = [[(u + slide, v) for u, v in q] for q in (MOUTH[0] if yaw > 0 else MOUTH[1], part_way(far, left))]
    s.face.mouth_at = (slide, -29.0)
    return s


# --- markings, on the resting squirrel ---------------------------------------------------------------------------------
def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 36) ** 2 + ((q[:, 1] + 27) / 24) ** 2 < 1)


def bib(q):
    return (q[:, 1] < -4) & ((q[:, 0] / 21) ** 2 + ((q[:, 2] - 4) / 44) ** 2 < 1)


def ear_in(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 8) ** 2 + ((q[:, 1] - 9) / 17) ** 2 < 1)


def stripe(q):
    """The tail's pale heart: a limb's own z is always the side towards us, so it is seen from all round."""
    r = np.interp(q[:, 1], np.arange(N + 1) * SEG, TAIL_R)
    return (q[:, 2] > 0) & (np.abs(q[:, 0]) < 0.30 * r * np.clip((q[:, 1] - 8) / 30, 0, 1) ** 0.5 * np.clip((SEG * (N - 0.2) - q[:, 1]) / 22, 0, 1) ** 0.5)


def sole(q):
    return (q[:, 2] > 12) & ((q[:, 0] / 7) ** 2 + ((q[:, 1] + 1) / 4.2) ** 2 < 1)


def coat(fur, light, tuft, **k):
    return K.Look(fur, {'tuft': tuft}, [(CREAM, ('skull',), muzzle), (CREAM, ('hip', 'belly', 'chest'), bib), (EAR_IN, ('ear',), ear_in),
                                        (light, ('tail',), stripe)], **k)


LOOKS = {'common': coat('#E0823F', '#EB9A60', '#D8743A'), 'cinnamon': coat('#E9A06A', '#F1BA8B', '#E39560'),
         'snowy': coat('#F4F0EC', '#FBF9F7', '#E8E2DE', iris='#7A9FD6', glow=True)}
POSES = {'stand': STAND, 'sit': SIT}

if __name__ == '__main__':
    turnaround(model, LOOKS, (SIT, STAND), sys.argv[1])
