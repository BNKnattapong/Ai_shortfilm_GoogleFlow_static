"""Free synthesized Lanna-style background score (0 credits) — a stand-in until real music (Lyria / ElevenLabs) arrives.

usage: python3 scripts/synth_music.py sections.json out.wav [total_seconds]
sections.json: [{"t": 0, "mood": "cold"}, {"t": 13, "mood": "arrival"}, ...]   (start seconds, mood name)
moods: cold, arrival, legend, aside, payoff, discovery, mystery, dig, today, callback, ending

Voices: drone pad (D/A), sueng plucks (Karplus-Strong, D major pentatonic, 72 BPM), khlui-like flute,
temple gong at each section change, hand drum. Mid-range kept light so narration sits on top.
"""
import json, sys
import numpy as np

SR = 44100
BPM = 72
BEAT = 60 / BPM
rng = np.random.default_rng(7)

sections = json.load(open(sys.argv[1]))
out = sys.argv[2]
TOT = float(sys.argv[3]) if len(sys.argv) > 3 else sections[-1]["t"] + 10
N = int(TOT * SR)
mix = np.zeros((N, 2))

# per-mood levels: drone, pluck density (notes per beat), flute, drum, pluck octave shift
MOOD = {
    "cold":      dict(drone=.22, pluck=.5, flute=0, drum=0, oct=0),
    "arrival":   dict(drone=.18, pluck=1, flute=0, drum=.0, oct=0),
    "legend":    dict(drone=.16, pluck=2, flute=0, drum=.5, oct=0),
    "aside":     dict(drone=.05, pluck=2, flute=0, drum=.7, oct=1),
    "payoff":    dict(drone=.30, pluck=1, flute=.25, drum=0, oct=0),
    "discovery": dict(drone=.20, pluck=2, flute=.12, drum=.45, oct=0),
    "mystery":   dict(drone=.28, pluck=.25, flute=.18, drum=0, oct=-1),
    "dig":       dict(drone=.12, pluck=1, flute=0, drum=.6, oct=1),
    "today":     dict(drone=.16, pluck=1, flute=0, drum=0, oct=0),
    "callback":  dict(drone=.22, pluck=.5, flute=.28, drum=0, oct=0),
    "ending":    dict(drone=.24, pluck=1, flute=.2, drum=.3, oct=0),
}
D = 146.83  # D3
SCALE = [0, 2, 4, 7, 9]  # pentatonic degrees


def note(deg, octave=0):
    o, d = divmod(deg, 5)
    return D * 2 ** ((SCALE[d] + 12 * (o + octave)) / 12)


def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    mix[i:i + len(sig), 0] += sig * (1 - pan) / 2 * 2 ** .5
    mix[i:i + len(sig), 1] += sig * (1 + pan) / 2 * 2 ** .5


def pluck(f, dur=1.6):
    n = int(SR / f)
    buf = rng.uniform(-1, 1, n)
    out = np.zeros(int(dur * SR))
    for k in range(len(out)):
        out[k] = buf[k % n]
        buf[k % n] = 0.996 * 0.5 * (buf[k % n] + buf[(k + 1) % n])
    return out * np.exp(-np.linspace(0, 3, len(out)))


def flute(f, dur):
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * rng.normal(size=len(t)) * np.sin(ph) ** 2
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.4)
    return s * env


def gong(dur=6.0):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy)
            for f, a, dcy in [(98, 1, .5), (196.7, .5, .8), (271, .35, 1.1), (402, .2, 1.6), (551, .12, 2.2)])
    return s * np.minimum(1, t / 0.01)


def drum(low=True):
    t = np.arange(int(0.35 * SR)) / SR
    thump = np.sin(2 * np.pi * (90 if low else 160) * t * (1 - 0.3 * t)) * np.exp(-t * 14)
    slap = rng.normal(size=len(t)) * np.exp(-t * 40) * 0.3
    return thump + slap


# drone: continuous, level follows sections with smooth ramps
t_all = np.arange(N) / SR
lvl = np.zeros(N)
for i, s in enumerate(sections):
    a = int(s["t"] * SR)
    b = int(sections[i + 1]["t"] * SR) if i + 1 < len(sections) else N
    lvl[a:b] = MOOD[s["mood"]]["drone"]
k = int(1.5 * SR)
lvl = np.convolve(lvl, np.ones(k) / k, mode="same")
lfo = 1 + 0.15 * np.sin(2 * np.pi * 0.07 * t_all)
dr = (np.sin(2 * np.pi * D / 2 * t_all) + 0.6 * np.sin(2 * np.pi * D * 0.75 * t_all)
      + 0.3 * np.sin(2 * np.pi * D * t_all + 0.3)) * lvl * lfo * 0.35
mix[:, 0] += dr
mix[:, 1] += dr * 0.97

# melody motif (degrees), reused with variation
MOTIF = [5, 7, 8, 7, 5, 4, 2, 4, 5, 4, 2, 0, 2, 4, 5, 7]
step = 0
for i, s in enumerate(sections):
    m = MOOD[s["mood"]]
    t0 = s["t"]
    t1 = sections[i + 1]["t"] if i + 1 < len(sections) else TOT - 3
    if i > 0:
        add(gong(), t0, pan=0.0, gain=0.35 if s["mood"] in ("payoff", "ending", "mystery") else 0.2)
    if m["pluck"] > 0:
        dt = BEAT / m["pluck"]
        t = t0
        while t < t1 - 0.5:
            deg = MOTIF[step % len(MOTIF)] + (rng.integers(-1, 2) if step % 5 == 4 else 0)
            add(pluck(note(deg, m["oct"]) * 2), t, pan=rng.uniform(-.4, .4), gain=0.32)
            step += 1
            t += dt
    if m["drum"] > 0:
        t = t0
        b = 0
        while t < t1 - 0.3:
            add(drum(low=b % 2 == 0), t, pan=-0.2, gain=0.5 * m["drum"])
            if b % 4 == 3:
                add(drum(low=False), t + BEAT / 2, pan=0.2, gain=0.35 * m["drum"])
            b += 1
            t += BEAT
    if m["flute"] > 0:
        t = t0 + 0.5
        fi = 0
        while t < t1 - 2:
            dur = BEAT * (4 if fi % 2 == 0 else 3)
            deg = [7, 9, 8, 7, 5, 7][fi % 6]
            add(flute(note(deg, 1), min(dur, t1 - t - 0.5)), t, pan=0.25, gain=m["flute"] * 0.5)
            t += dur + BEAT
            fi += 1

# final gong + fade
add(gong(8), TOT - 6, gain=0.4)
fade = np.ones(N)
fi = int(2 * SR)
fade[:int(1.0 * SR)] = np.linspace(0, 1, int(1.0 * SR))
fade[-fi:] = np.linspace(1, 0, fi)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.8

import wave
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(out, round(TOT, 2), "s")
