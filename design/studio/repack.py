"""The drawn critters' files (godot/art/drawn), packed smaller for the repo and the installer:  python repack.py FROM TO

Run once on all the critters together, when their pictures are final. kit_export.py goes on writing one critter by itself, and the game
(critters/drawn.gd) reads both.

- hang-<item>.bin, where a thing worn hangs in every picture, as whole numbers: "2", then zlib over little-endian int16. A piece after
  another, and in a piece the six numbers of kit_export.py a column each: which, x, y, lean, layer, floor, times SCALE. No floor is -32768.
  A place is off by a 32nd of a unit at most, a 60th of a pixel.
- A file that is there already, of this critter or another, is not kept twice: clips.json says where it is, "same": {"hang-beret":
  "kitten/hang-beanie", "wear-beret": "golden_glitter/wear-beret"}. The golden kittens wear the same things, the lop the rabbit's, the
  sprout the turtle's. A thing's pictures are shared only if both sizes of them and their rows in index.json are the same.
"""
import glob, hashlib, json, os, shutil, sys, zlib
import numpy as np

SCALE = np.array([1, 16, 16, 64, 1, 16])


def columns(raw, pieces):
    a = np.frombuffer(zlib.decompress(raw), '<f4').reshape(pieces, -1, 6)
    n = np.round(a * SCALE)
    none = a[..., 5] <= -9999
    n[..., 5][none] = 0
    assert np.abs(n).max() <= 32767, 'a number too large for this'
    n[..., 5][none] = -32768
    return b'2' + zlib.compress(n.transpose(0, 2, 1).astype('<i2').tobytes(), 9)


def sha(*parts):
    return hashlib.sha256(b'\0'.join(parts)).hexdigest()


def main(src, dst):
    assert not os.path.exists(dst), f'{dst} is there already'
    there, was, now = {}, 0, 0
    for shape in sorted(d for d in os.listdir(src) if not d.endswith('_old_heads')):
        d, to = f'{src}/{shape}', f'{dst}/{shape}'
        sizes = sorted(os.path.basename(p) for p in glob.glob(f'{d}/x*'))
        info = json.load(open(f'{d}/clips.json', encoding='utf-8'))
        rows = {s: json.load(open(f'{d}/{s}/index.json', encoding='utf-8')) for s in sizes}
        assert 'same' not in info, f'{shape} has been through here'
        for s in sizes:
            os.makedirs(f'{to}/{s}')
        same = {}
        for path in sorted(glob.glob(f'{d}/hang-*.bin')):
            name = os.path.basename(path)[:-4]
            out = columns(open(path, 'rb').read(), info['wear'][name[5:]]['pieces'])
            first = there.setdefault(sha(b'hang', str(info['wear'][name[5:]]['pieces']).encode(), out), f'{shape}/{name}')
            if first == f'{shape}/{name}':
                open(f'{to}/{name}.bin', 'wb').write(out)
            else:
                same[name] = first
        for name in sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{d}/{sizes[0]}/wear-*.bin')):
            key = sha(name.encode(), *(open(f'{d}/{s}/{name}.bin', 'rb').read() + json.dumps(rows[s]['wear'][name[5:]]).encode() for s in sizes))
            first = there.setdefault(key, f'{shape}/{name}')
            if first != f'{shape}/{name}':
                same[name] = first
        for s in sizes:
            for path in glob.glob(f'{d}/{s}/*'):
                if os.path.basename(path)[:-4] not in same:
                    shutil.copyfile(path, f'{to}/{s}/{os.path.basename(path)}')
        json.dump({**info, 'same': same}, open(f'{to}/clips.json', 'w', encoding='utf-8', newline='\n'), separators=(',', ':'))
        a, b = (sum(os.path.getsize(p) for p in glob.glob(f'{r}/**/*.*', recursive=True)) for r in (d, to))
        was, now = was + a, now + b
        print(f'{shape}: {a / 1e6:.1f} MB to {b / 1e6:.1f}, {len(same)} files kept elsewhere')
    print(f'in all {was / 1e6:.1f} MB to {now / 1e6:.1f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
