# Oltin Squeeze H4 (1:2)

1. D1 (yopilgan sham): close > EMA50 va EMA20 > EMA50 -> faqat buy. Aksi -> faqat sell.
2. H4: Bollinger(20,2) kengligi / ATR(14) oxirgi 5 shamda 100 shamlik eng tor 25% ga tushgan (siqilish).
3. H4 shami band tashqarisida yopildi, MACD(12,26,9) gistogrammasi shu tomonda.
4. Keyingi sham ochilishida kirish. SL = 1.5 x ATR(14), TP = 2R. Bir vaqtda bitta savdo.

## Sinov (OANDA, xarajat $0.40 + buy svopi yiliga 5%)
4 strategiya x 2 TF x 2 stop = 16 variantdan 2006-2018 da tanlangan (ikki manbadagi o'rtacha t bo'yicha).

| | Savdo | Yutgan | O'rtacha | Pasayish |
|---|---|---|---|---|
| 2006-2026 | 454 | 41.9% | +0.190R ±0.136 | 10.7R |
| 2019-2026 (tanlovda ishlatilmagan) | 176 | 45.5% | +0.310R ±0.221 | 10.7R |
| - buy | 115 | 50.4% | +0.447R (tasodifiy buy +0.229R, p=0.08) | 6.6R |
| - sell | 61 | 36.1% | +0.053R (tasodifiy +0.061R) | 8.9R |
| 2-manba, 2019-2026-01 | 151 | 42.4% | +0.214R ±0.236 | 14.6R |

Cheklov: 2019-2026 foydasining ko'p qismi (54.6R dan 47R) 2024-2026 dagi kuchli o'sishdan.
Pine kodi TradingView'da hali ishga tushirib ko'rilmagan; u yerda H4/D1 sham chegaralari boshqacha, signallar biroz farq qiladi.
Kod: `../backtest/strategiya_lab.py`, `../backtest/strategiya_yakuniy.py`.
