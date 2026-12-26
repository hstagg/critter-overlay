"""kit.py's _march in machine code: the same sums in the same order, so the same pictures to the last bit (kit_fast.py check MODULE).
kit_out.py uses it when march.dll is beside it. That is built here and not in git; in design/studio, in the native compiler's prompt:
    cl /nologo /O2 /GS- /fp:precise /LD march.c /link /NOENTRY /NODEFAULTLIB
Without it everything is drawn the slow way, about three times slower. A form with fluff goes the slow way in any case. On Windows march.dll is loaded as it is; on Linux its code is copied into memory, since it calls nothing."""
import ctypes as C
import os
import struct
import sys

import numpy as np

import kit as K

P, f32, i32 = C.c_void_p, C.c_float, C.c_int


class Cut(C.Structure):
    _fields_ = [('a', P), ('b', f32), ('k', f32)]


class Form(C.Structure):
    _fields_ = [('kind', i32), ('ncut', i32)] + [(n, P) for n in ('c0', 'c1', 'c2', 'c3')] + [(n, f32) for n in ('s0', 's1', 'tan', 'iL', 'L', 'ra', 'dr', 'flat')] + [('cut', P)]


class Group(C.Structure):
    _fields_ = [(n, i32) for n in ('nform', 'nbite', 'into', 'pad')] + [(n, f32) for n in ('k', 'kin', 'reach', 'rz')] + [('rr', P), ('form', P)]


class Job(C.Structure):
    _fields_ = [(n, i32) for n in ('n', 'ngroup', 'most', 'pad')] + [('lo', f32), ('eps', f32), ('z', P), ('d', P), ('group', P)]


def _load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'march.dll')
    if os.name == 'nt':
        f = C.CDLL(path).march
    else:                                                                # the file as Windows would lay it out in memory, and a few bytes that pass the argument the Windows way
        import mmap
        b = open(path, 'rb').read()
        pe = struct.unpack_from('<I', b, 60)[0]
        n, opt = struct.unpack_from('<H', b, pe + 6)[0], struct.unpack_from('<H', b, pe + 20)[0]
        size = struct.unpack_from('<I', b, pe + 24 + 56)[0]
        m = mmap.mmap(-1, size + 4096, prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
        for i in range(n):
            _, at, raw, off = struct.unpack_from('<4I', b, pe + 24 + opt + 40 * i + 8)
            m[at:at + raw] = b[off:off + raw]
        exp = struct.unpack_from('<I', b, pe + 24 + 112)[0]
        entry = struct.unpack_from('<I', m, struct.unpack_from('<I', m, exp + 28)[0])[0]
        base = C.addressof(C.c_char.from_buffer(m))
        m[size:size + 24] = b'\x48\x89\xf9\x48\x83\xec\x28\x48\xb8' + struct.pack('<Q', base + entry) + b'\xff\xd0\x48\x83\xc4\x28\xc3'
        f = C.CFUNCTYPE(None, P)(base + size)
        f.keep = m
    f.argtypes, f.restype = [P], None
    return f


MARCH, SLOW = _load(), K._march


def fast(R, z, lo, most, eps):
    if any(f.kind != 'egg' and f.fluff for _, fs, _, bites in R.g for f, _ in fs + bites):
        return SLOW(R, z, lo, most, eps)
    keep, n, groups, seen = [], len(z), [], {}

    def arr(a):
        a = np.ascontiguousarray(a)
        assert a.dtype == np.float32 and a.shape == (n,)
        keep.append(a)
        return a.ctypes.data
    for g, fs, rt, bites in R.g:
        if not fs:
            continue
        rows = (Form * len(fs + bites))()
        for r, (f, c) in zip(rows, fs + bites):
            if f.kind == 'egg':
                r.kind, r.c0, r.c1, r.s0, r.c2, r.c3, r.s1, r.ncut = 0, arr(c[0]), arr(c[1]), c[2], arr(c[3]), arr(c[4]), c[5], len(c[6])
                if c[6]:
                    cuts = (Cut * len(c[6]))(*[(arr(a), b, k) for a, b, k in c[6]])
                    keep.append(cuts)
                    r.cut = C.addressof(cuts)
            else:
                r.kind, r.c0, r.s0, r.c1, r.c2, r.s1 = 1, arr(c[0]), c[1], arr(c[2]), arr(c[3]), c[4]
                r.tan, r.iL, r.L, r.ra, r.dr, r.flat = f.ftan, f.iL, f.fL, f.fra, f.fdr, f.fflat
        keep.append(rows)
        into = seen.get(g.into, -1) if rt is not None else -1
        q = Group(len(fs), len(bites), into, 0, K.F(g.k), K.F(g.kin), K.F(g.reach) if into >= 0 else 1, rt[1] if into >= 0 else 0, arr(rt[0]) if into >= 0 else None, C.addressof(rows))
        seen[g.name] = len(groups)
        groups.append(q)
    if not groups or len(groups) > 64:
        return SLOW(R, z, lo, most, eps)
    z, d, gs = np.array(z, np.float32), np.empty(n, np.float32), (Group * len(groups))(*groups)
    job = Job(n, len(groups), most, 0, lo, eps, z.ctypes.data, d.ctypes.data, C.addressof(gs))
    MARCH(C.addressof(job))
    return z, d


K._march = fast


def check(names):
    import importlib
    import time
    for name in names:
        mod = importlib.import_module(name)
        bad = tot = 0
        ta = tb = 0.0
        for c in list(mod.CLIPS)[::5]:
            clip = mod.CLIPS[c]
            p = clip.pose(clip.T * 0.4)
            got = []
            for fn in (SLOW, fast):
                K._march = fn
                t = time.time()
                g = K.solve(mod.model(p))
                got.append(g)
                ta, tb = (ta + time.time() - t, tb) if fn is SLOW else (ta, tb + time.time() - t)
            same = all(np.array_equal(getattr(got[0], q), getattr(got[1], q)) for q in ('depth', 'gid', 'pid', 'rest', 'n'))
            tot += 1
            if not same:
                bad += 1
                print(name, c, 'differs in', int((got[0].depth != got[1].depth).sum()), 'of', got[0].depth.size)
        print(name, tot, 'poses,', bad, 'differ;', round(ta / tot, 3), 's before,', round(tb / tot, 3), 's now', flush=True)


if __name__ == '__main__':
    check(sys.argv[1:])
