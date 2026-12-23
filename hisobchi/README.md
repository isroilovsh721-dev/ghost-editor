# Oshxona hisobchisi (Telegram bot)

Oshxona egasi ish orasida ovozli xabar yuboradi, bot uni o'zi hisobga yozadi. Xarajat, qarz, oylik va kassa bitta joyda turadi, kimga qachon pul berish kerakligini bot o'zi eslatadi.

## Egasi nima deydi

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

## Ishga tushirish

1. [@BotFather](https://t.me/BotFather) da `/newbot` bilan **yangi** bot oching (kanal boti emas).
2. [Claude Console](https://platform.claude.com) da API kalit oching (claude.ai obunasidan alohida, pullik).
3. ElevenLabs hisobida API kalit oching.
4. Serverda `.env` fayl yarating. Kalitlarni chatga va gitga yozmang:

   ```
   HISOBCHI_BOT_TOKEN=...
   HISOBCHI_KOD=...             # o'ylab topilgan uzun kod: lotin harflari va raqamlar
   ANTHROPIC_API_KEY=...
   ELEVENLABS_API_KEY=...
   ```

5. Serverda ishga tushiring:

   ```bash
   docker build -t hisobchi hisobchi && docker run -d --name hisobchi --restart always --env-file .env -v hisobchi-data:/data hisobchi
   ```

6. Egasiga `https://t.me/<bot_nomi>?start=<HISOBCHI_KOD>` havolasini yuboring. U bir marta bosadi. Bu havolani olgan odam hisobni ko'ra oladi, shuning uchun boshqalarga bermang.

**ElevenLabs'siz:** `ELEVENLABS_API_KEY` qo'yilmasa, ovozni serverning o'zidagi bepul model taniydi (`pip install -r hisobchi/requirements-mahalliy.txt`, `ffmpeg` kerak, Docker'siz). Sinovda 15 soniyalik ovozga 4 yadroli protsessorda 8–10 soniya ketdi, qattiq shovqinda summalarni buzib yozdi.

**Arzonroq model:** gapni standart holatda `claude-opus-5-6` tushunadi. `CLAUDE_MODEL=claude-haiku-5-5` ancha arzon, lekin avval haqiqiy xabarlarda solishtirib ko'ring.

## Bilib qo'ying

- Bu ichki hisob. Soliq hisoboti va buxgalter o'rnini bosmaydi.
- «Qoldi» = kassa − shu kuni to'langan pul. Nasiyaga olingan mahsulot to'langan kuni chiqim bo'ladi.
- Naqd qarz olinsa yoki berilsa, u qarzlar ro'yxatiga tushadi, lekin kunlik kassa hisobiga qo'shilmaydi.
- Ovoz ElevenLabs'ga, matn va daftarning oxirgi yozuvlari Anthropic'ka yuboriladi (Anthropic so'rovlarni 30 kun saqlaydi).
- Baza bitta faylda (`/data/hisob.db`). `/fayl` buyrug'i hamma yozuvni Excel uchun yuboradi.

Testlar: `pytest tests/test_hisobchi.py`
