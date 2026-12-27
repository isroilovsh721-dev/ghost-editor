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

# 2-sinov: H1 daraja, M5/M15 kirish, kichik stop (2026-12-27)

Qoidalar `h1_m5_kirish.py` boshida. OANDA, M5 kirish, buy, xarajat $0.40.
"Stop >= $2" filtri birinchi natijadan KEYIN qo'shilgan (r=$0.02 bo'lgan savdo -44R bergani uchun).

| TP | Savdo | Win rate | O'rtacha | Tasodifiy kirish |
|---|---|---|---|---|
| 2R, filtrsiz | 728 | 35.6% | -0.088R | -0.107R |
| 2R, stop >= $2 | 679 | 35.9% | +0.003R | |
| 3R, stop >= $2 | 648 | 29.6% | +0.111R (±0.141) | -0.075R |
| 5R, stop >= $2 | 598 | 20.7% | +0.169R (±0.195) | -0.057R |

5R davrlar bo'yicha: 2006-2012 +0.52R, 2013-2018 -0.03R, 2019-2023 +0.22R, 2024-2026 -0.17R.
5R: maxDD 33R, ketma-ket 30 zarar. Bir nechta TP va TF sinalgan, eng yaxshisi tasodif bo'lishi mumkin.
M5 ma'lumoti: `5/` papkasi -> `dl/a5/`, `5m.parquet` -> `dl/b/`.

# 3-sinov: Malaysian SNR + SMC + tasdiq shami, TP 2R (2026-12-27)

Qoidalar `snr_smc.py` boshida. OANDA, buy+sell birga, xarajat $0.40, stop >= $2.

| Bosqich | M5 kirish | M15 kirish |
|---|---|---|
| A: H1 daraja + H1 tasdiq shami | -0.096R (1348) | -0.098R (1348) |
| B: kichik TF tasdiq shami | -0.114R (2255) | -0.155R (2368) |
| C: CHoCH + tasdiq shami | -0.095R (1550) | -0.056R (970) |
| D: CHoCH + BOS + tasdiq shami | -0.071R (1254) | +0.054R ±0.129 (486) |
| D2: D, SL oxirgi HL/LH ortida | -0.129R (954) | +0.015R (450) |

D, M15: buy +0.109R (232), tasodifiy buy +0.121R; sell +0.003R (254), tasodifiy sell -0.071R.
2-manbada D, M15: +0.034R ±0.127 (496). Tasodifdan ishonchli ustunlik topilmadi.

# 4-sinov: indikatorsiz SMC / SND / SNR / ICT, TP 1:2 (2026-12-27)

Qoidalar `price_action.py` boshida. 7 variantdan 2006-2018 da bittasi tanlandi: Malaysian SNR (RBS/SBR), H4 zona, H1 kirish.
$100 hisob, har savdoda $0.50 risk (qo'shilmasdan), OANDA:

| | Savdo | Yutgan | Yutqazgan | Sof |
|---|---|---|---|---|
| 2006-2026 | 790 | 301 | 489 | +$23.4 |
| 2019-2026 (ko'rilmagan) | 307 | 108 | 199 | -$1.4 |

2-manbada butun davr -$15 atrofida. Ustunlik topilmadi. SMC, SND, ICT variantlari tanlov davridayoq minusda.
ICT sessiyalari UTC deb olingan; 2-manbaning vaqt zonasi tasdiqlanmagan.

# 5-sinov: Alchemist (Malaysian SNR), TP 1:2 (2026-12-27)

Rasmiy qoida topilmadi; ochiq qo'llanmalar tavsifidan o'zimizning talqin, `alchemist.py` boshida.
8 variantdan 2006-2018 da tanlangani: D1 > H4 > H1, Quasimodo kirish, roadblock filtri bilan.
$100 hisob, har savdoda $0.50 risk (qo'shilmasdan):

| | Savdo | Yutgan | Yutqazgan | Sof | Eng katta pasayish |
|---|---|---|---|---|---|
| OANDA 2006-2026 | 208 | 83 | 125 | +$13.1 | $3.9 |
| OANDA 2019-2026 (ko'rilmagan) | 80 | 31 | 49 | +$4.2 | $3.3 |
| 2-manba 2004-2026-01 | 193 | 65 | 128 | -$6.3 | $13.3 |
| 2-manba 2019-2026-01 | 56 | 19 | 37 | -$1.5 | $7.2 |

Ikki manba bir-birini tasdiqlamadi. H4 > H1 > M15 ning 4 varianti ham ikkala manbada minusda.
