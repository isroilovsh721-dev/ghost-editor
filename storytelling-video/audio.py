import sys, os, math, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import *

SR = 44100
D = os.path.dirname(os.path.abspath(__file__)) + "/"
N = int((TOTAL + 1.0) * SR)
music = np.zeros((N, 2), np.float32)
sfx = np.zeros((N, 2), np.float32)
rng = np.random.default_rng(3)

def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR

def add(buf, t0, sig, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    buf[i:j, 0] += s * (1 - max(0, pan)); buf[i:j, 1] += s * (1 + min(0, pan))

# ---------- instruments ----------
def pizz(f, d=0.45):
    t = tt(d); s = np.zeros_like(t)
    for k in range(1, 7):
        if f * k > 12000: break
        s += np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (7 + 3 * k))
    return s * np.minimum(1, t / 0.003) * 0.5

def xylo(f, d=0.35):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30)
    return s * np.minimum(1, t / 0.002) * 0.45

def bass(f, d=0.4):
    t = tt(d); s = np.zeros_like(t)
    for k in range(1, 9): s += np.sin(2 * np.pi * f * k * t) / k ** 1.3
    return s * np.exp(-t * 5) * np.minimum(1, t / 0.006) * 0.35

def brass(f, d=0.6, vib=True):
    t = tt(d); s = np.zeros_like(t)
    ph = 2 * np.pi * f * t + (0.004 * np.sin(2 * np.pi * 5.5 * t) * 2 * np.pi * f / 5.5 if vib else 0)
    for k in range(1, 13): s += np.sin(ph * k) / k * (0.9 ** k)
    env = np.minimum(1, t / 0.04) * np.exp(-t * 1.5) * np.minimum(1, (d - t) / 0.08)
    return s * env * 0.3

def snare(d=0.18, g=1.0):
    t = tt(d)
    return (rng.normal(0, 1, len(t)) * np.exp(-t * 28) * 0.35 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * 0.3) * g

def kick(d=0.5, f0=95, f1=45, dec=7):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * dec) * 0.9

def hat(d=0.05):
    t = tt(d); n = rng.normal(0, 1, len(t)); n = np.diff(n, prepend=0)
    return n * np.exp(-t * 80) * 0.12

def cymbal(d=2.5):
    t = tt(d); n = rng.normal(0, 1, len(t)); n = np.diff(n, prepend=0)
    return n * np.exp(-t * 2.2) * 0.25 * np.minimum(1, t / 0.002)

# ---------- SFX ----------
def whoosh(d=0.6, up=True):
    t = tt(d); n = rng.normal(0, 1, len(t))
    # moving one-pole lowpass
    out = np.zeros_like(n); y = 0.0
    fc = np.linspace(300, 4000, len(t)) if up else np.linspace(4000, 300, len(t))
    a = np.exp(-2 * np.pi * fc / SR)
    for i in range(len(n)):
        y = a[i] * y + (1 - a[i]) * n[i]; out[i] = y
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * env * 1.6

def boing(d=0.55, f0=180):
    t = tt(d); f = f0 + 140 * np.exp(-t * 6) * np.sin(2 * np.pi * 14 * t) + 260 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.45

def pop(f0=900):
    t = tt(0.09); f = f0 * np.exp(-t * 25) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * 0.5

def ding(f=1568):
    t = tt(1.2)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)) * np.exp(-t * 3) * 0.3

def click():
    t = tt(0.03); return rng.normal(0, 1, len(t)) * np.exp(-t * 300) * 0.5 + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 200) * 0.2

def scratch(d=0.45):
    t = tt(d)
    f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.2 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return (saw * 0.35 + rng.normal(0, 0.3, len(t))) * np.exp(-t * 2) * np.minimum(1, t / 0.005)

def wahwah():
    out = []
    notes = [(mf(58), 0.42), (mf(57), 0.42), (mf(56), 0.42), (mf(55), 1.3)]
    for i, (f, d) in enumerate(notes):
        t = tt(d); vib = 0.012 * np.sin(2 * np.pi * 6 * t) * (t > 0.4)
        ph = 2 * np.pi * np.cumsum(f * (1 + vib)) / SR
        s = sum(np.sin(ph * k) / k * (0.85 ** k) for k in range(1, 10))
        wah = 0.5 + 0.5 * np.sin(np.pi * np.clip(t / min(d, 0.4), 0, 1))
        out.append(s * wah * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06) * 0.35)
    return np.concatenate(out)

def footsteps(d, rate=7.0):
    o = np.zeros(int(d * SR))
    for k in range(int(d * rate)):
        s = kick(0.12, 140, 70, 30) * 0.35
        i = int(k / rate * SR); j = min(len(o), i + len(s)); o[i:j] += s[:j - i]
    return o

def stampede(d):
    o = np.zeros(int(d * SR))
    for k in range(int(d * 22)):
        s = kick(0.1, rng.uniform(110, 170), 60, 35) * rng.uniform(0.15, 0.3)
        i = int((k / 22 + rng.uniform(0, 0.03)) * SR); j = min(len(o), i + len(s))
        if i < len(o): o[i:j] += s[:j - i]
    return o

def drumroll(d):
    o = np.zeros(int(d * SR)); t = 0.0
    while t < d:
        g = 0.25 + 0.75 * (t / d)
        s = snare(0.08, g * 0.8); i = int(t * SR); j = min(len(o), i + len(s)); o[i:j] += s[:j - i]
        t += 0.055
    return o

# ---------- sequencer ----------
def play_loop(t0, t1, bpm, mel, inst, bassline, chords=None, drums="march", mgain=1.0, fade_out=0.25):
    e = 60 / bpm / 2  # eighth
    loop_len = sum(l for _, l in mel) * e
    t = t0
    while t < t1:
        tm = t
        for m, l in mel:
            if tm >= t1: break
            if m is not None: add(music, tm, inst(mf(m), min(0.5, l * e * 1.3)), 0.55 * mgain, pan=0.15)
            tm += l * e
        bars = int(round(loop_len / (8 * e)))
        for b in range(bars):
            bt = t + b * 8 * e
            root = bassline[b % len(bassline)]
            for q in range(4):
                qt = bt + q * 2 * e
                if qt >= t1: break
                if drums == "march":
                    if q % 2 == 0: add(music, qt, bass(mf(root if q == 0 else root + 7)), 0.8 * mgain, -0.1)
                    else:
                        if chords:
                            for cm in chords[b % len(chords)]: add(music, qt, pizz(mf(cm), 0.2), 0.18 * mgain, -0.25)
                        add(music, qt, snare(0.12, 0.5), 0.6 * mgain, 0.1)
                    if q == 0: add(music, qt, kick(0.3), 0.35 * mgain)
                elif drums == "gallop":
                    add(music, qt, bass(mf(root if q % 2 == 0 else root + 7), 0.25), 0.8 * mgain, -0.1)
                    add(music, qt + e, snare(0.1, 0.6), 0.55 * mgain, 0.1)
                    add(music, qt, hat(), 1.0 * mgain, 0.3); add(music, qt + e, hat(), 0.7 * mgain, 0.3)
                    if q % 2 == 0: add(music, qt, kick(0.25), 0.4 * mgain)
                elif drums == "sneak":
                    if q % 2 == 0: add(music, qt, bass(mf(root), 0.3), 0.7 * mgain, -0.1)
                    add(music, qt + e, hat(), 0.6 * mgain, 0.4)
        t += loop_len
    # hard cut region after t1 is handled by fade mask
    i1 = int(t1 * SR); fl = int(fade_out * SR)
    seg = music[i1:i1 + int(6 * SR)]
    # remove spill beyond t1 for notes started in this loop: approximate by fading the tail
    return

MARCH = [(67,1),(72,1),(76,1),(79,1),(76,2),(72,2), (74,1),(77,1),(81,1),(77,1),(74,2),(71,2),
         (72,1),(76,1),(79,1),(84,1),(83,1),(81,1),(79,1),(77,1), (76,2),(74,2),(72,4)]
MARCH_CH = [[64,67,72],[65,71,74],[64,67,72],[65,67,71]]
CHASE = [(69,1),(72,1),(76,1),(72,1),(69,1),(72,1),(76,1),(72,1), (68,1),(71,1),(76,1),(71,1),(68,1),(71,1),(76,1),(71,1),
         (69,1),(72,1),(77,1),(72,1),(69,1),(72,1),(77,1),(72,1), (71,1),(74,1),(76,1),(80,1),(81,2),(76,2)]
SNEAK = [(62,1),(None,1),(65,1),(None,1),(69,1),(None,1),(68,1),(69,1), (70,1),(None,1),(69,1),(None,1),(65,2),(None,2),
         (62,1),(None,1),(64,1),(None,1),(65,1),(None,1),(67,1),(69,1), (61,1),(None,1),(64,1),(None,1),(62,2),(None,2)]

def vt(si, x): return STARTS[si] + VO_OFF + x

punch_t = vt(2, SCENES[2][5]["punch"])
punchline_t = vt(8, SCENES[8][5]["punchline"])
roll_t = vt(8, ROLL_AT - 0.1)

# music sections render into separate buffers so each can be cut cleanly
def section(fn, t0, t1, fade=0.3):
    global music
    keep = music; music = np.zeros_like(keep)
    fn()
    m = np.ones(len(music), np.float32)
    i0, i1 = int(t0 * SR), int(t1 * SR); f = int(fade * SR)
    m[:i0] = 0
    m[i1:i1 + f] = np.linspace(1, 0, len(m[i1:i1 + f])); m[i1 + f:] = 0
    music = keep + music * m[:, None]


def pad_chord(notes, d, gain=1.0):
    t = tt(d + 1.5); s = np.zeros_like(t)
    for m in notes:
        f = mf(m)
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            ph = 2 * np.pi * ff * t + rng.uniform(0, 6.28)
            for k in range(1, 6): s += np.sin(ph * k) / (k ** 1.8)
    env = np.minimum(1, t / 1.2) * np.where(t > d, np.exp(-(t - d) * 2.5), 1.0)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t)
    return s * env * lfo * 0.03 * gain

def cello(m, d, gain=1.0):
    t = tt(d + 1.0); f = mf(m)
    ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t) * 2 * np.pi * f / 5
    s = sum(np.sin(ph * k) / k ** 1.5 for k in range(1, 8))
    env = np.minimum(1, t / 0.6) * np.where(t > d, np.exp(-(t - d) * 3), 1.0)
    return s * env * 0.06 * gain

def progression(t0, t1, chords, bar=4.0, gain=1.0):
    t = t0; k = 0
    while t < t1 - 0.5:
        d = min(bar, t1 - t)
        notes = chords[k % len(chords)]
        add(music, t, pad_chord(notes[1:], d, gain), 1.0, 0.0)
        add(music, t, cello(notes[0], d, gain), 1.0, -0.2)
        t += bar; k += 1

# A minor, noble & curious
NOBLE = [[45, 57, 60, 64], [41, 57, 60, 65], [36, 55, 60, 64], [43, 55, 59, 62]]
TENSE = [[38, 50, 53, 57], [38, 50, 53, 58]]
LIGHT = [[48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 53, 57, 60]]
FINAL = [[48, 55, 60, 64, 67], [41, 57, 60, 65, 69], [43, 55, 59, 62, 67], [48, 55, 60, 64, 72]]

def intro():
    progression(0, INTRO, [[33, 45, 52, 57]], bar=INTRO, gain=0.9)
    add(music, HOOK2, kick(1.2, 80, 42, 3), 0.7)
section(intro, 0, INTRO, 0.4)
section(lambda: progression(INTRO, STARTS[2], NOBLE, 4.0), INTRO, STARTS[2], 0.6)
def tense():
    progression(STARTS[2], punch_t, TENSE, 2.0, 1.1)
    k = STARTS[2] + 0.3
    while k < punch_t - 0.2:
        add(music, k, kick(0.4, 60, 40, 8), 0.35); k += 0.75   # heartbeat-like timpani
section(tense, STARTS[2], punch_t, 0.05)
section(lambda: progression(punch_t + 0.4, STARTS[5], NOBLE[::-1], 3.0, 1.1), punch_t + 0.4, STARTS[5], 0.6)
section(lambda: progression(STARTS[5], STARTS[8], LIGHT, 4.0), STARTS[5], STARTS[8], 0.6)
section(lambda: progression(STARTS[8], roll_t, NOBLE, 4.0), STARTS[8], roll_t, 0.8)
def finale():
    progression(punchline_t, TOTAL, FINAL, 3.0, 1.2)
    for c in [48, 55, 60, 64]: add(music, punchline_t, brass(mf(c), 1.6, False), 0.25)
section(finale, punchline_t - 0.01, TOTAL - 0.3, 0.3)

# ---------- SFX placement (subtle) ----------
add(sfx, 0.0, whoosh(0.9), 0.4)
for i, st in enumerate(STARTS):
    add(sfx, st - 0.3, whoosh(0.55, i % 2 == 0), 0.22, pan=(-0.4 if i % 2 else 0.4))
add(sfx, OUTRO_START - 0.3, whoosh(0.55), 0.22)
for n in range(8): add(sfx, STARTS[0] + 0.3 + n * 0.09, click(), 0.4, pan=0.2)
add(sfx, punch_t, kick(1.4, 75, 38, 2.5), 1.0)
add(sfx, punch_t, cymbal(1.8), 0.35)
add(sfx, STARTS[3], stampede(scene_dur(3)), 0.45)
add(sfx, STARTS[5] + 0.2, ding(), 0.35)
add(sfx, STARTS[6] + 0.1, footsteps(scene_dur(6) - 0.2, 7.5), 0.5)
add(sfx, roll_t, drumroll(punchline_t - roll_t), 0.6)
add(sfx, punchline_t, cymbal(3.0), 0.6)
add(sfx, punchline_t, kick(1.2, 80, 40, 3), 0.8)

# ---------- reverb on music ----------
def reverb(x, secs=1.1, wet=0.18):
    L = int(secs * SR); t = np.arange(L) / SR
    out = np.zeros_like(x)
    for ch in range(2):
        ir = np.random.default_rng(ch).normal(0, 1, L) * np.exp(-t * 5.5); ir[0] = 0
        n = 1 << int(math.ceil(math.log2(len(x) + L)))
        y = np.fft.irfft(np.fft.rfft(x[:, ch], n) * np.fft.rfft(ir, n), n)[:len(x)]
        out[:, ch] = x[:, ch] + wet * y / np.max(np.abs(ir)) * 0.06
    return out

music = reverb(music, 2.2, 0.35)
sfx_r = reverb(sfx, 0.6, 0.1)

# ---------- optional voiceover ----------
voice = np.zeros_like(music)
have_voice = False
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
places = [0.3] + [STARTS[i] + VO_OFF for i in range(len(SCENES))] + [OUTRO_START + 0.3]
for k, t0 in enumerate(places):
    v = load(D + f"audio/v{k}.mp3")
    i0 = int(t0 * SR); j = min(len(voice), i0 + len(v))
    voice[i0:j] += v[:j - i0]; have_voice = True

def norm(x, peak):
    m = np.max(np.abs(x)); return x * (peak / m) if m > 0 else x

music = norm(music, 0.55); sfx_r = norm(sfx_r, 0.75)
if have_voice:
    env = np.abs(voice).max(axis=1)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 1 - 0.45 * np.clip(env * 8, 0, 1)
    mix = music * duck[:, None] * 0.55 + sfx_r * 0.55 + norm(voice, 0.9)
else:
    mix = music + sfx_r * 0.85
mix = np.tanh(mix * 1.1) * 0.92
mix = mix[:int(TOTAL * SR)]
fo = int(0.8 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("voice:", have_voice, "dur", len(pcm) / SR)
