import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import *

D = os.path.dirname(os.path.abspath(__file__)) + "/"
FONT_M = D + "fonts/Montserrat.ttf"
FONT_B = D + "fonts/Bangers-Regular.ttf.ttf"
FONT_P = D + "fonts/PlayfairDisplay.ttf"

def mfont(size, style="ExtraBold"):
    f = ImageFont.truetype(FONT_M, size)
    try: f.set_variation_by_name(style)
    except Exception: pass
    return f

def pfont(size):
    f = ImageFont.truetype(FONT_P, size)
    try: f.set_variation_by_name("Black")
    except Exception:
        try: f.set_variation_by_name("Bold")
        except Exception: pass
    return f

CAP = mfont(66)
SRC = [Image.open(p).convert("RGB") for p in IMGS]
SRC = [im.resize((1215, 2160), Image.LANCZOS) for im in SRC]  # uniform 9:16, a bit above output res

# vignette
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W/2)/(W/2))**2 + ((yy - H/2)/(H/2))**2)
VIG = np.clip(1.0 - 0.38*np.clip(r - 0.55, 0, None)**1.4, 0.55, 1.0)[..., None].astype(np.float32)
# bottom gradient for captions
grad = np.ones((H, 1), np.float32)
g0 = int(H*0.62)
grad[g0:, 0] = 1.0 - 0.55*((np.arange(H-g0)/(H-g0))**1.2)
GRAD = grad[:, :, None]
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 5.5, (H//2, W//2, 1)).astype(np.float32) for _ in range(6)]

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x*x*(3-2*x)

def cam_frame(idx, cx, cy, z, dx=0, dy=0):
    im = SRC[idx]
    sw, sh = im.size
    cw, ch = sw/z, sh/z
    x0 = cx*sw - cw/2 + dx*sw/W/z
    y0 = cy*sh - ch/2 + dy*sh/H/z
    x0 = min(max(x0, 0), sw-cw); y0 = min(max(y0, 0), sh-ch)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0+cw, y0+ch))

def shake(t, amp):
    return (amp*(math.sin(t*47.0)+0.6*math.sin(t*83.0+1.3)), amp*(math.cos(t*53.0)+0.5*math.sin(t*97.0)))

def text_stroke(draw, xy, txt, font, fill, stroke=6, sfill=(0,0,0), anchor="la"):
    draw.text(xy, txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)

# ---------- captions ----------
def make_pages(words):
    pages, cur = [], []
    for w, s in words:
        cur.append((w, s))
        if len(cur) >= 6 or w.endswith((".", "!", "...", "?")) and len(cur) >= 2:
            pages.append(cur); cur = []
    if cur:
        if pages and len(cur) == 1: pages[-1] += cur
        else: pages.append(cur)
    return pages

def layout_page(page, font, maxw=930):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    space = d.textlength(" ", font=font)
    lines, line, lw = [], [], 0
    for w, s in page:
        ww = d.textlength(w, font=font)
        if line and lw + space + ww > maxw:
            lines.append((line, lw)); line, lw = [], 0
        line.append((w, s, ww)); lw += (space if lw else 0) + ww
    if line: lines.append((line, lw))
    out = []
    lh = 84
    y = 1500 - (len(lines)-1)*lh/2
    for ln, lwid in lines:
        x = W/2 - lwid/2
        for w, s, ww in ln:
            out.append((w, s, x, y)); x += ww + space
        y += lh
    return out

SCENE_PAGES = []
for sc in SCENES:
    pages = make_pages(sc[2])
    SCENE_PAGES.append([(pg[0][1], layout_page(pg, CAP)) for pg in pages])

def draw_captions(draw, si, lt):
    """lt = time since voice start in scene"""
    pages = SCENE_PAGES[si]
    cur = None
    for k, (st, lay) in enumerate(pages):
        if lt >= st - 0.05: cur = k
    if cur is None: return
    lay = pages[cur][1]
    for j, (w, s, x, y) in enumerate(lay):
        if lt < s - 0.02: continue
        nxt = lay[j+1][1] if j+1 < len(lay) else s + 0.6
        active = s - 0.02 <= lt < max(nxt, s+0.25)
        a = ease((lt - s + 0.02)/0.12)
        yo = (1-a)*18
        col = (255, 214, 64) if active else (255, 255, 255)
        text_stroke(draw, (x, y + yo), w, CAP, col, stroke=7)

# ---------- overlays ----------
STAMP_F = pfont(120); STAMP_F2 = mfont(40, "Bold")
BADGE_F = mfont(42, "Black")
BANG_BIG = ImageFont.truetype(FONT_B, 190)
BANG_MID = ImageFont.truetype(FONT_B, 110)
HOOK_F = mfont(58, "Black")
OUT_F = mfont(60, "Black"); OUT_F2 = mfont(44, "SemiBold")

confetti = [(random.Random(i).uniform(0, W), random.Random(i+99).uniform(-900, 0),
             random.Random(i+7).uniform(380, 820), random.Random(i+3).choice([(255,214,64),(237,41,57),(255,255,255),(0,85,164),(120,200,255)]),
             random.Random(i+5).uniform(0, 6.28)) for i in range(140)]

def draw_confetti(draw, t):
    for x, y0, v, c, ph in confetti:
        y = y0 + v*t
        if y > H: continue
        xx = x + 30*math.sin(t*3 + ph)
        s = 10 + 6*abs(math.sin(t*5+ph))
        draw.rectangle([xx, y, xx+s, y+18], fill=c)

def pop_scale(x):
    # overshoot pop 0..1
    if x <= 0: return 0
    if x >= 1: return 1
    return 1 + 0.25*math.sin(x*math.pi)*(1-x) if x > 0.5 else ease(x*2)*1.12

def draw_centered_scaled(base, txt, font, cy, scale, fill, stroke=10, rot=0):
    if scale <= 0.01: return
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    tw, th = bb[2]-bb[0]+40, bb[3]-bb[1]+40
    lay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((20-bb[0], 20-bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    nw, nh = max(1, int(tw*scale)), max(1, int(th*scale))
    lay = lay.resize((nw, nh), Image.BILINEAR)
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BILINEAR)
    base.alpha_composite(lay, (int(W/2 - lay.width/2), int(cy - lay.height/2)))

def progress(draw, t):
    p = t/TOTAL
    draw.rectangle([0, 0, W, 12], fill=(0, 0, 0))
    draw.rectangle([0, 0, int(W*p), 12], fill=(255, 196, 40))

# ---------- scene frame ----------
def scene_image(si, lt_scene):
    idx, vdur, words, c0, c1, ex = SCENES[si]
    dur = scene_dur(si)
    p = ease(lt_scene/dur)
    cx = c0[0] + (c1[0]-c0[0])*p; cy = c0[1] + (c1[1]-c0[1])*p; z = c0[2] + (c1[2]-c0[2])*p
    dx = dy = 0
    vt = lt_scene - VO_OFF
    if "punch" in ex and vt >= ex["punch"]:
        k = ease((vt - ex["punch"])/0.25)
        z *= 1 + 0.28*k; cy = cy + (0.22 - cy)*k*0.6
        if vt - ex["punch"] < 0.6:
            dx, dy = shake(lt_scene, 10*(1-(vt-ex["punch"])/0.6))
    if "shake" in ex:
        dx, dy = shake(lt_scene, ex["shake"])
    if "punchline" in ex and vt >= ex["punchline"]:
        k = ease((vt - ex["punchline"])/0.2)
        z *= 1 + 0.08*k
        if vt - ex["punchline"] < 0.5:
            dx, dy = shake(lt_scene, 12*(1-(vt-ex["punchline"])/0.5))
    return cam_frame(idx, cx, cy, z, dx, dy)

def intro_image(t):
    z = 1.55 - 0.2*ease(t/INTRO)
    dx, dy = shake(t, 5)
    return cam_frame(3, 0.5, 0.33, z, dx, dy)

def outro_image(t):
    global _OUT_BG
    try: bg = _OUT_BG
    except NameError:
        bg = cam_frame(8, 0.5, 0.45, 1.0).filter(ImageFilter.GaussianBlur(14))
        bg = ImageEnhance.Brightness(bg).enhance(0.45)
        _OUT_BG = bg
    return bg

def base_at(t):
    """returns (PIL RGB image, kind, scene index, local t)"""
    if t < INTRO:
        return intro_image(t), "intro", -1, t
    if t >= OUTRO_START:
        return outro_image(t-OUTRO_START), "outro", -1, t-OUTRO_START
    si = max(i for i in range(len(SCENES)) if STARTS[i] <= t)
    return scene_image(si, t - STARTS[si]), "scene", si, t - STARTS[si]

XF = 0.32
def frame(t):
    img, kind, si, lt = base_at(t)
    # crossfade into next segment
    nxt_start = None
    if kind == "intro": nxt_start = INTRO
    elif kind == "scene": nxt_start = STARTS[si+1] if si+1 < len(SCENES) else OUTRO_START
    if nxt_start is not None and nxt_start - t < XF:
        img2, *_ = base_at(nxt_start + 0.001)
        img = Image.blend(img2, img, (nxt_start - t)/XF)
    arr = np.asarray(img).astype(np.float32)
    arr *= VIG
    if kind != "outro": arr *= GRAD
    # white flash at start of flashy scenes / punch moments
    flash = 0.0
    if kind == "scene":
        ex = SCENES[si][5]
        if ex.get("flash") and lt < 0.25: flash = 0.75*(1 - lt/0.25)
        vt = lt - VO_OFF
        if "punch" in ex and 0 <= vt - ex["punch"] < 0.18: flash = 0.55*(1-(vt-ex["punch"])/0.18)
        if "punchline" in ex and 0 <= vt - ex["punchline"] < 0.2: flash = 0.7*(1-(vt-ex["punchline"])/0.2)
        if si == 0 and lt < 0.6:  # sepia-ish warm in
            arr = arr*(0.6+0.4*lt/0.6)
    if kind == "intro" and t < 0.25: flash = 0.0; arr *= t/0.25
    if flash > 0: arr = arr*(1-flash) + 255*flash
    g = GRAIN[int(t*FPS) % len(GRAIN)]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    arr = np.clip(arr + g, 0, 255).astype(np.uint8)
    base = Image.fromarray(arr).convert("RGBA")
    draw = ImageDraw.Draw(base)

    if kind == "intro":
        a = ease((t-0.2)/0.3); b = ease((t-HOOK2)/0.25)
        if a > 0:
            draw_centered_scaled(base, "Yevropani titratgan imperator...", HOOK_F, 560, a, (255, 255, 255), stroke=7)
        if b > 0:
            draw_centered_scaled(base, "QUYONLARDAN", BANG_BIG, 740, pop_scale(min(1, (t-HOOK2)/0.35)), (255, 214, 64), rot=-4)
            if t > HOOK2+0.55: draw_centered_scaled(base, "QOCHDI!", BANG_BIG, 920, pop_scale(min(1, max(0,t-HOOK2-0.55)/0.35)), (255, 255, 255), rot=3)
    elif kind == "scene":
        ex = SCENES[si][5]; vt = lt - VO_OFF
        if ex.get("stamp"):
            s = "1807-YIL"
            n = int(max(0, min(len(s), (lt-0.3)/0.09)))
            if n:
                al = 1 - ease((lt-8.5)/0.6)
                if al > 0:
                    c = (255, 214, 120, int(255*al))
                    draw.text((W/2, 200), s[:n], font=STAMP_F, fill=c, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, int(255*al)))
                    if lt > 1.2:
                        a2 = ease((lt-1.2)/0.4)*al
                        draw.text((W/2, 300), "FRANSIYA  •  IMPERIYA", font=STAMP_F2, fill=(255, 255, 255, int(255*a2)), anchor="mm",
                                  stroke_width=4, stroke_fill=(0, 0, 0, int(255*a2)))
        if "badge" in ex and lt > 0.2:
            a = pop_scale(min(1, (lt-0.2)/0.35))
            bl = Image.new("RGBA", (520, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
            bd.rounded_rectangle([0, 0, 519, 109], 55, fill=(237, 41, 57, 240))
            bd.text((260, 55), "💡 " + ex["badge"] if False else ex["badge"], font=BADGE_F, fill=(255, 255, 255), anchor="mm")
            nw, nh = int(520*a), int(110*a)
            if nw > 2:
                bl = bl.resize((nw, nh), Image.BILINEAR); base.alpha_composite(bl, (int(W/2-nw/2), int(230-nh/2)))
        if "punchline" in ex and vt >= ex["punchline"]:
            dt = vt - ex["punchline"]
            draw_confetti(draw, dt)
            draw_centered_scaled(base, "ODDIY", BANG_BIG, 560, pop_scale(min(1, dt/0.35)), (255, 255, 255), rot=-3)
            draw_centered_scaled(base, "QUYONLAR!", BANG_BIG, 750, pop_scale(min(1, max(0, dt-0.25)/0.35)), (255, 214, 64), rot=2)
        else:
            draw_captions(draw, si, vt)
    elif kind == "outro":
        a = ease((lt-OUT_T[0])/0.4); b = ease((lt-OUT_T[1]+0.5)/0.4); c = ease((lt-OUT_T[1])/0.4)
        if a > 0: draw_centered_scaled(base, "Sizga yoqdimi?", BANG_MID, 700, pop_scale(min(1, max(0,lt-OUT_T[0])/0.35)), (255, 214, 64))
        if b: draw.text((W/2, 880), "Like bosing va do‘stlaringizga ulashing", font=OUT_F2, fill=(255, 255, 255, int(255*b)), anchor="mm",
                        stroke_width=4, stroke_fill=(0, 0, 0, int(255*b)))
        if c:
            sc = pop_scale(min(1, max(0,lt-OUT_T[1])/0.35)) * (1 + 0.04*math.sin(lt*6))
            bw, bh = int(560*sc), int(120*sc)
            if bw > 2:
                bl = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
                bd.rounded_rectangle([0, 0, 559, 119], 60, fill=(237, 41, 57, 255))
                bd.text((280, 60), "OBUNA BO‘LING", font=OUT_F, fill=(255, 255, 255), anchor="mm")
                bl = bl.resize((bw, bh), Image.BILINEAR); base.alpha_composite(bl, (int(W/2-bw/2), int(1060-bh/2)))
        if lt > OUT_T[2]:
            d2 = ease((lt-OUT_T[2])/0.4)
            draw.text((W/2, 1240), "Tarixning yana qiziqarli voqealari — tez orada!", font=mfont(38, "SemiBold"),
                      fill=(255, 255, 255, int(220*d2)), anchor="mm")
    progress(draw, t)
    return base.convert("RGB")

if __name__ == "__main__":
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    if out.endswith(".png"):
        frame(t0).save(out); sys.exit()
    n0, n1 = int(round(t0*FPS)), int(round(t1*FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); p.wait()
