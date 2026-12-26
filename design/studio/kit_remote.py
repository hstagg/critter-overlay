"""Draw clips on the spare host instead of this PC: python design/studio/kit_out.py <module> <clips> --far

The host's name is not in the repo: set CRITTER_RENDER_HOST to it (an ssh name that signs in without a password). It needs
~/critter-render/venv with numpy and Pillow (python3 -m venv, no sudo) and nothing else.

What happens: the studio's scripts are copied to a folder of this run's own, the frames are drawn there at low priority
behind the same gate as here (one at a time, shared by every chat, and none while the test VM is checking an installer), brought back, and the folder is deleted,
whatever went wrong. It will not start with under 1 GB of memory or 1.5 GB of disk free. Keep the host clean: it runs
the test VM and other people's windows.
"""
import glob
import io
import os
import subprocess
import sys
import tarfile
import uuid

import kit as K

HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = 'awk \'/MemAvailable/{print int($2/1024)}\' /proc/meminfo; df -Pm ~ | awk \'NR==2{print $4}\''


def _ssh(cmd, **k):
    host = os.environ.get('CRITTER_RENDER_HOST')
    if not host:
        sys.exit('set CRITTER_RENDER_HOST to the spare host\'s ssh name first (the notes folder says which)')
    return subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', host, cmd], check=True, **k)


def no_stale_over(names):
    """A frame brought back without an -over.png no longer has one: the old one here goes, as kit_out.py does with its own."""
    for f in names:
        over = f[:-4] + '-over.png'
        if f.endswith('.png') and not f.endswith('-over.png') and over not in names and os.path.exists(os.path.join(HERE, 'out', over)):
            os.remove(os.path.join(HERE, 'out', over))


def run(argv, bring):
    """Run one of the studio's scripts there, then bring back what it wrote under out/: bring = a folder or file in out/."""
    mem, disk = (int(v) for v in _ssh(ROOM, capture_output=True, text=True).stdout.split())
    if mem < 1000 or disk < 1500:
        sys.exit(f'the host is short: {mem} MB of memory, {disk} MB of disk free. Draw here, or later')
    work = f'critter-render/{os.path.basename(argv[0])[:-3]}-{uuid.uuid4().hex[:6]}'
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        for f in glob.glob(os.path.join(HERE, '*.py')) + glob.glob(os.path.join(HERE, 'march.dll')):
            t.add(f, os.path.basename(f))
    quick = 'KIT_QUICK=1 ' if '--quick' in argv or K.QUICK else ''
    quick += 'KIT_HEADS=old ' if K.OLD_HEADS else ''
    try:
        _ssh(f'mkdir -p {work}/out/{os.path.dirname(bring)} && tar xzf - -C {work}', input=buf.getvalue())
        _ssh(f'cd {work} && {quick}nice -n 15 ../venv/bin/python ' + ' '.join(argv))
        got = _ssh(f'tar cf - -C {work}/out {bring}', capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(got)) as t:
            t.extractall(os.path.join(HERE, 'out'), filter='data')
            no_stale_over(t.getnames())
    finally:
        _ssh(f'rm -rf {work}')


def render(modname, species, clips, looks, zooms, quick=False):
    run(['kit_out.py', modname, *clips, '--looks', ','.join(looks), '--zoom', ','.join(map(str, zooms)), '--draw'] + ['--quick'] * quick, species)


if __name__ == '__main__':                                             # python kit_remote.py out/<file or folder> <script.py> [arguments]
    run(sys.argv[2:], sys.argv[1].replace('\\', '/').removeprefix('out/'))
