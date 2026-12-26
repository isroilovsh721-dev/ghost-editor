# Oshxona buyurtma boti (Telegram)

Mijozlar uchun:
- 🍽 Menyu: bo‘limlar → taomlar (rasm, tavsif, narx) → savat.
- 🚚 Yetkazib berish (lokatsiya yoki manzil) yoki 🏃 olib ketish (vaqt tanlanadi).
- 💳 To‘lov kartaga o‘tkazma orqali: bot karta raqamini va summani ko‘rsatadi, mijoz chek rasmini yuboradi.
- 📅 Stol band qilish: kun, vaqt, kishi soni, ism, telefon.
- 📦 Buyurtmalarim: oxirgi buyurtmalar va holati.

Oshxona uchun:
- Har bir buyurtma va bron **guruhga** ham, **admin(lar)ga** ham keladi (chek rasmi, lokatsiya bilan).
- Tugmalar: ✅ To‘lov tasdiqlandi → 🚚 Yo‘lga chiqdi / 🛍 Tayyor → ✅ Yakunlandi (yoki ❌ Rad etish).
  Har bosilganda mijozga avtomatik xabar boradi, kim bosgani yoziladi.
- Bron uchun: ✅ Tasdiqlash / ❌ Joy yo‘q.

Admin panel (`/admin` yoki «⚙️ Admin panel» tugmasi):
- Bo‘lim qo‘shish / nomini o‘zgartirish / o‘chirish.
- Taom qo‘shish (nom, narx, tavsif, rasm), narx/nom/rasmni o‘zgartirish, «⛔ tugadi» belgisi, o‘chirish.
- Karta raqami va egasi, yetkazib berish narxi, aloqa matni.

## O‘rnatish

1. Telegram’da **@BotFather** → `/newbot` → nom bering → **token** oling.
2. Oshxona xodimlari uchun Telegram **guruh** oching va botni guruhga qo‘shing.
3. Serverda:
   ```bash
   pip install -r requirements.txt
   cp .env.example .env      # va ichini to‘ldiring
   python3 bot.py
   ```
4. Botga `/chatid` yozing — sizning ID raqamingiz chiqadi → `.env` dagi `ADMIN_IDS` ga yozing.
   Guruhda `/chatid` yozing — guruh ID si chiqadi → `ORDERS_CHAT_ID` ga yozing. Botni qayta ishga tushiring.
5. Botda `/admin` → bo‘limlar, taomlar, karta raqamini kiriting. Tayyor!

Bot 24/7 ishlashi uchun doimiy yoqiq server (VPS) kerak. Ma’lumotlar `oshxona.db` faylida saqlanadi —
undan vaqti-vaqti bilan nusxa oling.

## Sinov

`python3 test_flow.py` — Telegram’ga ulanmasdan butun oqimni sinaydi (31 ta tekshiruv).
