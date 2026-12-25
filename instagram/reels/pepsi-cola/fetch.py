import json, sys, re, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)) + "/"
tts = json.load(open(D + "tts_sessions.json")); inv_t = {v: k for k, v in tts.items()}
img = json.load(open(D + "img_sessions.json")); inv_i = {v: k for k, v in img.items()}
words = json.load(open(D + "words.json")) if os.path.exists(D + "words.json") else {}
for f in sys.argv[1:]:
    txt = open(f).read()
    try: data = json.loads(txt)
    except Exception:
        data = json.loads(txt[txt.index("{"):])
    gens = {g["id"]: g for g in data.get("generations", [])}
    for m in data.get("media", []):
        url = m.get("master_url") or m.get("url")
        sess = re.search(r"content_generation/([^/]+)/", url).group(1)
        if m["kind"] == "audio" and sess in inv_t:
            key = inv_t[sess]; out = D + f"audio/{key}.mp3"
            if not os.path.exists(out):
                subprocess.run(["curl", "-sS", "-o", out, url], check=True)
            words[key] = [(w["text"], w["start"], w["end"]) for w in m.get("words", []) if w.get("type") == "word"]
            print("audio", key)
        if m["kind"] == "image" and sess in inv_i:
            key = inv_i[sess]; out = D + f"img/{key}.png"
            if not os.path.exists(out):
                subprocess.run(["curl", "-sS", "-o", out, m["master_url"]], check=True)
            print("img", key)
json.dump(words, open(D + "words.json", "w"), ensure_ascii=False, indent=0)
