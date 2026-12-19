"""Stollar uchun chop etiladigan QR kartalar (PNG). Har bir karta t.me/<bot>?start=table_N havolasini ochadi."""
import io
import os

import qrcode
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Montserrat.ttf")
W, H = 1200, 1700
GREEN, GOLD, CREAM = (22, 70, 52), (214, 170, 72), (250, 246, 236)


def table_link(bot_username, n):
    return f"https://t.me/{bot_username}?start=table_{n}"


def font(size, weight="ExtraBold"):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def fit(draw, text, weight, size, max_w):
    while size > 20:
        f = font(size, weight)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return font(size, weight)


def make_card(bot_username, n, name):
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=GREEN)
    d.text((W / 2, 150), name, font=fit(d, name, "ExtraBold", 96, W - 120), fill=CREAM, anchor="mm")
    d.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=6)
    d.text((W / 2, 440), f"STOL {n}", font=font(150, "Black"), fill=GREEN, anchor="mm")
    qr = qrcode.QRCode(border=2, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(table_link(bot_username, n))
    q = qr.make_image(fill_color=GREEN, back_color="white").convert("RGB").resize((760, 760), Image.NEAREST)
    im.paste(q, ((W - 760) // 2, 560))
    d.text((W / 2, 1400), "Kamerani QR-kodga tuting", font=font(56, "Bold"), fill=GREEN, anchor="mm")
    d.text((W / 2, 1480), "menyu ochiladi — buyurtma to‘g‘ri oshxonaga", font=font(40, "Medium"),
           fill=(70, 70, 70), anchor="mm")
    d.text((W / 2, 1570), "Ofitsiantni chaqirish va hisob ham shu yerda", font=font(36, "Medium"),
           fill=(110, 110, 110), anchor="mm")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


if __name__ == "__main__":
    open("/tmp/stol_test.png", "wb").write(make_card("meros_oshxona_bot", 5, "Meros oshxonasi"))
