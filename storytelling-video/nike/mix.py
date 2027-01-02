import os, sys, math, wave, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, D)
from timeline import *

SR = 44100
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(3)

def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def tt(d): return np.arange(int(d * SR)) / SR

def add(buf, t0, sig, gain=1.0, pan=0.0):
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    i = int(t0 * SR); j = min(len(buf), i + len(sig))
    if j > i: buf[i:j] += sig[:j - i] * gain

def whoosh(d=0.5, up=True):
    n = rng.normal(0, 1, int(d * SR)); out = np.zeros_like(n); y = 0.0
    fc = np.linspace(300, 3500, len(n)) if up else np.linspace(3500, 300, len(n))
    a = np.exp(-2 * np.pi * fc / SR)
    for i in range(len(n)): y = a[i] * y + (1 - a[i]) * n[i]; out[i] = y
    t = tt(d); return out * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * 1.4

def boom(d=1.6, f0=70, f1=35):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 10)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8) * 0.9

def cymbal(d=2.5):
    t = tt(d); n = np.diff(rng.normal(0, 1, len(t)), prepend=0)
    return n * np.exp(-t * 2.0) * 0.25

def click():
    t = tt(0.03); return rng.normal(0, 1, len(t)) * np.exp(-t * 300) * 0.5

def riser(d=1.2):
    t = tt(d); n = rng.normal(0, 1, len(t))
    return n * (t / d) ** 2 * 0.25

voice = np.zeros((N, 2), np.float32)
for s, st in zip(SCENES, STARTS):
    add(voice, st + VO_OFF, load(s["audio"]))
add(voice, OUTRO_START + 0.3, load(OUT_AUDIO))

music = np.zeros((N, 2), np.float32)
mpath = D + "audio/music.mp3"
if os.path.exists(mpath):
    m = load(mpath)
    T = int(TOTAL * SR)
    if len(m) >= T: m = m[len(m) - T:]          # align the music's ending with the video's end
    else: m = np.concatenate([np.zeros((T - len(m), 2), np.float32), m])
    fi = int(0.8 * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[:T] = m

sfx = np.zeros((N, 2), np.float32)
for i, st in enumerate(STARTS[1:] + [OUTRO_START]):
    add(sfx, st - 0.25, whoosh(0.45, i % 2 == 0), 0.12, pan=(-0.3 if i % 2 else 0.3))
for s, st in zip(SCENES, STARTS):
    ex = s["ex"]
    if "stamp" in ex:
        for n in range(len(ex["stamp"][0])): add(sfx, st + 0.2 + n * 0.08, click(), 0.35)
    if ex.get("shake"): add(sfx, st, boom(1.0, 90, 40), 0.45)
    if ex.get("flash") and not ex.get("shake"): add(sfx, st, cymbal(1.2), 0.15)
    if s.get("trig") is not None:
        t = st + VO_OFF + s["trig"]
        if ex.get("punch") or ex.get("punchline"):
            add(sfx, t - 1.1, riser(1.1), 0.5)
            add(sfx, t, boom(), 0.8); add(sfx, t, cymbal(2.5), 0.35)
        if ex.get("hook"): add(sfx, t, boom(1.2, 80, 40), 0.6)

def norm(x, peak):
    m = np.max(np.abs(x)); return x * (peak / m) if m > 0 else x

env = np.abs(voice).max(axis=1); k = int(0.3 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
duck = 1 - 0.6 * np.clip(env * 10, 0, 1)
mix = norm(music, 0.5) * duck[:, None] * 0.6 + sfx + norm(voice, 0.9)
mix = np.tanh(mix * 1.05) * 0.95
mix = mix[:int(TOTAL * SR)]
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("mix", len(pcm) / SR, "music:", os.path.exists(mpath))
