# Patrick bilan 8 haftalik reja (XAUUSD)

**Maqsad:** 2 oyda o'z savdo rejangiz, to'ldirilgan jurnalingiz va o'lchangan natijangiz bo'ladi. Foyda kafolatlanmaydi: ko'pchilik treyder pul yo'qotadi, prop challenge'dan ham ozchilik o'tadi.

**Kerak:** kuniga 30–45 daqiqa, MT5 demo hisob ($10 000), TradingView bepul tarifi. Hammasi tekin.

| Hafta | Mavzu | Hafta oxirida (imtihon) |
|---|---|---|
| 1 | Asoslar: MT5, XAUUSD, lot, spread, leverage, order turlari | 10 ta lot masalasidan 9 tasi to'g'ri; demo'da SL va TP bilan 3 ta mashq orderi |
| 2 | Risk: 1R, 0.5% qoida, risk/foyda nisbati, win rate, drawdown | Yozilgan risk qoidalari; 10 ta masaladan 9 tasi to'g'ri |
| 3 | Grafik: trend, tuzilma, support/resistance, H1 va M15, ATR | 10 ta skrinshotda trend va zonalarni belgilash, 8 tasi asosli |
| 4 | Bitta strategiya: yorib o'tish va qayta test; sessiyalar, yangiliklar | 1 betlik savdo rejasi: kirish, SL, TP, qachon savdo qilinmaydi |
| 5 | Backtest: tarixdan 100 ta misol | 100 qator jurnal; win rate, o'rtacha R va eng katta pasayish hisoblangan |
| 6 | Demo savdo 1 | Barcha savdolar jurnalda, qoida buzilishi 10% dan kam |
| 7 | Demo savdo 2: psixologiya, xatolar tahlili | Eng ko'p takrorlangan 1 ta xato topilgan va kamaygan |
| 8 | Yakuniy imtihon: demo'da mini prop challenge (5 savdo kuni) | Pastdagi shartlar |

Imtihondan o'tilmasa, hafta takrorlanadi. Shoshilish yo'q.

## O'quv strategiyasi: yorib o'tish va qayta test
Bu o'rganish uchun namuna. Foydali ekani isbotlanmagan, 5-haftada o'zimiz tekshiramiz.

1. **Yo'nalish (H1):** cho'qqi va tublar ko'tarilsa — faqat buy, pasaysa — faqat sell. Noaniq bo'lsa — savdo yo'q.
2. **Zona (M15):** narx kamida 2 marta qaytgan daraja.
3. **Yorib o'tish:** M15 shami darajadan tashqarida **yopiladi**.
4. **Kirish:** narx darajaga qaytib kelib, undan yana trend tomonga yopilganda.
5. **SL:** qayta test tubi (buy) yoki cho'qqisi (sell) ortida, kamida 1 × ATR(14, M15).
6. **TP:** 2R. (2R da nolga chiqish uchun taxminan 33% win rate kerak, spread hisobga olinmagan.)
7. **Vaqt:** London–New York kesishuvi, Toshkent vaqti bilan taxminan 18:00–22:00 (yozda 17:00–21:00).
8. **Savdo yo'q:** muhim AQSh yangiligidan (NFP, CPI, FOMC) 30 daqiqa oldin va keyin.

## Risk
- Savdoga 0.5% ($10 000 da $50). Kuniga ko'pi bilan 2 ta savdo.
- 2 ta zarar — kun tugadi. Bu kuniga ko'pi bilan taxminan −1%.
- `lot = risk ($) / (SL masofasi ($) × 100)`

## 8-hafta imtihoni
- [ ] Qoida buzilishi: 0
- [ ] Kunlik zarar limiti (−1%) buzilmagan
- [ ] Umumiy pasayish 5% dan kam
- [ ] Har bir savdo skrinshoti bilan jurnalda
- [ ] Hafta foyda yoki zarar bilan tugagani **baholanmaydi**: 5 kun buni ko'rsatish uchun juda qisqa

## Real pulga o'tish sharti
Hammasi bajarilsa, gaplashamiz:
- [ ] 8-hafta imtihonidan o'tilgan
- [ ] Demo'da kamida 100 ta savdo (odatda yana 2–3 oy)
- [ ] Shu 100 ta savdoda spread bilan o'rtacha natija 0R dan yuqori
- [ ] Yo'qotsangiz ham hayotingizga ta'sir qilmaydigan pul (qarz emas)

Shart bajarilmasa — strategiyani o'zgartiramiz yoki demo'da davom etamiz. "Bu menga to'g'ri kelmaydi" degan xulosa ham yaxshi natija: u tekinga olinadi.
