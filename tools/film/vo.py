"""Turn a voiceover script into narration and word timings for edit.py.

  python tools/film/vo.py script.txt OUTDIR [--voice af_heart] [--speed 1.1]

Writes OUTDIR/vo.wav and OUTDIR/vo.words.json. In the cut, "voiceover" plays
the wav and "captions" shows the words (see edit.py).

The script is plain text, one line per beat; a blank line adds a longer pause.
Each line is spoken separately and joined with a short gap, so the pacing
follows the script. Write numbers and times as they are said ("three forty",
not "3:40").

Speech comes from Kokoro-82M (Apache-2.0 weights) through kokoro-onnx, on the
CPU: about a quarter of real time, so a 30 s script takes about two minutes.
Timings come from faster-whisper (base.en, MIT). Whisper mishears words
("won" as "one"), so the captions keep the script's own words and take only
the times from Whisper, matched word by word in order; a script word Whisper
missed gets a time shared out between its neighbours.

The models live outside the repo, in CRITTER_MODELS (default ~/critter-models):
kokoro/kokoro-v1.0.int8.onnx, kokoro/voices-v1.0.bin, and hf/ for Whisper.
Needs kokoro-onnx, faster-whisper, numpy and ffmpeg on PATH.
"""

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

MODELS = Path(os.environ.get("CRITTER_MODELS", Path.home() / "critter-models"))
GAP, PARA = 0.22, 0.55          # seconds between lines, and at a blank line


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def speak(lines, voice, speed):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS / "kokoro" / "kokoro-v1.0.int8.onnx"), str(MODELS / "kokoro" / "voices-v1.0.bin"))
    lang = "en-gb" if voice.startswith("b") else "en-us"
    parts, sr, spans, t = [], 24000, [], 0.0
    for line in lines:
        if not line:
            parts.append(np.zeros(int(PARA * sr), np.float32))
            t += PARA
            continue
        s, sr = k.create(line, voice=voice, speed=speed, lang=lang)
        spans.append((t, t + len(s) / sr))
        parts += [s.astype(np.float32), np.zeros(int(GAP * sr), np.float32)]
        t += len(s) / sr + GAP
    return np.concatenate(parts), sr, spans


def whisper_words(audio, sr):
    """(word, start, end) from faster-whisper. It gets a 16 kHz array, not a
    path: its own file loader breaks with av 19."""
    os.environ.setdefault("HF_HOME", str(MODELS / "hf"))
    from faster_whisper import WhisperModel
    raw = subprocess.run([shutil.which("ffmpeg"), "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1",
                          "-i", "-", "-f", "f32le", "-ar", "16000", "-ac", "1", "-"],
                         input=audio.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, language="en")
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]


def align(script_words, heard):
    """Script words with times: matched in order to what Whisper heard,
    the rest shared out between the nearest timed neighbours."""
    a = [norm(w) for w, _ in script_words]
    b = [norm(w) for w, _, _ in heard]
    times = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = heard[blk.b + k][1:]
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i else (heard[0][1] if heard else 0.0)
        hi = times[j][0] if j < len(times) else (heard[-1][2] if heard else lo + 0.4 * (j - i))
        hi = max(hi, lo + 0.05 * (j - i))
        step = (hi - lo) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    return [{"w": w, "t0": round(t[0], 3), "t1": round(t[1], 3), "line": ln}
            for (w, ln), t in zip(script_words, times)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.1)
    a = ap.parse_args()
    lines = [ln.strip() for ln in a.script.read_text(encoding="utf-8").splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    audio, sr, spans = speak(lines, a.voice, a.speed)
    spoken = [ln for ln in lines if ln]
    script_words = [(w, n) for n, ln in enumerate(spoken) for w in ln.split()]
    words = align(script_words, whisper_words(audio, sr))
    a.out.mkdir(parents=True, exist_ok=True)
    with wave.open(str(a.out / "vo.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    meta = {"voice": a.voice, "speed": a.speed, "length": round(len(audio) / sr, 3),
            "lines": [{"text": t, "t0": round(s0, 3), "t1": round(s1, 3)} for t, (s0, s1) in zip(spoken, spans)],
            "words": words}
    (a.out / "vo.words.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"{a.out / 'vo.wav'}: {meta['length']:.1f} s, {len(words)} words, {len(spoken)} lines")


if __name__ == "__main__":
    main()
