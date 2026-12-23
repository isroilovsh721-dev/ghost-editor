import os, sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, D)
from timeline import *

FD = D + "fonts/" if os.path.isdir(D + "fonts") else D + "../fonts/"
FONT_M = FD + "Montserrat.ttf"
FONT_B = FD + "Bangers-Regular.ttf.ttf"
FONT_P = FD + "PlayfairDisplay.ttf"

def mfont(size, style="ExtraBold"):
    f = ImageFont.truetype(FONT_M, size)
    try: f.set_variation_by_name(style)
    except Exception: pass
    return f

def pfont(size):
    f = ImageFont.truetype(FONT_P, size)
    for s in ("Black", "Bold"):
        try: f.set_variation_by_name(s); break
        except Exception: pass
    return f

CAP = mfont(64)
SW, SH = 1296, 2304  # source canvas (1.2x output) for Ken Burns headroom
def _load(i):
    p = SCENES[i]["img"]
    while not os.path.exists(p): i -= 1; p = SCENES[i]["img"]  # preview fallback
    return Image.open(p).convert("RGB").resize((SW, SH), Image.LANCZOS)
SRC = [_load(i) for i in range(len(SCENES))]

yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W/2)/(W/2))**2 + ((yy - H/2)/(H/2))**2)
VIG = np.clip(1.0 - 0.35*np.clip(r - 0.6, 0, None)**1.4, 0.6, 1.0)[..., None].astype(np.float32)
grad = np.ones((H, 1), np.float32); g0 = int(H*0.6)
grad[g0:, 0] = 1.0 - 0.6*((np.arange(H-g0)/(H-g0))**1.3)
GRAD = grad[:, :, None]
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 5.0, (H//2, W//2, 1)).astype(np.float32) for _ in range(6)]

def ease(x):
    x = min(max(x, 0.0), 1.0); return x*x*(3-2*x)

# camera presets: (start (cx,cy,zoom), end)
MOVES = [((0.5,0.5,1.0),(0.5,0.45,1.18)), ((0.5,0.4,1.2),(0.5,0.55,1.05)), ((0.42,0.5,1.15),(0.58,0.5,1.15)),
         ((0.5,0.6,1.08),(0.5,0.4,1.22)), ((0.58,0.45,1.18),(0.42,0.5,1.1)), ((0.5,0.5,1.25),(0.5,0.5,1.02))]

def cam_frame(idx, cx, cy, z, dx=0, dy=0):
    im = SRC[idx]
    cw, ch = SW/z, SH/z  # zoom 1.0 = full image
    x0 = cx*SW - cw/2 + dx*SW/W/z; y0 = cy*SH - ch/2 + dy*SH/H/z
    x0 = min(max(x0, 0), SW-cw); y0 = min(max(y0, 0), SH-ch)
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
        if len(cur) >= 5 or (w.endswith((".", "!", "...", "?", ":", "—", ",")) and len(cur) >= 3):
            pages.append(cur); cur = []
    if cur:
        if pages and len(cur) == 1: pages[-1] += cur
        else: pages.append(cur)
    return pages

def layout_page(page, font, maxw=940, cy=1480):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    space = d.textlength(" ", font=font)
    lines, line, lw = [], [], 0
    for w, s in page:
        ww = d.textlength(w, font=font)
        if line and lw + space + ww > maxw:
            lines.append((line, lw)); line, lw = [], 0
        line.append((w, s, ww)); lw += (space if lw else 0) + ww
    if line: lines.append((line, lw))
    out = []; lh = 82
    y = cy - (len(lines)-1)*lh/2
    for ln, lwid in lines:
        x = W/2 - lwid/2
        for w, s, ww in ln:
            out.append((w, s, x, y)); x += ww + space
        y += lh
    return out

PAGES = [[(pg[0][1], layout_page(pg, CAP)) for pg in make_pages(s["words"])] for s in SCENES]

def draw_captions(draw, si, vt):
    pages = PAGES[si]; cur = None
    for k, (st, lay) in enumerate(pages):
        if vt >= st - 0.05: cur = k
    if cur is None: return
    lay = pages[cur][1]
    for j, (w, s, x, y) in enumerate(lay):
        if vt < s - 0.03: continue
        nxt = lay[j+1][1] if j+1 < len(lay) else s + 0.6
        active = s - 0.03 <= vt < max(nxt, s+0.25)
        a = ease((vt - s + 0.03)/0.12)
        col = (255, 214, 64) if active else (255, 255, 255)
        text_stroke(draw, (x, y + (1-a)*16), w, CAP, col, stroke=7)

# ---------- overlays ----------
STAMP_F = pfont(124); STAMP_F2 = mfont(40, "Bold")
BADGE_F = mfont(42, "Black")
BANG_BIG = ImageFont.truetype(FONT_B, 180)
BANG_MID = ImageFont.truetype(FONT_B, 110)
HOOK_F = mfont(54, "Black")
OUT_F = mfont(60, "Black"); OUT_F2 = mfont(42, "SemiBold")

confetti = [(random.Random(i).uniform(0, W), random.Random(i+99).uniform(-900, 0), random.Random(i+7).uniform(380, 820),
             random.Random(i+3).choice([(255,214,64),(237,41,57),(255,255,255),(255,120,40),(120,200,255)]),
             random.Random(i+5).uniform(0, 6.28)) for i in range(150)]

def draw_confetti(draw, t):
    for x, y0, v, c, ph in confetti:
        y = y0 + v*t
        if y > H: continue
        xx = x + 30*math.sin(t*3 + ph); s = 10 + 6*abs(math.sin(t*5+ph))
        draw.rectangle([xx, y, xx+s, y+18], fill=c)

def pop_scale(x):
    if x <= 0: return 0
    if x >= 1: return 1
    return 1 + 0.25*math.sin(x*math.pi)*(1-x) if x > 0.5 else ease(x*2)*1.12

def draw_centered_scaled(base, txt, font, cy, scale, fill, stroke=10, rot=0):
    if scale <= 0.01: return
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    tw, th = bb[2]-bb[0]+40, bb[3]-bb[1]+40
    scale *= min(1.0, (W-70)/tw)
    lay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((20-bb[0], 20-bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    lay = lay.resize((max(1, int(tw*scale)), max(1, int(th*scale))), Image.BILINEAR)
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BILINEAR)
    base.alpha_composite(lay, (int(W/2 - lay.width/2), int(cy - lay.height/2)))

def pill(base, txt, font, cy, scale, color, w=520, h=110):
    if scale <= 0.02: return
    bl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
    bd.rounded_rectangle([0, 0, w-1, h-1], h//2, fill=color)
    bd.text((w/2, h/2), txt, font=font, fill=(255, 255, 255), anchor="mm")
    nw, nh = int(w*scale), int(h*scale)
    bl = bl.resize((nw, nh), Image.BILINEAR); base.alpha_composite(bl, (int(W/2-nw/2), int(cy-nh/2)))

HANDLE = "@creator.abdulaziz"
def insta_card(base, cy, scale, w=760, h=150):
    if scale <= 0.02: return
    g = np.zeros((h, w, 4), np.uint8)
    x = np.linspace(0, 1, w)[None, :, None]
    c0, c1, c2 = np.array([131, 58, 180]), np.array([253, 29, 29]), np.array([252, 176, 69])
    col = np.where(x < 0.5, c0 + (c1 - c0) * (x / 0.5), c1 + (c2 - c1) * ((x - 0.5) / 0.5))
    g[..., :3] = np.broadcast_to(col, (h, w, 3)).astype(np.uint8)
    card = Image.fromarray(g, "RGBA")
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, w-1, h-1], 40, fill=255)
    card.putalpha(mask)
    d = ImageDraw.Draw(card)
    # simple camera glyph
    d.rounded_rectangle([40, 35, 120, 115], 22, outline=(255, 255, 255), width=8)
    d.ellipse([62, 57, 98, 93], outline=(255, 255, 255), width=8)
    d.ellipse([101, 45, 111, 55], fill=(255, 255, 255))
    d.text((150 + (w-150)/2 - 20, h/2), HANDLE, font=mfont(54, "Black"), fill=(255, 255, 255), anchor="mm")
    nw, nh = int(w*scale), int(h*scale)
    card = card.resize((nw, nh), Image.BILINEAR); base.alpha_composite(card, (int(W/2-nw/2), int(cy-nh/2)))

WM_F = mfont(34, "Bold")
def watermark(draw):
    draw.text((W/2, 1790), HANDLE, font=WM_F, fill=(255, 255, 255, 150), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 110))

def progress(draw, t):
    draw.rectangle([0, 0, W, 12], fill=(0, 0, 0))
    draw.rectangle([0, 0, int(W*t/TOTAL), 12], fill=(255, 196, 40))

def seg_start(s, k=1):
    return s["trig"] if s.get("trig") is not None else 0.0

# ---------- scene frame ----------
def scene_image(si, lt):
    s = SCENES[si]; ex = s["ex"]
    (c0, c1) = MOVES[si % len(MOVES)]
    p = ease(lt/scene_dur(s))
    cx = c0[0]+(c1[0]-c0[0])*p; cy = c0[1]+(c1[1]-c0[1])*p; z = c0[2]+(c1[2]-c0[2])*p
    dx = dy = 0; vt = lt - VO_OFF
    if lt < 0.35:  # entry punch-in
        z *= 1 + 0.06*(1-ease(lt/0.35))
    if "shake" in ex and vt < 2.5:
        dx, dy = shake(lt, ex["shake"]*(1 - max(0, vt)/2.5))
    if "punch" in ex:
        pt = seg_start(s, 1)
        if vt >= pt:
            k = ease((vt-pt)/0.25); z *= 1 + 0.15*k
            if vt-pt < 0.6: dx, dy = shake(lt, 12*(1-(vt-pt)/0.6))
    if ex.get("punchline"):
        pt = seg_start(s, 1)
        if vt >= pt:
            z *= 1 + 0.06*ease((vt-pt)/0.2)
            if vt-pt < 0.5: dx, dy = shake(lt, 12*(1-(vt-pt)/0.5))
    return cam_frame(si, cx, cy, z, dx, dy)

_OUT_BG = None
def outro_image():
    global _OUT_BG
    if _OUT_BG is None:
        bg = cam_frame(len(SCENES)-1, 0.5, 0.5, 1.0).filter(ImageFilter.GaussianBlur(14))
        _OUT_BG = ImageEnhance.Brightness(bg).enhance(0.42)
    return _OUT_BG

def base_at(t):
    if t >= OUTRO_START: return outro_image(), "outro", -1, t-OUTRO_START
    si = max(i for i in range(len(SCENES)) if STARTS[i] <= t)
    return scene_image(si, t-STARTS[si]), "scene", si, t-STARTS[si]

XF = 0.22
def frame(t):
    img, kind, si, lt = base_at(t)
    if kind == "scene":
        nxt = STARTS[si+1] if si+1 < len(SCENES) else OUTRO_START
        if nxt - t < XF:
            img2, *_ = base_at(nxt + 0.001)
            img = Image.blend(img2, img, (nxt - t)/XF)
    arr = np.asarray(img).astype(np.float32) * VIG
    if kind != "outro": arr *= GRAD
    flash = 0.0
    if kind == "scene":
        ex = SCENES[si]["ex"]; vt = lt - VO_OFF
        if ex.get("flash") and lt < 0.25: flash = 0.7*(1 - lt/0.25)
        for key, amt in (("punch", 0.55), ("punchline", 0.7)):
            if ex.get(key):
                pt = seg_start(SCENES[si], 1)
                if 0 <= vt-pt < 0.18: flash = amt*(1-(vt-pt)/0.18)
    if t < 0.3: arr *= t/0.3
    if flash > 0: arr = arr*(1-flash) + 255*flash
    g = GRAIN[int(t*FPS) % len(GRAIN)]
    arr = np.clip(arr + np.repeat(np.repeat(g, 2, 0), 2, 1), 0, 255).astype(np.uint8)
    base = Image.fromarray(arr).convert("RGBA"); draw = ImageDraw.Draw(base)

    if kind == "scene":
        s = SCENES[si]; ex = s["ex"]; vt = lt - VO_OFF
        show_caps = True
        if ex.get("hook"):
            a = ease((lt-0.1)/0.3)
            if a > 0: draw_centered_scaled(base, "FERRARI vs LAMBORGHINI", BANG_MID, 250, pop_scale(min(1, lt/0.35)), (255, 255, 255), rot=-2)
            pt = seg_start(s, 1)
            if vt >= pt:
                dt = vt - pt
                draw_centered_scaled(base, "TRAKTORCHI", BANG_MID, 560, pop_scale(min(1, dt/0.3)), (255, 255, 255), rot=-3)
                draw_centered_scaled(base, "QASOSI!", BANG_BIG, 720, pop_scale(min(1, max(0, dt-0.2)/0.35)), (255, 214, 64), rot=3)
        if "stamp" in ex:
            big, sub = ex["stamp"]
            n = int(max(0, min(len(big), (lt-0.2)/0.08)))
            al = 1 - ease((lt - scene_dur(s) + 0.6)/0.4)
            if n and al > 0:
                draw.text((W/2, 230), big[:n], font=STAMP_F, fill=(255, 214, 120, int(255*al)), anchor="mm",
                          stroke_width=6, stroke_fill=(0, 0, 0, int(255*al)))
                if lt > 0.9:
                    a2 = ease((lt-0.9)/0.4)*al
                    draw.text((W/2, 335), sub, font=STAMP_F2, fill=(255, 255, 255, int(255*a2)), anchor="mm",
                              stroke_width=4, stroke_fill=(0, 0, 0, int(255*a2)))
        if "badge" in ex and lt > 0.2:
            pill(base, ex["badge"], BADGE_F, 250, pop_scale(min(1, (lt-0.2)/0.35)), (237, 41, 57, 240))
        if ex.get("punchline"):
            pt = seg_start(s, 1)
            if vt >= pt:
                dt = vt - pt
                draw_confetti(draw, dt)
                draw_centered_scaled(base, "HAQORATDAN —", BANG_BIG, 520, pop_scale(min(1, dt/0.35)), (255, 255, 255), rot=-3)
                draw_centered_scaled(base, "AFSONAGA!", BANG_BIG, 710, pop_scale(min(1, max(0, dt-0.3)/0.35)), (255, 214, 64), rot=2)
        if show_caps: draw_captions(draw, si, vt)
        watermark(draw)
    else:
        lt2 = lt - 0.3
        def wt(prefix, default):
            for w, a in reversed(OUT_WORDS):
                if w.lower().strip("«»,.!?").startswith(prefix): return a
            return default
        tK, tO, tL = wt("kreator", 1.5), wt("obuna", 3.5), wt("yuboring", 4.5)
        if lt2 > 0: draw_centered_scaled(base, "FERRARI yoki LAMBO?", BANG_MID, 560, pop_scale(min(1, lt2/0.35)), (255, 214, 64))
        b = ease((lt2 - 1.0)/0.4)
        if b > 0: draw.text((W/2, 720), "Izohda yozing — qaysi birini tanlaysiz?", font=OUT_F2, fill=(255, 255, 255, int(255*b)),
                            anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, int(255*b)))
        if lt2 > tK:
            sc = pop_scale(min(1, (lt2-tK)/0.35)) * (1 + 0.03*math.sin(lt*5))
            insta_card(base, 900, sc)
        if lt2 > tO:
            sc = pop_scale(min(1, (lt2-tO)/0.35)) * (1 + 0.04*math.sin(lt*6))
            pill(base, "OBUNA BO‘LING", OUT_F, 1100, sc, (237, 41, 57, 255), 600, 124)
        if lt2 > tL:
            d2 = ease((lt2-tL)/0.4)
            draw.text((W/2, 1270), "LAYK  •  IZOH  •  ULASHING", font=mfont(44, "Black"),
                      fill=(255, 255, 255, int(235*d2)), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, int(235*d2)))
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
