"""The otter and the squirrel into the game without their pictures ever coming to this PC: draws every clip its game sheet names, in every look, and
packs them (kit_export.py), all on the spare host, and brings back only what the game reads.

    python design/studio/ottsq_export.py otter|squirrel     -> godot/art/drawn/<shape>/
"""
import importlib
import os
import shutil
import sys

import kit as K


def there(name):
    """What the host runs."""
    import kit_export
    import kit_out
    sheet = importlib.import_module(name + '_game')
    for m in sheet.CLIPS:
        mod = importlib.import_module(m)
        clips = [c for c in mod.CLIPS if c not in sheet.SKIP]
        sys.argv = ['kit_out.py', m, *clips, '--looks', ','.join(sheet.LOOKS), '--zoom', '3', '--draw']
        kit_out.main()
    kit_export.GAME = os.path.join(K.HERE, 'out', 'game')
    sys.argv = ['kit_export.py', name + '_game']
    kit_export.main()


if __name__ == '__main__':
    name = sys.argv[1]
    if sys.argv[-1] == 'there':
        there(name)
    else:
        import kit_export
        import kit_remote
        kit_remote.run(['ottsq_export.py', name, 'there'], f'game/{name}')
        to = os.path.join(kit_export.GAME, name)
        if os.path.isdir(to):
            shutil.rmtree(to)
        shutil.move(os.path.join(K.HERE, 'out', 'game', name), to)
        print('->', to)
