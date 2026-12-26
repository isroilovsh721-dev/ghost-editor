"""Render Instagram story cards (1080x1920) for the brand-history account.

usage: python3 ig_stories/make_cards.py ig_stories/content.json OUT_DIR [--day N]
--day N renders only day N (1-based) of content.json.
Writes dayN_1_fact.jpg, dayN_2_quiz.jpg, dayN_3_answer.jpg, dayN_4_quote.jpg, dayN_5_next.jpg.
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONTS = Path(__file__).resolve().parent.parent / "fonts"
BG_TOP, BG_BOT = (38, 28, 22), (14, 12, 18)
CREAM, GOLD, RED, GREEN, MUTED = (245, 236, 218), (247, 196, 64), (222, 74, 58), (76, 186, 110), (170, 158, 140)


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_name(weight)
    return f


def head(size):
    return font("Bangers-Regular.ttf.ttf", size)


def mont(size, weight="Bold"):
    return font("Montserrat.ttf", size, weight)


def play(size, weight="Bold"):
    return font("PlayfairDisplay.ttf", size, weight)


def background(seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-300, 200, W + 300, 1300], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    img = Image.composite(Image.new("RGB", (W, H), (120, 80, 40)), img, glow)
    noise = Image.effect_noise((W, H), 28).convert("RGB")
    img = Image.blend(img, noise, 0.06)
    d = ImageDraw.Draw(img)
    d.rectangle([40, 40, W - 40, H - 40], outline=(90, 74, 58), width=3)
    for _ in range(18):
        x, y = rnd.randint(60, W - 60), rnd.randint(60, H - 60)
        d.ellipse([x, y, x + 3, y + 3], fill=(110, 92, 70))
    return img


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, text, f, y, fill=CREAM, maxw=880, gap=1.32, align="center"):
    lines = wrap(d, text, f, maxw)
    lh = int(f.size * gap)
    for i, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=f)) / 2 if align == "center" else (W - maxw) / 2
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh


def fitted(d, text, weight, maxw, maxh, start=78, minsize=44):
    size = start
    while size > minsize:
        f = mont(size, weight)
        if len(wrap(d, text, f, maxw)) * size * 1.32 <= maxh:
            return f
        size -= 4
    return mont(minsize, weight)


def tag(d, label, color, y=230):
    f = mont(34, "ExtraBold")
    tw = d.textlength(label, font=f)
    x0 = (W - tw) / 2 - 30
    d.rounded_rectangle([x0, y, x0 + tw + 60, y + 70], radius=35, fill=color)
    d.text(((W - tw) / 2, y + 14), label, font=f, fill=(20, 16, 14))


def footer(d, handle, line="Har kuni 19:50 da — yangi brend tarixi"):
    f = mont(40, "ExtraBold")
    d.text(((W - d.textlength(handle, font=f)) / 2, H - 250), handle, font=f, fill=GOLD)
    f2 = mont(30, "Medium")
    d.text(((W - d.textlength(line, font=f2)) / 2, H - 190), line, font=f2, fill=MUTED)


def heading(d, text, y, size=150, color=GOLD):
    f = head(size)
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2 + 6, y + 6), text, font=f, fill=(0, 0, 0))
    d.text(((W - tw) / 2, y), text, font=f, fill=color)


def card_fact(day, handle, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    tag(d, "BRENDLAR SIRI", GOLD)
    heading(d, "BILASIZMI?", 420, 170)
    f = fitted(d, day["fact"], "Bold", 860, 760)
    text_block(d, day["fact"], f, 720)
    footer(d, handle)
    return img


def options(d, opts, top, correct=None):
    f = mont(52, "ExtraBold")
    for i, o in enumerate(opts):
        y = top + i * 190
        if correct is None:
            fill, txt = (58, 46, 38), CREAM
        elif i == correct:
            fill, txt = GREEN, (14, 24, 16)
        else:
            fill, txt = (46, 38, 34), (120, 110, 100)
        d.rounded_rectangle([110, y, W - 110, y + 150], radius=40, fill=fill)
        letter = "ABC"[i] + ")"
        d.text((160, y + 44), letter, font=f, fill=GOLD if correct is None else txt)
        fo, sz = f, 52
        while d.textlength(o, font=fo) > W - 110 - 260 - 40 and sz > 30:
            sz -= 2
            fo = mont(sz, "ExtraBold")
        d.text((260, y + 75 - sz * 0.6), o, font=fo, fill=txt)


def card_quiz(day, handle, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    tag(d, "VIKTORINA", GOLD)
    heading(d, "TOPA OLASIZMI?", 400, 130)
    q = day["quiz"]
    f = fitted(d, q["q"], "ExtraBold", 860, 330, start=66)
    text_block(d, q["q"], f, 620)
    options(d, q["opts"], 1000)
    hint = "Javob soat 15:00 da shu yerda"
    f2 = mont(36, "SemiBold")
    d.text(((W - d.textlength(hint, font=f2)) / 2, 1590), hint, font=f2, fill=MUTED)
    footer(d, handle)
    return img


def card_answer(day, handle, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    tag(d, "TO‘G‘RI JAVOB", GREEN)
    q = day["quiz"]
    f = fitted(d, q["q"], "SemiBold", 860, 260, start=50, minsize=38)
    text_block(d, q["q"], f, 390, fill=MUTED)
    options(d, q["opts"], 700, correct=q["a"])
    f3 = fitted(d, q["why"], "Bold", 860, 300, start=46, minsize=34)
    text_block(d, q["why"], f3, 1310)
    footer(d, handle)
    return img


def card_quote(day, handle, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    tag(d, "KUN IQTIBOSI", GOLD)
    qf = play(400, "Black")
    d.text(((W - d.textlength("“", font=qf)) / 2, 300), "“", font=qf, fill=GOLD)
    qt = day["quote"]
    size = 76
    while size > 48:
        f = play(size, "Bold")
        if len(wrap(d, qt["text"], f, 860)) * size * 1.3 <= 700:
            break
        size -= 4
    end = text_block(d, qt["text"], f, 760, gap=1.3)
    who = "— " + qt["who"]
    f2 = mont(40, "Bold")
    text_block(d, who, f2, end + 70, fill=GOLD)
    footer(d, handle)
    return img


def card_next(day, handle, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    tag(d, "SIZ TANLAYSIZ", GOLD)
    heading(d, "KEYINGI", 430, 170)
    heading(d, "QAYSI BREND?", 600, 150, CREAM)
    body = "Qaysi brend tarixini ko‘rmoqchisiz? Nomini direktga yozing — eng ko‘p so‘ralganini albatta tayyorlayman."
    text_block(d, body, mont(54, "Bold"), 900)
    f = mont(44, "ExtraBold")
    label = "DIREKTGA YOZING  ✉"
    label = "DIREKTGA YOZING"
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 50, 1400, (W + tw) / 2 + 50, 1520], radius=60, fill=GOLD)
    d.text(((W - tw) / 2, 1434), label, font=f, fill=(20, 16, 14))
    footer(d, handle)
    return img


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    makers = [("fact", card_fact), ("quiz", card_quiz), ("answer", card_answer), ("quote", card_quote), ("next", card_next)]
    only = int(sys.argv[sys.argv.index("--day") + 1]) if "--day" in sys.argv else None
    for n, day in enumerate(data["days"], 1):
        if only and n != only:
            continue
        for k, (name, fn) in enumerate(makers, 1):
            img = fn(day, data["handle"], n * 10 + k)
            img.save(out / f"day{n}_{k}_{name}.jpg", quality=90)
    print("done", out)


if __name__ == "__main__":
    main()
