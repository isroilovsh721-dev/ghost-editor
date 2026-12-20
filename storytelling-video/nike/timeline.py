import os, re, json, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, D)
from scenes import SCENES as RAW, OUTRO_VO

FPS, W, H = 30, 1080, 1920
SPEED = 1.1          # voice tempo
VO_OFF, GAP = 0.15, 0.25
WORDS = json.load(open(D + "words.json"))

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)

def fast(key):
    src, dst = D + f"audio/{key}.mp3", D + f"audio/fast_{key}.wav"
    if not os.path.exists(dst):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={SPEED}", "-ar", "44100", "-ac", "2", dst], check=True)
    return dst

def clean(n): return re.sub(r"\[[^\]]*\]\s*", "", n).strip()

def words_for(key, narr):
    vw = [(w, a / SPEED, b / SPEED) for w, a, b in WORDS[key] if not w.startswith("[")]
    disp = clean(narr).split()
    disp = [d for d in disp if d not in ("—",)]
    vw = [x for x in vw if x[0] not in ("—",)]
    if len(disp) == len(vw):
        return [(d, a, b) for d, (_, a, b) in zip(disp, vw)]
    print("WARN word mismatch", key, len(disp), len(vw), file=sys.stderr)
    return vw

def trig_time(words, trig):
    for w, a, b in words:
        if w.lower().strip("«»,.!?").startswith(trig): return a
    return words[len(words)//2][1]

SCENES = []
for key, narr, prompt, ex in RAW:
    a = fast(key); ws = words_for(key, narr)
    s = dict(key=key, img=D + f"img/{key}.png", audio=a, vdur=dur(a), words=[(w, st) for w, st, en in ws], ex=ex)
    s["trig"] = trig_time(ws, ex["trig"]) if "trig" in ex else None
    SCENES.append(s)
SCENES[-1]["tail"] = 1.8
OUT_AUDIO = fast("out")
OUT_VDUR = dur(OUT_AUDIO)
OUT_WORDS = [(w, a / SPEED) for w, a, b in WORDS.get("out", []) if not w.startswith("[")]

def scene_dur(s): return VO_OFF + s["vdur"] + GAP + s.get("tail", 0)
STARTS = []; _t = 0.0
for s in SCENES:
    STARTS.append(_t); _t += scene_dur(s)
OUTRO_START = _t
OUTRO = 0.3 + OUT_VDUR + 1.2
TOTAL = OUTRO_START + OUTRO
