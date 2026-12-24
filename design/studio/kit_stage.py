"""Films with a stage: one critter doing move after move with its joins, or several together, at the game's 30 a second.

    film('hunt', [Actor(kitten_clips, ['stand-rest', 'hunt', ('walk', 4)])], captions={'hunt': 'The hunt'})
    film('sniff', [Actor(kitten_scenes, ['sniff-a'], x=-142), Actor(kitten_scenes, ['sniff-b'], x=112, face=-1)])

An actor faces right (face=1) or left (-1), and after a clip that ends on `back` (the turn) it goes on facing the other way.
Its place moves by each clip's path, so feet that slide will show. x is in the critter's own units; on the stage it is kept
in pixels at real size, as two species' units differ. The same moment at real size is in the corner. Frames
must be drawn already (kit_out.py), at zoom 1 and at `zoom`.
"""
import subprocess

from PIL import Image, ImageDraw

import kit_out as O


class Actor:
    def __init__(self, mod, rows, x=0.0, face=1, look='common', wait=0.0):
        """rows: [clip or (clip, times) or (clip, times, up) or the same with the module first]. up: how far a hand lifts it, or it falls,
        over the clip, in units, or up(seconds) for it to follow (up.T: cut the clip there). wait: seconds before it starts (it stands on its first frame)."""
        self.look, self.ticks = look, []
        y, recs = 0.0, {}
        for r in rows:
            r = (r,) if isinstance(r, str) else r
            m, r = (mod, r) if isinstance(r[0], str) else (r[0], r[1:])
            clip, times, up = r[0], (r[1:] or (1,))[0], (r[2:] or (0.0,))[0]
            c = m.CLIPS[clip]
            rs = recs.setdefault((m.__name__, clip), O.recs(m, clip))
            end = c.path(c.T) if c.path else (0, 0)
            for turn in range(times):
                tk = 0
                for k, q in enumerate(rs):
                    hold = c.ticks[k] - (1 if not c.loop and k == len(rs) - 1 else 0)      # the next clip's first frame is this one's last
                    for _ in range(hold):
                        if (turn * sum(c.ticks) + tk) / O.TICK >= getattr(up, 'T', 1e9) - 1e-6:
                            break
                        u = (turn + tk / sum(c.ticks)) / times
                        self.ticks.append((m, clip, k, q, (x + face * q['path'][0]) * q['px'], y + q['path'][1] + (up((turn * sum(c.ticks) + tk) / O.TICK) if callable(up) else up * (u * u if up < 0 else u * u * (3 - 2 * u))), face))
                        tk += 1
                x, y = x + face * end[0], y + end[1]
            y += up(getattr(up, 'T', times * c.T)) if callable(up) else up
            if c.b == 'back':
                face = -face
        self.ticks = [self.ticks[0]] * round(wait * O.TICK) + self.ticks

    def at(self, i):
        return self.ticks[min(i, len(self.ticks) - 1)]


def picture(im, r, x, y, face, zoom, s):
    """The frame turned the right way, and where its left and top go, in pixels from the stage's origin."""
    if face < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        return im, x * s - r['box'][0] * s - im.width, (r['box'][3] + y) * s
    return im, (x + r['box'][0]) * s, (r['box'][3] + y) * s


def lay(sh, im, X, Y):
    X, Y = round(X), round(Y)
    if X < sh.width and Y < sh.height and X + im.width > 0 and Y + im.height > 0:
        sh.alpha_composite(im, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))


def film(name, actors, out, captions=None, zoom=3, size=(960, 540), bg=O.NIGHT, tail=0.4, follow=True, dress=None, wall=None, keep=False):
    """out: a folder. dress(actor number, picture, clip, k, zoom) may change a frame's picture before it is laid.
    wall: where a wall stands, in units along the ground. keep: the camera stays with it up and down too (a floor of dots shows it going)."""
    captions, cache = captions or {}, {}
    n = max(len(a.ticks) for a in actors) + round(tail * O.TICK)
    ground, small = size[1] - 60, (size[0] - 150, 150)
    f, tiny = O._font(24), O._font(13)
    path = f'{out}/{name}.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(O.TICK), '-i', '-', '-c:v', 'libx264',
           '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path]

    def load(i, a, m, clip, k, z):
        key = (i, m.__name__, clip, k, z)
        if key not in cache:
            if len(cache) > 400:
                cache.clear()
            im = O.frame_png(m, clip, k, a.look, z)
            cache[key] = dress(i, im, clip, k, z) if dress else im
        return cache[key]

    with O.gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        cam = sum(a.at(0)[4] for a in actors) / len(actors)
        for i in range(n):
            now = [a.at(i) for a in actors]
            mid = sum(q[4] for q in now) / len(now)
            cam += (mid - cam) * (0.12 if follow else 0)
            at = cam / now[0][3]['px']                                    # the camera in the first one's units, for the ground
            im = Image.new('RGBA', size, bg + (255,))
            d = ImageDraw.Draw(im)
            s = now[0][3]['px'] * zoom
            low = now[0][5] if keep else 0.0
            if keep:
                for m in range(-6, 7):
                    for w in range(-6, 7):
                        gx, gz = size[0] / 2 + (m * 60 - at % 60) * s, ground + (w * 24 + low % 24) * s
                        d.ellipse((gx - 1.5, gz - 1, gx + 1.5, gz + 1), fill=(86, 76, 102, 255))
            else:
                d.line((0, ground, size[0], ground), fill=(96, 86, 112, 255))
                for m in range(-12, 13):                                    # posts along the ground, so its travel shows
                    gx = size[0] / 2 + (m * 100 - at % 100) * s
                    d.line((gx, ground, gx, ground + 6), fill=(96, 86, 112, 255))
            if wall is not None:
                gx = size[0] / 2 + (wall - at) * s
                d.rectangle((gx, 0, gx + 10, ground), fill=(62, 54, 76, 255))
            for j, (a, (mod, clip, k, r, x, y, face)) in reversed(list(enumerate(zip(actors, now)))):        # the first is in front
                for z, ox, gy in ((zoom, size[0] / 2, ground), (1, small[0], small[1])):
                    p, X, Y = picture(load(j, a, mod, clip, k, z), r, (x - cam) / r['px'], y - low, face, z, r['px'] * z)
                    lay(im, p, ox + X, gy - Y)
            t, clip = i, now[0][1]
            d.text((18, 14), captions.get(clip, clip.replace('_', ' ')), fill=(240, 232, 244, 255), font=f)
            d.text((18, 46), f'{i / O.TICK:5.2f} s   ' + '   '.join(f'{q[1]} {q[2]}' for q in now), fill=(140, 130, 156, 255), font=tiny)
            d.text((small[0] - 28, small[1] + 8), 'real size', fill=(140, 130, 156, 255), font=tiny)
            pr.stdin.write(im.convert('RGB').tobytes())
        pr.stdin.close()
        pr.wait()
    return path
