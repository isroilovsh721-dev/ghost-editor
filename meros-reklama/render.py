# Meros somsa — 30 s 9:16 2D motion-graphics ad (cairo + PIL text)
import math, sys, subprocess, os
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__)) + "/"
FD = "/home/user/fonts/"
W, H, FPS = 1080, 1920, 30
TOTAL = 30.0

# scene starts (s) and voice offsets
S = [0.0, 5.2, 11.6, 18.4, 25.4, TOTAL]
VO = [0.4, 5.4, 11.8, 18.5, 26.0]
XF = 0.45  # transition length

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)
NAVY = hexc("121540"); NAVY2 = hexc("1C2160"); GOLD = hexc("E2AE45"); GOLD_L = hexc("F6D27E")
GOLD_D = hexc("B9832A"); CREAM = hexc("FBF3E4"); CREAM2 = hexc("F3E6CC"); WHITE = hexc("FFFFFF")
TERRA = hexc("C9733F"); TERRA_D = hexc("8E4320"); BLUE = hexc("1E5AA8"); GREEN = hexc("3E9B4F")
RED = hexc("C8432F"); ORANGE = hexc("E8862A"); INK = hexc("2A2A3A")

def cl(x): return max(0.0, min(1.0, x))
def prog(t, a, d): return cl((t - a) / d) if d > 0 else float(t >= a)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return 4*x*x*x if x < .5 else 1 - (-2*x + 2) ** 3 / 2
def eback(x, s=1.70158):
    x = cl(x); x -= 1; return x*x*((s+1)*x + s) + 1
def pop(t, a, d=0.45): return eback(prog(t, a, d), 2.2) if t >= a else 0.0

# ---------- PIL text → cairo surfaces ----------
_KEEP = []
def pil_to_surface(img):
    a = np.asarray(img.convert("RGBA")).astype(np.float32)
    al = a[..., 3:4] / 255.0
    rgb = a[..., :3] * al
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]).astype(np.uint8)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
    data = bytearray(buf.tobytes())
    surf = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, w, h, stride)
    _KEEP.append(data)
    return surf

_fonts = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fonts:
        fam, var = {"play": ("PlayfairDisplay.ttf", "Black"), "playb": ("PlayfairDisplay.ttf", "Bold"),
                    "mont": ("Montserrat.ttf", "ExtraBold"), "monts": ("Montserrat.ttf", "SemiBold"),
                    "montm": ("Montserrat.ttf", "Medium")}[kind]
        f = ImageFont.truetype(FD + fam, size); f.set_variation_by_name(var); _fonts[k] = f
    return _fonts[k]

_txt = {}
def text_surf(txt, kind, size, fill, stroke=0, sfill=(0, 0, 0, 255), track=0):
    k = (txt, kind, size, fill, stroke, sfill, track)
    if k in _txt: return _txt[k]
    f = font(kind, size); pad = stroke + 8
    if track == 0:
        l, t, r, b = f.getbbox(txt, stroke_width=stroke)
        img = Image.new("RGBA", (r - l + 2*pad, b - t + 2*pad))
        ImageDraw.Draw(img).text((pad - l, pad - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    else:
        ws = [f.getlength(c) for c in txt]; tw = int(sum(ws) + track*(len(txt)-1))
        l, t, r, b = f.getbbox("ÅgÉ", stroke_width=stroke)
        img = Image.new("RGBA", (tw + 2*pad, b - t + 2*pad)); d = ImageDraw.Draw(img); x = pad
        for c, w in zip(txt, ws):
            d.text((x, pad - t), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); x += w + track
    s = pil_to_surface(img); _txt[k] = s; return s

def draw_surf(ctx, s, cx, cy, sc=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.003 or sc <= 0.003: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.set_source_surface(s, -s.get_width()/2, -s.get_height()/2); ctx.paint_with_alpha(min(1, alpha)); ctx.restore()

def txt(ctx, t, kind, size, fill, cx, cy, sc=1.0, alpha=1.0, rot=0.0, stroke=0, sfill=(0, 0, 0, 255), track=0):
    draw_surf(ctx, text_surf(t, kind, size, fill, stroke, sfill, track), cx, cy, sc, alpha, rot)

MARK = pil_to_surface(Image.open(D + "assets/mark.png"))  # 1000x~995 gold mark
MW, MH = MARK.get_width(), MARK.get_height()

def draw_mark(ctx, cx, cy, size, alpha=1.0, rot=0.0):
    sc = size / MW; ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.set_source_surface(MARK, -MW/2, -MH/2); ctx.paint_with_alpha(alpha); ctx.restore()

# ---------- shapes ----------
def rrect(ctx, x, y, w, h, r):
    r = min(r, w/2, h/2)
    ctx.new_sub_path(); ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); ctx.close_path()

def src(ctx, c): ctx.set_source_rgba(*c)

def shadow(ctx, path_fn, dy=14, blur_steps=5, a=0.10):
    for i in range(blur_steps):
        ctx.save(); ctx.translate(0, dy); path_fn(i*3); ctx.set_source_rgba(0.25, 0.15, 0.05, a/blur_steps); ctx.fill(); ctx.restore()

def somsa(ctx, x, y, s, rot=0.0, alpha=1.0, seed=0):
    """Golden triangular somsa centered at x,y, size s (width)."""
    if alpha <= 0 or s <= 1: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    pts = [(0, -0.52), (0.56, 0.36), (-0.56, 0.36)]
    def path(grow=0):
        g = grow/s; k = 0.22; ctx.new_path()
        P = [(px*(1+g), py*(1+g)) for px, py in pts]
        for i in range(3):
            v = P[i]; pv = P[i-1]; nx = P[(i+1) % 3]
            pin = (v[0]+(pv[0]-v[0])*k, v[1]+(pv[1]-v[1])*k); pout = (v[0]+(nx[0]-v[0])*k, v[1]+(nx[1]-v[1])*k)
            if i == 0: ctx.move_to(*pin)
            else:
                # slightly bulged edge from previous pout to this pin
                mx, my = (prev[0]+pin[0])/2, (prev[1]+pin[1])/2; ox, oy = mx*0.10, my*0.10
                ctx.curve_to(prev[0]+ox, prev[1]+oy, pin[0]+ox, pin[1]+oy, *pin)
            ctx.curve_to(v[0], v[1], v[0], v[1], *pout); prev = pout
        p0 = P[0]; pin0 = (p0[0]+(P[2][0]-p0[0])*k, p0[1]+(P[2][1]-p0[1])*k)
        mx, my = (prev[0]+pin0[0])/2, (prev[1]+pin0[1])/2; ox, oy = mx*0.10, my*0.10
        ctx.curve_to(prev[0]+ox, prev[1]+oy, pin0[0]+ox, pin0[1]+oy, *pin0); ctx.close_path()
    ctx.push_group()
    # shadow
    ctx.save(); ctx.translate(0.0, 0.05); path(); ctx.set_source_rgba(0.35, 0.18, 0.05, 0.28); ctx.fill(); ctx.restore()
    path(); g = cairo.LinearGradient(0, -0.55, 0, 0.4)
    g.add_color_stop_rgb(0, 0.98, 0.82, 0.48); g.add_color_stop_rgb(0.55, 0.90, 0.62, 0.26); g.add_color_stop_rgb(1, 0.72, 0.40, 0.14)
    ctx.set_source(g); ctx.fill_preserve()
    rg = cairo.RadialGradient(-0.12, -0.12, 0.02, -0.08, -0.05, 0.45)
    rg.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.55); rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(rg); ctx.fill_preserve()
    ctx.set_source_rgba(0.55, 0.28, 0.08, 1); ctx.set_line_width(0.028); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    # crimped seam along the bottom
    ctx.set_source_rgba(0.62, 0.33, 0.10, 0.9); ctx.set_line_width(0.02)
    for i in range(9):
        sx = -0.40 + i*0.1; ctx.new_path(); ctx.arc(sx, 0.30, 0.045, math.pi*1.05, math.pi*1.95); ctx.stroke()
    # fold line
    ctx.set_source_rgba(0.62, 0.33, 0.10, 0.55); ctx.set_line_width(0.018); ctx.new_path()
    ctx.move_to(0, -0.42); ctx.curve_to(0.02, -0.15, -0.02, 0.05, 0, 0.24); ctx.stroke()
    # sesame
    rng = np.random.default_rng(seed + 7)
    for _ in range(9):
        sx, sy = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.15)
        if abs(sx) > 0.3*(sy + 0.5): continue
        ctx.save(); ctx.translate(sx, sy); ctx.rotate(rng.uniform(0, 3.14)); ctx.scale(0.022, 0.012)
        ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.set_source_rgba(1, 0.96, 0.84, 1); ctx.fill(); ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def steam(ctx, x, y, t, scale=1.0, alpha=0.6, n=3):
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (t*0.7 + i/n) % 1.0; a = alpha*math.sin(math.pi*ph)
        ox = (i - (n-1)/2)*38*scale; base = y - ph*120*scale
        ctx.new_path()
        for j in range(20):
            yy = base - j*6*scale; xx = x + ox + math.sin(j*0.45 + t*4 + i)*10*scale
            (ctx.move_to if j == 0 else ctx.line_to)(xx, yy)
        ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(9*scale); ctx.stroke()
    ctx.restore()

def tandir(ctx, x, y, s, t, glow=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # ground shadow
    ctx.save(); ctx.scale(1, 0.18); ctx.arc(0, 0.62/0.18, 0.62, 0, 2*math.pi); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill(); ctx.restore()
    # body dome
    ctx.new_path(); ctx.move_to(-0.55, 0.6); ctx.curve_to(-0.62, 0.05, -0.45, -0.38, -0.24, -0.44)
    ctx.line_to(0.24, -0.44); ctx.curve_to(0.45, -0.38, 0.62, 0.05, 0.55, 0.6); ctx.close_path()
    g = cairo.LinearGradient(-0.6, 0, 0.6, 0)
    g.add_color_stop_rgb(0, 0.55, 0.25, 0.11); g.add_color_stop_rgb(0.4, 0.86, 0.52, 0.28); g.add_color_stop_rgb(1, 0.50, 0.22, 0.10)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(0.35, 0.14, 0.05, 1); ctx.set_line_width(0.02); ctx.stroke()
    # rings
    ctx.set_source_rgba(0.45, 0.19, 0.07, 0.45); ctx.set_line_width(0.014)
    for yy, w in ((-0.2, 0.47), (0.08, 0.55), (0.36, 0.58)):
        ctx.save(); ctx.scale(1, 0.12); ctx.new_path(); ctx.arc(0, yy/0.12, w, 0.05*math.pi, 0.95*math.pi); ctx.stroke(); ctx.restore()
    # mouth
    ctx.save(); ctx.scale(1, 0.32); ctx.new_path(); ctx.arc(0, -0.44/0.32, 0.25, 0, 2*math.pi)
    ctx.set_source_rgba(0.30, 0.11, 0.04, 1); ctx.fill_preserve()
    fl = 0.8 + 0.2*math.sin(t*13) * math.sin(t*5.3)
    rg = cairo.RadialGradient(0, -0.44/0.32, 0.02, 0, -0.44/0.32, 0.25)
    rg.add_color_stop_rgba(0, 1, 0.85, 0.35, glow*fl); rg.add_color_stop_rgba(0.6, 1, 0.45, 0.1, glow*0.8*fl); rg.add_color_stop_rgba(1, 0.6, 0.15, 0.02, glow*0.3)
    ctx.set_source(rg); ctx.fill(); ctx.restore()
    # rim
    ctx.save(); ctx.scale(1, 0.32); ctx.new_path(); ctx.arc(0, -0.44/0.32, 0.27, 0, 2*math.pi)
    ctx.set_source_rgba(0.62, 0.30, 0.14, 1); ctx.set_line_width(0.05); ctx.stroke(); ctx.restore()
    ctx.restore()
    # glow halo above mouth
    ctx.save(); rg = cairo.RadialGradient(x, y - 0.44*s, 0, x, y - 0.44*s, 0.9*s)
    rg.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.35*glow); rg.add_color_stop_rgba(1, 1, 0.5, 0.1, 0); ctx.set_source(rg)
    ctx.paint(); ctx.restore()

def plov(ctx, x, y, s, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.save(); ctx.scale(1, 0.3); ctx.arc(0, 0.15/0.3, 0.6, 0, 2*math.pi); ctx.restore()
    src(ctx, WHITE); ctx.fill_preserve(); src(ctx, BLUE); ctx.set_line_width(0.04); ctx.stroke()
    for i in range(14):
        a = i/14*2*math.pi; ctx.arc(math.cos(a)*0.52, 0.15 + math.sin(a)*0.15, 0.025, 0, 2*math.pi); src(ctx, BLUE); ctx.fill()
    ctx.new_path(); ctx.move_to(-0.42, 0.12); ctx.curve_to(-0.38, -0.32, 0.38, -0.32, 0.42, 0.12); ctx.close_path()
    g = cairo.LinearGradient(0, -0.3, 0, 0.12); g.add_color_stop_rgb(0, 0.98, 0.86, 0.52); g.add_color_stop_rgb(1, 0.90, 0.68, 0.30)
    ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(14):
        cx, cy = rng.uniform(-0.3, 0.3), rng.uniform(-0.15, 0.08); a = rng.uniform(0, 3.14)
        ctx.new_path(); ctx.move_to(cx-0.05*math.cos(a), cy-0.05*math.sin(a)); ctx.line_to(cx+0.05*math.cos(a), cy+0.05*math.sin(a))
        src(ctx, ORANGE); ctx.set_line_width(0.028); ctx.stroke()
    for px, py in ((-0.12, -0.16), (0.1, -0.12), (0.0, -0.22)):
        rrect(ctx, px-0.06, py-0.045, 0.12, 0.09, 0.03); ctx.set_source_rgba(0.45, 0.24, 0.12, 1); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def choynak(ctx, x, y, s, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.set_line_width(0.06); src(ctx, WHITE)
    ctx.new_path(); ctx.move_to(0.32, 0.0); ctx.curve_to(0.55, -0.05, 0.55, -0.25, 0.62, -0.3); ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(0.09); ctx.stroke()
    ctx.new_path(); ctx.arc(-0.38, -0.02, 0.16, math.pi*0.5, math.pi*1.5); ctx.set_line_width(0.06); ctx.stroke()
    ctx.save(); ctx.scale(1, 0.85); ctx.new_path(); ctx.arc(0, 0, 0.38, 0, 2*math.pi); ctx.restore()
    src(ctx, WHITE); ctx.fill_preserve(); ctx.set_source_rgba(0.75, 0.80, 0.9, 1); ctx.set_line_width(0.015); ctx.stroke()
    # paxta (cotton) pattern
    for (px, py) in ((-0.15, -0.02), (0.15, 0.06), (0.0, 0.14)):
        for k in range(4):
            a = k*math.pi/2 + math.pi/4; ctx.arc(px+math.cos(a)*0.05, py+math.sin(a)*0.05, 0.035, 0, 2*math.pi); src(ctx, BLUE); ctx.fill()
        ctx.arc(px, py, 0.03, 0, 2*math.pi); src(ctx, WHITE); ctx.fill()
    ctx.save(); ctx.scale(1, 0.4); ctx.new_path(); ctx.arc(0, -0.33/0.4, 0.17, math.pi, 2*math.pi); ctx.restore(); src(ctx, BLUE); ctx.fill()
    ctx.arc(0, -0.39, 0.04, 0, 2*math.pi); src(ctx, GOLD); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def heart(ctx, x, y, s, c):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.new_path(); ctx.move_to(0, 0.35)
    ctx.curve_to(-0.6, -0.05, -0.35, -0.6, 0, -0.25); ctx.curve_to(0.35, -0.6, 0.6, -0.05, 0, 0.35); src(ctx, c); ctx.fill(); ctx.restore()

def check(ctx, x, y, s, c, p=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.arc(0, 0, 0.5, 0, 2*math.pi); src(ctx, c); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(0.1)
    pts = [(-0.22, 0.0), (-0.06, 0.16), (0.24, -0.16)]; ctx.move_to(*pts[0])
    if p < 0.4: q = p/0.4; ctx.line_to(pts[0][0]+(pts[1][0]-pts[0][0])*q, pts[0][1]+(pts[1][1]-pts[0][1])*q)
    else:
        q = (p-0.4)/0.6; ctx.line_to(*pts[1]); ctx.line_to(pts[1][0]+(pts[2][0]-pts[1][0])*q, pts[1][1]+(pts[2][1]-pts[1][1])*q)
    ctx.stroke(); ctx.restore()

def plane_icon(ctx, x, y, s, c=WHITE):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.new_path()
    ctx.move_to(-0.45, -0.02); ctx.line_to(0.45, -0.38); ctx.line_to(0.28, 0.38); ctx.line_to(0.02, 0.18); ctx.line_to(-0.08, 0.34); ctx.line_to(-0.1, 0.1); ctx.close_path()
    src(ctx, c); ctx.fill(); ctx.restore()

def phone_icon(ctx, x, y, s, c=WHITE):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); rrect(ctx, -0.28, -0.45, 0.56, 0.9, 0.1); src(ctx, c); ctx.fill()
    rrect(ctx, -0.2, -0.34, 0.4, 0.62, 0.03); src(ctx, NAVY); ctx.fill(); ctx.arc(0, 0.37, 0.04, 0, 2*math.pi); src(ctx, c); ctx.fill(); ctx.restore()

def scooter(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # speed lines
    for i in range(4):
        L = 0.3 + 0.2*((i*37) % 3); yy = -0.35 + i*0.18; ox = -0.75 - ((t*3 + i*0.3) % 0.4)
        ctx.new_path(); ctx.move_to(ox, yy); ctx.line_to(ox - L, yy); ctx.set_source_rgba(*GOLD[:3], 0.7); ctx.set_line_width(0.035); ctx.stroke()
    for wx in (-0.42, 0.45):
        ctx.arc(wx, 0.3, 0.17, 0, 2*math.pi); src(ctx, INK); ctx.fill(); ctx.arc(wx, 0.3, 0.07, 0, 2*math.pi); src(ctx, hexc("D9D9E0")); ctx.fill()
        ctx.save(); ctx.translate(wx, 0.3); ctx.rotate(t*12); ctx.move_to(-0.07, 0); ctx.line_to(0.07, 0); ctx.set_line_width(0.02); src(ctx, INK); ctx.stroke(); ctx.restore()
    ctx.new_path(); ctx.move_to(-0.6, 0.22); ctx.curve_to(-0.55, -0.05, -0.2, -0.02, 0.0, 0.08); ctx.line_to(0.3, 0.08)
    ctx.line_to(0.42, -0.35); ctx.line_to(0.5, -0.35); ctx.line_to(0.62, 0.22); ctx.close_path(); src(ctx, RED); ctx.fill()
    ctx.new_path(); ctx.move_to(0.42, -0.35); ctx.line_to(0.32, -0.42); ctx.set_line_width(0.05); src(ctx, INK); ctx.stroke()
    # delivery box with mark
    rrect(ctx, -0.62, -0.42, 0.42, 0.38, 0.04); src(ctx, NAVY); ctx.fill()
    ctx.restore(); draw_mark(ctx, x + (-0.41)*s, y + (-0.23)*s, 0.26*s)
    # rider (simple)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0.12, -0.62, 0.12, 0, 2*math.pi); src(ctx, GOLD); ctx.fill()
    ctx.new_path(); ctx.move_to(0.1, -0.5); ctx.line_to(0.02, -0.12); ctx.line_to(0.22, 0.06); ctx.set_line_width(0.1); src(ctx, NAVY2); ctx.stroke()
    ctx.new_path(); ctx.move_to(0.08, -0.4); ctx.line_to(0.34, -0.36); ctx.set_line_width(0.07); ctx.stroke()
    ctx.restore()

# ---------- backgrounds ----------
def bg_navy(ctx, t):
    src(ctx, NAVY); ctx.paint()
    rg = cairo.RadialGradient(W/2, H*0.62, 50, W/2, H*0.62, H*0.75)
    rg.add_color_stop_rgba(0, 0.30, 0.18, 0.12, 0.9); rg.add_color_stop_rgba(1, 0.05, 0.05, 0.15, 0); ctx.set_source(rg); ctx.paint()
    pattern(ctx, t, 0.06)

def bg_cream(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *CREAM); g.add_color_stop_rgba(1, *CREAM2)
    ctx.set_source(g); ctx.paint(); pattern(ctx, t, 0.07)

def pattern(ctx, t, a):
    step = 300; off = (t*18) % step
    for j in range(-1, H//step + 2):
        for i in range(-1, W//step + 2):
            x = i*step + (step/2 if j % 2 else 0) + off*0.3; y = j*step + off
            draw_mark(ctx, x, y, 130, a)

def border(ctx, a=1.0):
    ctx.save(); ctx.set_source_rgba(*GOLD[:3], 0.9*a); ctx.set_line_width(6); rrect(ctx, 30, 30, W-60, H-60, 30); ctx.stroke()
    ctx.set_line_width(2); rrect(ctx, 44, 44, W-88, H-88, 22); ctx.stroke(); ctx.restore()

# ---------- scenes ----------
def word_tag(ctx, t, items, y):
    """items: list of (start, end, text, size, color). Text pops in and slides out."""
    for a, b, s, size, col in items:
        if t < a or t > b + 0.3: continue
        k = pop(t, a, 0.4); out = eo(prog(t, b, 0.3))
        txt(ctx, s, "play", size, col, W/2, y - 60*out, sc=0.6 + 0.4*k, alpha=min(1, k)*(1 - out), stroke=0)

def scene1(ctx, t):
    bg_navy(ctx, t)
    ty = 1420; rise = eo(prog(t, 0.0, 0.7))
    tandir(ctx, W/2, ty + (1 - rise)*700, 640, t, glow=0.6 + 0.4*prog(t, 0.5, 0.6))
    targets = [(-230, 930, -0.25), (230, 930, 0.25), (0, 820, 0.0)]
    for i, (dx, yy, r) in enumerate(targets):
        a = 1.25 + i*0.3; p = prog(t, a, 0.75)
        if p <= 0: continue
        e = eo(p); sx, sy = W/2, ty - 0.44*640
        x = sx + dx*e; y = sy + (yy - sy)*e - math.sin(math.pi*min(1, p))*220
        sc = 0.3 + 0.7*eback(p, 1.6); bob = math.sin(t*2.2 + i)*6 if p >= 1 else 0
        somsa(ctx, x, y + bob, 300*sc, r*e, seed=i)
        if p >= 1: steam(ctx, x, y - 90, t + i*0.4, 0.8, 0.5*prog(t, a+0.8, 0.5))
    word_tag(ctx, t - VO[0] + S[0], [(0.0, 1.9, "TANDIRDAN", 120, (246, 210, 126, 255)),
                                     (2.0, 3.1, "QARSILDOQ", 130, (246, 210, 126, 255))], 380)
    lt = t - VO[0] + S[0]
    if lt >= 3.2:
        k = pop(lt, 3.2, 0.4); k2 = pop(lt, 3.85, 0.45)
        txt(ctx, "ISSIQQINA", "play", 118, (255, 255, 255, 255), W/2, 330, sc=0.6 + 0.4*k, alpha=min(1, k))
        txt(ctx, "SOMSA!", "play", 190, (246, 210, 126, 255), W/2, 500, sc=0.5 + 0.5*k2, alpha=min(1, k2), rot=-0.03)

def scene2(ctx, t):
    bg_cream(ctx, t); border(ctx)
    lt = t - VO[1]
    txt(ctx, "«MEROS» OSHXONASI", "mont", 64, (18, 21, 64, 255), W/2, 330, sc=0.7 + 0.3*pop(lt, 0.3), alpha=cl(pop(lt, 0.3)))
    cx, cy = W/2, 1020
    dk = pop(lt, 0.05, 0.5); dout = eo(prog(lt, 1.8, 0.35))
    if dk > 0 and dout < 1:
        ctx.save(); ctx.translate(cx, cy + 40); ctx.scale(dk*(1 - 0.5*dout), dk*(1 - 0.5*dout)*0.55)
        ctx.arc(0, 0, 300, 0, 2*math.pi); ctx.set_source_rgba(0.98, 0.93, 0.80, 1 - dout); ctx.fill()
        ctx.arc(0, 0, 300, 0, 2*math.pi); ctx.set_source_rgba(0.85, 0.72, 0.5, 1 - dout); ctx.set_line_width(8); ctx.stroke()
        ctx.restore()
        txt(ctx, "XAMIR + GO‘SHT + PIYOZ", "mont", 50, (185, 131, 42, 255), W/2, 1440, sc=dk, alpha=cl(dk)*(1 - dout))
    # ingredients flying in
    ing = [(-1, 0.2, "meat"), (1, 0.45, "onion"), (-1, 0.7, "onion"), (1, 0.95, "meat"), (-1, 1.2, "dough"), (1, 1.4, "spice")]
    dout0 = eo(prog(lt, 1.8, 0.35))
    for i, (side, a, kind) in enumerate(ing):
        p = prog(lt, a, 0.9)
        if p <= 0 or dout0 >= 1: continue
        e = eio(p); x0 = W/2 + side*700; y0 = 700 + i*90
        tx, ty = cx + side*(50 + i*28), cy + 30 + (i % 3)*30 - 30
        x = x0 + (tx - x0)*e; y = y0 + (ty - y0)*e - math.sin(math.pi*p)*200; r = 120*(1 - 0.5*e)
        ctx.save(); ctx.translate(x, y); ctx.rotate(p*6*side); ctx.scale(1 - dout0, 1 - dout0)
        if kind == "meat": rrect(ctx, -r/2, -r/2, r, r, r*0.25); ctx.set_source_rgba(0.78, 0.30, 0.28, 1); ctx.fill(); rrect(ctx, -r/2, -r/2, r, r*0.3, r*0.15); ctx.set_source_rgba(1, 0.92, 0.88, 1); ctx.fill()
        elif kind == "onion":
            ctx.arc(0, 0, r/2, 0, 2*math.pi); ctx.set_source_rgba(0.75, 0.55, 0.85, 1); ctx.set_line_width(r*0.16); ctx.stroke()
            ctx.arc(0, 0, r/3.4, 0, 2*math.pi); ctx.set_source_rgba(0.95, 0.88, 0.98, 1); ctx.set_line_width(r*0.1); ctx.stroke()
        elif kind == "dough": ctx.arc(0, 0, r/2, 0, 2*math.pi); ctx.set_source_rgba(0.98, 0.94, 0.84, 1); ctx.fill()
        else:
            for k in range(7): ctx.arc(math.cos(k)*r*0.4, math.sin(k*1.7)*r*0.4, r*0.07, 0, 2*math.pi); ctx.set_source_rgba(0.35, 0.2, 0.1, 1); ctx.fill()
        ctx.restore()
    k = pop(lt, 1.8, 0.6)
    if k > 0:
        # golden plate glow
        rg = cairo.RadialGradient(cx, cy, 20, cx, cy, 420); rg.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.55*cl(k)); rg.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        ctx.set_source(rg); ctx.paint()
        somsa(ctx, cx, cy + math.sin(t*2)*8, 520*k, -0.05, seed=4)
        steam(ctx, cx, cy - 170, t, 1.1, 0.7*prog(lt, 2.4, 0.5))
    # ribbon "Ota-bobolar retsepti"
    r = pop(lt, 2.5, 0.5)
    if r > 0:
        ctx.save(); ctx.translate(W/2, 1440); ctx.scale(r, r)
        ctx.new_path(); ctx.move_to(-430, -60); ctx.line_to(430, -60); ctx.line_to(470, 0); ctx.line_to(430, 60); ctx.line_to(-430, 60); ctx.line_to(-470, 0); ctx.close_path()
        g = cairo.LinearGradient(0, -60, 0, 60); g.add_color_stop_rgba(0, *GOLD_L); g.add_color_stop_rgba(1, *GOLD_D); ctx.set_source(g); ctx.fill()
        ctx.restore()
        txt(ctx, "Ota-bobolar retsepti", "playb", 72, (18, 21, 64, 255), W/2, 1436, sc=r)
    m = pop(lt, 4.6, 0.5)
    if m > 0:
        heart(ctx, W/2 - 205, 1630, 90*m*(1 + 0.08*math.sin(t*8)), RED)
        txt(ctx, "mehr bilan", "playb", 90, (200, 67, 47, 255), W/2 + 50, 1625, sc=m, alpha=cl(m))

def menu_card(ctx, y, k, label, accent, icon, t):
    if k <= 0: return
    x = W/2 + (1 - cl(k))*W*0.9; w, h = 880, 230
    ctx.save(); ctx.translate(x - w/2, y - h/2)
    for i in range(4): rrect(ctx, 0, 10 + i*3, w, h, 40); ctx.set_source_rgba(0.4, 0.25, 0.1, 0.05); ctx.fill()
    rrect(ctx, 0, 0, w, h, 40); src(ctx, WHITE); ctx.fill()
    rrect(ctx, 0, 0, 22, h, 11); src(ctx, accent); ctx.fill()
    ctx.restore()
    icon(x - w/2 + 160, y)
    txt(ctx, label, "playb", 74, (18, 21, 64, 255), x + 110, y - 4)

def scene3(ctx, t):
    bg_cream(ctx, t); border(ctx)
    lt = t - VO[2]
    txt(ctx, "MENYU", "play", 130, (18, 21, 64, 255), W/2, 250, sc=0.7 + 0.3*pop(lt, -0.1), alpha=cl(pop(lt, -0.1)), track=18)
    ctx.set_source_rgba(*GOLD); ctx.rectangle(W/2 - 120*cl(pop(lt, 0.1)), 330, 240*cl(pop(lt, 0.1)), 6); ctx.fill()
    rows = [(0.0, "Go‘shtli somsa", RED, lambda x, y: somsa(ctx, x, y, 170, 0, seed=1)),
            (0.88, "Qovoqli somsa", ORANGE, lambda x, y: somsa(ctx, x, y, 170, 0.1, seed=2)),
            (1.76, "Ko‘katli somsa", GREEN, lambda x, y: somsa(ctx, x, y, 170, -0.1, seed=3)),
            (3.2, "Milliy taomlar", BLUE, lambda x, y: plov(ctx, x, y + 15, 190))]
    for i, (a, label, acc, ic) in enumerate(rows):
        menu_card(ctx, 520 + i*270, eback(prog(lt, a, 0.55), 1.2), label, acc, ic, t)
    # teapot pops next to last card
    b = pop(lt, 5.1, 0.5)
    if b > 0:
        ctx.save(); ctx.translate(W/2, 1640); ctx.scale(b, b); rrect(ctx, -400, -85, 800, 170, 85); src(ctx, NAVY); ctx.fill(); ctx.restore()
        txt(ctx, "Barchasi bir joyda!", "playb", 76, (246, 210, 126, 255), W/2, 1636, sc=b)

def bubble(ctx, x, y, w, h, left, k, fill):
    if k <= 0: return
    ctx.save(); ox = x if left else x + w; ctx.translate(ox, y + h); ctx.scale(k, k); ctx.translate(-ox, -(y + h))
    rrect(ctx, x, y, w, h, 26); src(ctx, fill); ctx.fill(); ctx.restore()

def scene4(ctx, t):
    bg_cream(ctx, t); border(ctx)
    lt = t - VO[3]
    # title
    tk = pop(lt, 0.0)
    plane_bg = 110
    txt(ctx, "Telegram botda", "mont", 66, (18, 21, 64, 255), W/2 + 40, 190, sc=0.7 + 0.3*tk, alpha=cl(tk))
    txt(ctx, "BUYURTMA BERING", "play", 92, (185, 131, 42, 255), W/2, 290, sc=0.7 + 0.3*pop(lt, 0.15), alpha=cl(pop(lt, 0.15)))
    if tk > 0:
        ctx.arc(W/2 - 300, 190, 42*tk, 0, 2*math.pi); src(ctx, hexc("2AABEE")); ctx.fill(); plane_icon(ctx, W/2 - 302, 192, 52*tk)
    # phone
    shrink = eio(prog(lt, 4.9, 0.7))
    py = 1080 + (1 - eback(prog(lt, 0.0, 0.7), 1.2))*1400 - shrink*90
    sc = 1 - 0.28*shrink
    ctx.save(); ctx.translate(W/2, py); ctx.scale(sc, sc)
    pw, ph = 600, 1100
    for i in range(5): rrect(ctx, -pw/2, -ph/2 + 14 + i*4, pw, ph, 70); ctx.set_source_rgba(0.2, 0.1, 0.0, 0.05); ctx.fill()
    rrect(ctx, -pw/2, -ph/2, pw, ph, 70); src(ctx, hexc("1B1B2A")); ctx.fill()
    sw, sh = pw - 36, ph - 36; sx, sy = -sw/2, -sh/2
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 56); ctx.clip()
    g = cairo.LinearGradient(0, sy, 0, sy + sh); g.add_color_stop_rgb(0, 0.86, 0.91, 0.84); g.add_color_stop_rgb(1, 0.80, 0.87, 0.78)
    ctx.set_source(g); ctx.paint()
    # header
    ctx.rectangle(sx, sy, sw, 150); src(ctx, NAVY); ctx.fill()
    ctx.arc(sx + 90, sy + 92, 40, 0, 2*math.pi); src(ctx, CREAM); ctx.fill(); draw_mark(ctx, sx + 90, sy + 92, 58)
    txt(ctx, "Meros Oshxona", "mont", 36, (255, 255, 255, 255), sx + 290, sy + 78)
    txt(ctx, "bot", "montm", 26, (190, 200, 230, 255), sx + 175, sy + 118)
    y0 = sy + 190
    # bot greeting
    k1 = pop(lt, 0.7, 0.35)
    bubble(ctx, sx + 24, y0, 420, 120, True, k1, WHITE)
    if k1 > 0.6:
        txt(ctx, "Assalomu alaykum!", "mont", 30, (30, 30, 40, 255), sx + 24 + 160, y0 + 40)
        txt(ctx, "Menyudan tanlang:", "montm", 28, (60, 60, 70, 255), sx + 24 + 150, y0 + 84)
    # buttons
    btns = ["Somsalar", "Milliy taomlar", "Savat", "Stol band qilish"]
    for i, b in enumerate(btns):
        k = pop(lt, 1.0 + i*0.12, 0.35)
        if k <= 0: continue
        bx = sx + 24 + (i % 2)*(sw/2 - 12); by = y0 + 140 + (i//2)*92; bw = sw/2 - 36
        pressed = (i == 0 and 2.0 <= lt < 2.3)
        ctx.save(); ctx.translate(bx + bw/2, by + 38); ctx.scale(k*(0.94 if pressed else 1), k*(0.94 if pressed else 1))
        rrect(ctx, -bw/2, -38, bw, 76, 18); ctx.set_source_rgba(*(GOLD if pressed else (0.36, 0.48, 0.38, 0.55))); ctx.fill(); ctx.restore()
        txt(ctx, b, "monts", 28, (255, 255, 255, 255), bx + bw/2, by + 38, sc=k)
    # tap ripple
    for ta, (tx, ty) in ((2.0, (sx + 24 + (sw/2 - 36)/2, y0 + 178)), (3.2, (sx + sw - 90, y0 + 470)), (3.9, (sx + sw/2, sy + sh - 70))):
        p = prog(lt, ta - 0.25, 0.7)
        if 0 < p < 1:
            ctx.arc(tx, ty, 30 + 60*p, 0, 2*math.pi); ctx.set_source_rgba(1, 1, 1, 0.6*(1 - p)); ctx.set_line_width(6); ctx.stroke()
            ctx.arc(tx + 10, ty + 14, 26, 0, 2*math.pi); ctx.set_source_rgba(0.1, 0.1, 0.15, 0.35*(1 - abs(p - 0.4)*1.6)); ctx.fill()
    # item card
    k2 = pop(lt, 2.4, 0.35)
    iy = y0 + 345
    bubble(ctx, sx + 24, iy, sw - 48, 200, True, k2, WHITE)
    if k2 > 0.6:
        somsa(ctx, sx + 120, iy + 100, 130, 0, seed=1)
        txt(ctx, "Go‘shtli somsa", "mont", 34, (30, 30, 40, 255), sx + 330, iy + 70)
        n = 1 + int(lt >= 3.2) + int(lt >= 3.35) + int(lt >= 3.5)
        txt(ctx, f"× {n}", "mont", 40, (185, 131, 42, 255), sx + 260, iy + 135)
        ctx.arc(sx + sw - 90, iy + 125, 38, 0, 2*math.pi); src(ctx, GOLD); ctx.fill()
        txt(ctx, "+", "mont", 54, (255, 255, 255, 255), sx + sw - 90, iy + 121)
    # order button bar
    k3 = pop(lt, 3.6, 0.3)
    if k3 > 0:
        bar_h = 110; rrect(ctx, sx + 24, sy + sh - bar_h - 20, sw - 48, bar_h, 30)
        src(ctx, hexc("2AABEE") if lt < 3.9 else GOLD_D); ctx.fill()
        txt(ctx, "Buyurtma berish", "mont", 38, (255, 255, 255, 255), sx + sw/2, sy + sh - bar_h/2 - 20, sc=k3)
    # confirmation
    k4 = pop(lt, 4.2, 0.4)
    cy = iy + 230
    bubble(ctx, sx + 24, cy, sw - 48, 150, True, k4, WHITE)
    if k4 > 0.6:
        check(ctx, sx + 105, cy + 75, 90, GREEN, prog(lt, 4.35, 0.4))
        txt(ctx, "Buyurtmangiz", "mont", 34, (30, 30, 40, 255), sx + 300, cy + 52)
        txt(ctx, "qabul qilindi!", "mont", 34, (62, 155, 79, 255), sx + 300, cy + 98)
    ctx.restore(); ctx.restore()
    # delivery scooter
    p = prog(lt, 5.0, 1.6)
    if p > 0:
        x = -300 + eio(p)*(W/2 + 300) if p < 1 else W/2 + (lt - 6.6)*60
        scooter(ctx, x, 1700 + math.sin(t*20)*3, 300, t)
        k5 = pop(lt, 5.5, 0.4)
        rrect(ctx, W/2 - 380, 1480 - 50, 760, 100, 50); ctx.set_source_rgba(*NAVY[:3], cl(k5)); ctx.fill()
        txt(ctx, "Issiq holda yetkazamiz!", "mont", 46, (246, 210, 126, 255), W/2, 1478, sc=k5, alpha=cl(k5))

LET = "MEROS"
def scene5(ctx, t):
    bg_cream(ctx, t); border(ctx)
    lt = t - S[4]
    # radiating gold rays behind the mark
    ra = cl(prog(lt, 0.3, 0.8))
    if ra > 0:
        ctx.save(); ctx.translate(W/2, 640); ctx.rotate(t*0.15)
        for i in range(24):
            ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, 900, i*2*math.pi/24, i*2*math.pi/24 + 0.06)
            ctx.close_path(); ctx.set_source_rgba(*GOLD[:3], 0.10*ra); ctx.fill()
        ctx.restore()
    mk = eback(prog(lt, 0.0, 0.8), 1.4)
    if mk > 0:
        draw_mark(ctx, W/2, 640, 500*mk, alpha=cl(mk), rot=(1 - cl(mk))*-math.pi/2)
        # shine sweep across the mark
        sp = prog(lt, 0.9, 0.7)
        if 0 < sp < 1:
            ctx.save(); ctx.translate(W/2, 640); ctx.scale(500/MW, 500/MW)
            ctx.push_group(); ctx.set_source_surface(MARK, -MW/2, -MH/2); ctx.paint()
            g = cairo.LinearGradient(-MW + sp*2*MW - 200, 0, -MW + sp*2*MW + 200, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.9, 0.85); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            ctx.set_operator(cairo.OPERATOR_ATOP); ctx.set_source(g); ctx.paint()
            ctx.pop_group_to_source(); ctx.paint(); ctx.restore()
    # MEROS letters
    f = font("play", 230); widths = [f.getlength(c) for c in LET]; total = sum(widths) + 14*4
    x = W/2 - total/2
    for i, (c, w) in enumerate(zip(LET, widths)):
        k = eo(prog(lt, 0.55 + i*0.08, 0.5))
        txt(ctx, c, "play", 230, (18, 21, 64, 255), x + w/2, 1100 + (1 - k)*80, alpha=k)
        x += w + 14
    sk = eo(prog(lt, 1.0, 0.6))
    txt(ctx, "SOMSA", "play", 96, (226, 174, 69, 255), W/2, 1265, alpha=sk, track=int(30 + 30*(1 - sk)))
    # tagline + contacts
    tg = pop(lt, 2.0, 0.45)
    txt(ctx, "Mazasi — meros!", "playb", 70, (185, 131, 42, 255), W/2, 1400, sc=0.7 + 0.3*tg, alpha=cl(tg))
    c1 = eo(prog(lt, 2.5, 0.5)); c2 = eo(prog(lt, 2.75, 0.5))
    for k, y, icon, label in ((c1, 1560, "tg", "@meros_bot"), (c2, 1690, "ph", "+998 XX XXX XX XX")):
        if k <= 0: continue
        xo = (1 - k)*-200
        rrect(ctx, W/2 - 360 + xo, y - 52, 720, 104, 52); ctx.set_source_rgba(*NAVY[:3], k); ctx.fill()
        if icon == "tg":
            ctx.arc(W/2 - 290 + xo, y, 36, 0, 2*math.pi); ctx.set_source_rgba(0.16, 0.67, 0.93, k); ctx.fill(); plane_icon(ctx, W/2 - 292 + xo, y + 2, 44)
        else:
            ctx.arc(W/2 - 290 + xo, y, 36, 0, 2*math.pi); ctx.set_source_rgba(*GOLD[:3], k); ctx.fill(); phone_icon(ctx, W/2 - 290 + xo, y, 46)
        txt(ctx, label, "mont", 46, (255, 255, 255, 255), W/2 + 30 + xo, y - 2, alpha=k)

SCENES = [scene1, scene2, scene3, scene4, scene5]

def frame_surface(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    i = max(k for k in range(5) if S[k] <= t)
    SCENES[i](ctx, t)
    # circle-wipe transition into scene i (first XF seconds of it)
    if i > 0 and t - S[i] < XF:
        p = eio((t - S[i]) / XF)
        old = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); octx = cairo.Context(old)
        SCENES[i-1](octx, t)
        R = math.hypot(W, H)/2 * p
        ctx.save(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.rectangle(0, 0, W, H); ctx.arc(W/2, H/2, R, 0, 2*math.pi); ctx.clip()
        ctx.set_source_surface(old, 0, 0); ctx.paint(); ctx.restore()
        ctx.arc(W/2, H/2, R, 0, 2*math.pi); ctx.set_source_rgba(*GOLD[:3], 1); ctx.set_line_width(26*(1 - p) + 4); ctx.stroke()
    # fade in from black at start
    if t < 0.25: ctx.set_source_rgba(0, 0, 0, 1 - t/0.25); ctx.paint()
    return surf

def frame_rgb(t):
    s = frame_surface(t); s.flush()
    a = np.ndarray((H, s.get_stride()//4, 4), np.uint8, s.get_data())[:, :W]
    return a[..., 2::-1].copy() if False else np.ascontiguousarray(a[..., [2, 1, 0]])

if __name__ == "__main__":
    out = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    if out.endswith(".png"):
        Image.fromarray(frame_rgb(t0)).save(out); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(round(t0*FPS)), int(round(t1*FPS))):
        p.stdin.write(frame_rgb(n/FPS).tobytes())
    p.stdin.close(); p.wait()
