# Storytelling video loyihasi — to‘liq xulosa

*14–20-dekabr 2026. Yangi sessiyada shu faylni Claude'ga ko‘rsating, shunda hammasini eslab oladi.*

---

## 1. Nima qildik

Siz 9 ta Pixar uslubidagi rasm va o‘zbekcha matn berdingiz. Shulardan **"Napoleon va quyonlar"** storytelling videosi yasaldi va Instagram'ga joylandi.

| | |
|---|---|
| **Video fayli** | `napoleon_va_quyonlar.mp4` (shu repozitoriyda) |
| **Format** | 1080×1920 (9:16), 30 fps, 92 soniya, ~68 MB |
| **Instagram** | https://www.instagram.com/reel/Dg-SJGaKuGq/ (@creator.abdulaziz) |
| **Joylangan vaqt** | 15-dekabr 2026, 19:52 (Toshkent) |

---

## 2. Video tuzilishi

1. **Intro hook (0:00–0:05):** "Yevropani titratgan imperator… QUYONLARDAN QOCHDI!", Napoleonning qo‘rqib ketgan kadri silkinib turadi.
2. **9 ta sahna**, har bir rasm uchun bitta sahna:
   1. Saroyda Napoleon, ustida "1807-YIL • FRANSIYA" shtampi yozuv mashinkasi tovushi bilan chiqadi.
   2. Odamlar quyonlarni olib keladi.
   3. Quyonlar to‘la dala. "Ammo kutilmagan hodisa…" deganda kamera keskin yaqinlashadi va zarb eshitiladi.
   4. Quyonlar Napoleonga yuguradi: kadr silkinadi, oq flesh chaqnaydi.
   5. Ofitserlar kuladi, kamera Napoleonga suriladi.
   6. "QIZIQ FAKT" belgisi: quyonlar uy quyonlari bo‘lib chiqadi.
   7. Napoleon aravaga qochadi.
   8. Aravada, quyonlar "navbatda" turibdi. Bu jumlani matnga men qo‘shdim, chunki rasm 9 ta, matn esa 8 qism edi.
   9. Final: baraban, keyin "ODDIY QUYONLAR!" yozuvi konfetti bilan chiqadi.
3. **Outro:** "Sizga yoqdimi?", "OBUNA BO‘LING" tugmasi.

**Doimiy elementlar:** karaoke subtitr (aytilayotgan so‘z sariq), Ken Burns kamera harakati, vinyetka, yengil kino donadorligi, tepada sariq progress chizig‘i.

---

## 3. Diktor ovozi

- **Xizmat:** ElevenLabs, model **Eleven v3**.
- **Ovoz:** **Azizbek – Storyteller** (o‘zbekcha), voice_id `YLpRHzXiynpFVbph1aWm`.
- Har bir sahna alohida faylda: intro, 1–9 sahnalar, outro, jami 11 ta. Shunda ovoz sahnaga aniq tushadi.
- Ohangni `[dramatically]`, `[excited]`, `[curious]`, `[pause]`, `[laughs]` kabi teglar boshqaradi.
- **Muhim saboq:** "1807" raqamini model inglizcha ("eighteen-oh-seven") o‘qidi. Narratsiyada yil va raqamlarni **so‘z bilan** yozing: "Bir ming sakkiz yuz yettinchi yil". Ekranda esa raqam qolaveradi.
- ElevenLabs flow: https://elevenlabs.io/app/flows/dSDwwcjZ2xtwwWy1lfDK

---

## 4. Musiqa va effektlar

- **Birinchi variant** multfilm uslubida edi: pitssikato marsh, ksilofon, "boing", "va-va-vaa" truba. Siz tarixiy fakt uchun g‘alati deb topdingiz, **rad etildi**.
- **Hozirgi variant** kinematografik va vazmin:
  - sekin torli akkordlar va past violonchel;
  - taranglik paytida yurak urishiga o‘xshash timpan;
  - finalda baraban, tarelka va tantanali akkord.
- **Effektlar** yumshoq: sahna almashganda "whoosh", mashinka tovushi, quyonlar dupuri, qadam tovushlari.
- Diktor gapirganda musiqa pasayadi. Umumiy balandlik -14 LUFS (Instagram standarti).

---

## 5. Instagram'ga joylash

- **Yo‘l:** Picsart orqali, Instagram akkaunti **@creator.abdulaziz** ulangan.
- **Eng yaxshi vaqt:** o‘zbek auditoriyasi uchun **19:50 Toshkent** atrofi, eng faol payt 20:00–22:00.
- **Qoida:** post qilishdan oldin Claude izoh va vaqtni ko‘rsatib, sizdan tasdiq oladi.
- **Ishlatilgan izoh:**

```
1807-yil. Napoleon Bonapart noodatiy ov uyushtiradi… ammo hammasi rejadagidek ketmaydi! 🐰👑

Yevropani larzaga solgan imperatorning eng g‘alati raqiblari — oddiy uy quyonlari edi 😄

Siz bu voqeani bilarmidingiz? Izohlarda yozing 👇

#tarix #napoleon #qiziqarlifaktlar #tarixiyfaktlar #quyonlar #uzbekistan #reels
```

- **Muqova:** rejalashtirilgan postda tanlab bo‘lmaydi. Kerak bo‘lsa Instagram'da **Edit → Edit cover** orqali o‘zgartiriladi.

---

## 6. Texnik sozlamalar (bir marta qilingan)

- **Tarmoq ruxsati:** bulutli muhitning (Default) ruxsat ro‘yxatiga ikki sayt qo‘shildi:
  - `upload.picsart.com`: videoni Picsart'ga yuklash;
  - `elevenlabsusercontent.com`: ElevenLabs ovozlarini yuklab olish.

  Endi telefondan yozsangiz ham hammasi ishlaydi. Mobil ilovada tasdiqlash oynasi ishlamaydi, shuning uchun yangi ruxsat kerak bo‘lsa kompyuter yoki brauzer kerak.
- **GitHub:** `isroilovsh721-dev/ghost-editor`, branch `claude/hopeful-pasteur-gppvme`.
- **Skriptlar** `storytelling-video/` papkasida:
  - `timeline.py`: rasmlar, sahna matnlari, kamera harakatlari, ovoz vaqtlari;
  - `render.py`: kadrlar, subtitrlar, effektlar;
  - `audio.py`: musiqa, SFX, diktor ovozi va ducking;
  - `fonts/`: Montserrat, Bangers, Playfair Display;
  - `README.md`: qisqa yo‘riqnoma.

---

## 7. Keyingi videolar uchun tartib

1. Siz rasmlar (9:16) va hikoya matnini yuborasiz.
2. Claude matnni sahnalarga bo‘ladi. Raqamlar so‘z bilan yoziladi, kerak bo‘lsa ko‘prik jumla qo‘shiladi.
3. ElevenLabs'da Azizbek ovozi bilan har bir sahna alohida o‘qitiladi.
4. Video yig‘iladi: hook, karaoke subtitr, effektlar, kinematografik musiqa.
5. MP4 sizga yuboriladi. Siz ko‘rib chiqib, kerak bo‘lsa tuzatish so‘raysiz.
6. Claude post vaqti va izohini taklif qiladi. Siz tasdiqlaganingizdan keyin Picsart orqali Instagram'ga rejalashtiriladi.

**Claude xotirasi:** bu yo‘nalish `storytelling-video-workflow` nomli eslatmada saqlangan.

---

## 8. Yangi sessiyada nima deyish kerak

Shu matnni nusxalab yuboring:

> `STORYTELLING_XULOSA.md` faylini o‘qi (isroilovsh721-dev/ghost-editor, branch claude/hopeful-pasteur-gppvme). Shu uslubda yangi storytelling video yasab ber: rasmlar va matnni hozir yuboraman.
