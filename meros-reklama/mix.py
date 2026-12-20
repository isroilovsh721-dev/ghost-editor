# Synthesised Uzbek-flavoured music bed (doira + dutar-like pluck + drone), SFX and voice mix -> mix.wav
import numpy as np, subprocess, wave, os
D = os.path.dirname(os.path.abspath(__file__)) + "/"
SR = 44100; TOTAL = 30.0; N = int(TOTAL*SR)
rng = np.random.default_rng(11)
S = [0.0, 5.2, 11.6, 18.4, 25.4]
VO = [0.4, 5.4, 11.8, 18.5, 26.0]
BPM = 104; BEAT = 60/BPM

def tt(d): return np.arange(int(d*SR))/SR
def add(buf, t0, sig, g=1.0, pan=0.0):
    if sig.ndim == 1: sig = np.stack([sig*(1 - max(0, pan)), sig*(1 + min(0, pan))], 1)
    i = int(t0*SR); j = min(len(buf), i + len(sig))
    if 0 <= i < j: buf[i:j] += sig[:j-i]*g
def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a*(x[i] - s); y[i] = s
    return y
def bp_noise(d, lo, hi):
    n = rng.normal(0, 1, int(d*SR)); f = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1/SR)
    f[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(f, len(n))/3

# --- doira ---
def dum():
    t = tt(0.45); f = 55 + 70*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.9 + bp_noise(0.45, 60, 400)*np.exp(-t*40)*0.4
def tak():
    t = tt(0.18); return bp_noise(0.18, 1800, 6000)*np.exp(-t*45)*1.1 + np.sin(2*np.pi*620*t)*np.exp(-t*60)*0.25
def jingle():
    t = tt(0.25); return bp_noise(0.25, 6000, 14000)*np.exp(-t*22)*0.5
# --- dutar-like pluck (Karplus-Strong) ---
def pluck(freq, d=1.2, bright=0.5):
    n = int(d*SR); p = int(SR/freq); buf = rng.uniform(-1, 1, p)*1.0; out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.5*(buf[i % p] + buf[(i+1) % p])*0.996
    out = out*(1 - bright) + np.diff(out, prepend=0)*bright*2
    return out*np.exp(-np.arange(n)/SR*1.2)
def nf(name):
    names = {"D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.0, "A3": 220.0, "Bb3": 233.08, "C4": 261.63, "C#4": 277.18,
             "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0, "A4": 440.0, "D2": 73.42, "A2": 110.0}
    return names[name]

music = np.zeros((N, 2), np.float32)
# drone pad D2/A2 with slow swell
t = tt(TOTAL)
pad = (np.sin(2*np.pi*nf("D2")*t) + 0.6*np.sin(2*np.pi*nf("A2")*t*1.002) + 0.3*np.sin(2*np.pi*nf("D3")*t*0.998))
pad *= (0.5 + 0.5*np.sin(2*np.pi*0.1*t)**2) * 0.12
env = np.clip(t/2.5, 0, 1) * np.clip((TOTAL - t)/1.5, 0, 1)
music += np.stack([pad*env, pad*env], 1).astype(np.float32)

# melody: 2-bar phrases (8th-note grid), D aeolian with a raised C# leading tone
PH_A = ["D4", None, "F4", "E4", "D4", None, "A3", None, "C4", "D4", "E4", None, "F4", "E4", "D4", None]
PH_B = ["A4", None, "G4", "F4", "E4", None, "F4", "G4", "F4", "E4", "D4", None, "C#4", None, "D4", None]
def melody(t0, t1, gain):
    i = 0; t = t0; phr = PH_A + PH_B
    while t < t1:
        n = phr[i % len(phr)]
        if n: add(music, t, pluck(nf(n), 1.0, 0.45), gain, pan=0.15)
        i += 1; t += BEAT/2
def doira(t0, t1, gain, full=True):
    b = 0; t = t0
    while t < t1:
        add(music, t, dum(), gain*1.0)
        add(music, t + BEAT*1.5, tak(), gain*0.7, 0.2)
        add(music, t + BEAT*2, tak(), gain*0.6, -0.2)
        add(music, t + BEAT*2.5, dum(), gain*0.8)
        add(music, t + BEAT*3, tak(), gain*0.75, 0.2)
        if full:
            for k in range(8): add(music, t + k*BEAT/2 + BEAT/4, jingle(), gain*0.35, -0.3)
        t += 4*BEAT; b += 1

# intro: fire crackle + sparse plucks, doira build from 2.6 s
crack = np.zeros(int(5.4*SR))
for _ in range(60):
    i = rng.integers(0, len(crack) - 800); crack[i:i+800] += rng.normal(0, 1, 800)*np.exp(-np.arange(800)/80)*rng.uniform(0.2, 1)
add(music, 0.0, crack*np.clip(np.arange(len(crack))/SR/1.0, 0, 1)*np.clip((5.4 - np.arange(len(crack))/SR)/0.5, 0, 1), 0.10)
for k, n in enumerate(["D3", "A3", "D4", "F4"]): add(music, 0.5 + k*BEAT, pluck(nf(n), 1.6, 0.3), 0.30)
doira(2.6, 5.2, 0.45, full=False)
melody(5.2, 25.2, 0.30)
doira(5.2, 25.3, 0.55)
# accent: roll into the logo
for k in range(12): add(music, 24.6 + k*0.06, tak(), 0.25 + k*0.04)
# logo hit: low boom + bright chord, then outro
def boom():
    t = tt(2.5); f = 40 + 60*np.exp(-t*8); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.8)
add(music, 25.4, boom(), 0.9)
add(music, 25.4, bp_noise(3.0, 3000, 14000)*np.exp(-tt(3.0)*1.5), 0.25)
for n in ["D3", "A3", "D4", "F4", "A4"]: add(music, 25.42, pluck(nf(n), 3.5, 0.3), 0.22)
for k, n in enumerate(["A4", "F4", "E4", "D4"]): add(music, 27.0 + k*BEAT/2, pluck(nf(n), 2.0, 0.4), 0.22)
add(music, 28.4, pluck(nf("D3"), 1.6, 0.2), 0.3); add(music, 28.4, pluck(nf("D4"), 1.6, 0.3), 0.25)

# --- SFX ---
sfx = np.zeros((N, 2), np.float32)
def whoosh(d=0.5):
    n = rng.normal(0, 1, int(d*SR)); fc = np.linspace(400, 5000, len(n)); y = np.zeros_like(n); s = 0
    a = 1 - np.exp(-2*np.pi*fc/SR)
    for i in range(len(n)): s += a[i]*(n[i] - s); y[i] = s
    return y*np.sin(np.pi*np.linspace(0, 1, len(n)))**2
def popfx():
    t = tt(0.12); f = 300 + 900*t/0.12; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
def click():
    t = tt(0.04); return bp_noise(0.04, 1500, 7000)*np.exp(-t*160)*2
def ding():
    t = tt(1.2); return (np.sin(2*np.pi*1318.5*t) + 0.5*np.sin(2*np.pi*1975.5*t))*np.exp(-t*4)*0.5
def sparkle():
    out = np.zeros(int(1.0*SR))
    for k in range(9):
        f = rng.uniform(2500, 5000); s = tt(0.25); seg = np.sin(2*np.pi*f*s)*np.exp(-s*18)
        i = int(k*0.08*SR); out[i:i+len(seg)] += seg[:len(out)-i]
    return out*0.3
def scoot(d=2.0):
    t = tt(d); f = 70 + 25*np.sin(2*np.pi*3*t); x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.3
    return lp(x, 0.08)*np.sin(np.pi*t/d)
for s in S[1:]: add(sfx, s - 0.15, whoosh(0.5), 0.35)
for k in range(3): add(sfx, 1.25 + k*0.3 + 0.2, popfx(), 0.35)
for a in (0.0, 0.88, 1.76, 3.2): add(sfx, VO[2] + a, whoosh(0.3), 0.18)
for a in (2.0, 3.2, 3.35, 3.5, 3.9): add(sfx, VO[3] + a - 0.05, click(), 0.5)
add(sfx, VO[3] + 4.25, ding(), 0.45)
add(sfx, VO[3] + 5.0, scoot(2.0), 0.35)
add(sfx, S[4] + 0.9, sparkle(), 0.4)

# --- voice ---
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
voice = np.zeros((N, 2), np.float32)
for i, v in enumerate(VO): add(voice, v, load(D + f"audio/v{i+1}.mp3"))

def norm(x, p): m = np.max(np.abs(x)); return x*(p/m) if m > 0 else x
e = np.abs(voice).max(1); k = int(0.25*SR); e = np.convolve(e, np.ones(k)/k, "same")
duck = 1 - 0.55*np.clip(e*8, 0, 1)
mix = norm(music, 0.55)*duck[:, None] + sfx + norm(voice, 0.95)
mix = np.tanh(mix*1.1)*0.92
pcm = (np.clip(mix, -1, 1)*32767).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm)/SR)
