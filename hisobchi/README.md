# Ovozli hisobchi (ko'p mijozli Telegram bot)

Oshxona, do'kon yoki ustaxona egasi ish orasida ovozli xabar yuboradi, bot uni o'zi hisobga yozadi. Xarajat, qarz, oylik va kassa bitta joyda turadi, kimga qachon pul berish kerakligini bot o'zi eslatadi. Har bir mijozning daftari alohida faylda, mijozlar bir-birinikini ko'rmaydi.

## Mijoz nima deydi

| Gap | Nima yoziladi |
|---|---|
| «O'n kilo go'sht oldim, to'qqiz yuz ming» | xarajat |
| «Akmaldan ikki millionlik guruch oldim nasiyaga, juma kuni beraman» | qarz va muddati |
| «Akmalga bir million berdim» | qarz kamayadi |
| «Dilshodning oyligi besh million, har oyning beshinchisida» | oylik va to'lov kuni |
| «Dilshodga besh yuz ming avans berdim» | oylikdan ayiriladi |
| «Kassa olti million ikki yuz bo'ldi» | tushum, darhol kunlik hisobot chiqadi |
| «Go'sht to'qqiz yuz emas, to'qqiz yuz ellik edi» | eski yozuv tuzatiladi |
| «Bugun kimga pul berishim kerak?» | javob beradi |

Bot har safar nima eshitgani va nima yozganini ko'rsatadi. Xato bo'lsa, xabar ostidagi **❌ Noto'g'ri, o'chirish** tugmasi hammasini qaytaradi. Summa aniq eshitilmasa, yozmaydi va so'raydi.

## Eslatmalar (Toshkent vaqti)

- **09:00** bugun va ertaga kimga pul berish kerak, kechikkan qarzlar, berilmagan oyliklar. Dushanba kuni haftalik, oyning 1-kuni oylik hisobot (Excel fayli bilan) ham keladi.
- **13:00** hali xarajat yozilmagan bo'lsa
- **22:00** kunlik hisobot va kassa haqida savol
- **23:00** kassa hali aytilmagan bo'lsa

Vaqtlar `bot.py` dagi `reminders` funksiyasida.

## Mijoz yo'li

1. Botga `/start` bosadi, ma'lumoti qayerga ketishini o'qib, rozilik beradi. Shundan keyin 14 kunlik bepul sinov boshlanadi.
2. `/taklif` bir martalik havola beradi: sherik yoki xodim shu daftarga qo'shiladi. `/azolar` orqali chiqarib yuboradi.
3. Muddat tugashiga 3 kun qolganda, oxirgi kuni va tugagach bot eslatadi. Keyin yangi yozuv qabul qilinmaydi, eski hisobotlar va `/fayl` ishlayveradi.
4. `/ochirish` daftar faylini butunlay o'chiradi.

## Siz (admin)

- `/mijozlar` mijozlar, qolgan kunlari, 30 kunlik xabar va token sarfi. Pul yozuvlari ko'rinmaydi.
- `/obuna 3 30` 3-mijozga 30 kun qo'shadi. To'lovni kartaga olib, shu buyruqni yozasiz.

## Ishga tushirish (bepul, o'z kompyuteringizda)

Python 3.10+ kerak.

1. [@BotFather](https://t.me/BotFather) da `/newbot` bilan **yangi** bot oching (kanal boti emas).
2. [Google AI Studio](https://aistudio.google.com/apikey) da API kalit oching.
3. `hisobchi/.env` fayl yarating. Kalitlarni chatga va gitga yozmang:

   ```
   HISOBCHI_BOT_TOKEN=...
   GEMINI_API_KEY=...
   HISOBCHI_ADMIN=...
   HISOBCHI_TOLOV=Oyiga ... so'm. Karta: ... To'lagach chekni @... ga yuboring.
   ```

4. Ishga tushiring:

   ```bash
   pip install -r hisobchi/requirements.txt
   python hisobchi/bot.py
   ```

5. Botga `/id` yozing, chiqqan raqamni `HISOBCHI_ADMIN` ga qo'yib, botni qayta yoqing.

Kompyuter o'chiq bo'lsa, bot javob bermaydi va eslatma yubormaydi. Telegram kelgan xabarlarni 24 soatgacha saqlab turadi, yoqilganda bot ularni yozib oladi. Bitta token bilan bir vaqtda faqat bitta bot ishlasin.

**Serverda:** `docker build -t hisobchi hisobchi && docker run -d --name hisobchi --restart always --env-file .env -v hisobchi-data:/data hisobchi`

Qolgan sozlamalar `bot.py` boshida yozilgan.

## Bepul tarifning narxi

- **Maxfiylik.** Gemini'ning bepul tarifida Google yuborilgan ma'lumotdan mahsulotlarini yaxshilashda foydalanadi, uni xodimlar ko'rishi mumkin, va shartlarida maxfiy yoki shaxsiy ma'lumot yubormaslikni so'raydi. Shuning uchun bepul tarif faqat **sinov** uchun. Pul to'laydigan mijoz kelishi bilan Google hisobida to'lovni yoqing va `.env` ga `GEMINI_PULLIK=1` yozing (rozilik matnidagi ogohlantirish olinadi).
- **Limit.** Kunlik so'rovlar soni cheklangan va o'zgarib turadi, aniq raqam AI Studio'da ko'rinadi. Limit tugasa, bot avval ikkinchi modelga o'tadi, u ham tugasa xabarni saqlab, keyin yozadi. Bitta xabar = bitta so'rov.

## Bilib qo'ying

- Bu ichki hisob. Soliq hisoboti va buxgalter o'rnini bosmaydi.
- «Qoldi» = kassa − shu kuni to'langan pul. Nasiyaga olingan mahsulot to'langan kuni chiqim bo'ladi.
- Naqd qarz olinsa yoki berilsa, u qarzlar ro'yxatiga tushadi, lekin kunlik kassa hisobiga qo'shilmaydi.
- Hamma ma'lumot `hisobchi/data/` papkasida. Botni to'xtatib, shu papkadan muntazam nusxa oling: disk buzilsa, mijozlarning hisobi yo'qoladi.
- Pullik yo'l: `GEMINI_API_KEY` qo'yilmasa, gapni Claude (`ANTHROPIC_API_KEY`), ovozni ElevenLabs (`ELEVENLABS_API_KEY`) yoki serverdagi Whisper (`requirements-mahalliy.txt`, `ffmpeg`) tushunadi.

Testlar: `pytest tests/test_hisobchi.py`
