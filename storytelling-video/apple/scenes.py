# Apple — 9:16 storytelling (ssenariy + rasm promptlari)
STYLE = ("Vertical 9:16 hand-drawn 2D cartoon illustration in the style of a YouTube history explainer channel: "
         "simple stick-figure characters with big round white heads, small dot eyes and simple expressive mouths, "
         "thin stick-like limbs, clean black ink outlines, detailed textured painted backgrounds, warm muted vintage "
         "palette, subtle paper grain. No text, no letters, no logos, no watermark.\n\nScene: ")
JOBS = ("Steve (a lean stick-figure dreamer: round white head, long messy dark hair, short dark beard, "
        "small round glasses, faded denim shirt and jeans)")
JOBS_OLD = ("Steve (a lean stick-figure visionary: round white head, very short grey-dark hair, light stubble, "
            "small round rimless glasses, black turtleneck, blue jeans, grey sneakers)")
WOZ = ("Woz (a cheerful stick-figure engineer: round white head, bushy curly brown hair, big full brown beard, "
       "big square glasses, red plaid flannel shirt)")

SCENES = [
 ("s00", "[dramatically] Garajda tug‘ilgan kompaniya bir kun dunyodagi eng qimmat kompaniyaga aylanadi. Ammo avval... o‘z asoschisini haydab yuboradi.",
  f"Split composition: bottom half a small cluttered 1970s suburban garage with a workbench and a homemade computer, {JOBS} standing in the doorway; top half a gleaming futuristic glass skyscraper rising into golden clouds, with a giant shiny red apple fruit with one bite taken out floating above it. Dramatic warm light.",
  {"hook": True, "trig": "ammo"}),
 ("s01", "Ming to‘qqiz yuz yetmish oltinchi yil. Ikki Stiv — Jobs va Voznyak — garajda kompyuter yig‘ishadi.",
  f"Inside a cozy cluttered 1970s California family garage: {WOZ} solders a green circuit board at a wooden workbench under a hanging lamp, {JOBS} leans over his shoulder, excited. Tools, wires, cardboard boxes, a parked old car partly visible. Warm evening light through the open garage door.",
  {"stamp": ["1976-YIL", "KALIFORNIYA"]}),
 ("s02", "Voznyak — daho muhandis. Jobs esa — orzu sotuvchi.",
  f"Two-panel style single image: on the left {WOZ} surrounded by glowing circuit diagrams and floating light bulbs, happily concentrating; on the right {JOBS} confidently pitching with an open hand gesture to a curious stick-figure shop owner (round white head, bald, brown vest). Cozy 1970s setting.",
  {}),
 ("s03", "Pul topish uchun Jobs mikroavtobusini, Voznyak esa sevimli kalkulyatorini sotadi.",
  f"A sunny 1970s California street: {JOBS} sadly hands car keys to a buyer next to an old white-and-blue Volkswagen van; nearby {WOZ} reluctantly hands over a small vintage pocket calculator to another buyer. Both receive a few banknotes. Palm trees, bright light.",
  {}),
 ("s04", "Uchinchi sherik Ronald Ueyn o‘n foiz ulushini atigi sakkiz yuz dollarga sotib yuboradi. Bugun bu ulush milliardlab dollar turardi!",
  "A plain 1970s office desk: a middle-aged stick-figure man (round white head, grey side-parted hair, grey cardigan, tie) cheerfully signs a paper and takes a small stack of green banknotes; behind him a ghostly thought cloud shows an enormous mountain of gold coins and cash that he doesn't see. Humorous ironic mood.",
  {"badge": "QIZIQ FAKT", "shake": 6}),
 ("s05", "Birinchi do‘kon ellikta kompyuterga buyurtma beradi. Apple tug‘iladi!",
  f"A small 1970s computer shop counter: a stick-figure shop owner (round white head, bald, brown vest) hands an order paper to a delighted {JOBS}; {WOZ} carries a tall stack of simple wooden-cased computer boxes. Bright, happy mood, confetti-like sparkles.",
  {"flash": True}),
 ("s06", "Keyingi kompyuterlari millionlab sotiladi. Jobs yigirma besh yoshida millioner bo‘ladi.",
  f"{JOBS} in a smarter suit jacket over his shirt stands on a stage in front of a huge cheering crowd, holding up a beige 1970s personal computer with a keyboard; money bills rain from above, newspapers fly. Bright spotlights.",
  {"stamp": ["1980-YIL", "MILLIONER"]}),
 ("s07", "Ming to‘qqiz yuz sakson to‘rtinchi yil. Macintosh chiqadi. Ammo savdo kutilganidek bo‘lmaydi.",
  f"{JOBS} proudly presents a small beige boxy all-in-one computer with a tiny screen on a stage; but the audience seats are half empty and a sales chart on an easel behind him goes down with a red arrow. Mixed proud and worried mood.",
  {"stamp": ["1984-YIL", "MACINTOSH"]}),
 ("s08", "[dramatically] Va eng qiziq joyi: Jobs o‘zi yaratgan kompaniyadan haydaladi!",
  f"A long corporate boardroom table with stern stick-figure executives in dark suits, all pointing toward the door; {JOBS} walks out carrying a cardboard box with his things, head down. Rain outside the big windows, cold blue light.",
  {"stamp": ["1985-YIL", "HAYDALDI"], "shake": 10, "flash": True}),
 ("s09", "Asoschisini haydab yuborgan kompaniya haqida bilmaydigan do‘stingizga videoni hoziroq yuboring — davomi yanada qiziq!",
  "Two stick-figure friends (round white heads; one in a red hoodie, one in a green jacket) on a cozy sofa; one shows his smartphone screen to the other, who drops his jaw in surprise. A half-eaten red apple fruit on the coffee table. Cozy room, warm lamp light.",
  {}),
 ("s10", "Lekin u taslim bo‘lmaydi: yangi NeXT kompaniyasini ochadi va Pixar studiyasini sotib oladi.",
  f"{JOBS} stands confidently between two scenes: on the left a sleek black cube-shaped computer on a desk in a minimalist office; on the right an animation studio with stick-figure animators drawing a cute desk lamp character on big screens. Hopeful morning light.",
  {}),
 ("s11", "Bu orada Apple qulay boshlaydi. Ming to‘qqiz yuz to‘qson yettinchi yilga kelib kompaniya bankrotlik yoqasida edi.",
  "A gloomy empty corporate office: a giant red apple fruit with a bite taken out is cracking and wilting on a pedestal, a sales chart on the wall crashes down, worried stick-figure employees in suits hold their heads. Dark stormy light through the windows.",
  {"stamp": ["1997-YIL", "BANKROTLIK YOQASIDA"], "shake": 8}),
 ("s12", "Apple NeXTni sotib oladi va Jobs uyga qaytadi!",
  f"{JOBS_OLD} walks back through big glass doors of a corporate campus, sunlight streaming behind him, stick-figure employees lining the hallway clapping and cheering. Triumphant warm light.",
  {"flash": True, "trig": "qaytadi"}),
 ("s13", "Hatto eng katta raqib Microsoft ham Applega bir yuz ellik million dollar sarmoya kiritadi.",
  f"A big conference stage: {JOBS_OLD} stands under a huge projection screen that shows the face of another stick-figure businessman (round white head, neat brown hair, big round glasses, light blue sweater) smiling down; the audience gasps in surprise. A giant check-shaped piece of paper with no writing hangs to the side.",
  {"badge": "QIZIQ FAKT"}),
 ("s14", "Keyin ketma-ket zarbalar: rang-barang iMac va cho‘ntakka ming qo‘shiq sig‘adigan iPod.",
  f"{JOBS_OLD} on a stage beside a row of colorful translucent egg-shaped desktop computers (blue, orange, green, purple), and he pulls a small white music player with a round wheel out of his jeans pocket; music notes and white earphone cables swirl around. Bright, playful light.",
  {"stamp": ["1998–2001", "iMac • iPod"]}),
 ("s15", "[excited] Ikki ming yettinchi yil! Jobs sahnaga chiqib, iPhone'ni ko‘rsatadi!",
  f"{JOBS_OLD} on a dark stage under a single spotlight holds up a sleek black touchscreen smartphone glowing with colorful app icons; a huge audience of stick figures rises from their seats, camera flashes everywhere.",
  {"stamp": ["2007-YIL", "iPHONE"], "flash": True, "punch": True, "trig": "ko‘rsatadi"}),
 ("s16", "Ikki ming o‘n birinchi yili Jobs vafot etadi. Ammo uning kompaniyasi to‘xtamaydi.",
  "A quiet respectful scene at dusk: in front of a glass storefront, stick-figure people leave flowers, candles and red apple fruits on the ground. A soft warm sunset, calm and dignified mood.",
  {"stamp": ["2011-YIL"]}),
 ("s17", "Ikki ming o‘n sakkizinchi yili Apple qiymati bir trillion dollarga yetgan birinchi Amerika kompaniyasi bo‘ladi. Hammasi esa... bitta garajdan boshlangan.",
  f"A giant glowing ring-shaped modern office campus surrounded by green trees seen from above at golden hour, fireworks above it; in the foreground a tiny old garage with the open door, where young {JOBS} and {WOZ} wave happily.",
  {"stamp": ["2018-YIL", "1 TRILLION $"], "punchline": True, "trig": "garajdan"}),
]
OUTRO_VO = ("Keyingi videoda qaysi brend tarixini xohlaysiz? Izohda yozing! "
            "Har kuni yangi brend tarixi — hoziroq «Kreator Abdulaziz» sahifasiga obuna bo‘ling va videoni "
            "do‘stlaringizga yuboring!")

COVER = (f"Thumbnail-style composition: a giant shiny red apple fruit with one bite taken out glowing in the centre under a golden spotlight, "
         f"a tiny old 1970s garage with an open door at its base, and {JOBS_OLD} peeking from the right side with a surprised face. "
         "Deep dark navy background with soft golden light. Keep the top fifth of the image and a lower-third band plain and calm "
         "(space for a title). Bold, high contrast, eye-catching.")

VOICE_SUBS = [("Voznyak", "Voznyak"), ("iPhone'ni", "ayfonni"), ("iPod", "aypod"), ("iMac", "aymak"), ("NeXT", "Nekst")]
def voice_text(n):
    for a, b in VOICE_SUBS: n = n.replace(a, b)
    return n

SUNO = ("Style: cinematic documentary underscore, soft piano, warm strings, light electronic pulse, "
        "subtle timpani for the dramatic fall, uplifting inspiring build at the end, no vocals\n"
        "Instrumental: ON\nLength: ~2 minutes (shorter is fine, I will loop/trim)")

if __name__ == "__main__":
    out = ["APPLE — rasm promptlari (9:16, vertikal)",
           "Har bir promptni generatorga to‘liq qo‘ying. Rasmlarni shu raqamlar bilan nomlab yuboring (01.png, 02.png ...).", ""]
    for i, (k, n, p, fx) in enumerate(SCENES, 1):
        out += [f"===== {i:02d} =====", STYLE + p, ""]
    out += ["===== OBLOJKA =====", STYLE + COVER, ""]
    open("prompts.txt", "w").write("\n".join(out))
    import re
    words = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", n))) for _, n, _, _ in SCENES) + len(OUTRO_VO.split())
    print("scenes", len(SCENES), "words", words)
