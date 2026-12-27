# Backtest: qo'sh tub + sweep (XAUUSD H1, buy), 2026-12-27

Qoidalar `qosh_tub.py` boshida; natijani ko'rishdan oldin belgilangan. Xarajat: savdoga $0.40.

| Sinov | Savdo | Win rate | O'rtacha | Jami |
|---|---|---|---|---|
| OANDA, 2006-03 – 2026-12 | 559 | 34.3% | -0.038R (±0.119) | -21.1R |
| Shu, xarajatsiz | 559 | 34.3% | +0.026R | +14.8R |
| 2-manba, 2004-06 – 2026-01 | 589 | 35.5% | -0.013R (±0.116) | -7.6R |
| Tasodifiy buy (OANDA, 200 marta) | | | -0.022R (95%: -0.129…+0.087) | |

Xulosa: tasodifiy kirishdan ustunligi topilmadi. Eng katta pasayish 54.7R, eng uzun zarar seriyasi 10.

Cheklovlar: 2-manbada 32 kunlik teshik bor; spread doimiy olingan; svop hisobga olinmagan;
ma'lumot 2026-12-11 da tugaydi, shuning uchun 23-dekabrdagi savdo sinovga kirmagan.

Ma'lumot (Hugging Face): `bunqi/OANDA_XAUUSD_Gold` (`60/` papkasi → `dl/a/`),
`zaidsheikh0315/xauusd-historical-candles-2004-2026` (`1H.parquet` → `dl/b/`).
Ishga tushirish: `pip install pandas numpy pyarrow`, keyin `python qosh_tub.py`.
