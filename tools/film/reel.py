"""Join several edit.py shots into one film (a trailer): each shot is cut from
its own take, then the shots cross-fade into each other under one music bed.

  python tools/film/reel.py REEL.json OUT.mp4 [--sounds DIR] [--work DIR] [--var NAME=VALUE]

The reel (JSON):
  "base": {...}          cut keys every shot starts from (frame, ss, fps...)
  "fade": 0.35           seconds each cross-fade takes
  "shots": [{"name": "open", "take": "tr-group", "cut": {...}}, ...]
                         take is a folder in Videos\\Critter Overlay\\takes
                         (or a path to a capture); cut is an edit.py cut, laid
                         over base, and needs a "length". Its sounds are the
                         shot's own (game sounds, sfx); leave music to the reel
  "music": {"file": "bed.mp3", "start": 12.0, "gain": 0.5, "fade": 2.0}
                         one track under the whole reel, from "start" in the
                         track, faded out over the last "fade" seconds
A shot is cut again only when its cut or take changed (the work folder keeps
each shot's mp4 and the cut it was made from). The finished film is
normalised to -14 LUFS.
"""

import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAKES = Path.home() / "Videos" / "Critter Overlay" / "takes"


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reel", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--sounds", type=Path, default=Path("."), help="folder for music and file: sounds")
    ap.add_argument("--work", type=Path, help="where shots are kept (default: next to OUT)")
    ap.add_argument("--var", action="append", default=[], help="NAME=VALUE, filling {NAME} in the reel")
    ap.add_argument("--only", help="cut just these shots (names, comma-separated) and stop")
    ap.add_argument("--jobs", type=int, default=3, help="shots cut at once")
    a = ap.parse_args()
    text = a.reel.read_text(encoding="utf-8")
    for kv in a.var:
        k, v = kv.split("=", 1)
        text = text.replace("{" + k + "}", v.replace("\\", "/"))
    reel = json.loads(text)
    work = a.work or a.out.parent / (a.out.stem + "-shots")
    work.mkdir(parents=True, exist_ok=True)
    fade = reel.get("fade", 0.35)
    fps = reel.get("base", {}).get("fps", 30)

    only = set(a.only.split(",")) if a.only else None
    files, lengths, jobs = [], [], []
    for s in reel["shots"]:
        cut = merge(reel.get("base", {}), s["cut"])
        take = Path(s["take"]) if ("/" in s["take"] or "\\" in s["take"]) else TAKES / s["take"] / "frames"
        cut_file, mp4 = work / f"{s['name']}.json", work / f"{s['name']}.mp4"
        text = json.dumps({"take": str(take), "cut": cut}, indent=1)
        stale = not mp4.exists() or not cut_file.exists() or cut_file.read_text(encoding="utf-8") != text
        if stale and (only is None or s["name"] in only):
            (work / f"{s['name']}.cut.json").write_text(json.dumps(cut, indent=1), encoding="utf-8")
            jobs.append((s["name"], [sys.executable, str(HERE / "edit.py"), str(take), str(mp4),
                                     "--cut", str(work / f"{s['name']}.cut.json"), "--sounds", str(a.sounds)],
                         cut_file, text))
        files.append(mp4)
        lengths.append(int(cut["length"] * fps) / fps)

    def run(job):
        name, cmd, cut_file, text = job
        r = subprocess.run(cmd)
        if r.returncode:
            return name
        cut_file.write_text(text, encoding="utf-8")
    with ThreadPoolExecutor(a.jobs) as ex:
        failed = [n for n in ex.map(run, jobs) if n]
    if failed:
        sys.exit(f"shots failed: {', '.join(failed)}")
    if only is not None:
        print(f"{len(jobs)} shots cut in {work}")
        return

    # video: a chain of xfades; audio: a chain of acrossfades, the same length
    inputs, fv, fa = [], [], []
    for f in files:
        inputs += ["-i", str(f)]
    v, au, t = "[0:v]", "[0:a]", lengths[0]
    for i in range(1, len(files)):
        fv.append(f"{v}[{i}:v]xfade=transition=fade:duration={fade}:offset={t - fade:.3f}[v{i}]")
        fa.append(f"{au}[{i}:a]acrossfade=d={fade}[a{i}]")
        v, au, t = f"[v{i}]", f"[a{i}]", t + lengths[i] - fade
    total = t
    graph = fv + fa
    mix = au
    m = reel.get("music")
    if m:
        inputs += ["-ss", str(m.get("start", 0)), "-i", str(a.sounds / m["file"])]
        k = len(files)
        mf = m.get("fade", 2.0)
        graph.append(f"[{k}:a]atrim=0:{total:.3f},volume={m.get('gain', 0.5)},"
                     f"afade=t=in:d=0.3,afade=t=out:st={total - mf:.3f}:d={mf}[mus]")
        graph.append(f"{au}[mus]amix=inputs=2:duration=first:normalize=0[mix]")
        mix = "[mix]"
    graph.append(f"{mix}loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph),
           "-map", v if v != "[0:v]" else "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", "-r", str(fps),
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", str(a.out)]
    subprocess.run(cmd, check=True)
    print(f"{a.out}: {len(files)} shots, {total:.1f} s")


if __name__ == "__main__":
    main()
