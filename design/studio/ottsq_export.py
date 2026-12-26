"""The otter and the squirrel into the game without their pictures ever coming to this PC: draws every clip its game sheet names, in every look, and
packs them (kit_export.py), all on the spare host, and brings back only what the game reads.

    python design/studio/ottsq_export.py otter|squirrel [bare]     -> godot/art/drawn/<shape>/; bare: the usual colour and no clothes, for a quick test
It keeps one folder there, ~/critter-render/ottsq, so a second run draws only what has changed. Delete that folder when the work is over.
"""
import importlib
import os
import shutil
import subprocess
import sys

import kit as K


ROOM = 'critter-render/ottsq'


def there(name, bare):
    """What the host runs."""
    try:
        import kit_fast                                                   # the same pictures, sooner, if it is about
    except ImportError:
        kit_fast = None
    import kit_export
    sheet = importlib.import_module(name + '_game')
    if bare:
        sheet.LOOKS, sheet.WEAR = sheet.LOOKS[:1], {}
    if 'pack' not in sys.argv:                                            # the packing starts afresh, with the clothes as they are by then
        before = list(sys.argv)
        draw(sheet)
        subprocess.run([sys.executable, *before, 'pack'], check=True)
        return
    draw(sheet)                                                           # what has changed since
    kit_export.GAME = os.path.join(K.HERE, 'out', 'game')
    sys.argv = ['kit_export.py', name + '_game']
    kit_export.main()
    print('PACKED', flush=True)


def draw(sheet):
    import kit_out
    for m in sheet.CLIPS:
        mod = importlib.import_module(m)
        clips = [c for c in mod.CLIPS if c not in sheet.SKIP]
        sys.argv = ['kit_out.py', m, *clips, '--looks', ','.join(sheet.LOOKS), '--zoom', '3', '--draw']
        kit_out.main()


def far(name, bare):
    import glob
    import io
    import tarfile
    import time

    import kit_export
    from kit_remote import _ssh

    def stubborn(*a, **k):                                               # the line drops now and then
        for i in range(8):
            try:
                return _ssh(*a, **k)
            except Exception as e:
                print('again:', e, flush=True)
                time.sleep(20)
        return _ssh(*a, **k)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        for f in glob.glob(os.path.join(K.HERE, '*.py')) + glob.glob(os.path.join(K.HERE, 'march.dll')) + glob.glob(os.path.join(K.HERE, 'out', 'flat', name + '.npz')):
            t.add(f, os.path.relpath(f, K.HERE).replace('\\', '/'))
    stubborn(f'mkdir -p {ROOM}/out && tar xzf - -C {ROOM}', input=buf.getvalue())
    log = f'{name}.log'
    alive = f'kill -0 $(cat {name}.pid 2>/dev/null) 2>/dev/null'
    stubborn(f'cd {ROOM}; {alive} || (rm -f {log}; nohup nice -n 15 ../venv/bin/python ottsq_export.py {name} there {"bare" * bare} > {log} 2>&1 < /dev/null & echo $! > {name}.pid)')
    while True:                                                           # it goes on there whether we are listening or not
        time.sleep(30)
        out = stubborn(f'cd {ROOM}; {alive} && echo busy; tail -n 6 {log}', capture_output=True, text=True).stdout
        if not out.startswith('busy'):
            print(out, flush=True)
            break
    if 'PACKED' not in out:
        sys.exit('it stopped')
    got = stubborn(f'tar cf - -C {ROOM}/out/game {name}', capture_output=True).stdout
    to = os.path.join(kit_export.GAME, name)
    if os.path.isdir(to):
        shutil.rmtree(to)
    with tarfile.open(fileobj=io.BytesIO(got)) as t:
        t.extractall(kit_export.GAME, filter='data')
    print('->', to)


if __name__ == '__main__':
    (there if 'there' in sys.argv else far)(sys.argv[1], 'bare' in sys.argv)
