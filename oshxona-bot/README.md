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

🪑 Stol rejimi (QR / NFC):
- Har bir stolga QR karta (yoki NFC stiker) qo‘yiladi. Mijoz kamerani tutsa, bot «Siz 5-stoldasiz» deb ochiladi.
- Buyurtma manzil, telefon va cheksiz to‘g‘ridan-to‘g‘ri oshxonaga **«STOL 5»** bo‘lib boradi:
  👨‍🍳 Qabul qilindi → 🍽 Stolga olib borildi → ✅ Yakunlandi. Har bosqichda mijozga xabar boradi.
- Mijozda 🙋 «Ofitsiantni chaqirish» va 🧾 «Hisobni so‘rash» tugmalari bor; xodim «✅ Boryapman» bosadi.
- Stol rejimi 4 soatdan keyin yoki «🚪 Stoldan chiqish» bosilganda tugaydi.
- Admin panel → «🪑 Stollar va QR»: stollar sonini kiriting → «🖨 QR kartalarni olish» — har bir stol uchun
  chop etishga tayyor PNG karta va NFC stikerlar uchun havolalar keladi.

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

Bot 24/7 ishlashi uchun doimiy yoqiq qurilma kerak: VPS yoki eski Android telefon (Termux, pastga qarang). Ma’lumotlar `oshxona.db` faylida saqlanadi —
undan vaqti-vaqti bilan nusxa oling.

## Eski Android telefonda ishga tushirish (Termux)

1. Telefonga **F-Droid** ilovasini o‘rnating, undan **Termux** ni o‘rnating (Play Market’dagi eski versiya ishlamaydi).
2. Termux’da:
   ```bash
   pkg update -y && pkg install -y python git
   git clone <repo havolasi> && cd <papka>/oshxona-bot
   pip install -r requirements.txt
   cp .env.example .env && nano .env      # tokenni shu yerga yozing (hech kimga yubormang)
   termux-wake-lock                       # telefon uxlab qolsa ham bot ishlayversin
   python bot.py
   ```
3. Telefonni zaryadga ulab, Wi-Fi’da qoldiring. Android sozlamalarida Termux uchun «Batareyani tejash»ni o‘chiring.

## Sinov

`python3 test_flow.py` — Telegram’ga ulanmasdan butun oqimni sinaydi (49 ta tekshiruv).
