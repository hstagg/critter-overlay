"""The otter as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out. (kit.md has the rules.)

Its measurements are today's drawing's (studio round 2, option 4): the head 120 x 100, eyes 25 either side of the
middle, a round body 108 wide sitting, and 140 long by 72 deep walking. The same animal does both: the spine lets out
and the ball becomes a long low body.

A pose's places are in the otter's own frame (X screen right when it faces us, Y up, Z forward), turned by `yaw`.
The head's turn is as the viewer sees it.

    python design/studio/otter_model.py OUT.png      sit and stand, turned eight ways
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import kit as K
from kit import v3, unit, rot

SKULL = v3(58, 48, 50)
SNOUT = (v3(0, -23, 37), v3(29, 18, 21))
EYES = (25.2, 4, 14.4, 16.2)
NOSE = [(-9, -15.4), (0, -12), (9, -15.4), (6, -22.4), (0, -24), (-6, -22.4)]
MOUTH = [[(-6.5, -31.5), (-3.4, -34.6), (0, -35.6), (3.4, -34.6), (6.5, -31.5)]]
WHISKERS = [[(s * 22, v), (s * 43, w)] for s in (-1, 1) for v, w in ((-21, -17.5), (-25, -25), (-29, -33))]
FUR, FUR_DK, CREAM, EAR = '#A8744E', '#8F6141', '#F3E1C8', '#F4B3AA'

LITHE = (7.0, 4.0, 3.2)                                                   # let out along the floor it is longer than its pose says: hips back, chest and head on; and as much slimmer

K.size(0.66)                                                              # critter_scale in its script in the game
STAND = dict(
    yaw=90.0, x=0.0, y=0.0, z=0.0,                                        # facing right
    hip=(0, 47, -42), hip_p=0.0, hip_w=0.0, chest=(0, 47, 34), chest_p=6.0, chest_w=0.0, belly=5.0, fat=1.0, lean=0.0,
    head=(0, 95, 61), hyaw=34.0, hpitch=6.0, hroll=0.0,
    fl=(19, 0, 26), fr=(-19, 0, 54), bl=(20, 0, -58), br=(-20, 0, -30),   # own left, own right: facing right, l is the far side
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=7.0, br_w=7.0,
    tail=(-34, -16, 20, 62), tail_w=(0, 0, 0, 0),                         # its rise at root, a third, two thirds, tip; and turn
    ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0,                         # laid back; and out from the head
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, grin=1.0, light=1, tongue=0.0, happy=0.0, tight=0.0, brow=0.0, breath=0.0, off=0.0,
)
SIT = dict(
    STAND, yaw=0.0, fat=0.97, hip=(0, 47, -6), hip_p=62.0, chest=(0, 77, 0), chest_p=78.0, belly=0.0, head=(0, 141, 6), hyaw=0.0, hpitch=5.0,
    fl=(13, 60, 48), fr=(-13, 60, 48), bl=(28, 0, 30), br=(-28, 0, 30),
    tail=(-15, -2, 8, 62), tail_w=(46, 78, 96, 100),
)
TAIL_SEG, TAIL_R = 15.6, (20, 18.5, 16.4, 14, 11.6, 9.4, 7.4, 5.6, 4.0)


def along(ctrl, n):
    """n smooth values through a tail's four numbers."""
    return K.curve(np.stack([np.linspace(0, 1, len(ctrl)), np.asarray(ctrl, float)], 1), 24)[:, 1][np.linspace(0, 24 * (len(ctrl) - 1), n).round().astype(int)]


def leg(top, end, la, lb, pole, least=1.0):
    """A leg's joint and its end; asked to reach too far it stretches a little, as a cartoon's may."""
    k = min(1.75, max(least, np.linalg.norm(end - top) / (la + lb - 0.5)))
    return K.reach_joint(top, end, la * k, lb * k, pole)


def model(p):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean, fat, br = rot(0, 0, p['lean']), p['fat'], 1 + 0.035 * p['breath']
    # --- the body: haunches, belly and chest. Drawn up it is a ball; let out it is long and low, and as much otter
    d = chest - hip
    n = np.linalg.norm(d)
    let = float(np.clip((n - 30) / 46, 0, 1))                              # 0 sitting, 1 stretched along
    hip, chest, d, n = hip - unit(d) * LITHE[0] * let, chest + unit(d) * LITHE[1] * let, d + unit(d) * (LITHE[0] + LITHE[1]) * let, n + (LITHE[0] + LITHE[1]) * let
    slim = LITHE[2] * let
    p = dict(p, head=v3(p['head']) + unit(d) * LITHE[1] * let)
    s.group('torso', k=26)
    Lh, Lc = lean @ rot(p['hip_w'], p['hip_p']), lean @ rot(p['chest_w'], p['chest_p'])
    Rh, Rc = B @ Lh, B @ Lc
    big = v3(48.5 - 13.5 * let - slim * 0.5, 45 - 11 * let - slim * 0.5, 44 - 5 * let) * fat
    s.egg('torso', W(hip), big, Rh, rest=((0, 0, -38), (36, 36, 39)), part='hip')
    mid = (hip + chest) / 2 + lean @ v3(0, p['belly'], 0)
    z_ = unit(d)                                                           # the belly's axes: Z along the back, Y out of it
    x_ = unit(np.cross(unit(Lh[:, 1] + Lc[:, 1]), z_))
    Rm = B @ np.stack([x_, np.cross(z_, x_), z_], 1)
    s.egg('torso', W(mid), v3((43.5 - 8.5 * let - slim) * br, (40.5 - 7.5 * let - slim) * br, 34 + n * 0.18) * fat, Rm, rest=((0, 0, 0), (35, 35, 40)), part='belly')
    s.egg('torso', W(chest), v3((37 - 4 * let - slim * 0.5) * br, (34 - 2 * let - slim * 0.5) * br, 31 + 2 * let) * fat, Rc, rest=((0, 0, 38), (34, 34, 33)), part='chest')
    # --- short legs; the hands are round and small
    up_ = lambda q: q[1] > 22
    flat = max(float(np.clip((abs(p['lean']) - 90) / 40, 0, 1)), let * float(np.clip((hip[1] - 42) / -8, 0, 1)))     # stretched out along the floor, a thigh is all body
    for f, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if f[1] == 'l' else -1
        foot, lift = v3(p[f]), p[f + '_p']
        base, turn, bones = (chest, Lc, (27, 27)) if front else (hip, Lh, (24, 22))
        Lf = rot(sd * p[f + '_w'], lift)
        w = (12, 7.5, 14) if front else (13.5, 8, 17)
        if not (front and up_(foot)):                                      # up on its toes, not through the floor
            foot[1] = max(foot[1], float(np.linalg.norm(Lf[1] * w) - (Lf @ v3(0, w[1], 4))[1]) - (3 * p['y'] + p['off']))
        hand = front and up_(foot)
        top = base + turn @ (v3(sd * (29 if hand else 23), -4 if hand else -10, 4) if front else v3(sd * 24, -14, 4))
        ank = foot + (v3(0, 0, -5) if hand else Lf @ v3(0, 9, -3))
        pole = (sd * 1.0, -0.45, 0.35) if hand else (sd * 0.15, 0.1, -1) if front else (sd * 0.4, 0.2, 1)
        up = float(np.clip((foot[1] - p['head'][1] + 58) / 22, 0, 1)) * float(np.clip(2 - abs(p['lean']) / 20, 0, 1)) if hand and foot[2] > 40 else 0.0      # a paw at the face: its arm comes up in front of the chin
        j, ank = leg(top, ank, *bones, pole, 1 + 0.2 * up)
        if up:
            j = j * (1 - up) + v3(ank[0] * 0.8 + sd * 8, ank[1] - 27, max(ank[2] + 1, p['head'][2] + 58)) * up
        if not hand:                                                       # nor does a bent knee as it pushes off, or an elbow as a paw lands
            j = v3(j[0], max(j[1], (9.5 if front else 13) - (3 * p['y'] + p['off'])), j[2])
        s.group(f, k=9, into='torso', kin=8 if hand else 16 - 10 * flat if front else 16 + 20 * flat, root=W(top), reach=18 if hand else 30 - 8 * flat if front else 30 + 22 * flat)
        r = (11.5, 9.5, 8.0) if front else (17 + 3 * (1 - let), 13, 9.5)
        part = 'arm' if front else 'leg'
        s.limb(f, W(top), W(j), r[0], r[1], part=part, rest=((0, 0, 0), 27))
        s.limb(f, W(j), W(ank), r[1], r[2], part=part, rest=((0, 27, 0), 27))
        if hand:
            s.egg(f, W(foot), (8, 7, 8.5), B, part='hand', rest=((0, 0, 0), (8, 7, 8.5)))
            continue
        Rp = B @ Lf
        c = W(foot + Lf @ v3(0, w[1], 4))
        s.egg(f, c, w, Rp, part='paw', rest=((0, 0, 0), w))
        for t in (-4.4, 4.4):                                              # the toes
            a = [c + Rp @ v3(t, y, math.sqrt(max(0, 1 - (t / w[0]) ** 2 - (y / w[1]) ** 2)) * w[2]) for y in (-4.5, -2.0, 0.6)]
            if (K.camera() @ (Rp @ v3(t * 0.3, 0, 1)))[2] > 0.12:
                s.marks.append((a, 2.0, None, 0.6))
    # --- the tail: thick where it leaves the back, one line running into it
    q = hip + lean @ rot(p['hip_w'], min(p['hip_p'], 40 + 50 * abs(math.sin(math.radians(p['lean']))))) @ v3(0, 2 - 14 * (1 - let), -30 - 4 * let)
    q[1] = max(q[1], TAIL_R[1] - 1 - (3 * p['y'] + p['off']))              # never so low that its first joint has to climb to the floor
    s.group('tail', k=1.5, into='torso', kin=30, root=W(q), reach=46)
    bones = [W(q)]
    for i, (e, a) in enumerate(zip(along(p['tail'], 8), along(p['tail_w'], 8))):
        e, a = math.radians(e), math.radians(a + p['hip_w'])
        q2 = q + v3(-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * TAIL_SEG
        q2[1] = max(q2[1], TAIL_R[i + 1] + 1 - (3 * p['y'] + p['off']))
        s.limb('tail', W(q), W(q2), TAIL_R[i], TAIL_R[i + 1], part='tail', rest=((0, i * TAIL_SEG, 0), TAIL_SEG))
        q = q2
        bones.append(W(q))
    # --- the head
    H, R = W(p['head']), rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=13)
    s.egg('head', H, SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ SNOUT[0], SNOUT[1], R, part='skull', rest=SNOUT)
    for sd, k in ((1, 'ear_l'), (-1, 'ear_r')):
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=4)
        s.egg(g, H + R @ v3(sd * (46 + p['ear_w' + g[3]] * 0.1), 31 + p[k] * 0.16, -6), (11.5, 10.5, 7), R @ rot(sd * 16, -p[k], 0), part='ear', rest=((0, 0, 0), (11.5, 10.5, 7)))
    if p.get('drops'):                                                     # water it has thrown: (place from its origin, as the viewer sees it, size, speed)
        s.group('water', k=3, ink=False)
        for q, r, (vx, vy) in p['drops']:                                  # round in front, drawn out to a point behind
            back = v3(vx, vy, 0) * -min(3.0 * r / max(1.0, float(np.hypot(vx, vy))), 0.07)
            s.limb('water', K.camera() @ v3(q), K.camera() @ (v3(q) + back), r * 1.3, r * 0.3, part='water', rest=((0, 0, 0), r))
    up = unit(v3(p['head']) - chest)
    f = lambda n: (W(p[n]), W(p[n])[1] < 0.4 and abs(p[n + '_p']) < 12)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet={n: f(n) for n in ('fl', 'fr', 'bl', 'br')}, bones={'tail': bones},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 0, 9)), mouth=H + R @ v3(0, -34, 58), scruff=W(chest + up * 26 - v3(0, 0, 16)), tail=bones[-1]),
                    neck=(W(chest * 0.5 + v3(p['head']) * 0.5 - v3(0, 14, 2)), B @ K.aim(up), 36), chest=(W(chest) + Rc @ v3(0, -26, 16), Rc, 28),
                    grip=(W((v3(p['fl']) + v3(p['fr'])) / 2 + v3(0, 0, 6)), B, 13))
    near = lambda q: (K.camera() @ (q - H))[2]                             # a paw before the face or the chest is saved again, to lay over what is worn. Wide enough that breathing does not tip it
    s.over = [n for n in ('fl', 'fr', 'bl', 'br') if p[n][1] > 24 and near(W(p[n])) > -8 and np.hypot(*(K.camera() @ (W(p[n]) - H))[:2]) < 125]
    s.face = K.Face(H, R, SKULL, EYES, nose=NOSE, mouth=MOUTH, blush=(39, -15, 9.5, 5.6), whiskers=WHISKERS,
                    lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], grin=p['grin'], light=p['light'], tongue=p['tongue'], brow=p['brow'], muzzle=9.0, mouth_at=(0.0, -34.0))
    return s


# --- markings, on the resting otter ---------------------------------------------------------------------------------
def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 36) ** 2 + ((q[:, 1] + 28) / 21) ** 2 < 1)


def bib(q):
    return (q[:, 1] < -3) & ((q[:, 0] / 25) ** 2 + ((q[:, 2] - 6) / 56) ** 2 < 1)


def ear_in(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 6.4) ** 2 + ((q[:, 1] + 0.5) / 5.8) ** 2 < 1)


def coat(fur, cream, **k):
    return K.Look(fur, {'water': '#9ED4EE'}, [(cream, ('skull',), muzzle), (cream, ('hip', 'belly', 'chest'), bib), (EAR, ('ear',), ear_in)], nose='#4A3632', **k)


LOOKS = {'common': coat(FUR, CREAM), 'sea': coat('#6F5243', '#EFE4D6'), 'snow': coat('#ECE8E4', '#FFFFFF', iris='#6FB7E8', glow=True)}
POSES = {'stand': STAND, 'sit': SIT}


def turnaround(model, looks, poses, out, look='common'):
    """Each pose turned eight ways, head and body together."""
    from PIL import Image
    import kit_out
    rows = []
    with kit_out.gate():
        for p in poses:
            rows.append([K.colour(K.solve(model(dict(p, yaw=a, hyaw=a))), looks[look], zoom=2) for a in range(0, 360, 45)])
    ims = [im[0] if isinstance(im, tuple) else im for r in rows for im in r]
    w, h = max(i.width for i in ims), max(i.height for i in ims)
    sheet = Image.new('RGBA', (w * 8, h * len(rows)), (243, 230, 214, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (i % 8 * w + (w - im.width) // 2, i // 8 * h + h - im.height))
    sheet.convert('RGB').save(out)


if __name__ == '__main__':
    turnaround(model, LOOKS, (SIT, STAND), sys.argv[1])
