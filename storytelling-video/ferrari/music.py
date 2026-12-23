# Ferrari vs Lamborghini — fon musiqasi kod bilan (dinamik, kinematografik). Timeline bo‘yicha.
import numpy as np, wave, subprocess, os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import STARTS, OUTRO_START, TOTAL
SR = 44100; DUR = TOTAL + 0.5; BPM = 80; BEAT = 60 / BPM; BAR = 4 * BEAT
D = os.path.dirname(os.path.abspath(__file__)) + "/"
rng = np.random.default_rng(7)
N = int(DUR * SR); L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def add(t0, s, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(s))
    if j <= i: return
    s = s[:j - i] * g
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lp(x, fc):  # FFT low-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))

def piano(m, d=2.5, v=1.0):
    t = tt(d); f = mf(m); s = np.zeros_like(t)
    for k, a in enumerate([1, .5, .3, .18, .1, .06], 1):
        s += a * np.sin(2 * np.pi * f * k * 1.0005 ** k * t) * np.exp(-t * (1.2 + .9 * k))
    return s * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .2) * .22 * v
def strings(ms, d, g=1.0, att=1.2):
    t = tt(d); s = np.zeros_like(t)
    for m in ms:
        for det in (-.12, 0, .11):
            f = mf(m + det * .1) * (1 + .002 * np.sin(2 * np.pi * 5 * t + rng.random() * 6))
            ph = 2 * np.pi * np.cumsum(f) / SR
            for k in range(1, 8): s += np.sin(ph * k) / k * .9 ** k
    s = lp(s, 1600)
    env = np.minimum(1, t / att) * np.minimum(1, (d - t) / 1.0)
    return s * env * .035 * g / max(1, len(ms) ** .5)
def cello(m, d, g=1.0):
    t = tt(d); f = mf(m) * (1 + .003 * np.sin(2 * np.pi * 5.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * k) / k ** 1.1 for k in range(1, 10))
    return lp(s, 900) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .6) * .09 * g
def timp(m=40, d=2.2, g=1.0):
    t = tt(d); f = mf(m) * (1 + .15 * np.exp(-t * 25))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * rng.normal(0, 1, len(t)) * np.exp(-t * 30)
    return s * np.exp(-t * 2.2) * .5 * g
def roll(d, g=1.0):
    out = np.zeros(int(d * SR))
    for i, x in enumerate(np.arange(0, d, .06)):
        h = timp(40, .4, (x / d) ** 1.5 * .5 * g); a = int(x * SR); b = min(len(out), a + len(h)); out[a:b] += h[:b - a]
    return out
def kick(g=1.0):
    t = tt(.45); f = 48 + 70 * np.exp(-t * 20)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * .7 * g
def shaker(g=1.0):
    t = tt(.07); n = np.diff(rng.normal(0, 1, len(t)), prepend=0)
    return n * np.exp(-t * 60) * .06 * g
def swell(d, g=1.0):
    t = tt(d); n = np.diff(rng.normal(0, 1, len(t)), prepend=0)
    return n * (t / d) ** 3 * .25 * g
def crash(g=1.0):
    t = tt(3.0); n = np.diff(rng.normal(0, 1, len(t)), prepend=0)
    return n * np.exp(-t * 1.6) * .22 * g
def heartbeat(t0, t1, g=1.0):
    x = t0
    while x < t1: add(x, kick(.6 * g)); add(x + .28, kick(.4 * g)); x += BAR / 2

# chords (MIDI): C major key, Am-F-C-G hopeful; Dm-Am-E tense
CH = {"Am": [57, 60, 64], "F": [53, 57, 60], "C": [48, 52, 55, 60], "G": [55, 59, 62],
      "Dm": [50, 53, 57], "E": [52, 56, 59], "Em": [52, 55, 59]}
BASS = {"Am": 45, "F": 41, "C": 36, "G": 43, "Dm": 38, "E": 40, "Em": 40}
def arps(t0, chords, g=1.0, pattern=(0, 1, 2, 1, 3, 1, 2, 1)):
    for ci, c in enumerate(chords):
        notes = CH[c] + [CH[c][0] + 12]
        for i, p in enumerate(pattern):
            add(t0 + ci * BAR + i * BEAT / 2, piano(notes[p % len(notes)] + 12, 2.0, .8 + .2 * (i == 0)), g, pan=-.2 + .4 * (i % 2))
def pads(t0, chords, g=1.0):
    for ci, c in enumerate(chords):
        add(t0 + ci * BAR, strings([n + 12 for n in CH[c]], BAR + 1.0, g), 1, 0)
        add(t0 + ci * BAR, cello(BASS[c], BAR + .4, g * .9))


S = STARTS + [OUTRO_START]
def arps2(t0, t1, chords, g=1.0, pattern=(0, 1, 2, 1, 3, 1, 2, 1)):
    cd = (t1 - t0) / len(chords); st = cd / len(pattern)
    for ci, c in enumerate(chords):
        notes = CH[c] + [CH[c][0] + 12]
        for i, p in enumerate(pattern):
            add(t0 + ci * cd + i * st, piano(notes[p % len(notes)] + 12, 2.0, .8 + .2 * (i == 0)), g, pan=-.2 + .4 * (i % 2))
def pads2(t0, t1, chords, g=1.0, high=False):
    cd = (t1 - t0) / len(chords)
    for ci, c in enumerate(chords):
        add(t0 + ci * cd, strings([n + 12 for n in CH[c]], cd + 1.0, g), 1)
        add(t0 + ci * cd, cello(BASS[c], cd + .4, g * .9))
        if high: add(t0 + ci * cd, strings([n + 24 for n in CH[c][:2]], cd + .8, g * .55), 1)
def tense2(t0, t1, chords, g=1.0):
    cd = (t1 - t0) / len(chords)
    for ci, c in enumerate(chords):
        add(t0 + ci * cd, strings(CH[c], cd + .8, .9 * g), 1)
        add(t0 + ci * cd, cello(BASS[c] - 12 if BASS[c] > 40 else BASS[c], cd + .5, 1.1 * g))
        add(t0 + ci * cd, piano(CH[c][0] + 24, 3, .6), 1, .3)
    x = t0
    while x < t1 - .3: add(x, kick(.55 * g)); add(x + .28, kick(.38 * g)); x += 1.5
def pulse(t0, t1, step, g=1.0, kick_every=4):
    n = int((t1 - t0) / step)
    for b in range(n):
        x = t0 + b * step; add(x, shaker(g * (1 + .5 * (b % 2 == 0))), 1, .3)
        if b % kick_every == 0: add(x, kick(.45 + .35 * b / max(1, n)))

# A hook — taranglik
tense2(0, S[1], ["Am", "E"], .9)
add(S[1] - 2.4, roll(2.4, 1.0)); add(S[1] - 2.2, swell(2.2, .8))
# B Italiya qishlog‘i, traktor, boylik (s01..s03) — quvnoq
add(S[1], timp(36, 2.5, .9))
b1 = ["C", "G", "Am", "F", "C", "G"]
arps2(S[1], S[4], b1, .9); pads2(S[1], S[4], b1, .6)
pulse(S[1], S[4], (S[4] - S[1]) / 48, .9, kick_every=4)
# C buzilish va sir (s04, s05)
tense2(S[4], S[6], ["Dm", "E", "Dm", "E"], .8)
add(S[5] + .3, timp(33, 2, .9))
# D Enzo bilan to‘qnashuv (s06, s07)
tense2(S[6], S[8], ["Am", "Dm", "E", "E"], 1.0)
add(S[7] - 1.6, roll(1.6, .9)); add(S[7], timp(33, 3, 1.4)); add(S[7], crash(.8))
# E ulashish (s08) — yengil
arps2(S[8], S[9], ["Am", "F"], .7, pattern=(0, 2, 1, 2, 3, 2, 1, 2)); pads2(S[8], S[9], ["Am", "F"], .5)
# F qaror va yangi zavod (s09, s10) — o‘sib boruvchi
bd = ["Am", "F", "G", "Em", "F", "G"]
arps2(S[9], S[11], bd, .95); pads2(S[9], S[11], bd, .85)
pulse(S[9], S[11], (S[11] - S[9]) / 48, 1.1, kick_every=2)
add(S[11] - 2.2, roll(2.2, .9)); add(S[11] - 2.5, swell(2.5, 1.0))
# G buqa logotipi (s11) — qahramonona
add(S[11], timp(36, 3, 1.3)); add(S[11], crash(.7))
hr = ["Am", "F", "C", "G"]
arps2(S[11], S[12], hr, 1.05, pattern=(0, 2, 3, 2, 1, 2, 3, 2)); pads2(S[11], S[12], hr, 1.1, high=True)
pulse(S[11], S[12], (S[12] - S[11]) / 32, 1.2, kick_every=2)
add(S[12] - 1.5, swell(1.5, .9))
# H Miura — tantana (s12, s13)
add(S[12], timp(36, 3, 1.5)); add(S[12], crash(1.0))
tr = ["C", "G", "Am", "F", "C", "G"]
arps2(S[12], S[14], tr, 1.15, pattern=(0, 2, 3, 2, 1, 2, 3, 2)); pads2(S[12], S[14], tr, 1.25, high=True)
pulse(S[12], S[14], (S[14] - S[12]) / 48, 1.35, kick_every=2)
add(S[14] - 2.0, roll(2.0, 1.0))
# I xulosa (s14) — ulug‘vor
add(S[14], timp(33, 3, 1.4)); add(S[14], crash(.9))
fn = ["F", "G", "C", "C"]
pads2(S[14], S[15], fn, 1.2, high=True); arps2(S[14], S[15], fn, .9)
# J outro
d = DUR - S[15]
add(S[15], timp(36, 3, 1.0)); add(S[15], strings([48, 55, 60, 64, 67], d, 1.1, att=.4)); add(S[15], cello(36, d - .3, 1.0))
arps2(S[15], DUR - 1.5, ["C", "G", "F", "C"], .8)
pulse(S[15], DUR - 2, (DUR - 2 - S[15]) / 32, .7, kick_every=4)

# reverb (FFT convolution with decaying noise IR)
def reverb(x, secs=2.2, wet=.25):
    ir = rng.normal(0, 1, int(secs * SR)) * np.exp(-np.arange(int(secs * SR)) / SR * 3.0); ir /= np.abs(ir).sum() ** .5 * 6
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x + wet * y
L2, R2 = reverb(L), reverb(R)
fade = np.minimum(1, (DUR - np.arange(N) / SR) / 2.0); L2 *= fade; R2 *= fade
st = np.stack([L2, R2], 1); st /= np.abs(st).max() / .9
with wave.open(D + "music_raw.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", D + "music_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5",
                "-ar", "44100", "-b:a", "192k", D + "audio/music.mp3"], check=True)
print("ok")
