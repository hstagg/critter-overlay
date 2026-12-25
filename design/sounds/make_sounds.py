"""Synthesises Critter Overlay's pop sounds, and listening samples to choose them by ear.

    python design/sounds/make_sounds.py --game     # the game's takes  -> godot/sounds/
    python design/sounds/make_sounds.py            # listening samples from them -> design/sounds/samples/
    python design/sounds/make_sounds.py --dragon   # the ideas for the dragon    -> design/sounds/samples/

Everything is made here from sine waves and noise: no recorded or third-party audio.

Why the v2 sounds grated (measured 8 Dec 2026): pure sine beeps peaking at -2 to -5 dBFS,
pitched at 900-1400 Hz where the ear is most sensitive, with 5-10 ms attacks, flat
sustains and the same file on every click. The new ones are quieter (matched loudness,
peaks at -11 to -16 dBFS), lower, rounder (a little second harmonic, then a gentle low-pass),
start over 4-20 ms, die away instead of holding, and come in several takes per sound.
"""

import math
import os
import random
import sys
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))


# --- Building blocks ------------------------------------------------------------

def t_of(dur):
    return np.arange(int(SR * dur)) / SR


def tone(freq, harm2=0.0, harm3=0.0):
    """A sine following freq (an array, Hz), with a little 2nd and 3rd harmonic."""
    ph = 2 * math.pi * np.cumsum(freq) / SR
    return np.sin(ph) + harm2 * np.sin(2 * ph) + harm3 * np.sin(3 * ph)


def glide(t, f0, f1, curve=1.0):
    """Pitch from f0 to f1 over t, eased (curve > 1 bends late, < 1 early)."""
    x = (t / max(t[-1], 1e-9)) ** curve
    return f0 * (f1 / f0) ** x   # in octaves, so it sounds even


def env(t, attack, decay):
    """Raised-cosine rise over attack, then an exponential fall (time constant decay),
    faded to silence over the last 15 ms so nothing ends on a click."""
    a = np.clip(t / attack, 0, 1)
    e = (0.5 - 0.5 * np.cos(math.pi * a)) * np.exp(-np.maximum(t - attack, 0) / decay)
    tail = int(0.015 * SR)
    e[-tail:] *= np.linspace(1, 0, tail)
    return e


def hump(t, peak_at=0.3):
    """A soft swell and fade (a "mew" shape): up to peak_at of the length, then down."""
    x = t / t[-1]
    up = np.sin(0.5 * math.pi * np.clip(x / peak_at, 0, 1)) ** 2
    down = np.cos(0.5 * math.pi * np.clip((x - peak_at) / (1 - peak_at), 0, 1)) ** 2
    return np.where(x < peak_at, up, down)


def lowpass(x, cutoff, q=0.707):
    """A 2-pole low-pass (RBJ biquad)."""
    w = 2 * math.pi * cutoff / SR
    al = math.sin(w) / (2 * q)
    c = math.cos(w)
    b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return y


def noise(n, rng):
    return np.array([rng.uniform(-1, 1) for _ in range(n)])


def pad(x, before=0.0):
    return np.concatenate([np.zeros(int(SR * before)), x])


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def level(x, rms_db=-22.0, peak_db=-8.0):
    """Matched loudness: scaled to rms_db over its loud part, never past peak_db."""
    loud = x[np.abs(x) > 0.1 * np.abs(x).max()]
    g = 10 ** (rms_db / 20) / max(np.sqrt(np.mean(loud ** 2)), 1e-9)
    g = min(g, 10 ** (peak_db / 20) / np.abs(x).max())
    return x * g


# --- The voices: each species' sound, softened -----------------------------------------
# Each takes an rng so every take differs a little. Pitches sit lower than v2's, and
# every one rises softly and dies away.

def kitten(rng):
    d = rng.uniform(0.26, 0.32)
    t = t_of(d)
    f = glide(t, rng.uniform(720, 780), rng.uniform(470, 520), 0.8)
    f *= 1 + 0.012 * np.sin(2 * math.pi * 6 * t)        # a little waver
    return lowpass(tone(f, 0.25, 0.08) * hump(t, 0.3), 2600)


def rabbit(rng):
    d = rng.uniform(0.11, 0.14)
    t = t_of(d)
    f = glide(t, rng.uniform(980, 1040), rng.uniform(820, 880))
    return lowpass(tone(f, 0.15) * env(t, 0.008, 0.04), 3000)


def duck(rng):
    d = rng.uniform(0.16, 0.2)
    t = t_of(d)
    f = glide(t, rng.uniform(400, 430), rng.uniform(330, 360))
    ph = 2 * math.pi * np.cumsum(f) / SR
    ph = ph + 1.2 * np.sin(2 * ph)                       # a nasal edge, kept small
    return lowpass((np.sin(ph) + 0.2 * np.sin(2 * ph)) * env(t, 0.01, 0.06), 1800)


def hedgehog(rng):
    out = []
    for k in range(2):                                  # snf-snf: two soft sniffs
        t = t_of(rng.uniform(0.07, 0.09))
        n = lowpass(noise(len(t), rng), rng.uniform(1300, 1700), q=2.0) * env(t, 0.012, 0.025)
        h = tone(np.full_like(t, rng.uniform(190, 215)), 0.3) * env(t, 0.012, 0.03) * 0.5
        out.append(pad(n + h, 0.1 * k))
    return mix(*out)


def turtle(rng):
    d = rng.uniform(0.22, 0.26)
    t = t_of(d)
    f = glide(t, rng.uniform(250, 270), rng.uniform(180, 200), 0.7)
    body = tone(f, 0.3, 0.1) * hump(t, 0.25)
    breath = lowpass(noise(len(t), rng), 900) * hump(t, 0.2) * 0.3
    return lowpass(body + breath, 1500)


def squirrel(rng):
    out = []
    for k in range(3):                                  # chk-chk-chk, quick and small
        t = t_of(0.045)
        f = glide(t, rng.uniform(1000, 1080), rng.uniform(800, 860))
        out.append(pad(tone(f, 0.1) * env(t, 0.004, 0.012) * (1 - 0.15 * k), 0.065 * k))
    return lowpass(mix(*out), 3200)


def otter(rng):
    d = rng.uniform(0.18, 0.22)
    t = t_of(d)
    x = t / t[-1]
    f = rng.uniform(600, 640) * (1 + 0.25 * np.sin(math.pi * x))   # up and back down
    return lowpass(tone(f, 0.2) * hump(t, 0.4), 2800)


def panda(rng):
    d = rng.uniform(0.22, 0.26)
    t = t_of(d)
    f = glide(t, rng.uniform(380, 400), rng.uniform(290, 310))
    return lowpass(tone(f, 0.35, 0.12) * hump(t, 0.25), 1800)


def chime(rng, base):
    """Two or three soft bell partials, ringing down: the specials' sparkle."""
    t = t_of(0.5)
    parts = []
    for i, ratio in enumerate([1.0, 1.5, 2.0][:rng.choice([2, 3])]):
        f = base * ratio * rng.uniform(0.995, 1.005)
        parts.append(pad(np.sin(2 * math.pi * f * t) * env(t, 0.006, 0.14) * (0.8 ** i), 0.05 * i))
    return lowpass(mix(*parts), 5000)


def unicorn(rng):
    return chime(rng, rng.choice([784.0, 880.0, 988.0]))


def golden_kitten(rng):
    return mix(kitten(rng), chime(rng, 1175.0) * 0.4)


VOICES = {"kitten": kitten, "rabbit": rabbit, "duck": duck, "hedgehog": hedgehog,
          "turtle": turtle, "squirrel": squirrel, "otter": otter, "panda": panda,
          "unicorn": unicorn, "golden_kitten": golden_kitten}


# --- Ideas for the dragon --------------------------------------------------------------
# Candidates to choose from by ear (25 Dec 2026). None is in the game: the dragon borrows
# the unicorn's chime until one is picked, and --game does not make these.

def voiced(f, flutter, formants, partials=14, tilt=1.25):
    """A small throat: partials of the pitch f (an array), each as loud as the mouth lets it
    through. formants: (centre Hz (an array), width Hz, gain) each; tilt: how fast the upper
    partials fall away; flutter (an array) opens and shuts it."""
    ph = 2 * math.pi * np.cumsum(f) / SR
    out = np.zeros_like(f)
    for k in range(1, partials + 1):
        g = sum(a / (1 + ((k * f - c) / w) ** 2) for c, w, a in formants)
        out += np.sin(k * ph) * (0.12 + g) / k ** tilt
    return out * flutter


def puff(rng, dur, c0, c1, attack, decay):
    """A breath: noise through a low-pass that closes from c0 to c1 as it goes."""
    t = t_of(dur)
    n = noise(len(t), rng)
    a, b = lowpass(n, c0), lowpass(n, c1)
    x = (t / t[-1]) ** 0.6
    x = a / a.std() * (1 - x) + b / b.std() * x
    return x * env(t, attack, decay)


def dragon_rumble(rng):
    """"Rrrow?": a purr of a roar. The mouth opens and shuts once and the purr smooths out."""
    d = rng.uniform(0.42, 0.48)
    t = t_of(d)
    x = t / t[-1]
    f = rng.uniform(176, 188) * (1 + 0.34 * np.sin(math.pi * x ** 1.4)) * (1 - 0.10 * x)
    rate = glide(t, rng.uniform(25, 27), rng.uniform(31, 34))
    beat = 0.5 + 0.5 * np.cos(2 * math.pi * np.cumsum(rate) / SR + math.pi)
    flutter = 1 - 0.72 * (1 - x) ** 0.8 * (1 - beat)
    mouth = np.sin(math.pi * x ** 0.7) ** 1.3
    y = voiced(f, flutter, [(330 + 380 * mouth, 130, 1.0), (850 + 420 * mouth, 190, 0.5)])
    breath = lowpass(noise(len(t), rng), 1000) * flutter * 0.5
    return lowpass((y + breath) * hump(t, 0.16), 1900)


def dragon_smoke(rng):
    """"Hff... ting": a puff of smoke, and a low bell in it. The unicorn's bells, an octave down."""
    p = puff(rng, rng.uniform(0.26, 0.30), 1150, 450, 0.035, 0.10)
    t = t_of(0.46)
    base = rng.choice([392.0, 440.0, 494.0])
    bell = np.zeros_like(t)
    for ratio, a, dec in ((1.0, 1.0, 0.13), (1.5, 0.5, 0.10), (2.0, 0.28, 0.07)):
        bell += a * np.sin(2 * math.pi * base * ratio * rng.uniform(0.997, 1.003) * t) * env(t, 0.014, dec)
    return lowpass(mix(p * 0.42, pad(bell * 0.62, 0.08)), 2000)


def dragon_flute(rng):
    """"Hoo-hee": two notes on a bamboo flute, a breath at the front of each."""
    lo = rng.choice([392.0, 440.0])
    d1, d2 = rng.uniform(0.13, 0.15), rng.uniform(0.26, 0.30)
    t = t_of(d1 + d2)
    up = 1 / (1 + np.exp(-(t - d1) / 0.007))
    f = lo * (4 / 3) ** up * (1 + 0.006 * np.sin(2 * math.pi * 5.5 * t) * up)
    f = f * (1 - 0.05 * np.exp(-t / 0.018))                       # the breath catching the note
    amp = env(t, 0.022, 0.16) * (1 - up) + up * (0.5 - 0.5 * np.cos(math.pi * np.clip((t - d1 + 0.02) / 0.05, 0, 1))) \
        * np.exp(-np.maximum(t - d1 - 0.03, 0) / 0.10)
    air = noise(len(t), rng)
    ph = 2 * math.pi * np.cumsum(f) / SR
    air = lowpass(air, 90) / 0.09 * np.sin(ph) + lowpass(air, 900) * 0.7      # air on the note itself, and round it
    chiff = np.exp(-t / 0.03) + 0.7 * np.exp(-np.maximum(t - d1, 0) / 0.03) * (t > d1)
    y = tone(f, 0.10, 0.16) + air * (0.40 + 0.5 * chiff)
    amp[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return lowpass(y * amp, 2200)


DRAGON_IDEAS = {"rumble": dragon_rumble, "smoke": dragon_smoke, "flute": dragon_flute}
DRAGON_SEEDS = {"rumble": 1225, "smoke": 1294, "flute": 1238}     # picked so the takes differ in pitch


def dragon_takes(takes=3):
    """Each idea's takes, the same ones every time: the ones listened to are the ones the game would get."""
    out = {}
    for name, fn in DRAGON_IDEAS.items():
        rng = random.Random(DRAGON_SEEDS[name])
        out[name] = [level(fn(rng)) for _ in range(takes)]
    return out


# --- Output ------------------------------------------------------------------------

def write(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_take(name, n):
    """One of the game's takes, from godot/sounds/."""
    with wave.open(os.path.join(ROOT, "godot", "sounds", "%s_%d.wav" % (name, n))) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768


def jitter(x, rng, semis=1.5, db=2.5):
    """What the game does on each play: nudge the pitch (and so the length) and level."""
    r = 2 ** (rng.uniform(-semis, semis) / 12)
    y = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
    return y * 10 ** (rng.uniform(-db, db) / 20)


def sequence(clips, gap=0.55):
    """Clips one after another, like clicking critters in turn."""
    out = []
    for c in clips:
        out.append(c)
        out.append(np.zeros(max(int(SR * gap) - len(c), int(0.15 * SR))))
    return np.concatenate([np.zeros(int(0.2 * SR))] + out)


def samples():
    """What a player hears, from the game's own takes with the game's jitter (main.gd
    POP_PITCH, POP_VOLUME_DB). On 8 Dec 2026 these were chosen by ear over a single
    bubble pop for everyone and a bubble followed by a quieter voice."""
    out = os.path.join(HERE, "samples")
    rng = random.Random(8)
    cast = list(VOICES)

    def take(sp):
        return jitter(read_take(sp, rng.randint(1, 3)), rng)

    write(os.path.join(out, "the_cast.wav"), sequence([take(sp) for sp in cast]))
    write(os.path.join(out, "eight_kittens.wav"), sequence([take("kitten") for _ in range(8)], 0.4))
    burst = ["kitten", "duck", "squirrel", "rabbit", "otter", "kitten", "panda", "rabbit"]
    write(os.path.join(out, "fast_burst.wav"), sequence([take(s) for s in burst], 0.22))
    print("samples in", out)


def game(takes=3):
    """The game's sounds: godot/sounds/<name>_<n>.wav, takes per voice."""
    rng = random.Random(2026)
    for name, fn in VOICES.items():
        for n in range(1, takes + 1):
            write(os.path.join(ROOT, "godot", "sounds", "%s_%d.wav" % (name, n)), level(fn(rng)))
    print("game sounds in godot/sounds")


def dragon():
    """Each idea's three takes, one after another, as the game would play them."""
    for name, clips in dragon_takes().items():
        rng = random.Random(8)
        write(os.path.join(HERE, "samples", "dragon_%s.wav" % name), sequence([jitter(c, rng) for c in clips], 0.9))
    print("the dragon's ideas in", os.path.join(HERE, "samples"))


if __name__ == "__main__":
    if "--dragon" in sys.argv:
        dragon()
    else:
        game() if "--game" in sys.argv else samples()
