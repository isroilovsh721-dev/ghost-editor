# On (On Cloud) — fon musiqasi kod bilan (kinematografik, vazmin). ~112 s, keyin mix'da moslanadi.
import numpy as np, wave, subprocess, os
SR = 44100; DUR = 112.0; BPM = 80; BEAT = 60 / BPM; BAR = 4 * BEAT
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

t = 0.0
# 1) Hook (0–9 s): drone + roll + hit
add(0, strings([45, 52, 57], 9.5, .8, att=2.5)); add(0, cello(33, 9.0, .8))
add(3.5, roll(3.6, 1.0)); add(7.1, timp(33, 3, 1.3)); add(7.1, crash(.6))
t = 9.0
# 2) Hopeful start (9–33): piano arps + soft pad
prog = ["Am", "F", "C", "G"] * 2
arps(t, prog, .9); pads(t + BAR * 4, prog[4:], .6)
t += BAR * 8          # 33
# 3) Pain / rejection (33–51): tense
tense = ["Dm", "Am", "E", "Am", "Dm", "E"]
for ci, c in enumerate(tense):
    add(t + ci * BAR, strings([n for n in CH[c]], BAR + .8, .9), 1)
    add(t + ci * BAR, cello(BASS[c] - 12 if BASS[c] > 40 else BASS[c], BAR + .5, 1.1))
    add(t + ci * BAR, piano(CH[c][0] + 24, 3, .6), 1, .3)
heartbeat(t, t + BAR * 6, .9)
add(t + BAR * 6 - 3, swell(3, .8))
t += BAR * 6          # 51
# 4) Build: founding & growth (51–81) running pulse
build = ["F", "G", "Am", "C", "F", "G", "Em", "Am", "F", "G"]
arps(t, build, 1.0); pads(t, build, .9)
for b in range(len(build) * 8):
    x = t + b * BEAT / 2
    add(x, shaker(1 + .5 * (b % 2 == 0)), 1, .3)
    if b % 4 == 0: add(x, kick(.5 + .3 * b / (len(build) * 8)))
add(t + BAR * len(build) - 3, swell(3, 1.0)); add(t + BAR * len(build) - 2.4, roll(2.4, .8))
t += BAR * len(build) # 81
# 5) Triumph (81–102): full, brighter
tri = ["C", "G", "Am", "F", "C", "G", "F"]
add(t, timp(36, 3, 1.4)); add(t, crash(.9))
arps(t, tri, 1.1, pattern=(0, 2, 3, 2, 1, 2, 3, 2)); pads(t, tri, 1.3)
for ci, c in enumerate(tri):
    add(t + ci * BAR, strings([n + 24 for n in CH[c][:2]], BAR + .8, .7), 1)   # high violins
for b in range(len(tri) * 8):
    x = t + b * BEAT / 2; add(x, shaker(1.3), 1, .3)
    if b % 2 == 0: add(x, kick(.8 if b % 8 == 0 else .5))
t += BAR * len(tri)   # 102
# 6) Resolve (102–112)
add(t, strings([48, 55, 60, 64, 67], 10.0, 1.2, att=.4)); add(t, cello(36, 9.5, 1.0))
add(t, piano(72, 6, 1.0)); add(t, piano(76, 6, .8), 1, .3); add(t, piano(79, 6, .7), 1, -.3); add(t, timp(36, 3, 1.0))

# reverb (FFT convolution with decaying noise IR)
def reverb(x, secs=2.2, wet=.25):
    ir = rng.normal(0, 1, int(secs * SR)) * np.exp(-np.arange(int(secs * SR)) / SR * 3.0); ir /= np.abs(ir).sum() ** .5 * 6
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x + wet * y
L2, R2 = reverb(L), reverb(R)
fade = np.minimum(1, (DUR - np.arange(N) / SR) / 4.0); L2 *= fade; R2 *= fade
st = np.stack([L2, R2], 1); st /= np.abs(st).max() / .9
with wave.open(D + "music_raw.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", D + "music_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5",
                "-ar", "44100", "-b:a", "192k", D + "on_music.mp3"], check=True)
print("ok")
