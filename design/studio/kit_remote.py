"""Draw clips on the spare host instead of this PC: python design/studio/kit_out.py <module> <clips> --far

The host's name is not in the repo: set CRITTER_RENDER_HOST to it (an ssh name that signs in without a password). It needs
~/critter-render/venv with numpy and Pillow (python3 -m venv, no sudo) and nothing else.

What happens: the studio's scripts are copied to a folder of this run's own, the frames are drawn there at low priority
behind the same gate as here (three at once at most, shared by every chat), brought back, and the folder is deleted,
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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = 'awk \'/MemAvailable/{print int($2/1024)}\' /proc/meminfo; df -Pm ~ | awk \'NR==2{print $4}\''


def _ssh(cmd, **k):
    host = os.environ.get('CRITTER_RENDER_HOST')
    if not host:
        sys.exit('set CRITTER_RENDER_HOST to the spare host\'s ssh name first (the notes folder says which)')
    return subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', host, cmd], check=True, **k)


def render(modname, species, clips, looks, zooms, quick=False):
    mem, disk = (int(v) for v in _ssh(ROOM, capture_output=True, text=True).stdout.split())
    if mem < 1000 or disk < 1500:
        sys.exit(f'the host is short: {mem} MB of memory, {disk} MB of disk free. Draw here, or later')
    work = f'critter-render/{species}-{uuid.uuid4().hex[:6]}'
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        for f in glob.glob(os.path.join(HERE, '*.py')):
            t.add(f, os.path.basename(f))
    args = ' '.join([modname, *clips, '--looks', ','.join(looks), '--zoom', ','.join(map(str, zooms)), '--draw'] + ['--quick'] * quick)
    try:
        _ssh(f'mkdir -p {work} && tar xzf - -C {work}', input=buf.getvalue())
        _ssh(f'cd {work} && nice -n 15 ../venv/bin/python kit_out.py {args}')
        got = _ssh(f'tar cf - -C {work}/out {species}', capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(got)) as t:
            t.extractall(os.path.join(HERE, 'out'), filter='data')
    finally:
        _ssh(f'rm -rf {work}')
