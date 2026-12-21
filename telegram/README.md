# Telegram kanal: @creator_abdulaziz_ai

- `posts.json` — tayyor postlar (chiqarish tartibida), Telegram HTML formatida.
- `videos.json` — har bir post videosining manbasi (Picsart havolasi yoki `git:<branch>:<fayl>`).
- `post.py` — navbatdagi postni kanalga joylaydi, `log.md` ga yozadi. 48 MB dan katta videoni avtomatik siqadi.
- `log.md` — joylangan postlar jurnali (bir post ikki marta chiqmaydi).

## Ishlatish
```bash
python3 telegram/post.py --check    # bot va admin huquqini tekshirish
python3 telegram/post.py --dry-run  # navbatdagi postni ko'rish
python3 telegram/post.py            # joylash
```
Keyin `telegram/log.md` ni commit va push qiling.

## Kerak
- `TELEGRAM_BOT_TOKEN` muhit o'zgaruvchisi (egasi muhit sozlamalarida o'zi kiritadi; chatga yozilmaydi).
- Bot kanalga admin qilib qo'shilgan, "Post messages" huquqi bilan.
- Tarmoq: `api.telegram.org`, `gcdn.picsart.com` ruxsat etilgan.

## Avtomatik jadval
Har kuni **20:47 (Toshkent)** da bitta post chiqadi (rejalashtirilgan vazifa "Telegram kanal: kunlik post"). Bir kunda bittadan ortiq chiqmaydi. Qo'lda `post.py` ni ishga tushirmang, aks holda o'sha kungi post ikkinchisi bilan almashib ketadi.

## Qo'shimcha postlar (fakt va so'rovnomalar)
`extra_posts.json` — videolar orasida chiqadigan matnli postlar va so'rovnomalar. Har kuni **12:23 (Toshkent)** da bittasi avtomatik chiqadi (`python3 telegram/post.py --extra`). Strategiya: `STRATEGIYA.md`.
