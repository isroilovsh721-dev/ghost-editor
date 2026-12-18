# Instagram story-teaser: videoning ilk ~10 s + 3.5 s "BUGUN 21:00 DA" kartasi
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)) + "/"; FD = D + "../fonts/"
W, H = 1080, 1920
def f(path, size, var=None):
    ft = ImageFont.truetype(path, size)
    if var:
        try: ft.set_variation_by_name(var)
        except Exception: pass
    return ft
BANG = FD + "Bangers-Regular.ttf.ttf"; MONT = FD + "Montserrat.ttf"
bg = Image.open(D + "img/s00.png").convert("RGB").resize((W, int(W * 2720 / 1530)))
bg = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(18))
bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
d = ImageDraw.Draw(bg)
def ct(y, txt, ft, fill, sw=6):
    d.text((W / 2, y), txt, font=ft, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0))
ct(520, "BUGUN SOAT 20:30 DA", f(BANG, 120), (255, 214, 64))
ct(660, "YANGI VIDEO!", f(BANG, 150), (255, 255, 255))
ct(860, "On Cloud qanday paydo bo‘lgan?", f(MONT, 56, "ExtraBold"), (255, 255, 255), 4)
ct(940, "To‘liq tarix — profilimizda", f(MONT, 52, "Bold"), (230, 230, 230), 4)
x0, x1, y0, y1 = 190, 890, 1080, 1210
pill = Image.new("RGBA", (W, H)); pd = ImageDraw.Draw(pill)
pd.rounded_rectangle((x0, y0, x1, y1), radius=65, fill=(225, 48, 108, 255))
bg = Image.alpha_composite(bg.convert("RGBA"), pill).convert("RGB"); d = ImageDraw.Draw(bg)
d.text((W / 2, (y0 + y1) / 2), "@creator.abdulaziz", font=f(MONT, 62, "Black"), fill=(255, 255, 255), anchor="mm")
ct(1330, "↑  PROFILGA O‘TING  ↑", f(MONT, 54, "Black"), (255, 255, 255), 4)
bg.save(D + "story_card.png")
run = lambda a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + a, check=True)
run(["-t", "10", "-i", D + "on_cloud_tarixi.mp4", "-af", "afade=t=out:st=9.6:d=0.4",
     "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", D + "st_a.mp4"])
run(["-ss", "84.5", "-t", "3.5", "-i", D + "audio/music.mp3", "-loop", "1", "-t", "3.5", "-i", D + "story_card.png",
     "-map", "1:v", "-map", "0:a", "-vf", "fade=t=in:st=0:d=0.3,format=yuv420p", "-af", "afade=t=in:d=0.3,afade=t=out:st=3.0:d=0.5",
     "-c:v", "libx264", "-crf", "22", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-shortest", D + "st_b.mp4"])
open(D + "st_list.txt", "w").write(f"file '{D}st_a.mp4'\nfile '{D}st_b.mp4'\n")
run(["-f", "concat", "-safe", "0", "-i", D + "st_list.txt", "-c", "copy", D + "on_cloud_story.mp4"])
print("ok")
