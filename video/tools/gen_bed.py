"""Generate bed.wav — 92s, 120 BPM minimal pulse bed for the submission film.

Sections: full beat 0-28s -> pad + sparse ticks 28-50s -> beat returns 50-78s -> pads for the card.
Deterministic (seeded). Run: python tools/gen_bed.py  -> assets/bed.wav
"""

import numpy as np
import wave
from pathlib import Path

SR = 44100
DUR = 92.0
BPM = 120.0
BEAT = 60.0 / BPM  # 0.5 s

rng = np.random.default_rng(7)
n = int(SR * DUR)
t = np.arange(n) / SR
out = np.zeros(n, dtype=np.float64)


def env_seg(start, length, signal):
    i0 = int(start * SR)
    i1 = min(i0 + int(length * SR), n)
    L = i1 - i0
    if L > 0:
        out[i0:i1] += signal[:L]


def kick(at):
    L = int(0.14 * SR)
    tt = np.arange(L) / SR
    f = 140 * np.exp(-tt * 40) + 42
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28)
    env_seg(at, 0.14, sig * 0.9)


def hat(at, open_=False):
    L = int((0.05 if not open_ else 0.12) * SR)
    tt = np.arange(L) / SR
    sig = rng.standard_normal(L) * np.exp(-tt * (120 if not open_ else 30))
    # crude highpass: differentiate
    sig = np.diff(sig, prepend=0)
    env_seg(at, L / SR, sig * 0.10)


def tick(at):
    L = int(0.006 * SR)
    sig = np.ones(L) * np.hanning(L)
    env_seg(at, L / SR, sig * 0.22)


def bass(at, dur, freq):
    L = int(dur * SR)
    tt = np.arange(L) / SR
    sig = np.sign(np.sin(2 * np.pi * freq * tt)) * 0.5 + np.sin(2 * np.pi * freq * tt) * 0.5
    env = np.minimum(tt / 0.01, 1) * np.minimum((dur - tt) / 0.05, 1).clip(0, 1)
    env_seg(at, dur, sig * env * 0.34)


def pad(at, dur, freqs, level=0.05):
    L = int(dur * SR)
    tt = np.arange(L) / SR
    sig = np.zeros(L)
    for f in freqs:
        sig += np.sign(np.sin(2 * np.pi * f * tt)) * 0.33
    # slow swell envelope
    env = np.sin(np.pi * tt / dur) ** 2
    env_seg(at, dur, sig * env * level)


def chime(at):
    L = int(1.6 * SR)
    tt = np.arange(L) / SR
    sig = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.5) for f in (329.6, 494.0, 659.2))
    env_seg(at, 1.6, sig * 0.16)


beats = np.arange(0, DUR, BEAT)
beat_on = (beats < 28.0) | (beats >= 50.0) & (beats < 78.0)

for b, on in zip(beats, beat_on):
    if on:
        kick(b)
for b in beats:
    off = b + BEAT / 2
    if beat_on[int(round(b / BEAT))] and off < DUR:
        hat(off, open_=(int(round(b / BEAT)) % 4 == 3))
# montage tick accents 3-28 s
for b in beats:
    if 3.0 <= b < 28.0:
        tick(b)
# sparse ticks under the miss 32-50
for b in beats:
    if 32.0 <= b < 50.0 and int(round(b / BEAT)) % 4 == 0:
        tick(b)

# bassline: one root per bar (8 beats), E - E - G - A cycle during beat sections
roots = [41.2, 41.2, 49.0, 55.0]
bar = 8 * BEAT  # 4s
for i, start in enumerate(np.arange(0, DUR, bar)):
    f = roots[i % 4]
    if start < 28.0 or (50.0 <= start < 78.0):
        bass(start, bar * 0.9, f)

# pads under landing + miss sections
pad(28.0, 10.0, (164.8, 196.0, 246.9), 0.055)
pad(38.0, 12.0, (155.6, 196.0, 233.1), 0.05)
chime(89.5)
pad(78.0, 12.0, (164.8, 196.0, 246.9), 0.05)

# fades + normalize
out[: int(0.15 * SR)] *= np.linspace(0, 1, int(0.15 * SR))
out[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))
out /= max(1e-9, np.abs(out).max() / 0.5)

pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
stereo = np.stack([pcm, pcm], axis=1)
Path("assets").mkdir(exist_ok=True)
with wave.open("assets/bed.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(stereo.tobytes())
print(f"assets/bed.wav {stereo.nbytes / 1e6:.1f} MB")
