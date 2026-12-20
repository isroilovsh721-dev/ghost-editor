# Loro Piana — 9:16 storytelling (ssenariy + rasm promptlari). Obunachi taklifi, 2026-12-20.
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no watermark.\n\nScene: ")
PIETRO = ("Pietro (an elegant stick-figure wool merchant: round white head, neatly combed grey hair, small round "
          "glasses, thick white mustache, 1920s dark brown three-piece suit with a gold pocket-watch chain)")
FRANCO = ("Franco (a confident stick-figure fabric salesman: round white head, slicked-back black hair, thin black "
          "mustache, 1950s navy double-breasted suit, carrying a brown leather case of fabric samples)")
BROS = ("the two brothers Sergio and Pier Luigi (stick figures with round white heads; Sergio has short grey hair and "
        "a camel-colored blazer, Pier Luigi has dark wavy hair, a navy crew-neck sweater over a white shirt collar)")
VIC = ("wild vicunas (slender, graceful llama-like Andean animals with long necks, golden-cinnamon fur, white "
       "bellies and big dark eyes)")
CAP = "a plain beige cashmere baseball cap with no logo"
RICH = ("a quietly rich stick-figure man (round white head, neat silver hair, plain beige cashmere sweater, "
        "beige trousers, suede loafers, no logos anywhere)")

SCENES = [
 ("s00", "[dramatically] Logotipi yo‘q oddiy kepka... olti yuz dollar! Nega eng boy odamlar aynan shuni kiyadi?",
  f"{CAP} displayed alone on a velvet pedestal under a museum spotlight, like a priceless jewel; a crowd of shocked stick figures (round white heads, mouths wide open) stare at it through a velvet rope. Dark elegant background, dramatic golden light.",
  {"hook": True, "trig": "nega"}),
 ("s01", "Ming to‘qqiz yuz yigirma to‘rtinchi yil. Italiyaning tog‘li Kvarona shaharchasida Pietro Loro Piana mato fabrikasini ochadi.",
  f"A small old Italian alpine town in a green valley with stone houses, a church bell tower, snowy Alps behind and a clear river; {PIETRO} proudly stands at the gate of a small stone wool mill with a water wheel. Morning light.",
  {"stamp": ["1924-YIL", "KVARONA, ITALIYA"]}),
 ("s02", "Oilasi esa undan yuz yil oldin ham jun sotgan.",
  "An early-1800s Italian village market: stick-figure merchants (round white heads, old-fashioned coats, flat caps) weigh big bales of raw wool on a wooden scale beside horse carts, sepia-toned warm light, like an old memory.",
  {}),
 ("s03", "Ularning qoidasi bitta edi: dunyodagi eng nozik xomashyoni topish.",
  f"Inside the wool mill {PIETRO} examines a single soft tuft of wool through a big brass magnifying glass at a wooden table covered with wool samples, spools and scales. Warm window light, dust in the air.",
  {}),
 ("s04", "Urushdan keyin Franko bu matolarni dunyoning eng zo‘r tikuvchilariga sota boshlaydi.",
  f"{FRANCO} opens his sample case on the counter of an elegant 1950s tailor's shop; a stick-figure tailor (round white head, measuring tape around his neck, pins in his lapel) touches the fabric in amazement. Rolls of fine cloth on the shelves.",
  {}),
 ("s05", "Yetmishinchi yillarda kompaniyani aka-uka Serjio va Pier Luiji boshqaradi.",
  f"A stylish 1970s office with wooden panels and big windows over the alpine valley; {BROS} stand side by side behind a desk covered with fabric swatches, shaking hands with determined smiles.",
  {"stamp": ["1970-YILLAR", "YANGI AVLOD"]}),
 ("s06", "Endi ular tayyor kiyim ham tikishadi.",
  "A bright elegant atelier: stick-figure seamstresses (round white heads, white work coats) cut and sew a soft camel coat and a beige cashmere sweater on mannequins, fabric rolls in muted beige, grey and navy tones.",
  {}),
 ("s07", "Ammo eng katta sir — And tog‘laridagi kichkina hayvon: vikunya.",
  f"High in the Andes mountains of Peru: a herd of {VIC} grazing on golden grass on a high plateau, snowy peaks and a deep blue sky behind them. Majestic, calm.",
  {"badge": "QIZIQ FAKT"}),
 ("s08", "Qadimda uning junini faqat Inka qirollari kiyardi.",
  "An ancient Inca king stick figure (round white head, golden crown with feathers, large golden ear discs) sits on a stone throne wrapped in a soft golden-cinnamon robe, Inca stone temple walls and mountains behind him; servants bow.",
  {}),
 ("s09", "Yigirmanchi asrda ov tufayli ulardan atigi bir necha ming bosh qoladi.",
  f"A grey, misty, empty Andean plateau: only a few lonely {VIC} stand far apart; a sad stick-figure Andean shepherd (round white head, colorful woven poncho, knitted hat) looks at them with worry. Melancholic cold light.",
  {}),
 ("s10", "Ming to‘qqiz yuz to‘qson to‘rtinchi yili Loro Piana Peru qishloqlari bilan kelishadi: hayvonlar asraladi, junini kompaniya sotib oladi.",
  f"In an Andean village square, Sergio (stick figure: round white head, short grey hair, camel-colored blazer) shakes hands with a smiling village elder stick figure in a colorful woven poncho and knitted hat; villagers cheer, {VIC} in the background.",
  {"stamp": ["1994-YIL", "PERU"]}),
 ("s11", "Bugun vikunyalar soni ikki yuz mingdan oshgan.",
  f"A sunny Andean valley full of hundreds of healthy {VIC} running free; happy stick-figure villagers in colorful ponchos gently gather fleece; rainbow over the mountains.",
  {}),
 ("s12", "Vikunya juni odam sochidan olti barobar ingichka. Bitta palto — yigirma ming dollardan qimmat!",
  f"Split image: on top, a super close-up of a single thick human hair next to a tiny, ultra-fine golden vicuna fiber under a microscope lens; below, {RICH} tries on a soft golden-cinnamon coat in a luxury store while a shocked shop assistant stick figure holds a very long receipt.",
  {"flash": True, "shake": 8}),
 ("s13", "Ular hatto lotos gulining poyasidan ham mato to‘qishadi — Myanmada, qo‘lda.",
  "A calm misty lake at dawn with wooden stilt houses and pink lotus flowers; in a wooden house, stick-figure women (round white heads, colorful head wraps) pull thin fibers from lotus stems and weave them on a wooden hand loom.",
  {"badge": "QIZIQ FAKT"}),
 ("s14", "Ikki ming o‘n uchinchi yili hashamat giganti LVMH Loro Pianani ikki milliard yevroga sotib oladi.",
  f"A grand modern glass boardroom in Paris with the Eiffel Tower through the window; {BROS} shake hands with a tall stick-figure CEO (round white head, grey hair, sharp black suit) over a signed contract, a big pile of gold coins on the table.",
  {"stamp": ["2013-YIL", "2 MLRD YEVRO"], "flash": True}),
 ("s15", "Brendning siri — logotipsiz hashamat. Uni faqat biladiganlar taniydi.",
  f"A busy city street: stick figures wearing loud clothes covered in big flashy patterns hurry past; {RICH} walks calmly among them, and only one other well-dressed stick figure turns and nods knowingly at him.",
  {}),
 ("s16", "Boylar uchun bu kepka — «men bilaman» degan maxfiy belgi.",
  f"Close-up of {RICH} wearing {CAP} on a luxury yacht deck at sunset, giving a small secret wink; another rich stick figure wearing the same plain cap winks back from a neighboring yacht.",
  {"badge": "QIZIQ FAKT", "punch": True, "trig": "maxfiy"}),
 ("s17", "Bu kepkaning narxini bilmaydigan do‘stingizga videoni hoziroq yuboring!",
  "Two stick-figure friends (round white heads; one in a red hoodie, one in a green jacket) on a sofa; one shows his smartphone to the other, who drops his jaw in surprise. Cozy room, warm lamp light.",
  {}),
 ("s18", "Mana shunday... eng qimmat narsalar ba’zan eng sodda ko‘rinadi.",
  f"{CAP} resting on a simple wooden chair in an empty sunlit room, a soft golden light beam falling on it, a few golden-cinnamon vicuna fibers floating in the air. Quiet, elegant, minimal.",
  {"punchline": True, "trig": "sodda"}),
]
OUTRO_VO = ("Bu mavzuni obunachimiz taklif qildi! Siz qaysi brendni xohlaysiz? Izohda yozing! "
            "Har kuni yangi brend tarixi — hoziroq «Kreator Abdulaziz» sahifasiga obuna bo‘ling va videoni "
            "do‘stlaringizga yuboring!")

COVER = (f"Thumbnail-style composition: {CAP} glowing on a velvet pedestal in the centre, a single golden spotlight on it, "
         f"two {VIC.replace('wild vicunas', 'wild vicuna')} heads peeking from the sides, deep dark navy background with soft golden light. "
         "Keep the top fifth of the image and a lower-third band plain and calm (space for a title). Bold, high contrast, eye-catching.")

VOICE_SUBS = [("LVMH", "El-Vi-Em-Ash"), ("Loro Piana", "Loro Piana")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

if __name__ == "__main__":
    out = ["LORO PIANA — rasm promptlari (9:16, vertikal)",
           "Har bir promptni generatorga to‘liq qo‘ying. Rasmlarni shu raqamlar bilan nomlab yuboring (01.png, 02.png ...).", ""]
    for i, (k, n, p, fx) in enumerate(SCENES, 1):
        out += [f"===== {i:02d} =====", STYLE + p, ""]
    out += ["===== OBLOJKA =====", STYLE + COVER, ""]
    open("prompts.txt", "w").write("\n".join(out))
    import re
    words = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", n))) for _, n, _, _ in SCENES) + len(OUTRO_VO.split())
    print("scenes", len(SCENES), "words", words)
