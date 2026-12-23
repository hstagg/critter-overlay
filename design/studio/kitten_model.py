"""The kitten as soft solids (kit.py): its body, its face, its colours and versions, and its rest poses.

It is today's kitten (godot/art/kitten/) in the round: the same big head (184 wide, 148 tall), the same
face drawn on it, a round body, short legs with cream paws, a tail with a dark tip. Front on and sitting
it should match the parts; from the side and in between it is the same animal turned, not a new drawing.

A pose is a dict (see REST and the poses below); build(pose, version) makes the Model. In the kitten's own
frame +z is forward (its nose), +y up, +x its left; `turn` turns it about y in the world and `at` moves it.

    spine   hip and shoulder points, arch (+ humps the back, - sags it), roll (leans the body sideways)
    head    centre offset from the shoulder, yaw / pitch / roll (degrees), squash
    ears    each (back, out): back swivels it round to the back, out folds it flat to the side
    legs    a paw target for each leg (fl, fr, bl, br), and for the hind legs a hock target or None
    tail    base pitch and yaw, and per-segment bends (pitch, yaw) along its eight segments
    face    eyes (1 open, 0 shut), look (dx, dy) in face units, mouth (0..1), tongue (0..1)
"""
import copy
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FaceTex, Model, OL, rot, two_bone, unit, v3, ypr

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godot', 'art'))
HEAD_R = (92.0, 74.0, 86.0)            # the head ellipsoid; front on it is today's head ellipse
HEAD_BOX = (58, 48, 242, 196)          # that ellipse's box in today's drawing
SEG = 13.0                             # tail segment length
NSEG = 8

# --- colours ------------------------------------------------------------------------------------------
# names the paint uses; a version maps each to its own colour
BASE = {'coat': '#F6C28F', 'stripe': '#E89A5B', 'belly': '#FFF1E2', 'sock': '#FFF1E2', 'ear_in': '#F7A9A2',
        'patch1': '#F6C28F', 'patch2': '#F6C28F', 'tip': '#E89A5B', 'ol': OL}
VERSIONS = {
    'common': dict(),
    'calico': dict(coat='#FFF8F0', stripe='#FFF8F0', tip='#F2A65E', patch1='#F2A65E', patch2='#4A4048'),
    'snow': dict(coat='#FBF8F6', stripe='#E4DDE2', tip='#E4DDE2'),
    'tuxedo': dict(coat='#4A4048', stripe='#4A4048', tip='#4A4048', belly='#FBF8F6', sock='#FBF8F6'),
    'grey_tabby': dict(coat='#BDB8BE', stripe='#8E8992', tip='#8E8992'),
    'longhair': dict(coat='#F8D9B0', stripe='#E6A66B', tip='#E6A66B'),
}
TIER = {'common': 'Common', 'calico': 'Rare', 'snow': 'Epic', 'tuxedo': 'unpicked', 'grey_tabby': 'unpicked',
        'longhair': 'unpicked'}


def palette(version):
    p = dict(BASE)
    p.update(VERSIONS.get(version, {}))
    return p


# --- the face: today's drawing, less its outline, patches and whiskers ---------------------------------------
def _svg(version, part, species='kitten'):
    for d in (os.path.join(ART, species, version), os.path.join(ART, species), os.path.join(ART, 'kitten')):
        f = os.path.join(d, part + '.svg')
        if version and os.path.exists(f):
            s = open(f, encoding='utf-8').read()
            return s[s.index('>') + 1:s.rindex('</svg>')]
    return ''


def face_svg(version='common', expr=None, species='kitten'):
    e = expr or {}
    v = '' if version == 'common' else version
    head = _svg(v or 'x', 'head', species)
    head = re.sub(r'^\s*<ellipse cx="150" cy="122" rx="92" ry="74"[^>]*/>', '', head, count=1)  # its outline
    head = re.sub(r'<clipPath id="p\d+">.*?</clipPath><g clip-path="url\(#p\d+\)">.*?</g>', '', head, flags=re.S)
    head = re.sub(r'<path d="M60 146[^>]*/>', '', head)                       # whiskers: drawn as lines
    head = re.sub(r'<path d="M6\d 120 L4\d[^>]*/>|<path d="M23\d 120 L26\d[^>]*/>', '', head)   # royal cheek ruffs
    open_ = float(e.get('eyes', 1.0))
    dx, dy = e.get('look', (0.0, 0.0))
    if open_ > 0.3:
        eyes = _svg(v or 'x', 'eyes', species)
        k = min(1.0, open_)
        eyes = f'<g transform="translate({dx:.2f} {dy:.2f}) translate(0 124) scale(1 {k:.3f}) translate(0 -124)">{eyes}</g>'
    else:
        eyes = f'<g transform="translate({dx * 0.5:.2f} 0)">{_svg(v or "x", "eyes-closed", species)}</g>'
    mouth = ''
    if e.get('mouth', 0) > 0.05:
        k = min(1.0, e['mouth'])
        mouth = f'<g transform="translate(150 152) scale({0.6 + 0.4 * k:.3f} {k:.3f}) translate(-150 -152)">{_svg(v or "x", "mouth-open", species)}</g>'
    tongue = ''
    if e.get('tongue', 0) > 0.05:
        tongue = f'<g transform="translate(0 158) scale(1 {min(1.0, e["tongue"]):.3f}) translate(0 -158)">{_svg(v or "x", "tongue", species)}</g>'
    return head + eyes + mouth + tongue


_FACES = {}


def faces_for(version, species='kitten'):
    def f(name, expr):
        key = (version, species, repr(sorted(expr.items())))
        if key not in _FACES:
            _FACES[key] = FaceTex(face_svg(version, expr, species), HEAD_BOX)
        return _FACES[key]
    return f


# --- rest poses ------------------------------------------------------------------------------------------------
REST = dict(
    at=(0.0, 0.0, 0.0), turn=0.0,
    hip=(0.0, 34.0, -24.0), shoulder=(0.0, 86.0, 4.0), arch=0.0, roll=0.0, belly=1.0,
    head=(0.0, 56.0, 16.0), head_ypr=(0.0, 0.0, 0.0), head_k=1.0,
    ear_l=(0.0, 0.0), ear_r=(0.0, 0.0),
    paw_fl=(20.0, 0.0, 34.0), paw_fr=(-20.0, 0.0, 34.0),
    paw_bl=(44.0, 0.0, 14.0), paw_br=(-44.0, 0.0, 14.0),
    hock_bl=(42.0, 9.0, -22.0), hock_br=(-42.0, 9.0, -22.0),
    lift_fl=0.0, lift_fr=0.0, lift_bl=0.0, lift_br=0.0,
    tail_base=(6.0, -74.0), tail=[(13.0, -5.0)] * NSEG,
    face=dict(eyes=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0),
)

SIT = copy.deepcopy(REST)

STAND = dict(copy.deepcopy(REST),
             hip=(0.0, 60.0, -38.0), shoulder=(0.0, 62.0, 36.0), head=(0.0, 52.0, 34.0),
             paw_fl=(19.0, 0.0, 40.0), paw_fr=(-19.0, 0.0, 40.0),
             paw_bl=(21.0, 0.0, -36.0), paw_br=(-21.0, 0.0, -36.0), hock_bl=None, hock_br=None,
             tail_base=(30.0, 0.0), tail=[(5.0, 0.0)] * NSEG)


# --- building the solids ---------------------------------------------------------------------------------------
def build(p, version='common'):
    """A pose -> the Model."""
    m = Model()
    W = rot('y', p['turn'])
    at = v3(p['at'])

    def w(x):                                  # the kitten's own frame -> the world
        return at + W @ v3(x)

    def wd(x):
        return W @ v3(x)

    m.root = at.copy()
    m.blend.update(body=24.0, head=12.0, tail=4.0, leg_fl=7.0, leg_fr=7.0, leg_bl=7.0, leg_br=7.0)

    # the spine: a curve from hip to shoulder, bowed by arch
    H, S = v3(p['hip']), v3(p['shoulder'])
    fwd0 = unit(S - H)
    side0 = unit(np.cross([0, 1.0, 0], fwd0))           # +x when it faces +z: its left
    up0 = unit(np.cross(fwd0, side0))
    R_roll = rot(fwd0, p.get('roll', 0.0))
    up0, side0 = R_roll @ up0, R_roll @ side0
    mid = (H + S) / 2 + up0 * p.get('arch', 0.0)

    def spine(u):
        return (1 - u) ** 2 * H + 2 * u * (1 - u) * mid + u * u * S

    def spine_t(u):
        return unit(2 * (1 - u) * (mid - H) + 2 * u * (S - mid))

    def frame(u):
        t = spine_t(u)
        sd = unit(np.cross(up0, t))
        up = unit(np.cross(t, sd))
        return np.stack([sd, up, t], 1)

    blen = np.linalg.norm(S - H)
    bk = p.get('belly', 1.0)
    for name, u, r, dn in (('haunch', 0.08, (56, 43, 44), 0.0), ('belly', 0.5, (52, 39 * bk, 44), -3.0 * bk),
                           ('chest', 0.9, (46, 41, 37), 0.0)):
        F = frame(u)
        c = spine(u) + F[:, 1] * dn
        m.ell(name, w(c), W @ F, r, group='body', paint=_body_paint(H, S, up0, W, at))
    # the shoulder blades: a small rise each side over the shoulder, higher over a leg that is pushing
    Fb = frame(0.86)
    for sgn, key in ((1, 'blade_l'), (-1, 'blade_r')):
        lift = p.get(key, 0.0)
        m.ell(key, w(spine(0.86) + Fb @ v3(sgn * 17, 22 + lift, -6)), W @ Fb, (15, 13, 22), group='body',
              paint=_body_paint(H, S, up0, W, at))
    m.body = w(spine(0.5))
    m.point('body', m.body)
    m.point('back', w(spine(0.45) + frame(0.45)[:, 1] * 40))
    m.bones['spine'] = (w(H), w(S))

    # the head: on the shoulder, turned by its yaw, pitch and roll
    HA = W @ ypr(*p['head_ypr'])
    hk = p.get('head_k', 1.0)
    hc = w(S + v3(p['head']))
    hr = v3(HEAD_R) * hk
    m.ell('head', hc, HA, hr, group='head', paint='coat')
    m.ell('muzzle', hc + HA @ v3(0, -0.40 * hr[1], 0.80 * hr[2]), HA, (31 * hk, 20 * hk, 19 * hk), group='head', paint='coat')
    m.face('face', 'head', hc, HA, hr, p['face'])
    m.head = dict(at=hc, axes=HA, r=hr[0])
    m.point('head', hc)
    m.point('nose', hc + HA @ v3(0, -0.3 * hr[1], 1.02 * hr[2]))
    m.point('brow', hc + HA @ v3(0, 0.98 * hr[1], 0.1 * hr[2]))
    m.point('chin', hc + HA @ v3(0, -0.92 * hr[1], 0.35 * hr[2]))
    m.point('neck', w(S + v3(p['head']) * 0.45))
    m.bones['neck'] = (w(S), hc)

    # ears: thin cones on the top of the head, their flat face forward
    for sgn, key in ((1, 'ear_l'), (-1, 'ear_r')):
        back, out = p[key]
        base = v3(sgn * 0.56 * hr[0], 0.62 * hr[1], -0.02 * hr[2])
        tipd = rot('z', sgn * (14 + out)) @ v3(0, 1, 0)
        tipd = rot('y', sgn * back) @ rot('x', -back * 0.25) @ tipd
        tip = base + tipd * 54 * hk
        a, b = hc + HA @ base, hc + HA @ tip
        facing = HA @ (rot('y', sgn * (back + 24)) @ v3(0, 0, 1))     # turned a little outwards, as a cat's are
        m.cone(key, a, b, 27 * hk, 3.5 * hk, group=key, paint=_ear_paint, flat=0.42, side=facing)
        m.point(key + '_tip', b)

    # whiskers: lines from the cheeks, drawn while the cheek faces us
    for sgn in (1, -1):
        root = v3(sgn * 0.90, -0.33, 0.30)
        root = root / np.linalg.norm(root)
        for dy, dz in ((0.03, 0.0), (-0.11, 0.05)):
            r0 = hc + HA @ (root * hr * 0.99 + v3(0, dy * hr[1], 0))
            d = HA @ unit(v3(sgn * 1.0, dy * 1.6, 0.35 + dz))
            m.stroke([r0, r0 + d * 22 * hk], 2.0, OL, 0.55, front=(r0, HA @ unit(root * v3(1, 1, 1.6))))

    # legs: front from the shoulder, hind from the hip
    Fs, Fh = frame(0.9), frame(0.08)
    for key, sgn in (('fl', 1), ('fr', -1)):
        top = S + Fs @ v3(sgn * 19, -14, -6)
        paw = v3(p['paw_' + key]) + v3(0, 9, 0)
        knee, end = two_bone(top, paw, 21, 22, top - Fs[:, 2] * 40)
        g = 'leg_' + key
        m.cone(key + '_up', w(top), w(knee), 15, 12.5, group=g, paint='coat')
        m.cone(key + '_lo', w(knee), w(end), 12.5, 11.5, group=g, paint='coat')
        _paw(m, key, w(end), wd(Fs[:, 2]), p['lift_' + key], g, w(p['paw_' + key]))
    for key, sgn in (('bl', 1), ('br', -1)):
        top = H + Fh @ v3(sgn * 30, -8, 6)
        paw = v3(p['paw_' + key]) + v3(0, 9, 0)
        hock = p.get('hock_' + key)
        hock = v3(hock) if hock is not None else paw + v3(0, 17, -5)
        knee, h2 = two_bone(top, hock, 23, 21, top + Fh[:, 2] * 40 + v3(sgn * 6, 0, 0))
        g = 'leg_' + key
        m.cone(key + '_thigh', w(top), w(knee), 22, 13, group=g, paint='coat')
        m.cone(key + '_shin', w(knee), w(h2), 13, 10, group=g, paint='coat')
        m.cone(key + '_foot', w(h2), w(paw), 10, 10.5, group=g, paint='coat')
        _paw(m, key, w(paw), wd(unit(paw - h2) * v3(1, 0, 1) + v3(0, 0, 1e-6)), p['lift_' + key], g, w(p['paw_' + key]))

    # the tail: from the top of the haunch, bending segment by segment
    # base pitch is up from straight back, base yaw round to its left (+) or right (-), in its own frame (not
    # the spine's, which stands up when it sits); then each segment bends up (+pitch) and round (+yaw)
    root = H + Fh @ v3(0, 22, -26)
    up = v3(0, 1, 0)
    d_now = rot(up, p['tail_base'][1]) @ rot('x', p['tail_base'][0]) @ v3(0, 0, -1)
    pts = [root]
    axis_side = unit(np.cross(d_now, up))
    for i in range(NSEG):
        bp, by = p['tail'][i]
        axis_side = unit(np.cross(d_now, up)) if abs(d_now @ up) < 0.97 else axis_side
        d_now = rot(up, by) @ rot(axis_side, bp) @ d_now
        pts.append(pts[-1] + d_now * SEG)
    radii = np.linspace(12.5, 9.5, NSEG + 1)
    tl = [w(q) for q in pts]
    for i in range(NSEG):
        m.cone(f'tail{i}', tl[i], tl[i + 1], radii[i], radii[i + 1], group='tail',
               paint='tip' if i >= NSEG - 2 else 'coat')
    m.point('tail_tip', tl[-1])
    m.point('tail_root', tl[0])
    return m


def _paw(m, key, c, fwd, lift, g, ground):
    """A paw at c, pointing fwd, tipped by lift; its ground point (the pose's paw target) is the contact."""
    f = unit(fwd)
    up = v3(0, 1, 0)
    sd = unit(np.cross(up, f))
    up = unit(np.cross(f, sd))
    A = np.stack([sd, up, f], 1) @ rot('x', -lift)
    m.ell('paw_' + key, c, A, (13, 9.5, 15), group=g, paint='sock')
    m.contact('paw_' + key, ground, bool(ground[1] < 1.0))
    m.point('paw_' + key, c)


def _body_paint(H, S, up0, W, at):
    """Cream underneath and on the chest, three stripes along the back, calico patches."""
    ax = S - H
    L2 = ax @ ax

    def f(P, L):
        Q = (P - at) @ W                      # world -> the kitten's own frame
        s = ((Q - H) @ ax) / L2
        rel = Q - (H + np.outer(s, ax))
        upc = rel @ up0
        side = rel @ unit(np.cross(up0, unit(ax)))
        out = np.full(len(P), 'coat', dtype=object)
        out[upc < -22 - 8 * np.clip(s - 0.7, 0, 1)] = 'belly'
        bib = (s > 0.88) & (upc < 18) & (np.abs(side) < 26)
        out[bib] = 'belly'
        stripe = (upc > 24) & (np.abs(side) < 30)
        for c0 in (0.30, 0.45, 0.60):
            band = np.abs(s - c0 - side * 0.0008) < 0.028 * (1 - np.abs(side) / 34)
            out[stripe & band] = 'stripe'
        p1 = ((s - 0.62) / 0.22) ** 2 + ((upc - 30) / 30) ** 2 + ((side + 20) / 30) ** 2 < 1
        p2 = ((s - 0.15) / 0.2) ** 2 + ((upc - 10) / 34) ** 2 + ((side - 30) / 26) ** 2 < 1
        out[p1 & (out != 'belly')] = 'patch1'
        out[p2 & (out != 'belly')] = 'patch2'
        return out
    return f


def _ear_paint(P, L):
    """Pink inside the ear, on its front face."""
    out = np.full(len(P), 'coat', dtype=object)
    inner = (L[:, 1] > 0.2) & (L[:, 0] > 0.12) & (L[:, 0] < 0.80) & (np.abs(L[:, 2]) < 0.62)
    out[inner] = 'ear_in'
    return out
